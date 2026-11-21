import express from 'express';
import path from 'node:path';
import { randomInt } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { db, FINAL_PERCENT, LOCAL_DAY, TZ } from './db.js';
import { hashPassword, checkPassword, createSession, destroySession, loadUser, requireRole } from './auth.js';
import { loadContent, catalog, getTopic, publicTopic, questions, gradeQuiz, toFive, levelName, GRADES } from './content.js';
import { askAssistant, gradeWritten, aiEnabled, onUsage, estimateCost, ASSIST_MODEL, GRADE_MODEL, Anthropic } from './ai.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const app = express();
app.use(express.json({ limit: '200kb' }));
app.use(loadUser);

const count = loadContent();
console.log(`Мазмұн жүктелді: ${count} тақырып (сыныптар: ${GRADES.join(', ')})`);

// ЖИ шығынын есепке алу
onUsage(({ kind, userId, model, usage }) => {
  db.prepare('INSERT INTO ai_usage (user_id, kind, model, input_tokens, output_tokens, cost_usd) VALUES (?, ?, ?, ?, ?, ?)')
    .run(userId, kind, model, usage?.input_tokens || 0, usage?.output_tokens || 0, estimateCost(model, usage));
});
// Бір оқушының күніне қоя алатын сұрақ саны (шығынды шектеу үшін)
const AI_DAILY_LIMIT = Number(process.env.AI_DAILY_LIMIT) || 30;

const bad = (res, msg, code = 400) => res.status(code).json({ error: msg });
const str = (v, max = 200) => (typeof v === 'string' ? v.trim().slice(0, max) : '');
const today = () => db.prepare(`SELECT date('now', '${TZ}') AS d`).get().d;
const isDate = (s) => /^\d{4}-\d{2}-\d{2}$/.test(s);

// Жауап жолын клиентке ыңғайлы түрге келтіру
function shapeSubmission(r) {
  if (!r) return r;
  const out = { ...r };
  if (typeof out.answers === 'string') out.answers = JSON.parse(out.answers);
  if (typeof out.ai_result === 'string') out.ai_result = JSON.parse(out.ai_result);
  if ('percent' in out) out.mark5 = toFive(out.percent);
  out.graded_by = out.teacher_mark != null ? 'teacher' : out.ai_score != null ? 'ai' : out.auto_score != null ? 'auto' : null;
  return out;
}

// ───────────── Тіркелу / кіру ─────────────
app.post('/api/auth/register-teacher', (req, res) => {
  const full_name = str(req.body.full_name, 120), login = str(req.body.login, 60).toLowerCase();
  const password = String(req.body.password || '');
  if (!full_name || !login || password.length < 6) return bad(res, 'Аты-жөні, логин және кемінде 6 таңбалы құпиясөз қажет');
  if (db.prepare('SELECT 1 FROM users WHERE login = ?').get(login)) return bad(res, 'Бұл логин бос емес');
  const r = db.prepare("INSERT INTO users (role, full_name, login, pass_hash) VALUES ('teacher', ?, ?, ?)")
    .run(full_name, login, hashPassword(password));
  createSession(res, Number(r.lastInsertRowid));
  res.json({ ok: true });
});

app.post('/api/auth/register-student', (req, res) => {
  const full_name = str(req.body.full_name, 120), login = str(req.body.login, 60).toLowerCase();
  const password = String(req.body.password || '');
  const code = str(req.body.join_code, 12).toUpperCase();
  if (!full_name || !login || password.length < 6) return bad(res, 'Аты-жөні, логин және кемінде 6 таңбалы құпиясөз қажет');
  const cls = db.prepare('SELECT id FROM classes WHERE join_code = ?').get(code);
  if (!cls) return bad(res, 'Сынып коды табылмады. Кодты мұғаліміңнен сұра');
  if (db.prepare('SELECT 1 FROM users WHERE login = ?').get(login)) return bad(res, 'Бұл логин бос емес');
  const r = db.prepare("INSERT INTO users (role, full_name, login, pass_hash, class_id) VALUES ('student', ?, ?, ?, ?)")
    .run(full_name, login, hashPassword(password), cls.id);
  createSession(res, Number(r.lastInsertRowid));
  res.json({ ok: true });
});

