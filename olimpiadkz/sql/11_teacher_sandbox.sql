-- Мұғалім де тест тапсыра алады: әр мұғалімге көрінбейтін «жаттығу оқушысы» (students.is_sandbox).
-- Ол 3 оқушы шегіне кірмейді, тізімдерде, мұғалім мен әкімші статистикасында көрінбейді.
-- Тест бастау мұғалімнің өз жазылымына бағынады (_attempt_start_guard өзгермейді).
alter table students add column if not exists is_sandbox boolean not null default false;
update students s set is_sandbox = true from teachers t where t.id = s.teacher_id and t.hidden;

create or replace function _teacher_sandbox(p_teacher uuid) returns uuid
language plpgsql security definer set search_path = public, extensions as $$
declare sid uuid;
begin
  select id into sid from students where teacher_id = p_teacher and is_sandbox limit 1;
  if sid is not null then return sid; end if;
  insert into students(teacher_id, login, pass_hash, full_name, grade, is_sandbox)
    values (p_teacher, '__t_' || replace(p_teacher::text, '-', ''), crypt(gen_random_uuid()::text, gen_salt('bf')), 'Мұғалім (жаттығу)', null, true)
    returning id into sid;
  return sid;
end $$;

-- әкімшінің жаттығу оқушысы да is_sandbox болсын
create or replace function _admin_sandbox(p_admin uuid) returns uuid
language plpgsql security definer set search_path = public, extensions as $$
declare sid uuid; tid uuid;
begin
  select sandbox_student into sid from admins where id = p_admin;
  if sid is not null and exists (select 1 from students where id = sid) then return sid; end if;
  select id into tid from teachers where hidden and login = '__admin_sandbox';
  if tid is null then
    insert into teachers(login, pass_hash, full_name, active_until, hidden, max_students, note)
      values ('__admin_sandbox', crypt(gen_random_uuid()::text, gen_salt('bf')), 'Әкімші (жаттығу)', '2099-12-31', true, 100, 'Жүйелік: әкімшінің жаттығуы')
      returning id into tid;
  end if;
  insert into students(teacher_id, login, pass_hash, full_name, grade, is_sandbox)
    values (tid, '__admin_' || replace(p_admin::text, '-', ''), crypt(gen_random_uuid()::text, gen_salt('bf')), 'Әкімші', null, true)
    returning id into sid;
  update admins set sandbox_student = sid where id = p_admin;
  return sid;
end $$;

create or replace function _uid(p_token uuid, p_role text) returns uuid
language plpgsql security definer set search_path = public as $$
declare v uuid; r text;
begin
  select user_id, role into v, r from sessions where token = p_token and expires_at > now();
  if v is null then raise exception 'AUTH' using errcode = '28000'; end if;
  if r = p_role then return v; end if;
  if p_role = 'student' and r = 'admin' then return _admin_sandbox(v); end if;
  if p_role = 'student' and r = 'teacher' then return _teacher_sandbox(v); end if;
  raise exception 'AUTH' using errcode = '28000';
end $$;

create or replace function tests_list(p_token uuid) returns json
language plpgsql security definer set search_path = public as $$
declare s record; sid uuid;
begin
  select * into s from sessions where token = p_token and expires_at > now();
  if not found then raise exception 'AUTH' using errcode = '28000'; end if;
  sid := case s.role when 'student' then s.user_id when 'admin' then _admin_sandbox(s.user_id) when 'teacher' then _teacher_sandbox(s.user_id) end;
  return coalesce((
    select json_agg(x order by x.sort) from (
      select t.id, t.subject, t.grade_label, t.grade, t.format, t.title, t.description, t.sources, t.per_variant,
        coalesce(t.max_score, t.per_variant) as max_score, t.sort,
        (select count(*) from questions q where q.test_id = t.id) as n_questions,
        (select count(*) from variants v where v.test_id = t.id) as n_variants,
        (select json_agg(tp.name order by tp.code) from topics tp where tp.test_id = t.id) as topics,
        (select json_object_agg(v.num, json_build_object('best', b.best, 'count', b.cnt))
          from variants v left join lateral (
            select max(a.score) best, count(*) cnt from attempts a
             where a.student_id = sid and a.test_id = t.id and a.variant = v.num and a.finished_at is not null) b on true
          where v.test_id = t.id and b.cnt > 0) as my
      from tests t where t.published) x), '[]'::json);
end $$;

