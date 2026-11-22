#!/usr/bin/env python3
"""«Жусан иісі» — кинетикалық типография (9:16). `python3 build.py` → index.html + compositions/*.html"""
import json, os, subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__)))
FONTS = open('fonts.css').read()
W, H = 1080, 1920
BG, INK, ACC, DIM = '#0B0C0E', '#F4F4F2', '#A9C7A0', '#6E7670'
VO = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', 'assets/vo.mp3']))
T = round(VO + 1.6, 2)

# сахна: (басы, соңы, html, js) — уақыт диктордың сөз уақытынан (Whisper)
S = []
def sc(a, b, html, js): S.append((a, b, html, js))

def glitch(id_, text, t, size, color=INK, y=0):
    """әріптері дірілдеп, бұлыңғырдан жиналатын сөз (детерминистік ығысулар)"""
    letters = ''.join(f'<span class="gl" id="{id_}-{i}">{c if c != " " else "&nbsp;"}</span>' for i, c in enumerate(text))
    js = ''.join(
        f"tl.fromTo('#{id_}-{i}', {{opacity:0, x:{((i*37)%23)-11}, y:{((i*53)%19)-9}, filter:'blur(10px)'}}, "
        f"{{opacity:1, x:0, y:0, filter:'blur(0px)', duration:.22, ease:'power3.out'}}, {t + i*0.025:.3f});"
        for i in range(len(text)))
    return f'<div class="big" id="{id_}" style="font-size:{size}px;color:{color};top:{y}px">{letters}</div>', js

def blurin(id_, t, d=.2):
    return f"tl.fromTo('#{id_}', {{opacity:0, filter:'blur(14px)', scale:1.06}}, {{opacity:1, filter:'blur(0px)', scale:1, duration:{d}, ease:'power3.out'}}, {t});"

def slam(id_, t):
    return f"tl.fromTo('#{id_}', {{opacity:0, scale:1.8}}, {{opacity:1, scale:1, duration:.22, ease:'power4.out'}}, {t});"

def out(sel, t):
    return f"tl.to('{sel}', {{opacity:0, filter:'blur(12px)', duration:.18, ease:'power3.in'}}, {t});"

# 1. Hook
g, gj = glitch('h1', 'ЖУСАННЫҢ', 0.25, 112, ACC, 0)
sc(0, 2.3, f'''<div class="sm c" id="h0" style="top:700px">Сен</div>{g.replace('top:0px','top:790px')}
<div class="sm c" id="h2" style="top:980px">иісін білесің бе?</div>''',
   blurin('h0', 0.0) + gj + blurin('h2', 0.95) + out('#root .c, #root .big', 2.1))
# 2. Автор + атау
sc(2.3, 5.1, '''<div class="kick c" id="a0" style="top:690px">САЙЫН МҰРАТБЕКОВ</div>
<div class="big c" id="a1" style="top:770px;font-size:126px">«ЖУСАН</div><div class="big c" id="a2" style="top:950px;font-size:126px;color:#A9C7A0">ИІСІ»</div>
<svg class="arc" id="a3" style="top:1200px" width="1080" height="200"><path id="a3p" pathLength="1" d="M100,150 C330,10 610,10 840,150"/></svg>''',
   blurin('a0', 0.05) + slam('a1', 1.4) + slam('a2', 1.75) +
   "tl.fromTo('#a3p', {strokeDasharray:1, strokeDashoffset:1}, {strokeDashoffset:0, duration:.9, ease:'power2.inOut'}, 1.6);" + out('#root .c, #root .arc', 2.6))
# 3. Соғыс жылдары / ауыл
g, gj = glitch('w1', 'СОҒЫС', 0.05, 168, INK, 0)
sc(5.1, 7.7, f'''{g.replace('top:0px','top:720px')}<div class="sm c" id="w2" style="top:930px">жылдары</div>
<div class="kick c" id="w3" style="top:1080px">ҚАЗАҚ АУЫЛЫ</div>''',
   gj + blurin('w2', 0.5) + blurin('w3', 1.45) + out('#root .big, #root .c', 2.4))
# 4. Әкелер / балалар
sc(7.7, 11.0, '''<div class="row" id="f1" style="top:700px"><b>ӘКЕЛЕР</b><i>— майданда</i></div>
<div class="row" id="f2" style="top:985px"><b style="color:#A9C7A0">БАЛАЛАР</b><i>— ауылда</i></div>
<div class="bar" id="f3" style="top:950px"></div>''',
   slam('f1', 0.05) + "tl.fromTo('#f3', {scaleX:0}, {scaleX:1, duration:.5, ease:'power2.inOut'}, 1.2);" + slam('f2', 1.8) + out('#root .row, #root .bar', 3.1))
