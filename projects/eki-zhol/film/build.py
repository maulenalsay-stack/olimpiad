#!/usr/bin/env python3
"""«Екі жол» мультфильмінің HyperFrames монтажын жасайды.
Кірісі: ../frames/fNN.png (кадр суреттері), assets/clips/cNN.mp4 (Kling клиптері),
../vo/vNN.mp3 (диктор), assets/music.mp3. Шығысы: index.html + compositions/*.html.
Өзгерту үшін SHOTS кестесін түзетіп, `python3 build.py` іске қосыңыз."""
import json, os, re, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
FONTS = open('fonts.css').read()

def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

# № : (сценарийдегі ұзақтық, белгі, белгі түсі, Ken Burns бағыты)
SHOTS = {
 1: (6, None, None, 'in'),   2: (6, None, None, 'left'),
 3: (6, 'МАҚТАНШАҚ', 'black', None), 4: (6, 'ТАЛАП', 'teal', 'in'),
 5: (7, 'ЕРІНШЕК', 'black', None),   6: (7, 'ЕҢБЕК', 'teal', None),
 7: (6, 'ТЕРЕҢ ОЙ', 'teal', 'in'),   8: (6, 'БЕКЕР МАЛ ШАШПАҚ', 'black', 'right'),
 9: (6, 'ӨСЕК', 'black', 'in'),      10: (6, None, None, 'out'),
 11: (6, 'ӨТІРІК', 'black', 'left'), 12: (5, None, None, 'in'),
 13: (6, None, None, None),          14: (6, None, None, 'in'),
 15: (7, 'ҚАНАҒАТ', 'teal', None),   16: (6, None, None, 'in'),
 17: (7, 'РАХЫМ', 'teal', None),     18: (6, None, None, 'in'),
 19: (7, None, None, None),          20: (6, None, None, 'right'),
 21: (7, None, None, 'in'),          22: (7, None, None, None),
}
NARR = [l.split('|')[1].strip() for l in open('narration.txt', encoding='utf8').read().strip().split('\n')]
LEAD, TAIL, X = 0.45, 1.0, 0.4      # диктор кідірісі, соңғы үзіліс, ауысу

os.makedirs('assets/frames', exist_ok=True); os.makedirs('assets/vo', exist_ok=True); os.makedirs('compositions', exist_ok=True)
shots, t = [], 0.0
for n in range(1, 23):
    sd, lab, col, kb = SHOTS[n]
    vo = f'assets/vo/v{n:02d}.mp3'; shutil.copy(f'../vo/v{n:02d}.mp3', vo)
    fr = f'assets/frames/f{n:02d}.png'; shutil.copy(f'../frames/f{n:02d}.png', fr)
    vd = dur(vo)
    L = round(max(sd, LEAD + vd + TAIL), 2)
    clip = f'assets/clips/c{n:02d}.mp4'
    cd = dur(clip) if os.path.exists(clip) else None
    shots.append(dict(n=n, start=round(t, 2), len=L, vo=vo, vd=round(vd, 2), frame=fr, clip=clip if cd else None,
                      cd=cd, label=lab, col=col, kb=kb or 'in', text=NARR[n - 1]))
    t += L - X
T = round(t + X + 0.6, 2)   # соңғы кадр сәл ұзағырақ тұрады

KB = {'in': ('1', '1.12', '0', '0'), 'out': ('1.12', '1', '0', '0'),
      'left': ('1.08', '1.08', '40', '-40'), 'right': ('1.08', '1.08', '-40', '40')}

