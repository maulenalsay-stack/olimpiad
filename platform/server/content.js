// Оқу мазмұны content/<сынып>/<пән>.json файлдарында сақталады.
// Жаңа тақырып қосу үшін код өзгертудің қажеті жоқ — тек JSON файлды толтырыңыз.
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const contentDir = path.join(here, '..', 'content');

export const GRADES = [5, 6, 7, 8, 9, 10, 11];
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
        topics.set(topic.id, topic);
        index[g][s.id].push(topic.id);
      }
    }
  }
  return topics.size;
}

export const getTopic = (id) => topics.get(id) || null;

// Тақырыптың статусы: қандай материалдар дайын
function readiness(t) {
  return {
    theory: Boolean(t.theory?.length),
    slides: Boolean(t.slides?.length),
    video: Boolean(t.video?.url),
    quiz: Boolean(t.quiz?.length),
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

// Оқушыға жіберілетін нұсқа: тест жауаптары алынып тасталады
export function publicTopic(t, { withAnswers = false } = {}) {
  return {
    ...t,
    ready: readiness(t),
    quiz: (t.quiz || []).map((q, i) => ({
      n: i,
      question: q.question,
      options: q.options,
      ...(withAnswers ? { answer: q.answer, explain: q.explain || null } : {}),
    })),
  };
}

// Тестті серверде тексеру (жауаптар браузерге жіберілмейді)
export function gradeQuiz(t, answers) {
  const quiz = t.quiz || [];
  const details = quiz.map((q, i) => {
    const given = Number.isInteger(answers?.[i]) ? answers[i] : null;
    return { n: i, given, correct: q.answer, ok: given === q.answer, explain: q.explain || null };
  });
  return { score: details.filter((d) => d.ok).length, max: quiz.length, details };
}
