-- Өтінімдерді Google кестеге жіберетін Apps Script сілтемесі және WhatsApp нөмірі баптаулардан алынады
insert into settings(key, value) values ('lead_hook', '') on conflict (key) do nothing;
update settings set value = '+7 702 383 18 43' where key = 'contact_phone';

create or replace function public_info() returns json
language sql security definer set search_path = public as $$
  select json_build_object(
    'price_month', (select value::int from settings where key = 'price_month'),
    'price_3m', (select value::int from settings where key = 'price_3m'),
    'price_season', (select value::int from settings where key = 'price_season'),
    'kaspi_phone', (select value from settings where key = 'kaspi_phone'),
    'kaspi_name', (select value from settings where key = 'kaspi_name'),
    'contact_phone', (select value from settings where key = 'contact_phone'),
    'trial_days', 0,
    'lead_hook', (select value from settings where key = 'lead_hook'),
    'tests', (select json_agg(json_build_object('grade', t.grade, 'title', t.title,
        'n_questions', (select count(*) from questions q where q.test_id = t.id),
        'n_variants', (select count(*) from variants v where v.test_id = t.id)) order by t.sort)
      from tests t where t.published and t.format = 'olymp'));
$$;

create or replace function admin_set_settings(p_token uuid, p_settings json) returns void
language plpgsql security definer set search_path = public as $$
declare k text; v text;
begin
  perform _uid(p_token, 'admin');
  for k, v in select * from json_each_text(p_settings) loop
    if k not in ('price_month','price_3m','price_season','price_year','kaspi_phone','kaspi_name','contact_phone','trial_days','lead_hook') then raise exception 'BAD_INPUT'; end if;
    if k in ('price_month','price_3m','price_season','price_year','trial_days') and v !~ '^[0-9]{1,7}$' then raise exception 'BAD_INPUT'; end if;
    if k = 'lead_hook' and v <> '' and v !~ '^https://script\.google\.com/macros/s/[A-Za-z0-9_-]+/exec$' then raise exception 'BAD_INPUT'; end if;
    insert into settings(key, value) values (k, left(v, 300)) on conflict (key) do update set value = excluded.value;
  end loop;
end $$;
grant execute on function public_info(), admin_set_settings(uuid,json) to anon;
