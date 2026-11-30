#!/usr/bin/env python3
"""Олимпиада KZ дерекқорының толық резерв көшірмесі.
python3 make_backup.py OUT_DIR  ->  OUT_DIR/olimpiadkz_backup_YYYY-MM-DD.sql.gz

Файл – өз-өзіне жеткілікті SQL: кестелер, деректер (логин, құпиясөз хэштері, сессиялар, нәтижелер),
кілттер, индекстер, RLS, барлық функциялар және anon рөліне рұқсаттар.
Жаңа (бос) Supabase жобасының SQL Editor-ында немесе psql арқылы бір рет іске қосса, сайт сол күйінде қалпына келеді.
ЕСКЕРТУ: файлда жеке деректер бар – ашық репозиторийге салмаңыз."""
import datetime, gzip, json, os, subprocess, sys

PROJECT = os.environ.get("SUPABASE_PROJECT", "ztotmwujibowwisztoxf")
URL = f"https://api.supabase.com/v1/projects/{PROJECT}/database/query"
TAG = "$olimpbk$"


def sql(q):
    body = json.dumps({"query": q})
    r = subprocess.run(["curl", "-sS", "-X", "POST", URL, "-H", "Content-Type: application/json",
                        "-H", "Authorization: Bearer x", "--data-binary", "@-"],
                       input=body, capture_output=True, text=True, timeout=300)
    data = json.loads(r.stdout)
    if isinstance(data, dict):
        raise SystemExit(f"API қатесі: {r.stdout[:500]}")
    return data


def one(q):
    rows = sql(q)
    return (rows[0].get("x") if rows else None) or ""


TABLES = [r["relname"] for r in sql(
    "select c.relname from pg_class c join pg_namespace n on n.oid=c.relnamespace "
    "where n.nspname='public' and c.relkind='r' order by 1")]

out = []
w = out.append
w(f"-- Олимпиада KZ резерв көшірмесі · {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC · жоба {PROJECT}")
w("-- Қалпына келтіру: бос жобада бір рет іске қосыңыз (Supabase SQL Editor немесе psql).")
w("begin;")
w("create schema if not exists extensions;")
w("create extension if not exists pgcrypto with schema extensions;")
w('create extension if not exists "uuid-ossp" with schema extensions;')
w("set search_path = public, extensions;")
# тізбектер
for r in sql("select c.relname from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname='public' and c.relkind='S'"):
    w(f'create sequence if not exists public."{r["relname"]}";')
# кестелер (кілттерсіз – деректер жүктелген соң қосылады)
w(one("""select string_agg(format('create table if not exists public.%I (%s);', c.relname,
  (select string_agg(format('%I %s%s%s', a.attname, format_type(a.atttypid, a.atttypmod),
     case when d.adbin is not null then ' default ' || pg_get_expr(d.adbin, d.adrelid) else '' end,
     case when a.attnotnull then ' not null' else '' end), ', ' order by a.attnum)
   from pg_attribute a left join pg_attrdef d on d.adrelid = a.attrelid and d.adnum = a.attnum
   where a.attrelid = c.oid and a.attnum > 0 and not a.attisdropped)), E'\\n' order by c.relname) x
from pg_class c join pg_namespace n on n.oid = c.relnamespace where n.nspname = 'public' and c.relkind = 'r'"""))
# деректер
counts = {}
for t in TABLES:
    rows = sql(f'select coalesce(json_agg(t), \'[]\'::json) x from public."{t}" t')[0]["x"]
    counts[t] = len(rows)
    if not rows:
        continue
    js = json.dumps(rows, ensure_ascii=False)
    assert TAG not in js
    w(f'insert into public."{t}" select * from json_populate_recordset(null::public."{t}", {TAG}{js}{TAG});')
# тізбек мәндері
for r in sql("select c.relname s, (select last_value from public.questions_id_seq) v from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname='public' and c.relkind='S'"):
    w(f"select setval('public.\"{r['s']}\"', (select greatest(coalesce(max(id), 1), {int(r['v'])}) from public.questions));")
# кілттер: алдымен PK/UNIQUE/CHECK, сосын FK
w(one("""select string_agg(format('alter table public.%I add constraint %I %s;', c.relname, k.conname, pg_get_constraintdef(k.oid)),
  E'\\n' order by case k.contype when 'p' then 0 when 'u' then 1 when 'c' then 2 else 3 end, c.relname, k.conname) x
from pg_constraint k join pg_class c on c.oid = k.conrelid join pg_namespace n on n.oid = c.relnamespace
where n.nspname = 'public' and k.contype in ('p','u','c','f')"""))
w(one("""select string_agg(indexdef || ';', E'\\n') x from pg_indexes i
where schemaname = 'public' and not exists (select 1 from pg_constraint k where k.conname = i.indexname)"""))
w(one("""select string_agg(format('alter table public.%I enable row level security;', c.relname), E'\\n') x
from pg_class c join pg_namespace n on n.oid = c.relnamespace where n.nspname = 'public' and c.relkind = 'r' and c.relrowsecurity"""))
# функциялар
for r in sql("""select pg_get_functiondef(p.oid) d from pg_proc p join pg_namespace n on n.oid = p.pronamespace
where n.nspname = 'public' and p.prokind = 'f' order by p.proname"""):
    w(r["d"].rstrip() + ";")
# anon рөліне рұқсаттар (Supabase-те anon бар; қарапайым PostgreSQL-де болмаса өткізіледі)
grants = one("""select string_agg(format('grant execute on function public.%I(%s) to anon;', p.proname, pg_get_function_identity_arguments(p.oid)), ' ') x
from pg_proc p join pg_namespace n on n.oid = p.pronamespace
where n.nspname = 'public' and p.prokind = 'f' and has_function_privilege('anon', p.oid, 'execute')""")
w("do $g$ begin if exists (select 1 from pg_roles where rolname = 'anon') then execute " + TAG + grants + TAG + "; end if; end $g$;")
w("commit;")
w("-- Жазбалар саны: " + ", ".join(f"{t}={n}" for t, n in counts.items()))

od = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(od, exist_ok=True)
fn = os.path.join(od, f"olimpiadkz_backup_{datetime.date.today():%Y-%m-%d}.sql.gz")
with gzip.open(fn, "wt", encoding="utf-8") as f:
    f.write("\n".join(out) + "\n")
print(fn, os.path.getsize(fn), "байт;", ", ".join(f"{t}={n}" for t, n in counts.items()))