create or replace function teacher_overview(p_token uuid) returns json
language plpgsql security definer set search_path = public as $$
declare tid uuid;
begin
  tid := _uid(p_token, 'teacher');
  return json_build_object(
    'students', coalesce((select json_agg(json_build_object(
        'id', st.id, 'name', st.full_name, 'login', st.login, 'grade', st.grade,
        'attempts', b.cnt, 'avg_pct', b.avg_pct, 'best_pct', b.best_pct, 'last', b.last) order by st.full_name)
      from students st left join lateral (
        select count(*) cnt, round(avg(100.0*a.score/nullif(a.total,0))) avg_pct,
               round(max(100.0*a.score/nullif(a.total,0))) best_pct, max(a.finished_at) last
        from attempts a where a.student_id = st.id and a.finished_at is not null) b on true
      where st.teacher_id = tid and not st.is_sandbox), '[]'::json),
    'recent', coalesce((select json_agg(r) from (
        select a.id, st.full_name as name, t.title as test_title, a.variant, a.score, a.total, a.mode, a.finished_at
        from attempts a join students st on st.id = a.student_id join tests t on t.id = a.test_id
        where st.teacher_id = tid and not st.is_sandbox and a.finished_at is not null
        order by a.finished_at desc limit 30) r), '[]'::json));
end $$;

create or replace function teacher_create_student(p_token uuid, p_full_name text, p_grade integer, p_login text, p_password text) returns json
language plpgsql security definer set search_path = public, extensions as $$
declare tid uuid; sid uuid; mx int;
begin
  tid := _uid(p_token, 'teacher');
  if not _teacher_active(tid) then raise exception 'SUBSCRIPTION'; end if;
  select max_students into mx from teachers where id = tid;
  if (select count(*) from students where teacher_id = tid and not is_sandbox) >= mx then raise exception 'LIMIT'; end if;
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
      'n_students', (select count(*) from students where teacher_id = teachers.id and not is_sandbox)) into r from teachers where id = s.user_id;
  else
    select json_build_object('role','student','name',st.full_name,'login',st.login,'grade',st.grade,'teacher',t.full_name,
      'active', _teacher_active(t.id))
      into r from students st join teachers t on t.id = st.teacher_id where st.id = s.user_id;
  end if;
  return r;
end $$;

create or replace function admin_teacher_students(p_token uuid, p_teacher uuid) returns json
language plpgsql security definer set search_path = public as $$
begin
  perform _uid(p_token, 'admin');
  return coalesce((select json_agg(json_build_object('id', s.id, 'name', s.full_name, 'login', s.login, 'grade', s.grade,
      'attempts', (select count(*) from attempts a where a.student_id = s.id and a.finished_at is not null)) order by s.full_name)
    from students s where s.teacher_id = p_teacher and not s.is_sandbox), '[]'::json);
end $$;

create or replace function admin_overview(p_token uuid) returns json
language plpgsql security definer set search_path = public as $$
begin
  perform _uid(p_token, 'admin');
  return json_build_object(
    'counts', json_build_object(
      'teachers', (select count(*) from teachers where not hidden),
      'active', (select count(*) from teachers where not hidden and _teacher_active(id)),
      'students', (select count(*) from students s join teachers t on t.id = s.teacher_id where not t.hidden and not s.is_sandbox),
      'attempts', (select count(*) from attempts a join students s on s.id = a.student_id
                    where not s.is_sandbox and a.finished_at is not null),
      'attempts_7d', (select count(*) from attempts a join students s on s.id = a.student_id
                    where not s.is_sandbox and a.finished_at > now() - interval '7 days'),
      'new_leads', (select count(*) from leads where status = 'new'),
      'revenue', (select coalesce(sum(amount),0) from payments),
      'revenue_30d', (select coalesce(sum(amount),0) from payments where created_at > now() - interval '30 days')),
    'teachers', coalesce((select json_agg(x order by x.created_at desc) from (
      select t.id, t.full_name, t.login, t.school, t.phone, t.note, t.active_until, t.blocked, t.max_students, t.created_at,
        _teacher_active(t.id) as active,
        (select count(*) from students s where s.teacher_id = t.id and not s.is_sandbox) as n_students,
        (select max(a.finished_at) from attempts a join students s on s.id = a.student_id where s.teacher_id = t.id and not s.is_sandbox) as last_activity,
        (select coalesce(sum(amount),0) from payments p where p.teacher_id = t.id) as paid
      from teachers t where not t.hidden) x), '[]'::json),
    'leads', coalesce((select json_agg(l order by l.created_at desc) from (select * from leads order by created_at desc limit 200) l), '[]'::json),
    'payments', coalesce((select json_agg(p order by p.created_at desc) from (
      select p.id, p.amount, p.plan, p.days, p.active_until, p.note, p.created_at, t.full_name as teacher
      from payments p left join teachers t on t.id = p.teacher_id order by p.created_at desc limit 200) p), '[]'::json),
    'settings', (select json_object_agg(key, value) from settings));
end $$;

revoke all on function _teacher_sandbox(uuid), _admin_sandbox(uuid) from public, anon, authenticated;
