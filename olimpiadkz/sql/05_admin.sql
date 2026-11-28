-- olimpiadkz: 2-кезең — админ, мұғалім жазылымы, 3 оқушы шегі, төлемдер, өтінімдер, баптаулар.

create table if not exists admins (
  id uuid primary key default gen_random_uuid(),
  login text unique not null,
  pass_hash text not null,
  full_name text not null,
  created_at timestamptz default now()
);
alter table admins enable row level security;

alter table sessions drop constraint if exists sessions_role_check;
alter table sessions add constraint sessions_role_check check (role in ('student','teacher','admin'));

alter table teachers add column if not exists phone text;
alter table teachers add column if not exists max_students int not null default 3;
alter table teachers add column if not exists blocked boolean not null default false;
alter table teachers add column if not exists note text;

create table if not exists payments (
  id uuid primary key default gen_random_uuid(),
  teacher_id uuid references teachers(id) on delete set null,
  amount int not null default 0,
  plan text not null,                    -- 'month' | 'year' | 'trial' | 'custom'
  days int not null,
  active_until date not null,
  note text,
  created_at timestamptz default now()
);
alter table payments enable row level security;

create table if not exists settings (key text primary key, value text);
alter table settings enable row level security;
insert into settings(key, value) values
  ('price_month', '2500'), ('price_year', '15000'), ('kaspi_phone', ''), ('kaspi_name', ''),
  ('contact_phone', ''), ('trial_days', '3')
on conflict (key) do nothing;

create table if not exists leads (
  id uuid primary key default gen_random_uuid(),
  full_name text not null,
  phone text not null,
  school text,
  plan text,
  message text,
  status text not null default 'new',    -- new | contacted | paid | rejected
  created_at timestamptz default now()
);
alter table leads enable row level security;
revoke all on admins, payments, settings, leads from anon, authenticated;

-- Мұғалімнің жазылымы белсенді ме
create or replace function _teacher_active(p_teacher uuid) returns boolean
language sql security definer set search_path = public as $$
  select coalesce((select not blocked and active_until is not null and active_until >= current_date
                   from teachers where id = p_teacher), false);
$$;

-- Кіру: админ → мұғалім → оқушы
create or replace function login(p_login text, p_password text) returns json
language plpgsql security definer set search_path = public, extensions as $$
declare r record; t uuid;
begin
  select id, full_name, pass_hash into r from admins where lower(login) = lower(trim(p_login));
  if found and r.pass_hash = crypt(p_password, r.pass_hash) then
    insert into sessions(role, user_id, expires_at) values ('admin', r.id, now() + interval '7 days') returning token into t;
    return json_build_object('token', t, 'role', 'admin', 'name', r.full_name);
  end if;
  select id, full_name, pass_hash, blocked into r from teachers where lower(login) = lower(trim(p_login));
  if found and r.pass_hash = crypt(p_password, r.pass_hash) then
    if r.blocked then perform pg_sleep(0.6); raise exception 'BLOCKED'; end if;
    insert into sessions(role, user_id) values ('teacher', r.id) returning token into t;
    return json_build_object('token', t, 'role', 'teacher', 'name', r.full_name);
  end if;
  select id, full_name, pass_hash into r from students where lower(login) = lower(trim(p_login));
  if found and r.pass_hash = crypt(p_password, r.pass_hash) then
    insert into sessions(role, user_id) values ('student', r.id) returning token into t;
    return json_build_object('token', t, 'role', 'student', 'name', r.full_name);
  end if;
  perform pg_sleep(0.6);
  raise exception 'BAD_LOGIN' using errcode = '28P01';
end $$;

