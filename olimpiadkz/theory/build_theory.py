"""Теория мазмұнын SQL-ға айналдырады: python3 build_theory.py 7 > out.sql"""
import json, random, sys, importlib.util, os
g = int(sys.argv[1]); here = os.path.dirname(os.path.abspath(__file__))
def load(name):
    sp = importlib.util.spec_from_file_location(name, os.path.join(here, name + ".py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
R = load(f"g{g}_rules").RULES; A = load(f"g{g}_authors").AUTHORS
def quiz(qs, key):
    out = []
    for i, (q, ok, bad, ex) in enumerate(qs):
        opts = [ok] + list(bad); rnd = random.Random(f"{key}-{i}"); order = list(range(len(opts))); rnd.shuffle(order)
        out.append({"q": q, "o": [opts[j] for j in order], "a": order.index(0), "e": ex})
    return out
s = lambda x: "'" + str(x).replace("'", "''") + "'" if x is not None else "null"
rows = []
for i, r in enumerate(R):
    body = {"lead": r["lead"], "rule": r["rule"], "olymp": r["olymp"], "trap": r["trap"], "quiz": quiz(r["quiz"], r["id"])}
    rows.append((r["id"], "rule", r["topic"], r["title"], r["lead"], None, i, body))
for i, a in enumerate(sorted(A, key=lambda a: a["born"])):
    body = {k: a[k] for k in ("lead", "role", "years", "facts", "works", "heroes", "quote", "know")}; body["quiz"] = quiz(a["quiz"], a["id"])
    rows.append((a["id"], "author", "k", a["name"], a["years"], a["born"], i, body))
ids = set()
print("begin;")
for (id_, kind, topic, title, sub, born, sort, body) in rows:
    assert id_ not in ids, id_; ids.add(id_)
    print(f"insert into theory(id,grade,kind,topic,title,sub,born,sort,body) values ({s(id_)},{g},{s(kind)},{s(topic)},{s(title)},{s(sub)},{born if born else 'null'},{sort},{s(json.dumps(body, ensure_ascii=False))}::jsonb) on conflict (id) do update set grade=excluded.grade, kind=excluded.kind, topic=excluded.topic, title=excluded.title, sub=excluded.sub, born=excluded.born, sort=excluded.sort, body=excluded.body;")
print(f"delete from theory where grade = {g} and id not in ({','.join(s(i) for i in ids)});")
print("commit;")
print(f"-- {len(rows)} rows", file=sys.stderr)
