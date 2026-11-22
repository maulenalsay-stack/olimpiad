#!/usr/bin/env python3
"""«Сүйінбай мен Қатаған айтысы» — HyperFrames монтажы (Grok клиптері + диктор + кейіпкер дауыстары).
Кірісі: ../clips/NN.mp4 (10 клип, 6 с), ../vo/vNN.mp3. Grok-тың өз дыбысы өшірілген.
Дыбыс топтары: бірнеше кадрға созылатын ұзын дыбыстар (шумақтар) сол кадрларға тең бөлінеді, клиптер баяулатылады."""
import json, os, re, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FONTS = open('fonts.css').read()
def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

# (кадрлар, дыбыстар, субтитр мәтіні, кім сөйлейді)
GROUPS = [   # (кадрлар, дыбыстар, мәтін, кім, lead). Диктор кезінде — беті көрінбейтін кадр; ауыз қозғалатын кадр — тек өз дауысымен.
 ([1], [1], ['1848 жылдың қоңыр күзі. Қырғыздың манабы Орманхан шешесіне ас берді.'], None, .5),
 ([2], [2], ['Асқа Тезек төре мен Бөлтірік шешен бастаған қазақтар жас ақын Сүйінбайды ала келді.'], None, .5),
 ([dict(c=3, z=2.2, fx=100, fy=60, id='e')], [3], ['Сүйінбай бауырлас қырғыз еліне сәлем беріп, асты құттықтады.'], None, .5),
 ([dict(c=1, z=1.7, fx=50, fy=60, id='b')], [4], ['Сол сәтте қомузын ала қырғыздың ақыны Қатаған қарғып тұрды.'], None, .5),
 ([4, 5, dict(c=5, z=1.8, fx=45, fy=30, id='c')], [5], ['§REC'], 'Қатаған', .1),
 ([6], [6], ['Қатаған қырғыздың көптігін, байлығын мақтады. Қазақ жағы үнсіз қалды. Сонда Бөлтірік шешен: «Сүйінжан, шығар даусыңды!» — деді.'], None, .5),
 ([dict(c=8, z=2.1, fx=75, fy=5, id='e')], [7], ['Сүйінбай бәйгеден оза шапқан жүйріктей толғап кетті.'], None, .5),
 ([7, 8, dict(c=3, z=1.6, fx=45, fy=40, id='b'), dict(c=7, z=1.9, fx=55, fy=35, id='c'), dict(c=8, z=1.7, fx=30, fy=40, id='d')], [8], ['§REC'], 'Сүйінбай', .1),
 ([9], [9], ['«Сүйінбай ботам! Сен жеңдің. Қатаған жеңілді.»'], 'Жантай', .3),
 ([10], [10], ['Қара Бәйтік жеңімпазға сыйлық тартты. Бұл айтыс сөз өнерінің шыңы ретінде ел есінде қалды.'], None, .5),
]
LEAD, GAP, TAIL, X, MIN_L = 0.5, 0.35, 0.8, 0.4, 5.6
END_CARD = 4.0

for d in ('assets/clips', 'assets/vo'): os.makedirs(d, exist_ok=True)
for n in range(1, 11):
    shutil.copy(f'../vo/v{n:02d}.mp3', f'assets/vo/v{n:02d}.mp3')
    c = f'assets/clips/c{n:02d}.mp4'
    if not os.path.exists(c):   # дыбыссыз көшірме
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'../clips/{n:02d}.mp4', '-an', '-c:v', 'copy', c], check=True)