def shot_html(s):
    n = s['n']; cid = f's{n:02d}'
    L = s['len'] + (0.6 if n == 22 else 0)
    if s['clip']:
        rate = min(1.0, round(s['cd'] / L, 3))
        media = (f'<video id="{cid}-v" class="clip" src="{s["clip"]}" muted playsinline data-start="0" '
                 f'data-duration="{L}" data-playback-rate="{rate}" data-track-index="0" '
                 f'style="position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover"></video>')
        mv = ''
    else:
        s0, s1, x0, x1 = KB[s['kb']]
        media = f'<div id="{cid}-kb" class="kb"><img id="{cid}-img" src="{s["frame"]}"></div>'
        mv = (f"tl.fromTo('#{cid}-kb', {{scale:{s0}, x:{x0}}}, {{scale:{s1}, x:{x1}, duration:{L}, ease:'none'}}, 0);")
    lab = ''; lab_js = ''
    if s['label']:
        lab = f'<div id="{cid}-lab" class="lab {s["col"]}">{s["label"]}</div>'
        lab_js = (f"tl.fromTo('#{cid}-lab', {{opacity:0, scale:1.5, rotation:0}}, {{opacity:1, scale:1, rotation:-4, duration:.25, ease:'power4.out'}}, {LEAD + 0.9});")
    extra = ''; extra_js = ''
    if n == 1:
        extra = ('<div id="s01-t" class="title"><div class="t1">ЕКІ ЖОЛ</div>'
                 '<div class="t2">Абайдың «Ғылым таппай мақтанба» өлеңі бойынша</div></div>')
        extra_js = ("tl.fromTo('#s01-t', {opacity:0, y:30}, {opacity:1, y:0, duration:.7, ease:'expo.out'}, 0.3);"
                    f"tl.to('#s01-t', {{opacity:0, duration:.4, ease:'power3.in'}}, {L - 1.2});")
    if n == 21:
        lines = ['Ғылым таппай мақтанба,', 'Орын таппай баптанба…', 'Бес нәрседен қашық бол,', 'Бес нәрсеге асық бол.']
        extra = '<div id="s21-p" class="chalk">' + ''.join(f'<div id="s21-l{i}">{l}</div>' for i, l in enumerate(lines)) + '</div>'
        extra_js = ''.join(f"tl.fromTo('#s21-l{i}', {{opacity:0, filter:'blur(6px)'}}, {{opacity:.92, filter:'blur(0px)', duration:.5, ease:'power2.out'}}, {LEAD + i * 1.25});" for i in range(4))
    if n == 22:
        extra = ('<div id="s22-q" class="title end"><div class="t1">Ал сен қай жолды таңдайсың?</div>'
                 '<div class="t2">«Екі жол» · Абай Құнанбайұлы, «Ғылым таппай мақтанба»</div></div>')
        extra_js = "tl.fromTo('#s22-q', {opacity:0, y:30}, {opacity:1, y:0, duration:.8, ease:'expo.out'}, 2.2);"
    fade = '' if n == 1 else f"tl.fromTo('#root', {{opacity:0}}, {{opacity:1, duration:{X}, ease:'power1.inOut'}}, 0);"
    return f"""<template>
  <style>{FONTS}
#root{{position:absolute;inset:0;overflow:hidden;background:#000;font-family:'Montserrat',sans-serif}}
.kb{{position:absolute;inset:0;transform-origin:50% 50%}}
.kb img{{width:1920px;height:1080px;object-fit:cover;display:block}}
.lab{{position:absolute;left:96px;top:86px;padding:22px 40px;border-radius:18px;font-weight:900;font-size:56px;letter-spacing:.04em;color:#F6EBD3;box-shadow:0 8px 0 rgba(0,0,0,.3)}}
.lab::after{{content:'';position:absolute;inset:9px;border:3px dashed #E8B04A;border-radius:12px}}
.lab.black{{background:#221C1B}} .lab.teal{{background:#1F7F78}}
.title{{position:absolute;left:0;right:0;top:330px;text-align:center;color:#fff;text-shadow:0 4px 24px rgba(0,0,0,.55)}}
.title .t1{{font-weight:900;font-size:140px;letter-spacing:.06em}}
.title .t2{{font-weight:600;font-size:40px;margin-top:10px}}
.title.end{{top:120px}} .title.end .t1{{font-size:84px;letter-spacing:0}}
.chalk{{position:absolute;left:330px;top:250px;font-family:'Lora',serif;font-style:italic;font-weight:500;font-size:70px;line-height:1.45;color:#F4F1E6;text-shadow:0 0 2px rgba(255,255,255,.4)}}
</style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080">
    {media}
    {lab}
    {extra}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {fade}
    {mv}
    {lab_js}
    {extra_js}
    tl.set({{}}, {{}}, {L});
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""

for s in shots:
    open(f'compositions/s{s["n"]:02d}.html', 'w').write(shot_html(s))

# субтитрлер: сөйлем/үтір бойынша бөліп, таңба санына қарай уақыт
def chunks(t):
    out = []
    for p in re.split(r'(?<=[.?!»])\s+', t):
        if len(p) > 58:
            cur = ''
            for q in re.split(r'(?<=[,:])\s+', p):
                if cur and len(cur) + len(q) > 58: out.append(cur); cur = q
                else: cur = (cur + ' ' + q).strip()
            if cur: out.append(cur)
        elif p: out.append(p)
    return out
subs = []
for s in shots:
    cs = chunks(s['text']); tot = sum(len(c) for c in cs); t0 = s['start'] + LEAD
    for c in cs:
        d = s['vd'] * len(c) / tot; subs.append((round(t0, 2), round(d + 0.15, 2), c)); t0 += d
cap = f"""<template>
  <style>{FONTS}
#root{{position:absolute;inset:0}}
.cap{{position:absolute;left:50%;bottom:58px;transform:translateX(-50%);white-space:nowrap;background:rgba(20,12,10,.74);color:#F6EBD3;padding:12px 28px;border-radius:10px;font-family:'Montserrat',sans-serif;font-weight:600;font-size:36px}}
</style>
  <div id="root" data-composition-id="captions" data-width="1920" data-height="1080" data-layout-allow-caption-zone>
{chr(10).join(f'    <div class="clip cap" id="cap{i}" data-start="{a}" data-duration="{d}" data-track-index="0">{c}</div>' for i, (a, d, c) in enumerate(subs))}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.set({{}}, {{}}, {T});
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
open('compositions/captions.html', 'w').write(cap)

hosts = '\n'.join(
    f'      <div id="s{s["n"]:02d}" data-composition-id="s{s["n"]:02d}" data-composition-src="compositions/s{s["n"]:02d}.html" '
    f'data-start="{s["start"]}" data-duration="{s["len"] + (0.6 if s["n"] == 22 else 0)}" data-track-index="{s["n"] % 2}" '
    f'data-track-kind="graphics" data-width="1920" data-height="1080" style="z-index:{s["n"]}"></div>' for s in shots)
vos = '\n'.join(
    f'      <audio id="vo{s["n"]:02d}" src="{s["vo"]}" data-start="{round(s["start"] + LEAD, 2)}" data-duration="{s["vd"]}" data-track-index="3" data-volume="1"></audio>'
    for s in shots)
music = (f'      <audio id="music" src="assets/music.mp3" data-start="0" data-duration="{T}" data-track-index="4" data-volume="1"></audio>'
         if os.path.exists('assets/music.mp3') else '')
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
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{T}" data-track-index="2" data-track-kind="captions" data-width="1920" data-height="1080" style="z-index:50"></div>
{vos}
{music}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
json.dump(dict(T=T, shots=[{k: v for k, v in s.items() if k != 'text'} for s in shots]), open('timing.json', 'w'), indent=1, ensure_ascii=False)
print('built', len(shots), 'shots; clips:', sum(1 for s in shots if s['clip']), '; T =', T)
