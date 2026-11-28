-- olimpiadkz: API функциялары (сайт тек осыларды шақырады)

create or replace function _uid(p_token uuid, p_role text) returns uuid
language plpgsql security definer set search_path = public as $$
declare v uuid;
begin
  select user_id into v from sessions
   where token = p_token and role = p_role and expires_at > now();
  if v is null then raise exception 'AUTH' using errcode = '28000'; end if;
  return v;
end $$;

create or replace function login(p_login text, p_password text) returns json
language plpgsql security definer set search_path = public, extensions as $$
declare r record; t uuid;
begin
  select id, full_name, pass_hash into r from teachers where lower(login) = lower(trim(p_login));
  if found and r.pass_hash = crypt(p_password, r.pass_hash) then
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

create or replace function logout(p_token uuid) returns void
language sql security definer set search_path = public as $$
  delete from sessions where token = p_token;
$$;

create or replace function me(p_token uuid) returns json
language plpgsql security definer set search_path = public as $$
declare s record; r json;
begin
  select * into s from sessions where token = p_token and expires_at > now();
  if not found then raise exception 'AUTH' using errcode = '28000'; end if;
  if s.role = 'teacher' then
    select json_build_object('role','teacher','name',full_name,'login',login,'school',school) into r from teachers where id = s.user_id;
  else
    select json_build_object('role','student','name',st.full_name,'login',st.login,'grade',st.grade,'teacher',t.full_name)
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
  if length(p_new) < 6 then raise exception 'SHORT_PASSWORD'; end if;
  if s.role = 'teacher' then
    select pass_hash into h from teachers where id = s.user_id;
    if h <> crypt(p_old, h) then raise exception 'BAD_PASSWORD'; end if;
    update teachers set pass_hash = crypt(p_new, gen_salt('bf')) where id = s.user_id;
  else
    select pass_hash into h from students where id = s.user_id;
    if h <> crypt(p_old, h) then raise exception 'BAD_PASSWORD'; end if;
    update students set pass_hash = crypt(p_new, gen_salt('bf')) where id = s.user_id;
  end if;
end $$;

-- Тесттер тізімі (+ оқушы үшін әр нұсқадағы ең жақсы нәтижесі)
create or replace function tests_list(p_token uuid) returns json
language plpgsql security definer set search_path = public as $$
declare s record;
begin
  select * into s from sessions where token = p_token and expires_at > now();
  if not found then raise exception 'AUTH' using errcode = '28000'; end if;
  return coalesce((
    select json_agg(x order by x.sort) from (
      select t.id, t.subject, t.grade_label, t.title, t.description, t.sources, t.per_variant, t.sort,
        (select count(*) from questions q where q.test_id = t.id) as n_questions,
        (select count(*) from variants v where v.test_id = t.id) as n_variants,
        (select json_agg(tp.name order by tp.code) from topics tp where tp.test_id = t.id) as topics,
        case when s.role = 'student' then (
          select json_object_agg(v.num, json_build_object('best', b.best, 'count', b.cnt))
          from variants v left join lateral (
            select max(a.score) best, count(*) cnt from attempts a
             where a.student_id = s.user_id and a.test_id = t.id and a.variant = v.num and a.finished_at is not null) b on true
          where v.test_id = t.id and b.cnt > 0)
        end as my
      from tests t where t.published) x), '[]'::json);
end $$;

-- Тест бастау: сұрақтар мен опциялар араластырылып беріледі, дұрыс жауап жіберілмейді
create or replace function attempt_start(p_token uuid, p_test text, p_variant int, p_mode text) returns json
language plpgsql security definer set search_path = public as $$
declare sid uuid; aid uuid; ids int[]; i int := 0; qid int;
begin
  sid := _uid(p_token, 'student');
  select question_ids into ids from variants where test_id = p_test and num = p_variant;
  if ids is null then raise exception 'NO_VARIANT'; end if;
  insert into attempts(student_id, test_id, variant, mode, total)
    values (sid, p_test, p_variant, case when p_mode = 'prac' then 'prac' else 'exam' end, array_length(ids,1))
    returning id into aid;
  for qid in select x from unnest(ids) x order by random() loop
    i := i + 1;
    insert into attempt_items(attempt_id, pos, question_id, opt_order)
      values (aid, i, qid, (select array_agg(o order by random()) from generate_series(1,4) o));
  end loop;
  return json_build_object('attempt', aid, 'mode', case when p_mode = 'prac' then 'prac' else 'exam' end,
    'items', (select json_agg(json_build_object(
        'pos', it.pos, 'topic', tp.name, 'q', q.q,
        'options', (select json_agg(q.options[o] order by k) from unnest(it.opt_order) with ordinality u(o,k)))
      order by it.pos)
      from attempt_items it join questions q on q.id = it.question_id
      left join topics tp on tp.test_id = q.test_id and tp.code = q.topic
      where it.attempt_id = aid));
