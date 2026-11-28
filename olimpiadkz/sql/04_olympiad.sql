-- olimpiadkz: олимпиада форматы — 5 жауап нұсқасы (A–E), ұпай салмағы (1/2/3), сынып бойынша сүзгі.
alter table questions add column if not exists points int not null default 1;
alter table tests add column if not exists grade int;
alter table tests add column if not exists max_score int;
alter table tests add column if not exists format text not null default 'basic'; -- 'basic' | 'olymp'

update tests set grade = 7, max_score = per_variant where id = 'lit-7' and grade is null;
update tests set grade = 7, max_score = per_variant where id = 'kaz-67' and grade is null;

-- Тесттер тізімі: + grade, max_score, format
create or replace function tests_list(p_token uuid) returns json
language plpgsql security definer set search_path = public as $$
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
        case when s.role = 'student' then (
          select json_object_agg(v.num, json_build_object('best', b.best, 'count', b.cnt))
          from variants v left join lateral (
            select max(a.score) best, count(*) cnt from attempts a
             where a.student_id = s.user_id and a.test_id = t.id and a.variant = v.num and a.finished_at is not null) b on true
          where v.test_id = t.id and b.cnt > 0)
        end as my
      from tests t where t.published) x), '[]'::json);
end $$;

-- Тест бастау: олимпиада тестінде сұрақтар ұпайы бойынша (1 → 2 → 3) реттеледі, әр деңгей ішінде араласады.
create or replace function attempt_start(p_token uuid, p_test text, p_variant int, p_mode text) returns json
language plpgsql security definer set search_path = public as $$
declare sid uuid; aid uuid; ids int[]; i int := 0; r record; tot int;
begin
  sid := _uid(p_token, 'student');
  select question_ids into ids from variants where test_id = p_test and num = p_variant;
  if ids is null then raise exception 'NO_VARIANT'; end if;
  select coalesce(sum(points), 0) into tot from questions where id = any(ids);
  insert into attempts(student_id, test_id, variant, mode, total)
    values (sid, p_test, p_variant, case when p_mode = 'prac' then 'prac' else 'exam' end, tot)
    returning id into aid;
  for r in select q.id, cardinality(q.options) n from questions q where q.id = any(ids) order by q.points, random() loop
    i := i + 1;
    insert into attempt_items(attempt_id, pos, question_id, opt_order)
      values (aid, i, r.id, (select array_agg(o order by random()) from generate_series(1, r.n) o));
  end loop;
  return json_build_object('attempt', aid, 'mode', case when p_mode = 'prac' then 'prac' else 'exam' end, 'total', tot,
    'items', (select json_agg(json_build_object(
        'pos', it.pos, 'topic', tp.name, 'q', q.q, 'points', q.points,
        'options', (select json_agg(q.options[o] order by k) from unnest(it.opt_order) with ordinality u(o,k)))
      order by it.pos)
      from attempt_items it join questions q on q.id = it.question_id
      left join topics tp on tp.test_id = q.test_id and tp.code = q.topic
      where it.attempt_id = aid));
end $$;

-- Жауап беру. p_choice – көрсетілген ретпен 1..N (N = опция саны)
create or replace function attempt_answer(p_token uuid, p_attempt uuid, p_pos int, p_choice int) returns json
language plpgsql security definer set search_path = public as $$
declare sid uuid; a record; it record; orig int; corr_disp int; ex text;
begin
  sid := _uid(p_token, 'student');
  select * into a from attempts where id = p_attempt and student_id = sid;
  if not found then raise exception 'NO_ATTEMPT'; end if;
  if a.finished_at is not null then raise exception 'FINISHED'; end if;
  select * into it from attempt_items where attempt_id = p_attempt and pos = p_pos;
  if not found or p_choice not between 1 and cardinality(it.opt_order) then raise exception 'BAD_INPUT'; end if;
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

-- Талдау: + әр сұрақтың ұпайы
create or replace function _attempt_review(p_attempt uuid) returns json
language sql security definer set search_path = public as $$
  select json_build_object(
    'attempt', a.id, 'test_id', a.test_id, 'test_title', t.title, 'subject', t.subject, 'variant', a.variant,
    'mode', a.mode, 'started_at', a.started_at, 'finished_at', a.finished_at, 'format', t.format,
    'duration', extract(epoch from (a.finished_at - a.started_at))::int, 'score', a.score, 'total', a.total,
    'by_topic', (select json_agg(json_build_object('topic', z.name, 'correct', z.c, 'total', z.n) order by z.code) from (
        select tp.code, tp.name, count(*) n, count(*) filter (where it.is_correct) c
        from attempt_items it join questions q on q.id = it.question_id
        join topics tp on tp.test_id = q.test_id and tp.code = q.topic
        where it.attempt_id = a.id group by tp.code, tp.name) z),
    'items', (select json_agg(json_build_object(
        'pos', it.pos, 'topic', tp.name, 'q', q.q, 'points', q.points,
        'options', (select json_agg(q.options[o] order by k) from unnest(it.opt_order) with ordinality u(o,k)),
        'chosen', array_position(it.opt_order, it.chosen), 'correct', array_position(it.opt_order, 1),
        'is_correct', coalesce(it.is_correct, false), 'expl', q.expl) order by it.pos)
      from attempt_items it join questions q on q.id = it.question_id
      left join topics tp on tp.test_id = q.test_id and tp.code = q.topic
      where it.attempt_id = a.id))
  from attempts a join tests t on t.id = a.test_id where a.id = p_attempt;
$$;

-- Аяқтау: балл = дұрыс жауаптардың ұпайлар қосындысы
create or replace function attempt_finish(p_token uuid, p_attempt uuid) returns json
language plpgsql security definer set search_path = public as $$
declare sid uuid; a record;
begin
  sid := _uid(p_token, 'student');
  select * into a from attempts where id = p_attempt and student_id = sid;
  if not found then raise exception 'NO_ATTEMPT'; end if;
  if a.finished_at is null then
    update attempts set finished_at = now(),
      score = (select coalesce(sum(q.points), 0) from attempt_items it join questions q on q.id = it.question_id
               where it.attempt_id = p_attempt and it.is_correct)
      where id = p_attempt;
  end if;
  return _attempt_review(p_attempt);
end $$;

revoke all on function _attempt_review(uuid) from public, anon, authenticated;
grant execute on function tests_list(uuid), attempt_start(uuid, text, int, text),
  attempt_answer(uuid, uuid, int, int), attempt_finish(uuid, uuid) to anon;