create or replace function me(p_token uuid) returns json
language plpgsql security definer set search_path = public as $$
declare s record; r json;
begin
  select * into s from sessions where token = p_token and expires_at > now();
  if not found then raise exception 'AUTH' using errcode = '28000'; end if;
  if s.role = 'admin' then
    select json_build_object('role','admin','name',full_name,'login',login) into r from admins where id = s.user_id;
  elsif s.role = 'teacher' then
    select json_build_object('role','teacher','name',full_name,'login',login,'school',school,
      'active_until', active_until, 'active', _teacher_active(id), 'max_students', max_students,
      'n_students', (select count(*) from students where teacher_id = teachers.id)) into r from teachers where id = s.user_id;
  else
    select json_build_object('role','student','name',st.full_name,'login',st.login,'grade',st.grade,'teacher',t.full_name,
      'active', _teacher_active(t.id))
      into r from students st join teachers t on t.id = st.teacher_id where st.id = s.user_id;
  end if;
  return r;
end $$;

create or replace function change_password(p_token uuid, p_old text, p_new text) returns void
language plpgsql security definer set search_path = public, extensions as $$
declare s record; h text;
begin
  select * into s from sessions where token = p_token and expires_at > now();
  if not found then raise exception 'AUTH' using errcode = '28000'; end if;
  if length(p_new) < 8 and s.role = 'admin' then raise exception 'SHORT_PASSWORD'; end if;
  if length(p_new) < 6 then raise exception 'SHORT_PASSWORD'; end if;
  if s.role = 'admin' then
    select pass_hash into h from admins where id = s.user_id;
    if h <> crypt(p_old, h) then raise exception 'BAD_PASSWORD'; end if;
    update admins set pass_hash = crypt(p_new, gen_salt('bf')) where id = s.user_id;
  elsif s.role = 'teacher' then
    select pass_hash into h from teachers where id = s.user_id;
    if h <> crypt(p_old, h) then raise exception 'BAD_PASSWORD'; end if;
    update teachers set pass_hash = crypt(p_new, gen_salt('bf')) where id = s.user_id;
  else
    select pass_hash into h from students where id = s.user_id;
    if h <> crypt(p_old, h) then raise exception 'BAD_PASSWORD'; end if;
    update students set pass_hash = crypt(p_new, gen_salt('bf')) where id = s.user_id;
  end if;
  delete from sessions where user_id = s.user_id and token <> p_token;
end $$;

-- Оқушы: мұғалімнің жазылымы біткенде тест бастай алмайды
create or replace function _attempt_start_guard(p_token uuid) returns void
language plpgsql security definer set search_path = public as $$
declare sid uuid; tid uuid;
begin
  sid := _uid(p_token, 'student');
  select teacher_id into tid from students where id = sid;
  if not _teacher_active(tid) then raise exception 'SUBSCRIPTION'; end if;
end $$;

do $$ begin
  -- attempt_start-тың басына тексеріс қосу: функцияны орап, атын өзгертеміз
  if not exists (select 1 from pg_proc where proname = '_attempt_start_core') then
    alter function attempt_start(uuid, text, int, text) rename to _attempt_start_core;
  end if;
end $$;
create or replace function attempt_start(p_token uuid, p_test text, p_variant int, p_mode text) returns json
language plpgsql security definer set search_path = public as $$
begin
  perform _attempt_start_guard(p_token);
  return _attempt_start_core(p_token, p_test, p_variant, p_mode);
end $$;

-- Мұғалім: 3 оқушы шегі және белсенді жазылым
create or replace function teacher_create_student(p_token uuid, p_full_name text, p_grade int, p_login text, p_password text) returns json
language plpgsql security definer set search_path = public, extensions as $$
declare tid uuid; sid uuid; mx int;
begin
  tid := _uid(p_token, 'teacher');
  if not _teacher_active(tid) then raise exception 'SUBSCRIPTION'; end if;
  select max_students into mx from teachers where id = tid;
  if (select count(*) from students where teacher_id = tid) >= mx then raise exception 'LIMIT'; end if;
  if length(trim(p_full_name)) < 2 then raise exception 'BAD_NAME'; end if;
  if trim(p_login) !~ '^[A-Za-z0-9._-]{3,32}$' then raise exception 'BAD_LOGIN_FORMAT'; end if;
  if length(p_password) < 6 then raise exception 'SHORT_PASSWORD'; end if;
  if exists (select 1 from students where lower(login) = lower(trim(p_login)))
     or exists (select 1 from teachers where lower(login) = lower(trim(p_login)))
     or exists (select 1 from admins where lower(login) = lower(trim(p_login))) then raise exception 'LOGIN_TAKEN'; end if;
  insert into students(teacher_id, login, pass_hash, full_name, grade)
    values (tid, lower(trim(p_login)), crypt(p_password, gen_salt('bf')), trim(p_full_name), p_grade) returning id into sid;
  return json_build_object('id', sid);
