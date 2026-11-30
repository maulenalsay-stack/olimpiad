#!/usr/bin/env python3
"""qtma-8 21–40 нұсқаларын оқулықтар бойынша теңгеріп қайта жинау.
Әдебиет: Қасқабасов : Зайкенова : Дәрібаев ≈ 1:1:1; тіл: Қапалбек : (Әрінова, Ермекова, «Мектеп») ≈ 1:1; әдебиет:тіл ≈ 2:1.
Жаңа Дәрібаев сұрақтары (q2/g8_dar.py) 851000-нан бастап қосылады. 1–20 нұсқаға тимейді."""
import json, re, random, subprocess, collections

TID, FIRST, COUNT = "qtma-8", 21, 20
def sql(q):
    r = subprocess.run(["/home/user/olimp-work/runsql.sh", "-c", q], capture_output=True, text=True)
    return json.loads(r.stdout)
def s(x): return "'" + x.replace("'", "''") + "'"
def words(x): return set(re.findall(r"[А-ЯӘҒҚҢӨҰҮҺІа-яәғқңөұүһі0-9–-]{4,}", x.lower()))

NEWF = [("g8_dar", 851000, "D"), ("g8_ae", 852000, "oldL")]
DB = sql(f"select id, topic, q, points, options[1] a, expl from questions where test_id = '{TID}' order by id")
have = {r["q"].strip() for r in DB}
INS = []  # (id, q-tuple)
for name, base, _ in NEWF:
    ns = {}; exec(open(f"/home/user/olimp-work/q2/{name}.py", encoding="utf-8").read(), ns)
    used_ids = {r["id"] for r in DB if base <= r["id"] < base + 1000}
    nxt = max(used_ids) + 1 if used_ids else base
    for q in ns["Q"]:
        if q[2].strip() in have: continue
        t, p_, text, a, d, e = q
        assert p_ in (1, 2, 3) and len(d) == 4 and a not in d and len(set(d)) == 4, text
        INS.append((nxt, q)); nxt += 1
items = []  # (id, topic, points, src, answer, words)
LANG = set("sexflwm")
for r in DB:
    i, t, e = r["id"], r["topic"], r["expl"] or ""
    if 851000 <= i < 852000: src = "D"
    elif 852000 <= i < 853000: src = "oldL"
    elif i >= 850000: src = "K" if t in "akt" else "Kap"
    elif "Зайкенова" in e: src = "Z"
    elif "Дәрібаев" in e: src = "D"
    else: src = "oldL" if t in LANG else "Z"
    items.append((i, t, r["points"], src, r["a"].strip().lower(), words(r["q"] + " " + r["a"])))
for i, (t, p, text, a, d, e) in INS:
    items.append((i, t, p, "D" if 851000 <= i < 852000 else "oldL", a.strip().lower(), words(text + " " + a)))
print("көздер:", dict(collections.Counter(x[3] for x in items)))

PATTERN = ["K", "Z", "D", "Kap", "K", "Z", "D", "oldL", "D", "Z", "K", "Kap", "Z", "D", "K", "oldL", "K", "D"]  # 12 әдебиет : 6 тіл
need = {1: 15, 2: 10, 3: 5}
rng = random.Random(20261201)
near = lambda x, y: x[4] == y[4] or len(x[5] & y[5]) >= 3
variants = [[] for _ in range(COUNT)]
use = collections.Counter()
FALL = {"K": ["Z", "D"], "Z": ["D", "K"], "D": ["Z", "K"], "Kap": ["oldL"], "oldL": ["Kap"]}
for p in (1, 2, 3):
    pools = {src: [x for x in items if x[2] == p and x[3] == src] for src in set(PATTERN)}
    for src in pools: rng.shuffle(pools[src])
    for v in range(COUNT):
        for j in range(need[p]):
            want = PATTERN[(j * 7 + v * 5 + p) % len(PATTERN)]
            placed = False
            for strict in (True, False):
                for src in [want] + FALL[want]:
                    cand = [x for x in pools[src] if use[x[0]] < (3 if src == "D" else 2) and all(x[0] != o[0] for o in variants[v])
                            and not (strict and any(near(x, o) for o in variants[v]))]
                    if cand:
                        x = min(cand, key=lambda x: (use[x[0]], x[0] < 850000, rng.random()))
                        variants[v].append(x); use[x[0]] += 1; placed = True; break
                if placed: break
            if not placed: raise SystemExit(f"орналастыру мүмкін болмады: {p} ұпай, {v}")
out = ["begin;",
       f"do $$ begin if exists (select 1 from attempts a join students st on st.id = a.student_id where a.test_id = {s(TID)} and a.variant >= {FIRST} "
       f"and not st.is_sandbox and a.student_id not in (select sandbox_student from admins where sandbox_student is not null)) then raise exception 'HAS_REAL_ATTEMPTS'; end if; end $$;"]
for i, (t, p, text, a, d, e) in INS:
    out.append(f"insert into questions(id, test_id, topic, q, options, expl, ord, points) values ({i}, {s(TID)}, {s(t)}, {s(text)}, array[{','.join(s(x) for x in [a] + d)}], {s(e)}, {i - 849000}, {p});")
out.append(f"delete from variants where test_id = {s(TID)} and num >= {FIRST};")
for n, v in enumerate(variants, FIRST):
    assert len(v) == 30 and sum(x[2] for x in v) == 50
    out.append(f"insert into variants(test_id, num, question_ids) values ({s(TID)}, {n}, array[{','.join(str(x[0]) for x in v)}]);")
out.append("commit;")
open("/home/user/olimp-work/sql_bal_8.sql", "w", encoding="utf-8").write("\n".join(out))
per = [collections.Counter(x[3] for x in v) for v in variants]
tot = collections.Counter(x[3] for v in variants for x in v)
print("жаңадан қосылатын:", len(INS), "| 21–40 жиыны:", dict(tot))
print("1 нұсқа мысалы:", dict(per[0]), "| ең аз K/Z/D:", min(c["K"] for c in per), min(c["Z"] for c in per), min(c["D"] for c in per))
for p in (1,2,3): print(p, dict(collections.Counter(x[3] for x in items if x[2]==p)))
for n, c in enumerate(per, FIRST): print(n, dict(sorted(c.items())))