app.post('/api/auth/login', (req, res) => {
  const login = str(req.body.login, 60).toLowerCase();
  const u = db.prepare('SELECT id, pass_hash FROM users WHERE login = ?').get(login);
  if (!u || !checkPassword(String(req.body.password || ''), u.pass_hash)) return bad(res, 'Логин немесе құпиясөз қате', 401);
  createSession(res, u.id);
  res.json({ ok: true });
});

app.post('/api/auth/logout', (req, res) => { destroySession(req, res); res.json({ ok: true }); });

app.get('/api/me', (req, res) => {
  const config = { grades: GRADES, ai: aiEnabled() };
  if (!req.user) return res.json({ user: null, config });
  const cls = req.user.class_id ? db.prepare('SELECT id, name, grade FROM classes WHERE id = ?').get(req.user.class_id) : null;
  res.json({ user: { ...req.user, class: cls }, config });
});

// ───────────── Мазмұн ─────────────
app.get('/api/catalog', (_req, res) => res.json(catalog()));

app.get('/api/topics/:id', (req, res) => {
  const t = getTopic(req.params.id);
  if (!t) return bad(res, 'Тақырып табылмады', 404);
  res.json(publicTopic(t, { withAnswers: req.user?.role === 'teacher' }));
});

// Жаттығу тесті (ешқайда сақталмайды, бақылау тестінен бөлек сұрақтар)
app.post('/api/topics/:id/check', (req, res) => {
  const t = getTopic(req.params.id);
  if (!t) return bad(res, 'Тақырып табылмады', 404);
  res.json(gradeQuiz(t.quiz, req.body.answers));
});

// ───────────── ЖИ-мен тексеру кезегі ─────────────
const grading = new Set();
async function runAiGrading(submissionId) {
  if (grading.has(submissionId) || !aiEnabled()) return;
  grading.add(submissionId);
  try {
    const s = db.prepare('SELECT * FROM submissions WHERE id = ?').get(submissionId);
    if (!s) return;
    const a = db.prepare('SELECT * FROM assignments WHERE id = ?').get(s.assignment_id);
    const text = JSON.parse(s.answers).text;
    const result = await gradeWritten({ topic: getTopic(a.topic_id), assignment: a, text, userId: s.student_id });
    db.prepare(`UPDATE submissions SET ai_status = 'done', ai_score = ?, ai_result = ?, needs_review = ? WHERE id = ?`)
      .run(result.score, JSON.stringify(result), result.needs_review ? 1 : 0, submissionId);
  } catch (err) {
    console.error(`ЖИ тексеру қатесі (жауап #${submissionId}):`, err.message);
    db.prepare(`UPDATE submissions SET ai_status = 'error', needs_review = 1 WHERE id = ?`).run(submissionId);
  } finally {
    grading.delete(submissionId);
  }
}
// Сервер қайта іске қосылғанда тексерілмей қалған жауаптарды жалғастыру
if (aiEnabled()) {
  for (const { id } of db.prepare("SELECT id FROM submissions WHERE ai_status = 'pending'").all()) runAiGrading(id);
}

// ───────────── Мұғалім ─────────────
const teacher = requireRole('teacher');

function ownClass(req, classId) {
  return db.prepare('SELECT * FROM classes WHERE id = ? AND teacher_id = ?').get(Number(classId), req.user.id);
}
function ownStudent(req, studentId) {
  return db.prepare(`SELECT u.id, u.full_name, u.login, u.created_at, c.id AS class_id, c.name AS class_name, c.grade
                     FROM users u JOIN classes c ON c.id = u.class_id
                     WHERE u.id = ? AND u.role = 'student' AND c.teacher_id = ?`).get(Number(studentId), req.user.id);
}
function ownSubmission(req, id) {
  return db.prepare(`SELECT s.* FROM submissions s JOIN assignments a ON a.id = s.assignment_id JOIN classes c ON c.id = a.class_id
                     WHERE s.id = ? AND c.teacher_id = ?`).get(Number(id), req.user.id);
}

function newJoinCode() {
  const abc = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  for (;;) {
    const code = Array.from({ length: 6 }, () => abc[randomInt(abc.length)]).join('');
    if (!db.prepare('SELECT 1 FROM classes WHERE join_code = ?').get(code)) return code;
  }
}

