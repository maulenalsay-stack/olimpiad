-- Әкімші тест тапсыра алады: оған жасырын мұғалім астындағы «жаттығу оқушысы» байланады.
-- Бұл мұғалім мен оқушы әкімші санақтарынан, тізімдерінен және аналитикадан шығарылады.
alter table teachers add column if not exists hidden boolean not null default false;
alter table admins add column if not exists sandbox_student uuid references students(id) on delete set null;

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
  insert into students(teacher_id, login, pass_hash, full_name, grade)
    values (tid, '__admin_' || replace(p_admin::text, '-', ''), crypt(gen_random_uuid()::text, gen_salt('bf')), 'Әкімші', null)
    returning id into sid;
  update admins set sandbox_student = sid where id = p_admin;
  return sid;
end $$;

-- Әкімші сессиясы «оқушы» ретінде сұралса, оның жаттығу оқушысы қайтарылады
create or replace function _uid(p_token uuid, p_role text) returns uuid
language plpgsql security definer set search_path = public as $$
declare v uuid; r text;
begin
  select user_id, role into v, r from sessions where token = p_token and expires_at > now();
  if v is null then raise exception 'AUTH' using errcode = '28000'; end if;
  if r = p_role then return v; end if;
  if p_role = 'student' and r = 'admin' then return _admin_sandbox(v); end if;
  raise exception 'AUTH' using errcode = '28000';
end $$;

create or replace function attempt_review(p_token uuid, p_attempt uuid) returns json
language plpgsql security definer set search_path = public as $$
declare s record; ok boolean;
begin
  select * into s from sessions where token = p_token and expires_at > now();
  if not found then raise exception 'AUTH' using errcode = '28000'; end if;
  if s.role = 'student' then
    select true into ok from attempts where id = p_attempt and student_id = s.user_id and finished_at is not null;
  elsif s.role = 'admin' then
    select true into ok from attempts where id = p_attempt and finished_at is not null;
  else
    select true into ok from attempts a join students st on st.id = a.student_id
      where a.id = p_attempt and st.teacher_id = s.user_id and a.finished_at is not null;
  end if;
  if ok is null then raise exception 'NO_ATTEMPT'; end if;
  return _attempt_review(p_attempt);
end $$;

create or replace function admin_overview(p_token uuid) returns json
language plpgsql security definer set search_path = public as $$
begin
  perform _uid(p_token, 'admin');
  return json_build_object(
    'counts', json_build_object(
      'teachers', (select count(*) from teachers where not hidden),
      'active', (select count(*) from teachers where not hidden and _teacher_active(id)),
      'students', (select count(*) from students s join teachers t on t.id = s.teacher_id where not t.hidden),
      'attempts', (select count(*) from attempts a join students s on s.id = a.student_id join teachers t on t.id = s.teacher_id
                    where not t.hidden and a.finished_at is not null),
      'attempts_7d', (select count(*) from attempts a join students s on s.id = a.student_id join teachers t on t.id = s.teacher_id
                    where not t.hidden and a.finished_at > now() - interval '7 days'),
      'new_leads', (select count(*) from leads where status = 'new'),
      'revenue', (select coalesce(sum(amount),0) from payments),
      'revenue_30d', (select coalesce(sum(amount),0) from payments where created_at > now() - interval '30 days')),
    'teachers', coalesce((select json_agg(x order by x.created_at desc) from (
      select t.id, t.full_name, t.login, t.school, t.phone, t.note, t.active_until, t.blocked, t.max_students, t.created_at,
        _teacher_active(t.id) as active,
        (select count(*) from students s where s.teacher_id = t.id) as n_students,
        (select max(a.finished_at) from attempts a join students s on s.id = a.student_id where s.teacher_id = t.id) as last_activity,
        (select coalesce(sum(amount),0) from payments p where p.teacher_id = t.id) as paid
      from teachers t where not t.hidden) x), '[]'::json),
    'leads', coalesce((select json_agg(l order by l.created_at desc) from (select * from leads order by created_at desc limit 200) l), '[]'::json),
    'payments', coalesce((select json_agg(p order by p.created_at desc) from (
      select p.id, p.amount, p.plan, p.days, p.active_until, p.note, p.created_at, t.full_name as teacher
      from payments p left join teachers t on t.id = p.teacher_id order by p.created_at desc limit 200) p), '[]'::json),
    'settings', (select json_object_agg(key, value) from settings));
end $$;

revoke all on function _admin_sandbox(uuid) from public, anon, authenticated;
CREATE OR REPLACE FUNCTION public.tests_list(p_token uuid)
 RETURNS json
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
declare s record;
begin
  select * into s from sessions where token = p_token and expires_at > now();
  if not found then raise exception 'AUTH' using errcode = '28000'; end if;
  return coalesce((
    select json_agg(x order by x.sort) from (
      select t.id, t.subject, t.grade_label, t.grade, t.format, t.title, t.description, t.sources, t.per_variant,
        coalesce(t.max_score, t.per_variant) as max_score, t.sort,
        (select count(*) from questions q where q.test_id = t.id) as n_questions,
        (select count(*) from variants v where v.test_id = t.id) as n_variants,
        (select json_agg(tp.name order by tp.code) from topics tp where tp.test_id = t.id) as topics,
        case when s.role in ('student','admin') then (
          select json_object_agg(v.num, json_build_object('best', b.best, 'count', b.cnt))
          from variants v left join lateral (
            select max(a.score) best, count(*) cnt from attempts a
             where a.student_id = (case when s.role = 'admin' then _admin_sandbox(s.user_id) else s.user_id end) and a.test_id = t.id and a.variant = v.num and a.finished_at is not null) b on true
          where v.test_id = t.id and b.cnt > 0)
        end as my
      from tests t where t.published) x), '[]'::json);
end $function$
;
