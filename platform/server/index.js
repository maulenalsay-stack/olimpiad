import express from 'express';
import path from 'node:path';
import { randomInt } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { db } from './db.js';
import { hashPassword, checkPassword, createSession, destroySession, loadUser, requireRole } from './auth.js';
import { loadContent, catalog, getTopic, publicTopic, gradeQuiz, GRADES } from './content.js';
import { askAssistant, Anthropic } from './ai.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const app = express();
app.use(express.json({ limit: '200kb' }));
app.use(loadUser);

const count = loadContent();
console.log(`Мазмұн жүктелді: ${count} тақырып`);

const bad = (res, msg, code = 400) => res.status(code).json({ error: msg });
const str = (v, max = 200) => (typeof v === 'string' ? v.trim().slice(0, max) : '');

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
  if (!req.user) return res.json({ user: null });
  const cls = req.user.class_id ? db.prepare('SELECT id, name, grade FROM classes WHERE id = ?').get(req.user.class_id) : null;
  res.json({ user: { ...req.user, class: cls } });
});

// ───────────── Мазмұн ─────────────
app.get('/api/catalog', (_req, res) => res.json(catalog()));

app.get('/api/topics/:id', (req, res) => {
  const t = getTopic(req.params.id);
  if (!t) return bad(res, 'Тақырып табылмады', 404);
  res.json(publicTopic(t, { withAnswers: req.user?.role === 'teacher' }));
});

// Өзін-өзі тексеру тесті (тапсырмаға жатпайды, ешқайда сақталмайды)
app.post('/api/topics/:id/check', (req, res) => {
  const t = getTopic(req.params.id);
  if (!t) return bad(res, 'Тақырып табылмады', 404);
  res.json(gradeQuiz(t, req.body.answers));
});

// ───────────── Мұғалім ─────────────
const teacher = requireRole('teacher');

function ownClass(req, classId) {
  return db.prepare('SELECT * FROM classes WHERE id = ? AND teacher_id = ?').get(Number(classId), req.user.id);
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
  if (!name || !GRADES.includes(grade)) return bad(res, 'Сынып атауы мен сыныбын (5–11) көрсетіңіз');
  const r = db.prepare('INSERT INTO classes (teacher_id, name, grade, join_code) VALUES (?, ?, ?, ?)')
    .run(req.user.id, name, grade, newJoinCode());
  res.json(db.prepare('SELECT * FROM classes WHERE id = ?').get(Number(r.lastInsertRowid)));
});

app.get('/api/teacher/classes/:id', teacher, (req, res) => {
  const cls = ownClass(req, req.params.id);
  if (!cls) return bad(res, 'Сынып табылмады', 404);
  const students = db.prepare("SELECT id, full_name, login, created_at FROM users WHERE class_id = ? AND role = 'student' ORDER BY full_name").all(cls.id);
  const assignments = db.prepare(`SELECT a.*, (SELECT COUNT(*) FROM submissions s WHERE s.assignment_id = a.id) AS done
                                  FROM assignments a WHERE class_id = ? ORDER BY created_at DESC`).all(cls.id);
  res.json({ class: cls, students, assignments });
});

