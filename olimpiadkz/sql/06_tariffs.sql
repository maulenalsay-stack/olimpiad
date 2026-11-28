-- Тарифтер: 1 ай / 3 ай / олимпиада маусымы (31 мамырға дейін)
insert into settings(key,value) values ('price_3m','5900'),('price_season','9900') on conflict (key) do nothing;
update settings set value='2500' where key='price_month';

create or replace function public_info() returns json
language sql security definer set search_path = public as $$
  select json_build_object(
    'price_month', (select value::int from settings where key = 'price_month'),
    'price_3m', (select value::int from settings where key = 'price_3m'),
    'price_season', (select value::int from settings where key = 'price_season'),
    'kaspi_phone', (select value from settings where key = 'kaspi_phone'),
    'kaspi_name', (select value from settings where key = 'kaspi_name'),
    'contact_phone', (select value from settings where key = 'contact_phone'),
    'trial_days', (select value::int from settings where key = 'trial_days'),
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
    if k not in ('price_month','price_3m','price_season','price_year','kaspi_phone','kaspi_name','contact_phone','trial_days') then raise exception 'BAD_INPUT'; end if;
    if k in ('price_month','price_3m','price_season','price_year','trial_days') and v !~ '^[0-9]{1,7}$' then raise exception 'BAD_INPUT'; end if;
    insert into settings(key, value) values (k, left(v, 100)) on conflict (key) do update set value = excluded.value;
  end loop;
end $$;
grant execute on function public_info(), admin_set_settings(uuid,json) to anon;