shots, audios, subs, t = [], [], [], 0.0
for shot_ids, vo_ids, texts, who, LEAD in GROUPS:
    vds = [dur(f'assets/vo/v{v:02d}.mp3') for v in vo_ids]
    G = max(MIN_L * len(shot_ids), LEAD + sum(vds) + GAP * (len(vds) - 1) + TAIL)
    L = round(G / len(shot_ids), 2)
    g0 = t
    for k, sp in enumerate(shot_ids):
        sp = sp if isinstance(sp, dict) else dict(c=sp, z=1.0, fx=50, fy=50, id='')
        cd = dur(f'assets/clips/c{sp["c"]:02d}.mp4')
        shots.append(dict(n=sp['c'], cid=f's{sp["c"]:02d}{sp["id"]}', z=sp['z'], fx=sp['fx'], fy=sp['fy'], start=round(t, 2), len=L,
                          clip=f'assets/clips/c{sp["c"]:02d}.mp4', rate=round(max(.5, min(1.0, (cd - .05) / L)), 3)))
        t += L - X if (k < len(shot_ids) - 1 or True) else L
    a = g0 + LEAD
    for v, vd, txt in zip(vo_ids, vds, texts):
        audios.append(dict(src=f'assets/vo/v{v:02d}.mp3', start=round(a, 2), dur=round(vd, 2)))
        if txt == '§REC':   # нағыз айтыс жазбасы: тек кім айтып тұрғаны
            subs.append(dict(start=round(a + .3, 2), dur=4.5, text='айтыстан үзінді', verse=True, who=who))
            a += vd + GAP; continue
        is_verse = '|' in txt
        parts = [p.strip() for p in txt.split('|')] if is_verse else ([txt] if who else re.split(r'(?<=[.?!»])\s+', txt))
        parts = [p for p in parts if p]
        tot = sum(len(p) for p in parts); a2 = a + (0.8 if is_verse else 0)   # шумақта домбыра кіріспесі бар
        span = vd - (1.6 if is_verse else 0)
        for p in parts:
            d = span * len(p) / tot
            subs.append(dict(start=round(a2, 2), dur=round(d - .03, 2), text=p, verse=is_verse, who=who if is_verse or who == 'Жантай' else None))
            a2 += d
        a += vd + GAP
END_START = round(t + X, 2); T = round(END_START + END_CARD, 2)

def shot_html(s):
    n, L, cid = s['n'], s['len'], s['cid']
    extra = extra_js = ''
    if cid == 's01':
        extra = ('<div id="s01-t" class="title"><div class="t0">1848 · Орманханның асы</div><div class="t1">Сүйінбай мен Қатаған<br>айтысы</div></div>')
        extra_js = ("tl.fromTo('#s01-t', {opacity:0, y:24}, {opacity:1, y:0, duration:1.0, ease:'expo.out'}, 0.3);"
                    f"tl.to('#s01-t', {{opacity:0, duration:.6, ease:'power2.in'}}, {L - 1.3});")
    fade = '' if cid == 's01' else f"tl.fromTo('#root', {{opacity:0}}, {{opacity:1, duration:{X}, ease:'power1.inOut'}}, 0);"
    return f"""<template>
  <style>{FONTS}
#root{{position:absolute;inset:0;overflow:hidden;background:#000;font-family:'Montserrat',sans-serif}}
#root::after{{content:'';position:absolute;inset:0;background:radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,.5) 100%);pointer-events:none}}
.title{{position:absolute;left:0;right:0;top:250px;text-align:center;color:#F7EEDC;text-shadow:0 4px 30px rgba(0,0,0,.8);z-index:2}}
.title .t0{{font-family:'Lora',serif;font-style:italic;font-weight:500;font-size:46px}}
.title .t1{{font-weight:900;font-size:104px;line-height:1.05;letter-spacing:.03em;text-transform:uppercase;margin-top:10px}}
</style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080">
    <video id="{cid}-v" class="clip" src="{s['clip']}" muted playsinline data-start="0" data-duration="{L}" data-playback-rate="{s['rate']}" data-track-index="0" style="position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover;transform-origin:{s['fx']}% {s['fy']}%"></video>
    {extra}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {fade}
    tl.fromTo('#{cid}-v', {{scale:{s['z']}}}, {{scale:{round(s['z'] * 1.05, 3)}, duration:{L}, ease:'none'}}, 0);
    {extra_js}
    tl.set({{}}, {{}}, {L});
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""
for s in shots: open(f'compositions/{s["cid"]}.html', 'w').write(shot_html(s))

open('compositions/endcard.html', 'w').write(f"""<template>
  <style>{FONTS}