app.get('/api/teacher/classes', teacher, (req, res) => {
  res.json(db.prepare(`SELECT c.*, (SELECT COUNT(*) FROM users u WHERE u.class_id = c.id) AS students
                       FROM classes c WHERE teacher_id = ? ORDER BY grade, name`).all(req.user.id));
});

app.post('/api/teacher/classes', teacher, (req, res) => {
  const name = str(req.body.name, 40), grade = Number(req.body.grade);
  if (!name || !GRADES.includes(grade)) return bad(res, `Сынып атауы мен сыныбын көрсетіңіз (қазір қолжетімді: ${GRADES.join(', ')})`);
  const r = db.prepare('INSERT INTO classes (teacher_id, name, grade, join_code) VALUES (?, ?, ?, ?)')
    .run(req.user.id, name, grade, newJoinCode());
  res.json(db.prepare('SELECT * FROM classes WHERE id = ?').get(Number(r.lastInsertRowid)));
});

app.get('/api/teacher/classes/:id', teacher, (req, res) => {
  const cls = ownClass(req, req.params.id);
  if (!cls) return bad(res, 'Сынып табылмады', 404);
  const total = db.prepare('SELECT COUNT(*) AS n FROM assignments WHERE class_id = ?').get(cls.id).n;
  const students = db.prepare(`
    SELECT u.id, u.full_name, u.login,
           COUNT(s.id) AS done,
           CAST(ROUND(AVG(${FINAL_PERCENT})) AS INTEGER) AS percent,
           MAX(s.created_at) AS last_at,
           SUM(CASE WHEN s.needs_review = 1 AND s.teacher_mark IS NULL THEN 1 ELSE 0 END) AS to_review
    FROM users u LEFT JOIN submissions s ON s.student_id = u.id
    WHERE u.class_id = ? AND u.role = 'student'
    GROUP BY u.id ORDER BY u.full_name`).all(cls.id)
    .map((r) => ({ ...r, total, mark5: toFive(r.percent), level: levelName(r.percent) }));
  const assignments = db.prepare(`SELECT a.*, (SELECT COUNT(*) FROM submissions s WHERE s.assignment_id = a.id) AS done
                                  FROM assignments a WHERE class_id = ? ORDER BY created_at DESC`).all(cls.id);
  res.json({ class: cls, students, assignments });
});

app.post('/api/teacher/assignments', teacher, (req, res) => {
  const cls = ownClass(req, req.body.class_id);
  if (!cls) return bad(res, 'Сынып табылмады', 404);
  const t = getTopic(str(req.body.topic_id, 80));
  if (!t || t.grade !== cls.grade) return bad(res, 'Тақырып табылмады');
  const kind = req.body.kind === 'written' ? 'written' : 'quiz';
  if (kind === 'quiz' && !t.test?.length) return bad(res, 'Бұл тақырыпта әлі бақылау тесті жоқ. «Жазбаша жауап» түрін таңдаңыз');
  const instructions = str(req.body.instructions, 3000) || null;
  if (kind === 'written' && !instructions) return bad(res, 'Жазбаша тапсырмаға нұсқаулық жазыңыз — ЖИ сол бойынша бағалайды');
  const title = str(req.body.title, 160) || `${t.title} — ${kind === 'quiz' ? 'тест' : 'жазба жұмыс'}`;
  const r = db.prepare('INSERT INTO assignments (class_id, topic_id, kind, title, instructions, due_date) VALUES (?, ?, ?, ?, ?, ?)')
    .run(cls.id, t.id, kind, title, instructions, str(req.body.due_date, 10) || null);
  res.json({ id: Number(r.lastInsertRowid) });
});

app.delete('/api/teacher/assignments/:id', teacher, (req, res) => {
  const r = db.prepare('DELETE FROM assignments WHERE id = ? AND class_id IN (SELECT id FROM classes WHERE teacher_id = ?)')
    .run(Number(req.params.id), req.user.id);
  res.json({ ok: r.changes > 0 });
});

