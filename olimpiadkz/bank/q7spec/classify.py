import json, subprocess, re, collections, sys
def sql(q): return json.loads(subprocess.run(["/home/user/olimp-work/runsql.sh", "-c", q], capture_output=True, text=True).stdout)
ROWS = sql("select id, test_id, topic, points, q, options, expl from questions where test_id in ('qtma-5','qtma-6','qtma-7') and topic in ('f','l','m','s','e','x') order by id")
# (код, атауы, кілт сөздер – сұрақ+дұрыс жауап+түсініктеме ішінен)
CATS0 = [
 ("sing", "Сингармонизм, үндестік заңы", r"сингармон|үндестік заң|буын үндест|ерін үндест|жуан.*жіңішке.*(сөз|буын)"),
 ("yqpal", "Ілгерінді, кейінді, тоғыспалы ықпал", r"ықпал"),
 ("tol", "Төл дыбыстар, айтылуы мен жазылуы", r"төл дыбыс|орфоэп|айтылады|айтылуы|екпін"),
 ("leks", "Синоним, антоним, омоним, көп мағыналы сөз", r"синоним|антоним|омоним|көп мағына|ауыспалы мағына|тура мағына"),
 ("quram", "Сөз құрамы, сөзжасам", r"түбір|сөзжасам|туынды сөз|туынды зат|біріккен сөз|қос сөз|қысқарған сөз|күрделі сөз|дара сөз|сөз құрам"),
 ("zat", "Зат есім: көптік, тәуелдік, септік", r"зат есім|көптік жалғ|тәуелдік|септік|жалғау"),
 ("syn", "Сын есім, шырай", r"сын есім|шырай|сапалық|қатыстық"),
 ("san", "Сан есім", r"сан есім|есептік|реттік|жинақтық|болжалдық|топтау|бөлшектік"),
 ("esim", "Есімдік", r"есімдік"),
 ("etis", "Етістік: шақ, рай, тұйық, болымсыз, көмекші", r"етістік|шақ\b|шағы| рай|райы|тұйық|болымсыз етіс|көмекші етіс|есімше|көсемше|етіс\b|етісті"),
 ("ustu", "Үстеу", r"үстеу"),
 ("shyl", "Шылау", r"шылау|септеулік|жалғаулық|демеулік"),
 ("odag", "Одағай, еліктеу сөз", r"одағай|еліктеу"),
 ("mushe", "Сөйлем мүшелері", r"бастауыш|баяндауыш|толықтауыш|анықтауыш|пысықтауыш|сөйлем мүше"),
 ("bail", "Сөздердің байланысу түрлері", r"қиысу|матасу|меңгеру|қабысу|жанасу"),
 ("soilem", "Сөйлем түрлері: айтылу мақсаты, жақты, жақсыз", r"хабарлы сөйлем|сұраулы сөйлем|бұйрықты сөйлем|лепті сөйлем|жақсыз сөйлем|жақты сөйлем|айтылу мақсат"),
 ("qurmal", "Құрмалас сөйлем", r"құрмалас"),
 ("tol_soz", "Төл сөз бен автор сөзі", r"төл сөз|автор сөз|төлеу сөз|диалог"),
]
ORDER = ["tol_soz", "qurmal", "bail", "soilem", "mushe", "odag", "shyl", "ustu", "esim", "san", "syn", "etis", "zat", "leks", "quram", "yqpal", "sing", "tol"]
CATS = sorted(CATS0, key=lambda c: ORDER.index(c[0]))
out = collections.defaultdict(list)
for r in ROWS:
    txt = (r["q"] + " " + r["options"][0]).lower()
    if "алдыңғы мәтін" in txt or "мәтінді оқыңыз" in txt or "мәтіндегі" in txt:
        out["_other"].append(r); continue
    for code, name, pat in CATS:
        if re.search(pat, txt):
            out[code].append(r); break
    else:
        out["_other"].append(r)
for code, name, _ in CATS + [("_other", "басқа", "")]:
    c = collections.Counter(x["points"] for x in out[code])
    print(f"{code:8} {len(out[code]):4}  {dict(c)}  {name}")
json.dump({k: v for k, v in out.items()}, open("/home/user/olimp-work/q7spec/pool.json", "w"), ensure_ascii=False)
