// Оқу мазмұны content/<сынып>/<пән>.json файлдарында сақталады.
// Жаңа тақырып қосу үшін код өзгертудің қажеті жоқ — тек JSON файлды толтырыңыз.
//
// Әр тақырыпта екі сұрақ жинағы болады:
//   quiz — жаттығу тесті (тақырып бетінде, жауаптары көрсетіледі)
//   test — бақылау тесті (тек мұғалім тапсырма ретінде береді, жауаптары оқушыға ешқашан көрінбейді)
// Сұрақтар әр түрлі болғандықтан, оқушы жаттығудағы жауаптарды бақылауға көшіре алмайды.
import { readFileSync, existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const contentDir = path.join(here, '..', 'content');

export const ALL_GRADES = [5, 6, 7, 8, 9, 10, 11];
// Қазір іске қосылған сыныптар. Жаңа сынып қосқанда: ACTIVE_GRADES=7,8
export const GRADES = (process.env.ACTIVE_GRADES || '7')
  .split(',').map(Number).filter((g) => ALL_GRADES.includes(g));

export const SUBJECTS = [
  { id: 'til', name: 'Қазақ тілі' },
  { id: 'adebiet', name: 'Қазақ әдебиеті' },
];

const topics = new Map(); // id -> topic (жауаптарымен бірге)
const index = {};         // grade -> subject -> [topic id]

export function loadContent() {
  topics.clear();
  for (const g of GRADES) {
    index[g] = {};
    for (const s of SUBJECTS) {
      index[g][s.id] = [];
      const file = path.join(contentDir, String(g), `${s.id}.json`);
      if (!existsSync(file)) continue;
      const data = JSON.parse(readFileSync(file, 'utf8'));
      for (const t of data.topics || []) {
        const topic = { ...t, grade: g, subject: s.id };
        if (topics.has(topic.id)) throw new Error(`Қайталанған тақырып id: ${topic.id}`);
        for (const set of ['quiz', 'test']) {
          for (const [i, q] of (topic[set] || []).entries()) {
            if (!Number.isInteger(q.answer) || q.answer < 0 || q.answer >= q.options.length) {
              throw new Error(`${topic.id}: ${set}[${i}] — answer дұрыс емес`);
            }
          }
        }
        topics.set(topic.id, topic);
        index[g][s.id].push(topic.id);
      }
    }
  }
  return topics.size;
}

export const getTopic = (id) => topics.get(id) || null;

function readiness(t) {
  return {
    theory: Boolean(t.theory?.length),
    slides: Boolean(t.slides?.length),
    video: Boolean(t.video?.url),
    quiz: Boolean(t.quiz?.length),
    test: Boolean(t.test?.length),
  };
}

export function catalog() {
  return GRADES.map((g) => ({
    grade: g,
    subjects: SUBJECTS.map((s) => ({
      ...s,
      topics: index[g][s.id].map((id) => {
        const t = topics.get(id);
        return { id, title: t.title, section: t.section || null, quarter: t.quarter || null, ready: readiness(t) };
      }),
    })),
  }));
}

export function questions(list = [], withAnswers = false) {
  return list.map((q, i) => ({
    n: i,
    question: q.question,
    options: q.options,
    ...(withAnswers ? { answer: q.answer, explain: q.explain || null } : {}),
  }));
}

// Тақырып беті үшін: теория, слайд, видео, жаттығу тесті. Бақылау тесті ешқашан қосылмайды.
export function publicTopic(t, { withAnswers = false } = {}) {
  const { test, ...rest } = t;
  return { ...rest, ready: readiness(t), quiz: questions(t.quiz, withAnswers) };
}

// Тестті серверде тексеру
export function gradeQuiz(list = [], answers) {
  const details = list.map((q, i) => {
    const given = Number.isInteger(answers?.[i]) ? answers[i] : null;
    return { n: i, given, correct: q.answer, ok: given === q.answer, explain: q.explain || null };
  });
  return { score: details.filter((d) => d.ok).length, max: list.length, details };
}

// ҚР бағалау шкаласы: пайыз → 5 балдық баға
export function toFive(percent) {
  if (percent == null) return null;
  if (percent >= 85) return 5;
  if (percent >= 65) return 4;
  if (percent >= 40) return 3;
  return 2;
}

export function levelName(percent) {
  if (percent == null) return 'Дерек жоқ';
  if (percent >= 85) return 'Жоғары';
  if (percent >= 65) return 'Орташадан жоғары';
  if (percent >= 40) return 'Орташа';
  return 'Төмен';
}