end $$;

-- Жауап беру. p_choice – көрсетілген ретпен 1..4
create or replace function attempt_answer(p_token uuid, p_attempt uuid, p_pos int, p_choice int) returns json
language plpgsql security definer set search_path = public as $$
declare sid uuid; a record; it record; orig int; corr_disp int; ex text;
begin
  sid := _uid(p_token, 'student');
  select * into a from attempts where id = p_attempt and student_id = sid;
  if not found then raise exception 'NO_ATTEMPT'; end if;
  if a.finished_at is not null then raise exception 'FINISHED'; end if;
  select * into it from attempt_items where attempt_id = p_attempt and pos = p_pos;
  if not found or p_choice not between 1 and 4 then raise exception 'BAD_INPUT'; end if;
  if a.mode = 'prac' and it.chosen is not null then raise exception 'ALREADY'; end if;
  orig := it.opt_order[p_choice];
  update attempt_items set chosen = orig, is_correct = (orig = 1) where attempt_id = p_attempt and pos = p_pos;
  if a.mode = 'prac' then
    select array_position(it.opt_order, 1) into corr_disp;
    select expl into ex from questions where id = it.question_id;
    return json_build_object('correct', orig = 1, 'correct_choice', corr_disp, 'expl', ex);
  end if;
  return json_build_object('ok', true);
end $$;

-- Талдау: бір әрекеттің толық шолуы
create or replace function _attempt_review(p_attempt uuid) returns json
language sql security definer set search_path = public as $$
  select json_build_object(
    'attempt', a.id, 'test_id', a.test_id, 'test_title', t.title, 'subject', t.subject, 'variant', a.variant,
    'mode', a.mode, 'started_at', a.started_at, 'finished_at', a.finished_at,
    'duration', extract(epoch from (a.finished_at - a.started_at))::int, 'score', a.score, 'total', a.total,
    'by_topic', (select json_agg(json_build_object('topic', z.name, 'correct', z.c, 'total', z.n) order by z.code) from (
        select tp.code, tp.name, count(*) n, count(*) filter (where it.is_correct) c
        from attempt_items it join questions q on q.id = it.question_id
        join topics tp on tp.test_id = q.test_id and tp.code = q.topic
        where it.attempt_id = a.id group by tp.code, tp.name) z),
    'items', (select json_agg(json_build_object(
        'pos', it.pos, 'topic', tp.name, 'q', q.q,
        'options', (select json_agg(q.options[o] order by k) from unnest(it.opt_order) with ordinality u(o,k)),
        'chosen', array_position(it.opt_order, it.chosen), 'correct', array_position(it.opt_order, 1),
        'is_correct', coalesce(it.is_correct, false), 'expl', q.expl) order by it.pos)
      from attempt_items it join questions q on q.id = it.question_id
      left join topics tp on tp.test_id = q.test_id and tp.code = q.topic
      where it.attempt_id = a.id))
  from attempts a join tests t on t.id = a.test_id where a.id = p_attempt;
$$;

create or replace function attempt_finish(p_token uuid, p_attempt uuid) returns json
language plpgsql security definer set search_path = public as $$
declare sid uuid; a record;
begin
  sid := _uid(p_token, 'student');
  select * into a from attempts where id = p_attempt and student_id = sid;
  if not found then raise exception 'NO_ATTEMPT'; end if;
  if a.finished_at is null then
    update attempts set finished_at = now(),
      score = (select count(*) from attempt_items where attempt_id = p_attempt and is_correct)
      where id = p_attempt;
  end if;
  return _attempt_review(p_attempt);
end $$;

create or replace function attempt_review(p_token uuid, p_attempt uuid) returns json
language plpgsql security definer set search_path = public as $$
declare s record; ok boolean;
begin
  select * into s from sessions where token = p_token and expires_at > now();
  if not found then raise exception 'AUTH' using errcode = '28000'; end if;
  if s.role = 'student' then
    select true into ok from attempts where id = p_attempt and student_id = s.user_id and finished_at is not null;
  else
    select true into ok from attempts a join students st on st.id = a.student_id
      where a.id = p_attempt and st.teacher_id = s.user_id and a.finished_at is not null;
  end if;
  if ok is null then raise exception 'NO_ATTEMPT'; end if;
  return _attempt_review(p_attempt);
end $$;

