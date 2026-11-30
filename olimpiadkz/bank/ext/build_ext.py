#!/usr/bin/env python3
"""build_ext.py GRADE [FIRST=21] [COUNT=20]
Бар олимпиада тестіне (qtma-GRADE) ҚОСЫМША нұсқалар жасайды. Бұрынғы сұрақтар мен нұсқаларға тиіспейді:
жаңа сұрақтар жаңа id-мен (GRADE*100000 + 50000 + i) қосылады, нұсқалар FIRST..FIRST+COUNT-1 нөмірімен.
Жаңа сұрақтар: q2/gGRADE_*.py. Жетпеген орынды бұрынғы банк сұрақтары (әрқайсысы бір реттен) толтырады."""
import sys, glob, json, random, collections, subprocess

g = int(sys.argv[1]); FIRST = int(sys.argv[2]) if len(sys.argv) > 2 else 21; COUNT = int(sys.argv[3]) if len(sys.argv) > 3 else 20
tid = f"qtma-{g}"
NAMES = {"f": "Фонетика және орфоэпия", "l": "Лексика және фразеология", "m": "Сөз құрамы және морфология",
         "s": "Синтаксис және тыныс белгілері", "e": "Емле", "x": "Мәтінмен жұмыс", "w": "Қазақ жазуының тарихы",
         "a": "Ауыз әдебиеті және ежелгі әдебиет", "k": "Ақын-жазушылар және шығармалар", "t": "Әдебиет теориясы"}

def sql(q):
    r = subprocess.run(["/home/user/olimp-work/runsql.sh", "-c", q], capture_output=True, text=True)
    return json.loads(r.stdout)

NEW = []
for f in sorted(glob.glob(f"/home/user/olimp-work/q2/g{g}_*.py")):
    ns = {}; exec(open(f, encoding="utf-8").read(), ns); NEW += ns["Q"]
OLD = sql(f"select id, topic, q, points, options[1] a from questions where test_id = '{tid}' order by id")
oldtext = {o["q"].strip() for o in OLD}
dup = [q for q in NEW if q[2].strip() in oldtext]
for q in dup: print("бұрынғы банкте бар, алынбады:", q[2])
NEW = [q for q in NEW if q[2].strip() not in oldtext]
seen = set()
for t, p, text, a, d, e in NEW:
    assert t in NAMES and p in (1, 2, 3) and len(d) == 4 and a not in d and len(set(d)) == 4, text
    assert text.strip() not in seen, "қайталанған: " + text
    assert text.strip() not in oldtext, "бұрынғы банкте бар: " + text
    seen.add(text.strip())

import re
def words(x): return set(re.findall(r"[А-ЯӘҒҚҢӨҰҮҺІа-яәғқңөұүһі0-9–-]{4,}", x.lower()))
NW = [(q[3].strip().lower(), words(q[2] + " " + q[3])) for q in NEW]
def clash(o):  # бұрынғы сұрақ жаңасымен бір деректі қайталай ма
    oa, ow = o["a"].strip().lower(), words(o["q"] + " " + o["a"])
    return any(oa == a or len(ow & w) >= 4 for a, w in NW)
OLD = [o for o in OLD if not clash(o)]
print("толтыруға жарамды бұрынғы сұрақтар:", len(OLD))
base = g * 100000 + 50000
maxid = sql(f"select coalesce(max(id),0) m from questions where id >= {base} and id < {base + 50000}")[0]["m"]
assert maxid == 0, "жаңа id аралығы бос емес"
exist = sql(f"select count(*) c from variants where test_id = '{tid}' and num >= {FIRST}")[0]["c"]
assert exist == 0, "бұл нөмірлі нұсқалар бар"

OLDQ = {o["id"]: o for o in OLD}
def info(it):
    if it[0] == "n": q = NEW[it[1]]; return q[3].strip().lower(), words(q[2] + " " + q[3])
    o = OLDQ[it[1]]; return o["a"].strip().lower(), words(o["q"] + " " + o["a"])
def near(x, y):
    (a1, w1), (a2, w2) = info(x), info(y)
    return a1 == a2 or len(w1 & w2) >= 3
need = {1: 15, 2: 10, 3: 5}
rng = random.Random(20261130 + g)
variants = [[] for _ in range(COUNT)]          # элементтер: ("n", i) жаңа немесе ("o", id) бұрынғы
for p in (1, 2, 3):
    newp = [i for i, q in enumerate(NEW) if q[1] == p]
    seq = []
    for rnd in range(2):                        # жаңа сұрақ ең көбі 2 нұсқада
        ids = newp[:]; rng.shuffle(ids); ids.sort(key=lambda i: NEW[i][0]); seq += [("n", i) for i in ids]
    total = need[p] * COUNT
    seq = seq[:total]
    if len(seq) < total:                        # бұрынғы банктен толтыру (әрқайсысы бір рет)
        oldp = [o for o in OLD if o["points"] == p]; rng.shuffle(oldp); oldp.sort(key=lambda o: o["topic"])
        seq += [("o", o["id"]) for o in oldp][: total - len(seq)]
    assert len(seq) == total, f"{p} ұпай жетпейді"
    cnt = [0] * COUNT; k = 0
    for it in seq:
      for rnd_pass in (0, 1):                   # алдымен ұқсас дерек бір нұсқаға түспейтіндей орналастыру
        placed = False
        for step in range(COUNT):
            v = (k + step) % COUNT
            if cnt[v] < need[p] and it not in variants[v] and not (rnd_pass == 0 and any(near(it, o) for o in variants[v])):
                variants[v].append(it); cnt[v] += 1; k = v + 1; placed = True; break
        if placed: break
      else:
        raise SystemExit("бөлу мүмкін болмады")

def s(x): return "'" + x.replace("'", "''") + "'"
out = [f"-- {tid}: қосымша {COUNT} нұсқа ({FIRST}–{FIRST + COUNT - 1}), {len(NEW)} жаңа сұрақ", "begin;"]
for code in sorted({q[0] for q in NEW}):
    out.append(f"insert into topics(test_id, code, name) values ({s(tid)}, {s(code)}, {s(NAMES[code])}) on conflict do nothing;")
for i, (t, p, text, a, d, e) in enumerate(NEW):
    opts = "array[" + ",".join(s(x) for x in [a] + d) + "]"
    out.append(f"insert into questions(id, test_id, topic, q, options, expl, ord, points) values ({base + i}, {s(tid)}, {s(t)}, {s(text)}, {opts}, {s(e)}, {1000 + i}, {p});")
for n, v in enumerate(variants, FIRST):
    ids = [base + x if kind == "n" else x for kind, x in v]
    assert len(set(ids)) == 30
    out.append(f"insert into variants(test_id, num, question_ids) values ({s(tid)}, {n}, array[{','.join(map(str, ids))}]);")
out.append("commit;")
path = f"/home/user/olimp-work/sql_ext_{g}.sql"
open(path, "w", encoding="utf-8").write("\n".join(out))
use = collections.Counter(it for v in variants for it in v)
newused = sum(1 for (k_, _) in use if k_ == "n"); oldused = sum(1 for (k_, _) in use if k_ == "o")
share = sum(c for (k_, _), c in use.items() if k_ == "n") / (30 * COUNT)
print(f"{tid}: жаңа сұрақ {len(NEW)} {dict(collections.Counter(q[1] for q in NEW))}, тақырып {dict(collections.Counter(q[0] for q in NEW))}")
print(f"нұсқалар {FIRST}–{FIRST + COUNT - 1}: жаңа сұрақтың үлесі {share:.0%}, бұрынғыдан толтырылғаны {oldused}; файл {path}")