app.get('/api/teacher/assignments/:id', teacher, (req, res) => {
  const a = db.prepare('SELECT a.* FROM assignments a JOIN classes c ON c.id = a.class_id WHERE a.id = ? AND c.teacher_id = ?')
    .get(Number(req.params.id), req.user.id);
  if (!a) return bad(res, 'Тапсырма табылмады', 404);
  const rows = db.prepare(`SELECT u.id AS student_id, u.full_name, s.id AS submission_id, s.answers, s.auto_score, s.max_score,
                                  s.ai_status, s.ai_score, s.ai_result, s.needs_review, s.teacher_mark, s.teacher_comment, s.created_at,
                                  ${FINAL_PERCENT} AS percent
                           FROM users u LEFT JOIN submissions s ON s.student_id = u.id AND s.assignment_id = ?
                           WHERE u.class_id = ? AND u.role = 'student' ORDER BY u.full_name`).all(a.id, a.class_id);
  const t = getTopic(a.topic_id);
  res.json({
    assignment: a,
    topic: t ? { id: t.id, title: t.title } : null,
    questions: a.kind === 'quiz' && t ? questions(t.test, true) : [],
    rows: rows.map(shapeSubmission),
  });
});

// Мұғалім бағаны өзгертеді (ЖИ бағасының үстінен) немесе бос қалдырып, ЖИ бағасына қайтарады
app.post('/api/teacher/submissions/:id/mark', teacher, (req, res) => {
  const s = ownSubmission(req, req.params.id);
  if (!s) return bad(res, 'Жауап табылмады', 404);
  const mark = req.body.mark === '' || req.body.mark == null ? null : Number(req.body.mark);
  if (mark !== null && !(Number.isInteger(mark) && mark >= 0 && mark <= 100)) return bad(res, 'Балл 0–100 аралығында болуы керек');
  db.prepare(`UPDATE submissions SET teacher_mark = ?, teacher_comment = ?, marked_at = datetime('now'),
              needs_review = CASE WHEN ? IS NOT NULL THEN 0 ELSE needs_review END WHERE id = ?`)
    .run(mark, str(req.body.comment, 2000) || null, mark, s.id);
  res.json({ ok: true, mark5: toFive(mark ?? s.ai_score) });
});

// ЖИ бағасын растау (тексеруді қажет ететін белгіні алып тастау)
app.post('/api/teacher/submissions/:id/approve', teacher, (req, res) => {
  const s = ownSubmission(req, req.params.id);
  if (!s) return bad(res, 'Жауап табылмады', 404);
  db.prepare('UPDATE submissions SET needs_review = 0 WHERE id = ?').run(s.id);
  res.json({ ok: true });
});

app.post('/api/teacher/submissions/:id/regrade', teacher, (req, res) => {
  const s = ownSubmission(req, req.params.id);
  if (!s) return bad(res, 'Жауап табылмады', 404);
  if (!aiEnabled()) return bad(res, 'ЖИ қосылмаған (ANTHROPIC_API_KEY жоқ)');
  const a = db.prepare('SELECT kind FROM assignments WHERE id = ?').get(s.assignment_id);
  if (a.kind !== 'written') return bad(res, 'Тест автоматты тексеріледі');
  db.prepare("UPDATE submissions SET ai_status = 'pending' WHERE id = ?").run(s.id);
  runAiGrading(s.id);
  res.json({ ok: true });
});

// Бір күнгі барлық бағалар (әдепкі — бүгін)
app.get('/api/teacher/daily', teacher, (req, res) => {
  const day = isDate(req.query.date) ? req.query.date : today();
  const classId = Number(req.query.class_id) || null;
  const rows = db.prepare(`
    SELECT s.id, s.student_id, u.full_name, c.id AS class_id, c.name AS class_name, a.id AS assignment_id, a.title, a.kind,
           s.auto_score, s.max_score, s.ai_status, s.ai_score, s.ai_result, s.needs_review, s.teacher_mark, s.teacher_comment,
           s.answers, s.created_at, ${FINAL_PERCENT} AS percent
    FROM submissions s
    JOIN assignments a ON a.id = s.assignment_id
    JOIN classes c ON c.id = a.class_id
    JOIN users u ON u.id = s.student_id
    WHERE c.teacher_id = ? AND ${LOCAL_DAY('s.created_at')} = ? AND (? IS NULL OR c.id = ?)
    ORDER BY c.name, u.full_name, s.created_at`).all(req.user.id, day, classId, classId).map(shapeSubmission);
  const graded = rows.filter((r) => r.percent != null);
  const dist = { 5: 0, 4: 0, 3: 0, 2: 0 };
  for (const r of graded) dist[r.mark5]++;
  res.json({
    date: day,
    today: today(),
    rows,
    summary: {
      total: rows.length,
      pending: rows.filter((r) => r.ai_status === 'pending').length,
      to_review: rows.filter((r) => r.needs_review && r.teacher_mark == null).length,
      avg: graded.length ? Math.round(graded.reduce((s, r) => s + r.percent, 0) / graded.length) : null,
      dist,
    },
  });
});

