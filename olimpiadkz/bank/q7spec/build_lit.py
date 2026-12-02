"""7-сынып олимпиада тақырыптары бойынша 5 нұсқа (Word үшін JSON)."""
import json, re, random, collections, sys
sys.path.insert(0, "/home/user/olimp-work/q7spec")
pool = json.load(open("/home/user/olimp-work/q7spec/pool_lit.json"))
ns = {}; exec(open("/home/user/olimp-work/q7spec/newlit.py", encoding="utf-8").read(), ns)
def words(x): return set(re.findall(r"[А-ЯӘҒҚҢӨҰҮҺІа-яәғқңөұүһі0-9–-]{4,}", x.lower()))
items = []  # dict(id, cat, p, q, o, src)
EXCL = set()
for cat, rows in pool.items():
    if cat == "_other": continue
    for r in rows:
        if r["id"] in EXCL: continue
        items.append(dict(id=r["id"], cat=cat, p=r["points"], q=r["q"], o=r["options"], e=r["expl"] or ""))
for k, (t, p, q, a, d, e, cat) in enumerate(ns["Q"]):
    assert len(d) == 4 and a not in d and len(set(d)) == 4, q
    items.append(dict(id=910000 + k, cat=cat, p=p, q=q, o=[a] + d, e=e))
for it in items: it["w"] = words(it["q"] + " " + it["o"][0]); it["a"] = it["o"][0].strip().lower()
SLOTS = {1: ["t1", "t1", "t2", "t2", "t3", "t3", "t4", "t5", "t6", "t6", "t7", "t8", "t9", "t10", "t11"],
         2: ["t1", "t2", "t3", "t4", "t5", "t6", "t7", "t8", "t9", "t10"],
         3: ["t1|t2", "t3", "t5|t6", "t8", "t10|t9"]}
FALL = {"t1": ["t2"], "t2": ["t1"], "t3": ["t4", "t5"], "t4": ["t3", "t2"], "t5": ["t6", "t3"], "t6": ["t5", "t7"], "t7": ["t6"],
        "t8": ["t6", "t3"], "t9": ["t10"], "t10": ["t9"], "t11": ["t10", "t9"]}
rng = random.Random(7)
use = collections.Counter(); variants = []
for n in range(5):
    v = []
    for p in (1, 2, 3):
        for slot in SLOTS[p]:
            cats = slot.split("|"); want = cats[n % len(cats)]
            chosen = None
            for maxuse in (1, 2):
                for c in [want] + FALL[want] + ["__any__"]:
                    cand = [x for x in items if (x["cat"] == c or (c == "__any__" and True)) and x["p"] == p and use[x["id"]] < maxuse and x not in v
                            and not any(x["a"] == y["a"] or len(x["w"] & y["w"]) >= 3 for y in v)]
                    if cand:
                        cand.sort(key=lambda x: (use[x["id"]], x["id"] < 910000, rng.random()))
                        chosen = cand[0]; break
                if chosen: break
            assert chosen, (n, p, slot)
            v.append(chosen); use[chosen["id"]] += 1
    assert len(v) == 30 and sum(x["p"] for x in v) == 50
    variants.append(v)
for n, v in enumerate(variants, 1):
    print(n, dict(collections.Counter(x["cat"] for x in v)))
print("қайталанған сұрақ:", sum(1 for c in use.values() if c > 1), "| жаңа сұрақ қолданылды:", sum(1 for i in use if i >= 910000))
qs = {x["id"]: x for v in variants for x in v}
json.dump([{"d": {"qs": [{"id": i, "q": x["q"], "o": x["o"], "p": x["p"]} for i, x in qs.items()],
                  "vars": [{"n": n, "ids": [x["id"] for x in v]} for n, v in enumerate(variants, 1)]}}],
          open("/home/user/olimp-work/q7spec/exp_7lit.json", "w"), ensure_ascii=False)
json.dump({str(i): {"cat": x["cat"], "e": x["e"]} for i, x in qs.items()}, open("/home/user/olimp-work/q7spec/meta_lit.json", "w"), ensure_ascii=False)