# 5. Аштық. Суық. Күту.
sc(11.0, 13.9, '''<div class="big c" id="k1" style="top:620px;font-size:132px">АШТЫҚ.</div>
<div class="big c" id="k2" style="top:820px;font-size:132px">СУЫҚ.</div>
<div class="big c" id="k3" style="top:1020px;font-size:132px;color:#A9C7A0">КҮТУ.</div>''',
   slam('k1', 0.05) + slam('k2', 0.9) + slam('k3', 1.8) + out('#root .big', 2.75))
# 6. Үміт
g, gj = glitch('u2', 'ҮМІТ', 1.55, 220, ACC, 0)
sc(13.9, 16.5, f'''<div class="sm c" id="u1" style="top:700px">Бірақ жүректерінде —</div>{g.replace('top:0px','top:800px')}
<svg class="arc" id="u3" style="top:1130px" width="1080" height="120"><path id="u3p" pathLength="1" d="M220,60 L780,60"/></svg>''',
   blurin('u1', 0.05) + gj + "tl.fromTo('#u3p', {strokeDasharray:1, strokeDashoffset:1}, {strokeDashoffset:0, duration:.6, ease:'power2.out'}, 1.9);" + out('#root .c, #root .big, #root .arc', 2.35))
# 7. Жусан иісі — туған жердің иісі (жусан бұтағы сызылады)
sc(16.5, 19.6, '''<svg id="j0" class="sprig" width="1080" height="560" viewBox="60 0 1080 560">
<path pathLength="1" d="M540,540 C536,420 548,300 540,60"/>
<path pathLength="1" d="M540,430 C480,400 440,360 410,300"/><path pathLength="1" d="M540,380 C600,350 640,300 668,240"/>
<path pathLength="1" d="M540,300 C490,270 462,230 446,170"/><path pathLength="1" d="M540,240 C590,215 612,180 626,128"/>
<path pathLength="1" d="M540,170 C510,140 500,115 494,80"/></svg>
<div class="sm c" id="j1" style="top:1010px">Жусан иісі —</div>
<div class="big c" id="j2" style="top:1100px;font-size:92px;color:#A9C7A0">ТУҒАН ЖЕРДІҢ</div><div class="big c" id="j3" style="top:1240px;font-size:120px">ИІСІ</div>''',
   "tl.fromTo('#j0 path', {strokeDasharray:1, strokeDashoffset:1}, {strokeDashoffset:0, duration:1.1, ease:'power2.inOut', stagger:.12}, 0);" +
   blurin('j1', 0.6) + slam('j2', 1.9) + slam('j3', 2.25) + out('#root .c, #root .big, #root .sprig', 2.9))
# 8. Сағындыратын шығарма
sc(19.6, 23.8, '''<div class="list" id="l0" style="top:600px"><div id="l1">балалық шақты,</div><div id="l2">ауылды,</div><div id="l3" class="acc">адамдықты</div></div>
<div class="big c" id="l4" style="top:1150px;font-size:84px">САҒЫНДЫРАТЫН</div><div class="sm c" id="l5" style="top:1280px">шығарма</div>''',
   blurin('l1', 0.0) + blurin('l2', 1.6) + blurin('l3', 2.6) + slam('l4', 3.15) + blurin('l5', 3.6) + out('#root .list, #root .c', 4.05))
# 9. Оқып көр + CTA
sc(23.8, T, '''<div class="big c" id="o1" style="top:720px;font-size:118px">ОҚЫП КӨР</div>
<div class="sm c" id="o2" style="top:980px;color:#6E7670">комментарийге</div>
<div class="pill" id="o3" style="top:1070px">ЖУСАН <span>сөзін жаз</span></div>''',
   slam('o1', 0.05) + blurin('o2', 1.3) + "tl.fromTo('#o3', {opacity:0, y:30}, {opacity:1, y:0, duration:.45, ease:'expo.out'}, 1.6);")

