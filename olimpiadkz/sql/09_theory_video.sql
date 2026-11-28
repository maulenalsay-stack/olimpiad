-- Теория парағына YouTube видеосы (тек видео ID сақталады)
alter table theory add column if not exists video text;

create or replace function theory_list(p_token uuid, p_grade int) returns json
language plpgsql security definer set search_path = public as $$
declare s sessions;
begin
  s := _session(p_token);
  if s.token is null then raise exception 'AUTH' using errcode = '28000'; end if;
  return coalesce((select json_agg(json_build_object('id', id, 'grade', grade, 'kind', kind, 'topic', topic, 'title', title, 'sub', sub, 'born', born,
      'video', video is not null) order by grade, kind desc, sort)
    from theory where p_grade is null or grade = p_grade), '[]'::json);
end $$;

create or replace function theory_get(p_token uuid, p_id text) returns json
language plpgsql security definer set search_path = public as $$
declare s sessions; ok boolean; r json;
begin
  s := _session(p_token);
  if s.token is null then raise exception 'AUTH' using errcode = '28000'; end if;
  if s.role = 'admin' then ok := true;
  elsif s.role = 'teacher' then ok := _teacher_active(s.user_id);
  else select _teacher_active(teacher_id) into ok from students where id = s.user_id;
  end if;
  if not coalesce(ok, false) then raise exception 'SUBSCRIPTION'; end if;
  select json_build_object('id', id, 'grade', grade, 'kind', kind, 'topic', topic, 'title', title, 'sub', sub, 'born', born, 'video', video, 'body', body)
    into r from theory where id = p_id;
  if r is null then raise exception 'NOT_FOUND'; end if;
  return r;
end $$;

create or replace function admin_set_theory_video(p_token uuid, p_id text, p_video text) returns void
language plpgsql security definer set search_path = public as $$
begin
  perform _uid(p_token, 'admin');
  if p_video is not null and p_video !~ '^[A-Za-z0-9_-]{11}$' then raise exception 'BAD_INPUT'; end if;
  update theory set video = p_video where id = p_id;
  if not found then raise exception 'NOT_FOUND'; end if;
end $$;
grant execute on function theory_list(uuid,int), theory_get(uuid,text), admin_set_theory_video(uuid,text,text) to anon;
