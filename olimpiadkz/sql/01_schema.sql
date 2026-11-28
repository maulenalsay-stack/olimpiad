-- olimpiadkz: схема. Барлық кесте RLS-пен жабық, деректерге тек SECURITY DEFINER функциялары арқылы қол жеткізіледі.
create extension if not exists pgcrypto with schema extensions;

create table if not exists teachers (
  id uuid primary key default gen_random_uuid(),
  login text unique not null,
  pass_hash text not null,
  full_name text not null,
  school text,
  active_until date,
  created_at timestamptz default now()
);

create table if not exists students (
  id uuid primary key default gen_random_uuid(),
  teacher_id uuid not null references teachers(id) on delete cascade,
  login text unique not null,
  pass_hash text not null,
  full_name text not null,
  grade int,
  created_at timestamptz default now()
);

create table if not exists sessions (
  token uuid primary key default gen_random_uuid(),
  role text not null check (role in ('student','teacher')),
  user_id uuid not null,
  expires_at timestamptz not null default now() + interval '30 days'
);

create table if not exists tests (
  id text primary key,
  subject text not null,          -- 'adebiet' | 'qazaq-tili'
  grade_label text not null,      -- '7 сынып', '6–7 сынып'
  title text not null,
  description text,
  sources text,
  per_variant int not null default 30,
  sort int default 0,
  published boolean default true
);

create table if not exists topics (
  test_id text references tests(id) on delete cascade,
  code text,
  name text not null,
  primary key (test_id, code)
);

create table if not exists questions (
  id serial primary key,
  test_id text not null references tests(id) on delete cascade,
  topic text not null,
  q text not null,
  options text[] not null,         -- options[1] әрқашан дұрыс жауап
  expl text,
  ord int
);
create index if not exists questions_test_idx on questions(test_id);

create table if not exists variants (
  test_id text references tests(id) on delete cascade,
  num int,
  question_ids int[] not null,
  primary key (test_id, num)
);

create table if not exists attempts (
  id uuid primary key default gen_random_uuid(),
  student_id uuid not null references students(id) on delete cascade,
  test_id text not null references tests(id),
  variant int not null,
  mode text not null default 'exam',
  started_at timestamptz default now(),
  finished_at timestamptz,
  score int,
  total int
);
create index if not exists attempts_student_idx on attempts(student_id);

create table if not exists attempt_items (
  attempt_id uuid references attempts(id) on delete cascade,
  pos int,                    -- сұрақтың нұсқадағы реті (1..30)
  question_id int references questions(id),
  opt_order int[] not null,   -- көрсетілетін ретпен опцияның бастапқы индексі (1..4)
  chosen int,                 -- оқушы таңдаған бастапқы индекс
  is_correct boolean,
  primary key (attempt_id, pos)
);

alter table teachers enable row level security;
alter table students enable row level security;
alter table sessions enable row level security;
alter table tests enable row level security;
alter table topics enable row level security;
alter table questions enable row level security;
alter table variants enable row level security;
alter table attempts enable row level security;
alter table attempt_items enable row level security;
-- Ешбір policy жоқ: anon/authenticated рөлдері кестелерді тікелей оқи да, жаза да алмайды.
revoke all on all tables in schema public from anon, authenticated;