// Оқушының жеке беті: жалпы деңгейі, күн сайынғы бағалары, барлық жұмыстары
app.get('/api/teacher/students/:id', teacher, (req, res) => {
  const st = ownStudent(req, req.params.id);
  if (!st) return bad(res, 'Оқушы табылмады', 404);
  const subs = db.prepare(`
    SELECT s.id, a.id AS assignment_id, a.title, a.kind, a.topic_id, s.auto_score, s.max_score, s.ai_status, s.ai_score, s.ai_result,
           s.needs_review, s.teacher_mark, s.teacher_comment, s.answers, s.created_at, ${LOCAL_DAY('s.created_at')} AS day,
           ${FINAL_PERCENT} AS percent
    FROM submissions s JOIN assignments a ON a.id = s.assignment_id
    WHERE s.student_id = ? ORDER BY s.created_at DESC`).all(st.id).map(shapeSubmission);
  const missing = db.prepare(`SELECT a.id, a.title, a.due_date, a.created_at FROM assignments a
                              WHERE a.class_id = ? AND a.id NOT IN (SELECT assignment_id FROM submissions WHERE student_id = ?)
                              ORDER BY a.created_at DESC`).all(st.class_id, st.id);

  const graded = subs.filter((s) => s.percent != null);
  const avg = graded.length ? Math.round(graded.reduce((x, s) => x + s.percent, 0) / graded.length) : null;
  const byDay = {};
  for (const s of graded) (byDay[s.day] ||= []).push(s.percent);
  const days = Object.entries(byDay).sort(([a], [b]) => a.localeCompare(b)).map(([day, list]) => {
    const p = Math.round(list.reduce((x, y) => x + y, 0) / list.length);
    return { day, percent: p, mark5: toFive(p), count: list.length };
  });
  const bySubject = {};
  for (const s of graded) {
    const subj = getTopic(s.topic_id)?.subject || 'other';
    (bySubject[subj] ||= []).push(s.percent);
  }
  const subjects = Object.fromEntries(Object.entries(bySubject).map(([k, l]) => {
    const p = Math.round(l.reduce((x, y) => x + y, 0) / l.length);
    return [k, { percent: p, mark5: toFive(p), count: l.length }];
  }));
  // Соңғы 5 жұмыс пен алдыңғы 5 жұмысты салыстырып, үрдісті анықтау
  const recent = graded.slice(0, 5), prev = graded.slice(5, 10);
  const mean = (l) => l.reduce((x, s) => x + s.percent, 0) / l.length;
  const trend = prev.length >= 2 && recent.length >= 2 ? Math.round(mean(recent) - mean(prev)) : null;
  const aiQuestions = db.prepare('SELECT COUNT(*) AS n FROM ai_questions WHERE user_id = ?').get(st.id).n;

  res.json({
    student: st,
    summary: { percent: avg, mark5: toFive(avg), level: levelName(avg), done: subs.length, missing: missing.length, trend, ai_questions: aiQuestions },
    subjects,
    days,
    submissions: subs.map((s) => ({ ...s, topic_title: getTopic(s.topic_id)?.title || null })),
    missing,
  });
});

