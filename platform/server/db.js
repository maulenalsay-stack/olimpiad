// Дерекқор: Node.js-тің ішкі SQLite модулі (қосымша орнату қажет емес).
// Өндіріске шыққанда PostgreSQL-ге ауыстыруға болады — сұраулар қарапайым SQL.
import { DatabaseSync } from 'node:sqlite';
import { mkdirSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const dataDir = process.env.DATA_DIR || path.join(here, '..', 'data');
mkdirSync(dataDir, { recursive: true });

export const db = new DatabaseSync(path.join(dataDir, 'platform.db'));
db.exec('PRAGMA journal_mode = WAL; PRAGMA foreign_keys = ON;');

db.exec(`
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY,
  role TEXT NOT NULL CHECK (role IN ('teacher','student')),
  full_name TEXT NOT NULL,
  login TEXT NOT NULL UNIQUE,
  pass_hash TEXT NOT NULL,
  class_id INTEGER REFERENCES classes(id) ON DELETE SET NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS classes (
  id INTEGER PRIMARY KEY,
  teacher_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  grade INTEGER NOT NULL CHECK (grade BETWEEN 5 AND 11),
  join_code TEXT NOT NULL UNIQUE,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS sessions (
  token TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS assignments (
  id INTEGER PRIMARY KEY,
  class_id INTEGER NOT NULL REFERENCES classes(id) ON DELETE CASCADE,
  topic_id TEXT NOT NULL,
  kind TEXT NOT NULL CHECK (kind IN ('quiz','written')),
  title TEXT NOT NULL,
  instructions TEXT,
  due_date TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS submissions (
  id INTEGER PRIMARY KEY,
  assignment_id INTEGER NOT NULL REFERENCES assignments(id) ON DELETE CASCADE,
  student_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  answers TEXT NOT NULL,
  auto_score INTEGER,
  max_score INTEGER,
  teacher_mark INTEGER,
  teacher_comment TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE (assignment_id, student_id)
);
CREATE TABLE IF NOT EXISTS ai_questions (
  id INTEGER PRIMARY KEY,
  user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
  topic_id TEXT,
  question TEXT NOT NULL,
  answer TEXT NOT NULL,
  via_voice INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
`);

db.exec(`
CREATE TABLE IF NOT EXISTS ai_usage (
  id INTEGER PRIMARY KEY,
  user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
  kind TEXT NOT NULL,
  model TEXT NOT NULL,
  input_tokens INTEGER NOT NULL DEFAULT 0,
  output_tokens INTEGER NOT NULL DEFAULT 0,
  cost_usd REAL NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
`);

// Жаңа бағандар (бұрыннан бар дерекқорды бұзбай қосамыз)
function addColumn(table, column, type) {
  const cols = db.prepare(`PRAGMA table_info(${table})`).all().map((c) => c.name);
  if (!cols.includes(column)) db.exec(`ALTER TABLE ${table} ADD COLUMN ${column} ${type}`);
}
// ai_status: none (ЖИ жоқ / тест) · pending (тексерілуде) · done · error
addColumn('submissions', 'ai_status', "TEXT NOT NULL DEFAULT 'none'");
addColumn('submissions', 'ai_score', 'INTEGER');
addColumn('submissions', 'ai_result', 'TEXT');
addColumn('submissions', 'needs_review', 'INTEGER NOT NULL DEFAULT 0');
addColumn('submissions', 'marked_at', 'TEXT');

// Қорытынды пайыз: мұғалім бағасы > ЖИ бағасы > тесттің автоматты нәтижесі
export const FINAL_PERCENT = `COALESCE(s.teacher_mark, s.ai_score,
  CASE WHEN s.max_score > 0 THEN CAST(ROUND(s.auto_score * 100.0 / s.max_score) AS INTEGER) END)`;

// Қазақстан уақыты (UTC+5) бойынша күн
const tzEnv = process.env.TZ_OFFSET || '+5 hours';
export const TZ = /^[+-]\d{1,2} hours$/.test(tzEnv) ? tzEnv : '+5 hours';
export const LOCAL_DAY = (col) => `date(${col}, '${TZ}')`;