end $$;

-- Оқушыны мұғалім өшіре алмайды (нәтижелер сақталады, орын ауыстыру арқылы шектеуді айналып өтуге болмайды)
create or replace function teacher_delete_student(p_token uuid, p_student uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  perform _uid(p_token, 'teacher');
  raise exception 'ADMIN_ONLY';
end $$;

-- ===== Жария (кірусіз) =====
create or replace function public_info() returns json
language sql security definer set search_path = public as $$
  select json_build_object(
    'price_month', (select value::int from settings where key = 'price_month'),
    'price_year', (select value::int from settings where key = 'price_year'),
    'kaspi_phone', (select value from settings where key = 'kaspi_phone'),
    'kaspi_name', (select value from settings where key = 'kaspi_name'),
    'contact_phone', (select value from settings where key = 'contact_phone'),
    'trial_days', (select value::int from settings where key = 'trial_days'),
    'tests', (select json_agg(json_build_object('grade', t.grade, 'title', t.title,
        'n_questions', (select count(*) from questions q where q.test_id = t.id),
        'n_variants', (select count(*) from variants v where v.test_id = t.id)) order by t.sort)
      from tests t where t.published and t.format = 'olymp'));
$$;

create or replace function lead_create(p_name text, p_phone text, p_school text, p_plan text, p_message text) returns json
language plpgsql security definer set search_path = public as $$
declare ph text;
begin
  ph := regexp_replace(coalesce(p_phone,''), '[^0-9+]', '', 'g');
  if length(trim(coalesce(p_name,''))) < 2 or length(ph) < 10 or length(ph) > 16 then raise exception 'BAD_INPUT'; end if;
  if (select count(*) from leads where created_at > now() - interval '1 hour') > 30 then raise exception 'TOO_MANY'; end if;
  if exists (select 1 from leads where phone = ph and created_at > now() - interval '10 minutes') then
    return json_build_object('ok', true);
  end if;
  insert into leads(full_name, phone, school, plan, message)
    values (left(trim(p_name), 120), ph, left(trim(coalesce(p_school,'')), 200), left(coalesce(p_plan,''), 20), left(trim(coalesce(p_message,'')), 1000));
  return json_build_object('ok', true);
end $$;

-- ===== Админ =====
create or replace function admin_overview(p_token uuid) returns json
language plpgsql security definer set search_path = public as $$
begin
  perform _uid(p_token, 'admin');
  return json_build_object(
    'counts', json_build_object(
      'teachers', (select count(*) from teachers),
      'active', (select count(*) from teachers where _teacher_active(id)),
      'students', (select count(*) from students),
      'attempts', (select count(*) from attempts where finished_at is not null),
      'attempts_7d', (select count(*) from attempts where finished_at > now() - interval '7 days'),
      'new_leads', (select count(*) from leads where status = 'new'),
      'revenue', (select coalesce(sum(amount),0) from payments),
      'revenue_30d', (select coalesce(sum(amount),0) from payments where created_at > now() - interval '30 days')),
    'teachers', coalesce((select json_agg(x order by x.created_at desc) from (
      select t.id, t.full_name, t.login, t.school, t.phone, t.note, t.active_until, t.blocked, t.max_students, t.created_at,
        _teacher_active(t.id) as active,
        (select count(*) from students s where s.teacher_id = t.id) as n_students,
        (select max(a.finished_at) from attempts a join students s on s.id = a.student_id where s.teacher_id = t.id) as last_activity,
        (select coalesce(sum(amount),0) from payments p where p.teacher_id = t.id) as paid
      from teachers t) x), '[]'::json),
    'leads', coalesce((select json_agg(l order by l.created_at desc) from (select * from leads order by created_at desc limit 200) l), '[]'::json),
    'payments', coalesce((select json_agg(p order by p.created_at desc) from (
      select p.id, p.amount, p.plan, p.days, p.active_until, p.note, p.created_at, t.full_name as teacher
      from payments p left join teachers t on t.id = p.teacher_id order by p.created_at desc limit 200) p), '[]'::json),
    'settings', (select json_object_agg(key, value) from settings));
end $$;

create or replace function admin_create_teacher(p_token uuid, p_full_name text, p_school text, p_phone text,
  p_login text, p_password text, p_days int, p_amount int, p_plan text) returns json
language plpgsql security definer set search_path = public, extensions as $$
declare tid uuid; until date;
begin
  perform _uid(p_token, 'admin');
  if length(trim(p_full_name)) < 2 then raise exception 'BAD_NAME'; end if;
  if trim(p_login) !~ '^[A-Za-z0-9._-]{3,32}$' then raise exception 'BAD_LOGIN_FORMAT'; end if;
  if length(p_password) < 6 then raise exception 'SHORT_PASSWORD'; end if;
  if exists (select 1 from students where lower(login) = lower(trim(p_login)))
     or exists (select 1 from teachers where lower(login) = lower(trim(p_login)))
     or exists (select 1 from admins where lower(login) = lower(trim(p_login))) then raise exception 'LOGIN_TAKEN'; end if;
  until := current_date + greatest(coalesce(p_days, 0), 0);
  insert into teachers(login, pass_hash, full_name, school, phone, active_until)
    values (lower(trim(p_login)), crypt(p_password, gen_salt('bf')), trim(p_full_name), nullif(trim(p_school),''), nullif(trim(p_phone),''), until)
    returning id into tid;
  if coalesce(p_days, 0) > 0 then
    insert into payments(teacher_id, amount, plan, days, active_until, note)
      values (tid, greatest(coalesce(p_amount,0),0), coalesce(nullif(p_plan,''),'custom'), p_days, until, 'Тіркеу кезінде');
  end if;
  return json_build_object('id', tid, 'active_until', until);
end $$;

-- Мерзімді ұзарту (төлемді тіркеу): ағымдағы мерзім біткен болса бүгіннен, болмаса соңынан қосылады
create or replace function admin_extend(p_token uuid, p_teacher uuid, p_days int, p_amount int, p_plan text, p_note text) returns json
language plpgsql security definer set search_path = public as $$
declare cur date; until date;
begin
  perform _uid(p_token, 'admin');
  if p_days is null or p_days = 0 or abs(p_days) > 3660 then raise exception 'BAD_INPUT'; end if;
  select active_until into cur from teachers where id = p_teacher;
  if not found then raise exception 'NO_TEACHER'; end if;
  until := greatest(coalesce(cur, current_date - 1), current_date - 1) + p_days;
  update teachers set active_until = until where id = p_teacher;
  insert into payments(teacher_id, amount, plan, days, active_until, note)
    values (p_teacher, greatest(coalesce(p_amount,0),0), coalesce(nullif(p_plan,''),'custom'), p_days, until, nullif(trim(coalesce(p_note,'')),''));
  return json_build_object('active_until', until);
end $$;

create or replace function admin_update_teacher(p_token uuid, p_teacher uuid, p_full_name text, p_school text, p_phone text,
  p_max_students int, p_blocked boolean, p_note text) returns void
language plpgsql security definer set search_path = public as $$
begin
  perform _uid(p_token, 'admin');
  if p_max_students is not null and (p_max_students < 0 or p_max_students > 200) then raise exception 'BAD_INPUT'; end if;
  update teachers set
    full_name = coalesce(nullif(trim(p_full_name),''), full_name),
    school = coalesce(p_school, school), phone = coalesce(p_phone, phone),
    max_students = coalesce(p_max_students, max_students),
    blocked = coalesce(p_blocked, blocked), note = coalesce(p_note, note)
  where id = p_teacher;
  if not found then raise exception 'NO_TEACHER'; end if;
  if p_blocked then delete from sessions where user_id = p_teacher; end if;
end $$;

create or replace function admin_reset_teacher_password(p_token uuid, p_teacher uuid, p_password text) returns void
language plpgsql security definer set search_path = public, extensions as $$
begin
  perform _uid(p_token, 'admin');
  if length(p_password) < 6 then raise exception 'SHORT_PASSWORD'; end if;
  update teachers set pass_hash = crypt(p_password, gen_salt('bf')) where id = p_teacher;
  if not found then raise exception 'NO_TEACHER'; end if;
  delete from sessions where user_id = p_teacher;
end $$;

create or replace function admin_teacher_students(p_token uuid, p_teacher uuid) returns json
language plpgsql security definer set search_path = public as $$
begin
  perform _uid(p_token, 'admin');
  return coalesce((select json_agg(json_build_object('id', s.id, 'name', s.full_name, 'login', s.login, 'grade', s.grade,
      'attempts', (select count(*) from attempts a where a.student_id = s.id and a.finished_at is not null)) order by s.full_name)
    from students s where s.teacher_id = p_teacher), '[]'::json);
end $$;

-- Оқушыны тек админ өшіре алады (нәтижелерімен бірге)
create or replace function admin_delete_student(p_token uuid, p_student uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  perform _uid(p_token, 'admin');
  delete from sessions where user_id = p_student;
  delete from students where id = p_student;
end $$;

create or replace function admin_set_lead(p_token uuid, p_lead uuid, p_status text) returns void
language plpgsql security definer set search_path = public as $$
begin
  perform _uid(p_token, 'admin');
  if p_status not in ('new','contacted','paid','rejected') then raise exception 'BAD_INPUT'; end if;
  update leads set status = p_status where id = p_lead;
end $$;

create or replace function admin_set_settings(p_token uuid, p_settings json) returns void
language plpgsql security definer set search_path = public as $$
declare k text; v text;
begin
  perform _uid(p_token, 'admin');
  for k, v in select * from json_each_text(p_settings) loop
    if k not in ('price_month','price_year','kaspi_phone','kaspi_name','contact_phone','trial_days') then raise exception 'BAD_INPUT'; end if;
    if k in ('price_month','price_year','trial_days') and v !~ '^[0-9]{1,7}$' then raise exception 'BAD_INPUT'; end if;
    insert into settings(key, value) values (k, left(v, 100)) on conflict (key) do update set value = excluded.value;
  end loop;
end $$;

-- Админ мұғалімнің кабинетін көре алады (қолдау үшін)
create or replace function admin_teacher_view(p_token uuid, p_teacher uuid) returns json
language plpgsql security definer set search_path = public as $$
declare t uuid;
begin
  perform _uid(p_token, 'admin');
  return json_build_object('students', admin_teacher_students(p_token, p_teacher));
end $$;

revoke all on function _teacher_active(uuid), _attempt_start_guard(uuid), _attempt_start_core(uuid, text, int, text) from public, anon, authenticated;
grant execute on function login(text,text), me(uuid), change_password(uuid,text,text), attempt_start(uuid,text,int,text),
  teacher_create_student(uuid,text,int,text,text), teacher_delete_student(uuid,uuid),
  public_info(), lead_create(text,text,text,text,text),
  admin_overview(uuid), admin_create_teacher(uuid,text,text,text,text,text,int,int,text), admin_extend(uuid,uuid,int,int,text,text),
  admin_update_teacher(uuid,uuid,text,text,text,int,boolean,text), admin_reset_teacher_password(uuid,uuid,text),
  admin_teacher_students(uuid,uuid), admin_delete_student(uuid,uuid), admin_set_lead(uuid,uuid,text),
  admin_set_settings(uuid,json), admin_teacher_view(uuid,uuid) to anon;