CSS = f"""{FONTS}
#root{{position:absolute;inset:0;overflow:hidden;font-family:'Montserrat',sans-serif;color:{INK}}}
.c{{position:absolute;left:70px;right:190px;text-align:center}}
.big{{position:absolute;left:70px;right:190px;text-align:center;font-weight:900;letter-spacing:-.02em;line-height:1;text-shadow:0 0 28px rgba(255,255,255,.18)}}
.gl{{display:inline-block}}
.sm{{font-weight:500;font-size:54px;color:#C9CEC8}}
.kick{{font-weight:800;font-size:44px;letter-spacing:.32em;color:{ACC}}}
.row{{position:absolute;left:130px;right:190px}} .row b{{display:block;font-weight:900;font-size:120px;letter-spacing:-.02em}} .row i{{display:block;font-style:normal;font-weight:500;font-size:60px;color:#C9CEC8;margin-top:10px}}
.bar{{position:absolute;left:130px;width:760px;height:3px;background:{ACC};transform-origin:0 50%;box-shadow:0 0 18px {ACC}}}
.arc{{position:absolute;left:0}} .arc path,.sprig path{{fill:none;stroke:{ACC};stroke-width:4;stroke-linecap:round;filter:drop-shadow(0 0 8px {ACC})}}
.sprig{{position:absolute;left:0;top:430px}}
.list{{position:absolute;left:70px;right:190px;text-align:center;font-weight:700;font-size:72px;line-height:1.35}} .list .acc{{color:{ACC}}}
.pill{{position:absolute;left:445px;transform:translateX(-50%);padding:26px 56px;border:3px solid {ACC};border-radius:80px;font-weight:900;font-size:76px;letter-spacing:.06em;white-space:nowrap;box-shadow:0 0 30px rgba(169,199,160,.35)}}
.pill span{{font-weight:500;font-size:52px;letter-spacing:0;color:#C9CEC8}}
"""
os.makedirs('compositions', exist_ok=True)
for i, (a, b, html, js) in enumerate(S):
    cid = f'z{i+1:02d}'
    open(f'compositions/{cid}.html', 'w').write(f"""<template>
  <style>{CSS}</style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
    {html}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {js}
    tl.set({{}}, {{}}, {round(b-a,2)});
    window.__timelines["{cid}"] = tl;
  </script>
</template>
""")
hosts = '\n'.join(f'      <div id="z{i+1:02d}" data-composition-id="z{i+1:02d}" data-composition-src="compositions/z{i+1:02d}.html" data-start="{a}" data-duration="{round(b-a,2)}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:5"></div>' for i, (a, b, h, j) in enumerate(S))
open('index.html', 'w').write(f"""<!doctype html>
<html lang="kk">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      {FONTS}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ margin:0; width:{W}px; height:{H}px; overflow:hidden; background:{BG}; }}
      #root {{ position:relative; width:100%; height:100%; font-family:'Montserrat',sans-serif; }}
      #bg {{ position:absolute; inset:0; background:radial-gradient(ellipse at 50% 45%, #15181A 0%, {BG} 70%); }}
      #hud {{ position:absolute; inset:0; color:{DIM}; font-size:30px; font-weight:600; letter-spacing:.08em; }}
      #hud .tl {{ position:absolute; left:130px; top:330px; }} #hud .tr {{ position:absolute; right:190px; top:330px; font-variant-numeric:tabular-nums; color:#C9CEC8; }}
      #hud .bl {{ position:absolute; left:130px; bottom:420px; }} #hud .br {{ position:absolute; right:190px; bottom:420px; text-align:right; }}
      #hud .ln {{ position:absolute; left:130px; right:190px; top:385px; height:1px; background:#22262A; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{T}" data-width="{W}" data-height="{H}">
      <div id="bg"></div>
      <div id="hud" class="clip" data-start="0" data-duration="{T}" data-track-index="0" data-layout-allow-overlap>
        <div class="tl">С. МҰРАТБЕКОВ · ЖУСАН ИІСІ</div><div class="tr" id="tc">00:00.00</div><div class="ln"></div>
        <div class="bl">ТУҒАН ӨЛКЕ · КІТАП</div><div class="br">моушн · Claude</div>
      </div>
{hosts}
      <audio id="music" src="assets/music.mp3" data-start="0" data-duration="{T}" data-track-index="3" data-volume="1"></audio>
      <audio id="vo" src="assets/vo.mp3" data-start="0" data-duration="{round(VO,2)}" data-track-index="2" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      const clock = {{ t: 0 }}; const tc = document.getElementById('tc');
      tl.fromTo(clock, {{ t: 0 }}, {{ t: {T}, duration: {T}, ease: 'none', onUpdate() {{
        const s = clock.t; tc.textContent = '00:' + String(Math.floor(s)).padStart(2,'0') + '.' + String(Math.floor((s%1)*100)).padStart(2,'0'); }} }}, 0);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""")
print('built', len(S), 'scenes, T =', T)