#root{{position:absolute;inset:0;background:#0d0b09;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#EFE4CF;font-family:'Montserrat',sans-serif;text-align:center}}
.a{{font-family:'Lora',serif;font-style:italic;font-size:42px;opacity:.85}}
.b{{font-weight:900;font-size:84px;letter-spacing:.04em;text-transform:uppercase;margin-top:8px}}
.c{{font-size:28px;margin-top:30px;opacity:.6;line-height:1.5}}
</style>
  <div id="root" data-composition-id="endcard" data-width="1920" data-height="1080">
    <div id="e-a" class="a">Ақындар айтысы · 1848</div><div id="e-b" class="b">Сүйінбай мен Қатаған</div>
    <div id="e-c" class="c">Дереккөз: adebiportal.kz — Садық Смағұлов ақын Өмірзақтың аузынан жазып алған нұсқа<br>Айтыс жазбасы: «Асыл мұра» · Күй: «Ерке сылқым» («Алтын домбыра»)</div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo('#root', {{opacity:0}}, {{opacity:1, duration:.6}}, 0);
    tl.fromTo(['#e-a','#e-b','#e-c'], {{opacity:0, y:16}}, {{opacity:1, y:0, duration:.8, stagger:.25, ease:'expo.out'}}, .3);
    tl.set({{}}, {{}}, {END_CARD});
    window.__timelines["endcard"] = tl;
  </script>
</template>
""")

def cap(i, s):
    if s['verse']:
        return (f'    <div class="clip cap verse" id="cap{i}" data-start="{s["start"]}" data-duration="{s["dur"]}" data-track-index="0">'
                f'<span class="who">{s["who"]}</span>{s["text"]}</div>')
    who = f'<span class="who">{s["who"]}</span>' if s['who'] else ''
    return f'    <div class="clip cap" id="cap{i}" data-start="{s["start"]}" data-duration="{s["dur"]}" data-track-index="0">{who}{s["text"]}</div>'
open('compositions/captions.html', 'w').write(f"""<template>
  <style>{FONTS}
#root{{position:absolute;inset:0}}
.cap{{position:absolute;left:50%;bottom:60px;transform:translateX(-50%);max-width:1600px;text-align:center;background:rgba(12,9,6,.68);color:#F6EBD3;padding:12px 28px;border-radius:10px;font-family:'Montserrat',sans-serif;font-weight:600;font-size:36px;line-height:1.3}}
.cap.verse{{font-family:'Lora',serif;font-style:italic;font-weight:600;font-size:46px;background:rgba(40,14,10,.72);border:2px solid rgba(232,176,74,.7)}}
.who{{display:block;font-family:'Montserrat',sans-serif;font-style:normal;font-weight:800;font-size:22px;letter-spacing:.12em;text-transform:uppercase;color:#E8B04A;margin-bottom:4px}}
</style>
  <div id="root" data-composition-id="captions" data-width="1920" data-height="1080" data-layout-allow-caption-zone>
{chr(10).join(cap(i, s) for i, s in enumerate(subs))}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.set({{}}, {{}}, {T});
    window.__timelines["captions"] = tl;
  </script>
</template>
""")

hosts = '\n'.join(
    f'      <div id="{s["cid"]}" data-composition-id="{s["cid"]}" data-composition-src="compositions/{s["cid"]}.html" data-start="{s["start"]}" data-duration="{s["len"]}" '
    f'data-track-index="{i % 2}" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:{i + 1}"></div>' for i, s in enumerate(shots))
auds = '\n'.join(f'      <audio id="vo{i:02d}" src="{a["src"]}" data-start="{a["start"]}" data-duration="{a["dur"]}" data-track-index="3" data-volume="1"></audio>' for i, a in enumerate(audios))
open('index.html', 'w').write(f"""<!doctype html>
<html lang="kk">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{T}" data-width="1920" data-height="1080">
{hosts}
      <div id="endcard" data-composition-id="endcard" data-composition-src="compositions/endcard.html" data-start="{END_START}" data-duration="{END_CARD}" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:40"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{END_START}" data-track-index="2" data-track-kind="captions" data-width="1920" data-height="1080" style="z-index:50"></div>
{auds}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
json.dump(dict(T=T, shots=shots, audios=audios), open('timing.json', 'w'), indent=1, ensure_ascii=False)
print('built', len(shots), 'shots; T =', T); [print(s['cid'], s['start'], s['len'], s['rate']) for s in shots]