app.post('/api/teacher/assignments', teacher, (req, res) => {
  const cls = ownClass(req, req.body.class_id);
  if (!cls) return bad(res, 'Сынып табылмады', 404);
  const t = getTopic(str(req.body.topic_id, 80));
  if (!t) return bad(res, 'Тақырып табылмады');
  const kind = req.body.kind === 'written' ? 'written' : 'quiz';
  if (kind === 'quiz' && !t.quiz?.length) return bad(res, 'Бұл тақырыпта әлі тест жоқ. «Жазбаша жауап» түрін таңдаңыз');
  const title = str(req.body.title, 160) || `${t.title} — ${kind === 'quiz' ? 'тест' : 'жазба жұмыс'}`;
  const r = db.prepare('INSERT INTO assignments (class_id, topic_id, kind, title, instructions, due_date) VALUES (?, ?, ?, ?, ?, ?)')
    .run(cls.id, t.id, kind, title, str(req.body.instructions, 3000) || null, str(req.body.due_date, 10) || null);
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
                                  s.teacher_mark, s.teacher_comment, s.created_at
                           FROM users u LEFT JOIN submissions s ON s.student_id = u.id AND s.assignment_id = ?
                           WHERE u.class_id = ? AND u.role = 'student' ORDER BY u.full_name`).all(a.id, a.class_id);
  const t = getTopic(a.topic_id);
  res.json({
    assignment: a,
    topic: t ? publicTopic(t, { withAnswers: true }) : null,
    rows: rows.map((r) => ({ ...r, answers: r.answers ? JSON.parse(r.answers) : null })),
  });
});

app.post('/api/teacher/submissions/:id/mark', teacher, (req, res) => {
  const mark = req.body.mark === '' || req.body.mark == null ? null : Number(req.body.mark);
  if (mark !== null && !(Number.isInteger(mark) && mark >= 0 && mark <= 100)) return bad(res, 'Баға 0–100 аралығында болуы керек');
  const r = db.prepare(`UPDATE submissions SET teacher_mark = ?, teacher_comment = ?
                        WHERE id = ? AND assignment_id IN (SELECT a.id FROM assignments a JOIN classes c ON c.id = a.class_id WHERE c.teacher_id = ?)`)
    .run(mark, str(req.body.comment, 2000) || null, Number(req.params.id), req.user.id);
  res.json({ ok: r.changes > 0 });
});

app.get('/api/teacher/ai-log', teacher, (req, res) => {
  res.json(db.prepare(`SELECT q.id, q.topic_id, q.question, q.answer, q.via_voice, q.created_at, u.full_name, c.name AS class_name
                       FROM ai_questions q JOIN users u ON u.id = q.user_id JOIN classes c ON c.id = u.class_id
                       WHERE c.teacher_id = ? ORDER BY q.id DESC LIMIT 200`).all(req.user.id)
    .map((r) => ({ ...r, topic_title: getTopic(r.topic_id)?.title || null })));
});

// ───────────── Оқушы ─────────────
const student = requireRole('student');

app.get('/api/student/assignments', student, (req, res) => {
  const rows = db.prepare(`SELECT a.*, s.id AS submission_id, s.auto_score, s.max_score, s.teacher_mark, s.teacher_comment, s.created_at AS submitted_at
                           FROM assignments a LEFT JOIN submissions s ON s.assignment_id = a.id AND s.student_id = ?
                           WHERE a.class_id = ? ORDER BY a.created_at DESC`).all(req.user.id, req.user.class_id);
  res.json(rows.map((r) => ({ ...r, topic_title: getTopic(r.topic_id)?.title || null })));
});

app.get('/api/student/assignments/:id', student, (req, res) => {
  const a = db.prepare('SELECT * FROM assignments WHERE id = ? AND class_id = ?').get(Number(req.params.id), req.user.class_id);
  if (!a) return bad(res, 'Тапсырма табылмады', 404);
  const s = db.prepare('SELECT * FROM submissions WHERE assignment_id = ? AND student_id = ?').get(a.id, req.user.id);
  const t = getTopic(a.topic_id);
  let result = null;
  if (s && a.kind === 'quiz' && t) result = gradeQuiz(t, JSON.parse(s.answers));
  res.json({
    assignment: a,
    topic: t ? publicTopic(t) : null,
    submission: s ? { ...s, answers: JSON.parse(s.answers) } : null,
    result,
  });
});

app.post('/api/student/assignments/:id/submit', student, (req, res) => {
  const a = db.prepare('SELECT * FROM assignments WHERE id = ? AND class_id = ?').get(Number(req.params.id), req.user.class_id);
  if (!a) return bad(res, 'Тапсырма табылмады', 404);
  if (db.prepare('SELECT 1 FROM submissions WHERE assignment_id = ? AND student_id = ?').get(a.id, req.user.id)) {
    return bad(res, 'Бұл тапсырманы сен орындап қойдың');
  }
  const t = getTopic(a.topic_id);
  let answers, score = null, max = null, result = null;
  if (a.kind === 'quiz') {
    answers = Array.isArray(req.body.answers) ? req.body.answers.map((x) => (Number.isInteger(x) ? x : null)) : [];
    result = gradeQuiz(t, answers);
    score = result.score; max = result.max;
  } else {
    const text = str(req.body.text, 20000);
    if (text.length < 5) return bad(res, 'Жауабыңды жаз');
    answers = { text };
  }
  db.prepare('INSERT INTO submissions (assignment_id, student_id, answers, auto_score, max_score) VALUES (?, ?, ?, ?, ?)')
    .run(a.id, req.user.id, JSON.stringify(answers), score, max);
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

  const topic = req.body.topic_id ? getTopic(str(req.body.topic_id, 80)) : null;
  const grade = req.user.class_id ? db.prepare('SELECT grade FROM classes WHERE id = ?').get(req.user.class_id)?.grade : null;
  try {
    const out = await askAssistant({ question, topic, grade, history: Array.isArray(req.body.history) ? req.body.history : [] });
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
