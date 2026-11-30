# 7-сынып: «Қазақ әдебиеті · 7» және «Қазақ тілі · 6–7» тесттерінің тексерілген сұрақтары (bank.json) олимпиада форматында.
import json
_b = json.load(open("/home/user/olimp-work/q2/bank7.json", encoding="utf-8"))
_X = {}
for _f in ("x7_a", "x7_b"):
    _ns = {}; exec(open(f"/home/user/olimp-work/q2/{_f}.py", encoding="utf-8").read(), _ns)
    _X.update({("lit", k): v for k, v in _ns["X"].items()})
_ns = {}; exec(open("/home/user/olimp-work/q2/x7_c.py", encoding="utf-8").read(), _ns); _X.update(_ns["X"])
_MAP = {"T": "a", "P": "a", "L": "a", "J": "k", "A": "k", "S": "k", "K": "t",
        "F": "f", "O": "e", "X": "m"}
_MAPL = {"L": "l"}
Q = []
for (bk, i), (p, x) in sorted(_X.items()):
    t, q, a, *rest = _b[bk]["q"][i]
    d, e = rest[:3], rest[3]
    assert x != a and x not in d, (bk, i, q)
    code = _MAPL.get(t, _MAP[t]) if bk == "kaz" else _MAP[t]
    Q.append((code, p, q, a, d + [x], e))
