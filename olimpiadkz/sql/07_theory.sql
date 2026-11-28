-- Теория: білгіш парақтар (kind='rule') және автор карталары (kind='author')
create table if not exists theory (
  id text primary key,
  grade int not null,
  kind text not null check (kind in ('rule','author')),
  topic text,
  title text not null,
  sub text,
  born int,
  sort int not null default 0,
  body jsonb not null
);
alter table theory enable row level security;

create or replace function _session(p_token uuid) returns sessions
language sql security definer set search_path = public stable as $$
  select * from sessions where token = p_token and expires_at > now();
$$;

create or replace function theory_list(p_token uuid, p_grade int) returns json
language plpgsql security definer set search_path = public as $$
declare s sessions;
begin
  s := _session(p_token);
  if s.token is null then raise exception 'AUTH' using errcode = '28000'; end if;
  return coalesce((select json_agg(json_build_object('id', id, 'grade', grade, 'kind', kind, 'topic', topic, 'title', title, 'sub', sub, 'born', born)
      order by grade, kind desc, sort)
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
  select json_build_object('id', id, 'grade', grade, 'kind', kind, 'topic', topic, 'title', title, 'sub', sub, 'born', born, 'body', body)
    into r from theory where id = p_id;
  if r is null then raise exception 'NOT_FOUND'; end if;
  return r;
end $$;

revoke all on function _session(uuid) from public, anon, authenticated;
grant execute on function theory_list(uuid,int), theory_get(uuid,text) to anon;