-- Оқушының жалпы статистикасы
create or replace function _student_stats(p_student uuid) returns json
language sql security definer set search_path = public as $$
  select json_build_object(
    'student', (select json_build_object('id', id, 'name', full_name, 'login', login, 'grade', grade) from students where id = p_student),
    'attempts', coalesce((select json_agg(json_build_object(
        'id', a.id, 'test_id', a.test_id, 'test_title', t.title, 'subject', t.subject, 'variant', a.variant, 'mode', a.mode,
        'score', a.score, 'total', a.total, 'finished_at', a.finished_at,
        'duration', extract(epoch from (a.finished_at - a.started_at))::int) order by a.finished_at desc)
      from attempts a join tests t on t.id = a.test_id
      where a.student_id = p_student and a.finished_at is not null), '[]'::json),
    'topics', coalesce((select json_agg(json_build_object('test_id', z.test_id, 'test_title', z.title, 'topic', z.name,
        'correct', z.c, 'total', z.n) order by z.test_id, z.code) from (
        select q.test_id, t.title, tp.code, tp.name, count(*) n, count(*) filter (where it.is_correct) c
        from attempts a join attempt_items it on it.attempt_id = a.id
        join questions q on q.id = it.question_id
        join tests t on t.id = q.test_id
        join topics tp on tp.test_id = q.test_id and tp.code = q.topic
        where a.student_id = p_student and a.finished_at is not null
        group by q.test_id, t.title, tp.code, tp.name) z), '[]'::json));
$$;

create or replace function my_stats(p_token uuid) returns json
language plpgsql security definer set search_path = public as $$
begin return _student_stats(_uid(p_token, 'student')); end $$;

-- Мұғалім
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
      where st.teacher_id = tid), '[]'::json),
    'recent', coalesce((select json_agg(r) from (
        select a.id, st.full_name as name, t.title as test_title, a.variant, a.score, a.total, a.mode, a.finished_at
        from attempts a join students st on st.id = a.student_id join tests t on t.id = a.test_id
        where st.teacher_id = tid and a.finished_at is not null
        order by a.finished_at desc limit 30) r), '[]'::json));
end $$;

create or replace function teacher_student(p_token uuid, p_student uuid) returns json
language plpgsql security definer set search_path = public as $$
declare tid uuid;
begin
  tid := _uid(p_token, 'teacher');
  if not exists (select 1 from students where id = p_student and teacher_id = tid) then raise exception 'NO_STUDENT'; end if;
  return _student_stats(p_student);
end $$;

create or replace function teacher_create_student(p_token uuid, p_full_name text, p_grade int, p_login text, p_password text) returns json
language plpgsql security definer set search_path = public, extensions as $$
declare tid uuid; sid uuid;
begin
  tid := _uid(p_token, 'teacher');
  if length(trim(p_full_name)) < 2 then raise exception 'BAD_NAME'; end if;
  if trim(p_login) !~ '^[A-Za-z0-9._-]{3,32}$' then raise exception 'BAD_LOGIN_FORMAT'; end if;
  if length(p_password) < 6 then raise exception 'SHORT_PASSWORD'; end if;
  if exists (select 1 from students where lower(login) = lower(trim(p_login)))
     or exists (select 1 from teachers where lower(login) = lower(trim(p_login))) then raise exception 'LOGIN_TAKEN'; end if;
  insert into students(teacher_id, login, pass_hash, full_name, grade)
    values (tid, lower(trim(p_login)), crypt(p_password, gen_salt('bf')), trim(p_full_name), p_grade) returning id into sid;
  return json_build_object('id', sid);
end $$;

create or replace function teacher_reset_password(p_token uuid, p_student uuid, p_password text) returns void
language plpgsql security definer set search_path = public, extensions as $$
declare tid uuid;
begin
  tid := _uid(p_token, 'teacher');
  if length(p_password) < 6 then raise exception 'SHORT_PASSWORD'; end if;
  update students set pass_hash = crypt(p_password, gen_salt('bf')) where id = p_student and teacher_id = tid;
  if not found then raise exception 'NO_STUDENT'; end if;
  delete from sessions where user_id = p_student and role = 'student';
end $$;

create or replace function teacher_delete_student(p_token uuid, p_student uuid) returns void
language plpgsql security definer set search_path = public as $$
declare tid uuid;
begin
  tid := _uid(p_token, 'teacher');
  delete from students where id = p_student and teacher_id = tid;
  if not found then raise exception 'NO_STUDENT'; end if;
end $$;

-- Құқықтар: anon тек API функцияларын шақыра алады, ішкі көмекшілерді – жоқ
revoke all on function _uid(uuid,text), _attempt_review(uuid), _student_stats(uuid) from public, anon, authenticated;
grant execute on function login(text,text), logout(uuid), me(uuid), change_password(uuid,text,text), tests_list(uuid),
  attempt_start(uuid,text,int,text), attempt_answer(uuid,uuid,int,int), attempt_finish(uuid,uuid), attempt_review(uuid,uuid),
  my_stats(uuid), teacher_overview(uuid), teacher_student(uuid,uuid), teacher_create_student(uuid,text,int,text,text),
  teacher_reset_password(uuid,uuid,text), teacher_delete_student(uuid,uuid) to anon;