// Мұғалімнің сыныптары бойынша осы айдағы ЖИ шығыны (шамамен)
app.get('/api/teacher/ai-usage', teacher, (req, res) => {
  const rows = db.prepare(`
    SELECT kind, COUNT(*) AS calls, SUM(cost_usd) AS cost FROM ai_usage
    WHERE strftime('%Y-%m', created_at, '${TZ}') = strftime('%Y-%m', 'now', '${TZ}')
      AND (user_id = ? OR user_id IN (SELECT u.id FROM users u JOIN classes c ON c.id = u.class_id WHERE c.teacher_id = ?))
    GROUP BY kind`).all(req.user.id, req.user.id);
  const by = Object.fromEntries(rows.map((r) => [r.kind, { calls: r.calls, cost: r.cost }]));
  res.json({
    month_cost: rows.reduce((x, r) => x + r.cost, 0),
    ask: by.ask || { calls: 0, cost: 0 },
    grade: by.grade || { calls: 0, cost: 0 },
    models: { assist: ASSIST_MODEL, grade: GRADE_MODEL },
    daily_limit: AI_DAILY_LIMIT,
  });
});

app.get('/api/teacher/ai-log', teacher, (req, res) => {
  res.json(db.prepare(`SELECT q.id, q.topic_id, q.question, q.answer, q.via_voice, q.created_at, u.id AS student_id, u.full_name, c.name AS class_name
                       FROM ai_questions q JOIN users u ON u.id = q.user_id JOIN classes c ON c.id = u.class_id
                       WHERE c.teacher_id = ? ORDER BY q.id DESC LIMIT 200`).all(req.user.id)
    .map((r) => ({ ...r, topic_title: getTopic(r.topic_id)?.title || null })));
});

// ───────────── Оқушы ─────────────
const student = requireRole('student');

// Оқушыға мұғалімге арналған ескертпе мен «тексеру керек» белгісі көрсетілмейді
function forStudent(s) {
  if (!s) return s;
  const { needs_review, ai_result, ...rest } = s;
  return { ...rest, ai_result: ai_result ? { criteria: ai_result.criteria, feedback: ai_result.feedback } : null };
}

app.get('/api/student/assignments', student, (req, res) => {
  const rows = db.prepare(`SELECT a.*, s.id AS submission_id, s.auto_score, s.max_score, s.ai_status, s.ai_score, s.teacher_mark,
                                  s.created_at AS submitted_at, ${FINAL_PERCENT} AS percent
                           FROM assignments a LEFT JOIN submissions s ON s.assignment_id = a.id AND s.student_id = ?
                           WHERE a.class_id = ? ORDER BY a.created_at DESC`).all(req.user.id, req.user.class_id);
  res.json(rows.map((r) => ({ ...r, mark5: toFive(r.percent), topic_title: getTopic(r.topic_id)?.title || null })));
});

app.get('/api/student/assignments/:id', student, (req, res) => {
  const a = db.prepare('SELECT * FROM assignments WHERE id = ? AND class_id = ?').get(Number(req.params.id), req.user.class_id);
  if (!a) return bad(res, 'Тапсырма табылмады', 404);
  const s = db.prepare(`SELECT s.*, ${FINAL_PERCENT} AS percent FROM submissions s WHERE assignment_id = ? AND student_id = ?`).get(a.id, req.user.id);
  const t = getTopic(a.topic_id);
  let result = null;
  if (s && a.kind === 'quiz' && t) result = gradeQuiz(t.test, JSON.parse(s.answers));
  res.json({
    assignment: a,
    topic: t ? { id: t.id, title: t.title } : null,
    questions: a.kind === 'quiz' && t ? questions(t.test) : [],
    submission: forStudent(shapeSubmission(s)),
    result,
  });
});

