#!/usr/bin/env python3
"""build.py GRADE -> sql/olymp_GRADE.sql : тест, тақырыптар, сұрақтар, нұсқалар (олимпиада форматы)."""
import sys, glob, random, collections

g = int(sys.argv[1])
TOPICS = [
    ("f", "Фонетика және орфоэпия"), ("l", "Лексика және фразеология"), ("m", "Сөз құрамы және морфология"),
    ("s", "Синтаксис және тыныс белгілері"), ("e", "Емле"), ("x", "Мәтінмен жұмыс"),
    ("a", "Ауыз әдебиеті және ежелгі әдебиет"), ("k", "Ақын-жазушылар және шығармалар"), ("t", "Әдебиет теориясы"),
]
Q = []
for f in sorted(glob.glob(f"/home/user/olimp-work/q/g{g}_*.py")):
    ns = {}
    exec(open(f, encoding="utf-8").read(), ns)
    Q += ns["Q"]

# тексеру
seen = set()
for q in Q:
    t, p, text, a, d, e = q
    assert t in dict(TOPICS), (t, text)
    assert p in (1, 2, 3) and len(d) == 4 and a not in d and len(set(d)) == 4, text
    key = text.strip() + "|" + a
    assert key not in seen, "қайталанған сұрақ: " + text
    seen.add(key)

by = collections.defaultdict(list)
for i, q in enumerate(Q):
    by[q[1]].append(i)
need = {1: 15, 2: 10, 3: 5}
nvar = min(len(by[p]) // need[p] for p in need)

# стратификацияланған детерминделген бөлу: әр нұсқада тақырыптар әртүрлі болуы үшін тақырып бойынша кезектестіреміз
rng = random.Random(20261128 + g)
variants = [[] for _ in range(nvar)]
for p in (1, 2, 3):
    ids = by[p][:]
    rng.shuffle(ids)
    ids.sort(key=lambda i: Q[i][0])           # тақырып бойынша топтау
    ids = ids[: need[p] * nvar]
    for k, i in enumerate(ids):              # round-robin: әр тақырып нұсқаларға біркелкі тарайды
        variants[k % nvar].append(i)

base = g * 100000
def s(x):
    return "'" + x.replace("'", "''") + "'"

tid = f"qtma-{g}"
out = [f"-- Олимпиада: {g}-сынып, {len(Q)} сұрақ, {nvar} нұсқа", "begin;",
       f"do $$ begin if exists (select 1 from attempts where test_id = {s(tid)}) then raise exception 'HAS_ATTEMPTS'; end if; end $$;",
       f"delete from variants where test_id = {s(tid)};", f"delete from questions where test_id = {s(tid)};",
       f"delete from topics where test_id = {s(tid)};", f"delete from tests where id = {s(tid)};"]
SRC = {
    5: "Қазақ тілі: Ермекова т.б. (Арман-ПВ, 2017), Дәулетбекова, Қапалбек. Әдебиет: Тұрсынғалиева, Зайкенова (Арман-ПВ, 2017), Ақтанова, Жундибаева (Атамұра, 2017), Керімбекова.",
    6: "Қазақ тілі: Ермекова, Әрінова, Жолшаева, Қасқабасов. Әдебиет: Тұрсынғалиева, Ақтанова, Керімбекова.",
    7: "Қазақ тілі: 1147, 1181, 1403 оқулықтары. Әдебиет: Керімбекова, Ақтанова, Тұрсынғалиева.",
    8: "Қазақ тілі: Ермекова, Әрінова, Қапалбек. Әдебиет: Зайкенова, Дәрібаев, Қасқабасов.",
}
out.append(
    "insert into tests(id, subject, grade_label, grade, format, title, description, sources, per_variant, max_score, sort, published) values ("
    f"{s(tid)}, 'qtma', {s(f'{g} сынып')}, {g}, 'olymp', {s('Қазақ тілі мен әдебиеті')}, "
    f"{s(f'Олимпиада форматы: 30 сұрақ, 5 жауап нұсқасы. 1–15 сұрақ – 1 ұпай, 16–25 – 2 ұпай, 26–30 – 3 ұпай (барлығы 50 ұпай). Бүкіл оқу жылы бойынша.')}, "
    f"{s(SRC.get(g, ''))}, 30, 50, {g}, true);")
used = sorted({q[0] for q in Q})
for code, name in TOPICS:
    if code in used:
        out.append(f"insert into topics(test_id, code, name) values ({s(tid)}, {s(code)}, {s(name)});")
for i, (t, p, text, a, d, e) in enumerate(Q):
    opts = "array[" + ",".join(s(x) for x in [a] + d) + "]"
    out.append(f"insert into questions(id, test_id, topic, q, options, expl, ord, points) values ({base + i}, {s(tid)}, {s(t)}, {s(text)}, {opts}, {s(e)}, {i}, {p});")
for n, v in enumerate(variants, 1):
    out.append(f"insert into variants(test_id, num, question_ids) values ({s(tid)}, {n}, array[{','.join(str(base + i) for i in v)}]);")
out.append("commit;")
open(f"/home/user/olimp-work/sql_olymp_{g}.sql", "w", encoding="utf-8").write("\n".join(out))
cnt = collections.Counter(q[1] for q in Q)
tc = collections.Counter(q[0] for q in Q)
print(f"{g}-сынып: {len(Q)} сұрақ {dict(cnt)}, {nvar} нұсқа; тақырыптар {dict(tc)}")
