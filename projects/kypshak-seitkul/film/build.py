#!/usr/bin/env python3
"""«Қыпшақ Сейітқұл» — HyperFrames монтажы (Flow/Veo клиптері + диктор + музыка).
Кірісі: ../clips/NN.mp4 (10 клип), ../vo/vNN.mp3 (диктор), assets/music.mp3.
Шығысы: index.html + compositions/*.html. Іске қосу: python3 build.py, сосын render."""
import json, os, re, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
FONTS = open('fonts.css').read()
def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

NARR = [l.split('|', 1)[1].strip() for l in open('narration.txt', encoding='utf8').read().strip().split('\n')]
N = len(NARR)
LEAD, TAIL, X = 0.5, 0.9, 0.4          # диктор кідірісі, сөйлемнен кейінгі үзіліс, ауысу
MIN_L, CLIP_SKIP = 6.0, 0.3            # ең қысқа сахна; клип басынан өткізу (Veo басындағы қатып тұрған кадр)
END_CARD = 3.5                         # соңғы қара титр

os.makedirs('assets/clips', exist_ok=True); os.makedirs('assets/vo', exist_ok=True); os.makedirs('assets/amb', exist_ok=True)
os.makedirs('compositions', exist_ok=True)
shots, t = [], 0.0
for n in range(1, N + 1):
    src = f'../clips/{n:02d}.mp4'; clip = f'assets/clips/c{n:02d}.mp4'
    if not os.path.exists(clip) or os.path.getmtime(clip) < os.path.getmtime(src):
        # дыбыссыз көшірме (видео) + клиптің өз дыбысы бөлек (жел, тұяқ т.б.)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-an', '-c:v', 'copy', clip], check=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ac', '2', '-b:a', '128k', f'assets/amb/a{n:02d}.mp3'], check=True)
    vo = f'assets/vo/v{n:02d}.mp3'; shutil.copy(f'../vo/v{n:02d}.mp3', vo)
    vd, cd = dur(vo), dur(clip)
    L = round(min(max(MIN_L, LEAD + vd + TAIL), cd - CLIP_SKIP), 2)
    shots.append(dict(n=n, start=round(t, 2), len=L, vo=vo, vd=round(vd, 2), clip=clip, cd=cd, text=NARR[n - 1]))
    t += L - X
END_START = round(t + X, 2)
T = round(END_START + END_CARD, 2)

def shot_html(s):
    n = s['n']; cid = f's{n:02d}'; L = s['len']
    media = (f'<video id="{cid}-v" class="clip" src="{s["clip"]}" muted playsinline data-start="0" data-media-start="{CLIP_SKIP}" '
             f'data-duration="{L}" data-track-index="0" style="position:absolute;left:0;top:0;width:1920px;height:1080px;object-fit:cover"></video>')
    extra = extra_js = ''
    if n == 1:
        extra = ('<div id="s01-t" class="title"><div class="t0">Ыбырай Алтынсарин</div><div class="t1">Қыпшақ<br>Сейітқұл</div></div>')
        extra_js = ("tl.fromTo('#s01-t', {opacity:0, y:24}, {opacity:1, y:0, duration:1.0, ease:'expo.out'}, 0.2);"
                    f"tl.to('#s01-t', {{opacity:0, duration:.6, ease:'power2.in'}}, {L - 1.4});")
    if n == N:
        extra = '<div id="sN-q" class="moral">Ерінбей еңбек еткен — халық қатарына қосылады.</div>'
        extra_js = f"tl.fromTo('#sN-q', {{opacity:0, y:20}}, {{opacity:1, y:0, duration:.9, ease:'expo.out'}}, {max(1.0, LEAD + s['vd'] - 0.6)});"
    fade = '' if n == 1 else f"tl.fromTo('#root', {{opacity:0}}, {{opacity:1, duration:{X}, ease:'power1.inOut'}}, 0);"
    return f"""<template>
  <style>{FONTS}
#root{{position:absolute;inset:0;overflow:hidden;background:#000;font-family:'Montserrat',sans-serif}}
#root::after{{content:'';position:absolute;inset:0;background:radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,.45) 100%);pointer-events:none}}
.title{{position:absolute;right:90px;top:170px;text-align:right;color:#F7EEDC;text-shadow:0 4px 30px rgba(0,0,0,.7);z-index:2}}
.title .t0{{font-family:'Lora',serif;font-style:italic;font-weight:500;font-size:48px;letter-spacing:.02em}}
.title .t1{{font-weight:900;font-size:96px;line-height:1.02;letter-spacing:.04em;text-transform:uppercase;margin-top:8px}}
.moral{{position:absolute;left:120px;right:120px;top:140px;text-align:center;color:#F7EEDC;font-family:'Lora',serif;font-weight:700;font-size:64px;line-height:1.25;text-shadow:0 4px 30px rgba(0,0,0,.75);z-index:2}}
</style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080">
    {media}
    {extra}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {fade}
    tl.fromTo('#{cid}-v', {{scale:1}}, {{scale:1.03, duration:{L}, ease:'none'}}, 0);
    {extra_js}
    tl.set({{}}, {{}}, {L});
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""
for s in shots:
    open(f'compositions/s{s["n"]:02d}.html', 'w').write(shot_html(s))

open('compositions/endcard.html', 'w').write(f"""<template>
  <style>{FONTS}