// Тапсырманы тек БІР рет орындауға болады: тексеру мұнда және дерекқордағы UNIQUE шектеуінде
app.post('/api/student/assignments/:id/submit', student, (req, res) => {
  const a = db.prepare('SELECT * FROM assignments WHERE id = ? AND class_id = ?').get(Number(req.params.id), req.user.class_id);
  if (!a) return bad(res, 'Тапсырма табылмады', 404);
  if (db.prepare('SELECT 1 FROM submissions WHERE assignment_id = ? AND student_id = ?').get(a.id, req.user.id)) {
    return bad(res, 'Бұл тапсырманы сен орындап қойдың. Қайта орындауға болмайды', 409);
  }
  const t = getTopic(a.topic_id);
  let answers, score = null, max = null, result = null, aiStatus = 'none';
  if (a.kind === 'quiz') {
    answers = Array.isArray(req.body.answers) ? req.body.answers.slice(0, t.test.length).map((x) => (Number.isInteger(x) ? x : null)) : [];
    result = gradeQuiz(t.test, answers);
    score = result.score; max = result.max;
  } else {
    const text = str(req.body.text, 20000);
    if (text.length < 5) return bad(res, 'Жауабыңды жаз');
    answers = { text };
    aiStatus = aiEnabled() ? 'pending' : 'none';
  }
  let id;
  try {
    id = Number(db.prepare('INSERT INTO submissions (assignment_id, student_id, answers, auto_score, max_score, ai_status) VALUES (?, ?, ?, ?, ?, ?)')
      .run(a.id, req.user.id, JSON.stringify(answers), score, max, aiStatus).lastInsertRowid);
  } catch (err) {
    if (String(err.message).includes('UNIQUE')) return bad(res, 'Бұл тапсырманы сен орындап қойдың. Қайта орындауға болмайды', 409);
    throw err;
  }
  if (aiStatus === 'pending') runAiGrading(id);
  res.json({ ok: true, result });
});

// ───────────── ЖИ көмекші ─────────────
const aiHits = new Map(); // қарапайым шектеу: бір пайдаланушыға минутына 10 сұрақ
app.post('/api/ai/ask', requireRole(null), async (req, res) => {
  const question = str(req.body.question, 1500);
  if (question.length < 2) return bad(res, 'Сұрағыңды жаз немесе айт');
  const now = Date.now();
  const hits = (aiHits.get(req.user.id) || []).filter((t) => now - t < 60_000);
  if (hits.length >= 10) return bad(res, 'Тым көп сұрақ. Бір минуттан кейін қайталап көр', 429);
  aiHits.set(req.user.id, [...hits, now]);
  if (req.user.role === 'student' && aiEnabled()) {
    const used = db.prepare(`SELECT COUNT(*) AS n FROM ai_questions WHERE user_id = ? AND ${LOCAL_DAY('created_at')} = ?`).get(req.user.id, today()).n;
    if (used >= AI_DAILY_LIMIT) return bad(res, `Бүгінгі сұрақ шегі (${AI_DAILY_LIMIT}) бітті. Ертең қайта сұрай аласың`, 429);
  }

  const topic = req.body.topic_id ? getTopic(str(req.body.topic_id, 80)) : null;
  const grade = req.user.class_id ? db.prepare('SELECT grade FROM classes WHERE id = ?').get(req.user.class_id)?.grade : null;
  try {
    const out = await askAssistant({ question, topic, grade, userId: req.user.id, history: Array.isArray(req.body.history) ? req.body.history : [] });
    if (!out.demo && req.user.role === 'student') {
      db.prepare('INSERT INTO ai_questions (user_id, topic_id, question, answer, via_voice) VALUES (?, ?, ?, ?, ?)')
        .run(req.user.id, topic?.id || null, question, out.text, req.body.via_voice ? 1 : 0);
    }
    res.json({ answer: out.text, demo: Boolean(out.demo) });
  } catch (err) {
    if (err instanceof Anthropic.RateLimitError) return bad(res, 'Көмекші қазір бос емес, сәлден соң қайталап көр', 429);
    if (err instanceof Anthropic.AuthenticationError) { console.error('ЖИ: API кілті жарамсыз'); return bad(res, 'Көмекші баптауында қате бар', 500); }
    if (err instanceof Anthropic.APIError) { console.error('ЖИ қатесі', err.status, err.message); return bad(res, 'Көмекші уақытша қолжетімсіз', 502); }
    console.error(err);
    return bad(res, 'Көмекші уақытша қолжетімсіз', 502);
  }
});

// ───────────── Статикалық беттер ─────────────
app.use('/media', express.static(path.join(here, '..', 'content', 'media')));
app.use(express.static(path.join(here, '..', 'public')));
app.get(/^\/(?!api\/).*/, (_req, res) => res.sendFile(path.join(here, '..', 'public', 'index.html')));

const port = Number(process.env.PORT) || 3000;
app.listen(port, () => console.log(`Туған өлке платформасы: http://localhost:${port}`));