#root{{position:absolute;inset:0;background:#0d0b09;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#EFE4CF;font-family:'Montserrat',sans-serif}}
.a{{font-family:'Lora',serif;font-style:italic;font-size:44px;opacity:.85}}
.b{{font-weight:900;font-size:96px;letter-spacing:.05em;text-transform:uppercase;margin-top:8px}}
.c{{font-size:30px;margin-top:28px;opacity:.6}}
</style>
  <div id="root" data-composition-id="endcard" data-width="1920" data-height="1080">
    <div id="e-a" class="a">Ыбырай Алтынсарин</div><div id="e-b" class="b">Қыпшақ Сейітқұл</div><div id="e-c" class="c">Тілеу Сейдалин сұлтанның әңгімесі бойынша · 1830-жылдар</div>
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

def chunks(t):
    out = []
    for p in re.split(r'(?<=[.?!»])\s+', t):
        if len(p) > 56:
            cur = ''
            for q in re.split(r'(?<=[,:])\s+', p):
                if cur and len(cur) + len(q) > 56: out.append(cur); cur = q
                else: cur = (cur + ' ' + q).strip()
            if cur: out.append(cur)
        elif p: out.append(p)
    res = []                                  # әлі ұзын жолды сөз бойынша екіге бөлу
    for c in out:
        if len(c) > 56:
            w = c.split(); best = min(range(1, len(w)), key=lambda i: abs(len(' '.join(w[:i])) - len(' '.join(w[i:]))))
            res += [' '.join(w[:best]), ' '.join(w[best:])]
        else: res.append(c)
    return res
subs = []
for s in shots:
    cs = chunks(s['text']); tot = sum(len(c) for c in cs); t0 = s['start'] + LEAD
    for c in cs:
        d = s['vd'] * len(c) / tot; subs.append((round(t0, 2), round(d + 0.15, 2), c)); t0 += d
open('compositions/captions.html', 'w').write(f"""<template>
  <style>{FONTS}
#root{{position:absolute;inset:0}}
.cap{{position:absolute;left:50%;bottom:60px;transform:translateX(-50%);white-space:nowrap;background:rgba(12,9,6,.68);color:#F6EBD3;padding:12px 28px;border-radius:10px;font-family:'Montserrat',sans-serif;font-weight:600;font-size:38px}}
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
""")

hosts = '\n'.join(
    f'      <div id="s{s["n"]:02d}" data-composition-id="s{s["n"]:02d}" data-composition-src="compositions/s{s["n"]:02d}.html" '
    f'data-start="{s["start"]}" data-duration="{s["len"]}" data-track-index="{s["n"] % 2}" data-track-kind="graphics" '
    f'data-width="1920" data-height="1080" style="z-index:{s["n"]}"></div>' for s in shots)
vos = '\n'.join(
    f'      <audio id="vo{s["n"]:02d}" src="{s["vo"]}" data-start="{round(s["start"] + LEAD, 2)}" data-duration="{s["vd"]}" data-track-index="3" data-volume="1"></audio>'
    for s in shots)
ambs = '\n'.join(
    f'      <audio id="amb{s["n"]:02d}" src="assets/amb/a{s["n"]:02d}.mp3" data-start="{s["start"]}" data-media-start="{CLIP_SKIP}" data-duration="{s["len"]}" data-track-index="{5 + s["n"] % 2}" data-volume="0.45"></audio>'
    for s in shots if os.path.exists(f'assets/amb/a{s["n"]:02d}.mp3'))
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
{vos}
{ambs}
      <audio id="music" src="assets/music.mp3" data-start="0" data-duration="{T}" data-track-index="4" data-volume="0.55"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
json.dump(dict(T=T, shots=[{k: v for k, v in s.items() if k != 'text'} for s in shots]), open('timing.json', 'w'), indent=1, ensure_ascii=False)
print('built', N, 'shots; T =', T)
