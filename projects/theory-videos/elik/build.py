"""Еліктеу сөздер видеосының сахналарын жасайды: python3 build.py
Дауыс: Gemini TTS (Kore), assets/vo.mp3 — нұсқаулық оқылған алғашқы 5,45 с кесілген.
Уақыттар диктордың үзілістерінен алынған (ffmpeg silencedetect + сегмент сәйкестендіру)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(HERE, "compositions"), exist_ok=True)

HEAD = """
  @font-face{font-family:"Geologica";src:url('assets/fonts/Geologica_wght-800.ttf');font-weight:800}
  @font-face{font-family:"Golos Text";src:url('assets/fonts/Golos_Text_wght-500.ttf');font-weight:500}
  @font-face{font-family:"Golos Text";src:url('assets/fonts/Golos_Text_wght-700.ttf');font-weight:700}
  @font-face{font-family:"Caveat";src:url('assets/fonts/Caveat_wght-700.ttf');font-weight:700}
  #root{position:absolute;inset:0;font-family:"Golos Text";color:#18202e}
  .h{font-family:"Geologica";font-weight:800;letter-spacing:-.02em;line-height:1.05}
  .hand{font-family:"Caveat";font-weight:700;color:#d92d20}
  .ink{color:#1f3fbf}
  .muted{color:#5b6579}
  .chip{position:absolute;padding:18px 40px;border:4px solid #18202e;border-radius:6px;background:#fff;
        font-family:"Geologica";font-weight:800;font-size:84px;line-height:1;white-space:nowrap}
  .chip.snd{border-color:#1f3fbf;color:#1f3fbf;box-shadow:10px 10px 0 #e6ecfb}
  .chip.see{border-color:#d92d20;color:#d92d20;box-shadow:10px 10px 0 #fde8e6}
  .hl{background:linear-gradient(transparent 55%,#ffe14d 55%);padding:0 6px}
"""

# Белгішелер (SVG)
EAR = """<svg viewBox="0 0 120 150" width="{w}" height="{h}"><path d="M30 60 C30 25 55 8 78 12 C102 16 112 40 104 62 C98 78 84 82 80 98 C76 116 64 134 46 130 C34 127 30 116 32 108"
 fill="none" stroke="#1f3fbf" stroke-width="9" stroke-linecap="round"/><path d="M54 62 C54 44 70 36 82 44 C90 50 88 62 80 68"
 fill="none" stroke="#1f3fbf" stroke-width="8" stroke-linecap="round"/></svg>"""
WAVES = """<svg viewBox="0 0 120 150" width="{w}" height="{h}"><g fill="none" stroke="#1f3fbf" stroke-width="8" stroke-linecap="round">
<path class="wv1" d="M20 55 Q38 75 20 95"/><path class="wv2" d="M48 38 Q78 75 48 112"/><path class="wv3" d="M78 20 Q118 75 78 130"/></g></svg>"""
EYE = """<svg viewBox="0 0 200 120" width="{w}" height="{h}"><path d="M10 60 Q100 -20 190 60 Q100 140 10 60 Z" fill="#fff" stroke="#d92d20" stroke-width="9" stroke-linejoin="round"/>
<circle class="pupil" cx="100" cy="60" r="26" fill="#d92d20"/><circle cx="110" cy="50" r="8" fill="#fff"/></svg>"""

SCENES = []
def scene(sid, start, dur, html, css, js):
    SCENES.append((sid, start, dur))
    doc = f"""<template>
<style>{HEAD}{css}</style>
<div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
{html}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
window.__timelines["{sid}"] = tl;
</script>
</template>
"""
    open(os.path.join(HERE, "compositions", sid + ".html"), "w", encoding="utf-8").write(doc)

# 1. «Тарс», «жалт», «маң-маң» — бір топ емес — 0 … 9.48
scene("s1", 0, 9.48, """
<div id="s1-a" class="chip" style="left:260px;top:330px">тарс</div>
<div id="s1-b" class="chip" style="left:760px;top:330px">жалт</div>
<div id="s1-c" class="chip" style="left:1250px;top:330px">маң-маң</div>
<div id="s1-br" style="position:absolute;left:260px;top:520px;width:1430px;height:40px;border:4px solid #18202e;border-top:none;border-radius:0 0 14px 14px;transform-origin:center top"></div>
<div id="s1-lab" class="h" style="position:absolute;left:0;right:0;top:600px;text-align:center;font-size:72px">еліктеу сөздер</div>
<div id="s1-div" style="position:absolute;left:630px;top:250px;width:6px;height:300px;background:#d92d20;border-radius:3px;transform-origin:center top;rotate:4deg"></div>
<div id="s1-q" class="hand" style="position:absolute;left:0;right:0;top:760px;text-align:center;font-size:96px">бірақ бір топқа жатпайды!</div>
""", "", """
tl.fromTo("#s1-a",{opacity:1,scale:1.12},{opacity:1,scale:1,duration:.4,ease:"back.out(2)"},0.2);
tl.fromTo("#s1-b",{opacity:0,scale:1.4},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},1.8);
tl.fromTo("#s1-c",{opacity:0,scale:1.4},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},3.05);
tl.fromTo("#s1-br",{scaleY:0,opacity:0},{scaleY:1,opacity:1,duration:.4,ease:"power2.out"},4.6);
tl.fromTo("#s1-lab",{opacity:0,y:16},{opacity:1,y:0,duration:.4,ease:"power3.out"},4.8);
tl.to("#s1-br",{opacity:0,duration:.3},6.7);
tl.to("#s1-lab",{opacity:.25,duration:.3},6.7);
tl.to("#s1-a",{x:-60,rotation:-3,borderColor:"#1f3fbf",color:"#1f3fbf",duration:.5,ease:"power2.out"},6.9);
tl.to(["#s1-b","#s1-c"],{x:60,rotation:2,borderColor:"#d92d20",color:"#d92d20",duration:.5,ease:"power2.out"},6.9);
tl.fromTo("#s1-div",{scaleY:0},{scaleY:1,duration:.4,ease:"power2.out"},7.1);
tl.fromTo("#s1-q",{opacity:0,rotation:-3,scale:1.2},{opacity:1,rotation:-2,scale:1,duration:.35,ease:"back.out(2)"},7.4);
""")

# 2. Еліктеуіш: құлаққа естілетін дыбыс — 9.48 … 18.17
scene("s2", 9.48, 8.69, f"""
<div id="s2-icon" style="position:absolute;left:190px;top:150px;display:flex;gap:10px">{EAR.format(w=150,h=188)}{WAVES.format(w=150,h=188)}</div>
<div id="s2-k" class="muted" style="position:absolute;left:560px;top:170px;font-size:46px;font-weight:700">Құлаққа естілетін дыбысқа еліктесе</div>
<div id="s2-t" class="h ink" style="position:absolute;left:560px;top:240px;font-size:112px">еліктеуіш сөз</div>
<div id="s2-ul" style="position:absolute;left:560px;top:372px;width:760px;height:8px;background:#d92d20;border-radius:4px;transform-origin:left;rotate:-1deg"></div>
<div id="s2-w1" class="chip snd" style="left:220px;top:560px">тарс</div>
<div id="s2-w2" class="chip snd" style="left:580px;top:560px">сарт-сұрт</div>
<div id="s2-w3" class="chip snd" style="left:1090px;top:560px">салдыр-гүлдір</div>
<div id="s2-n" class="hand" style="position:absolute;left:230px;top:800px;font-size:70px">дыбысы бар — естиміз</div>
""", "", """
tl.fromTo("#s2-icon",{opacity:0,x:-30},{opacity:1,x:0,duration:.45,ease:"power3.out"},0.2);
tl.fromTo("#s2-k",{opacity:0},{opacity:1,duration:.4},0.4);
tl.fromTo([".wv1",".wv2",".wv3"],{opacity:0},{opacity:1,duration:.2,stagger:.2,repeat:4,yoyo:true},0.6);
tl.fromTo("#s2-t",{opacity:0,y:24},{opacity:1,y:0,duration:.5,ease:"power3.out"},3.3);
tl.fromTo("#s2-ul",{scaleX:0},{scaleX:1,duration:.5,ease:"power2.out"},4.0);
tl.fromTo("#s2-w1",{opacity:0,y:30,scale:.8},{opacity:1,y:0,scale:1,duration:.3,ease:"back.out(2.2)"},5.25);
tl.fromTo("#s2-w2",{opacity:0,y:30,scale:.8},{opacity:1,y:0,scale:1,duration:.3,ease:"back.out(2.2)"},6.25);
tl.fromTo("#s2-w3",{opacity:0,y:30,scale:.8},{opacity:1,y:0,scale:1,duration:.3,ease:"back.out(2.2)"},7.45);
tl.fromTo("#s2-n",{opacity:0,rotation:-3},{opacity:1,rotation:-2,duration:.3},6.9);
""")

# 3. Бейнелеуіш: көзге көрінетін қимыл — 18.17 … 26.08
scene("s3", 18.17, 7.91, f"""
<div id="s3-icon" style="position:absolute;left:190px;top:190px">{EYE.format(w=300,h=180)}</div>
<div id="s3-k" class="muted" style="position:absolute;left:560px;top:170px;font-size:46px;font-weight:700">Көзге көрінетін қимылды суреттесе</div>
<div id="s3-t" class="h" style="position:absolute;left:560px;top:240px;font-size:112px;color:#d92d20">бейнелеуіш сөз</div>
<div id="s3-ul" style="position:absolute;left:560px;top:372px;width:820px;height:8px;background:#1f3fbf;border-radius:4px;transform-origin:left;rotate:-1deg"></div>
<div id="s3-w1" class="chip see" style="left:220px;top:560px">жалт</div>
<div id="s3-w2" class="chip see" style="left:620px;top:560px">маң-маң</div>
<div id="s3-w3" class="chip see" style="left:1110px;top:560px">кілт</div>
<div id="s3-n" class="hand" style="position:absolute;left:230px;top:800px;font-size:70px;color:#1f3fbf">дыбысы жоқ — көреміз</div>
""", "", """
tl.fromTo("#s3-icon",{opacity:0,scaleY:.1},{opacity:1,scaleY:1,duration:.4,ease:"power2.out"},0.2);
tl.fromTo("#s3-k",{opacity:0},{opacity:1,duration:.4},0.4);
tl.fromTo(".pupil",{x:0},{x:-30,duration:.5,ease:"power1.inOut",yoyo:true,repeat:3},0.9);
tl.fromTo("#s3-t",{opacity:0,y:24},{opacity:1,y:0,duration:.5,ease:"power3.out"},3.0);
tl.fromTo("#s3-ul",{scaleX:0},{scaleX:1,duration:.5,ease:"power2.out"},3.6);
tl.fromTo("#s3-w1",{opacity:0,x:-80},{opacity:1,x:0,duration:.18,ease:"power4.out"},5.0);
tl.fromTo("#s3-w2",{opacity:0,x:-40},{opacity:1,x:0,duration:.7,ease:"none"},6.0);
tl.fromTo("#s3-w3",{opacity:0,scale:1.3},{opacity:1,scale:1,duration:.12,ease:"power4.out"},7.25);
tl.fromTo("#s3-n",{opacity:0,rotation:-3},{opacity:1,rotation:-2,duration:.3},6.4);
""")

# 4. Құрамына қарай үш түрі — 26.08 … 37.43
scene("s4", 26.08, 11.35, """
<div id="s4-t" class="h" style="position:absolute;left:180px;top:130px;font-size:86px">Құрамына қарай — <span class="ink">3 түрі</span></div>
<div id="s4-c1" class="col" style="left:180px"><b>негізгі</b><div id="s4-e1" class="ex">тарс</div><span>бір түбір</span></div>
<div id="s4-c2" class="col" style="left:740px"><b>туынды</b><div id="s4-e2" class="ex">жалт<em>аң</em></div><span>түбір + жұрнақ</span></div>
<div id="s4-c3" class="col" style="left:1300px"><b>күрделі</b><div id="s4-e3" class="ex">тарс-тұрс</div><span>қосарланған</span></div>
""", """
  .col{position:absolute;top:330px;width:460px;height:520px;border:4px solid #18202e;border-radius:6px;background:#fff;padding:40px 36px}
  .col b{display:block;font-family:"Geologica";font-weight:800;font-size:64px}
  .col .ex{margin-top:80px;font-family:"Geologica";font-weight:800;font-size:80px;color:#1f3fbf;white-space:nowrap}
  .col .ex em{font-style:normal;color:#d92d20;background:linear-gradient(transparent 60%,#ffe14d 60%)}
  .col span{position:absolute;left:36px;bottom:40px;font-size:36px;color:#5b6579;font-weight:700}
""", """
tl.fromTo("#s4-t",{opacity:0,y:20},{opacity:1,y:0,duration:.45,ease:"power3.out"},0.25);
tl.fromTo("#s4-c1",{opacity:0,y:40},{opacity:1,y:0,duration:.45,ease:"power3.out"},2.9);
tl.fromTo("#s4-e1",{opacity:0,scale:1.4},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},4.0);
tl.fromTo("#s4-c2",{opacity:0,y:40},{opacity:1,y:0,duration:.45,ease:"power3.out"},5.2);
tl.fromTo("#s4-e2",{opacity:0,scale:1.4},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},6.6);
tl.fromTo("#s4-c3",{opacity:0,y:40},{opacity:1,y:0,duration:.45,ease:"power3.out"},8.55);
tl.fromTo("#s4-e3",{opacity:0,scale:1.4},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},9.6);
""")

# 5. «ет» көмекші етістігімен — 37.43 … 45.40
scene("s5", 37.43, 7.97, """
<div id="s5-t" class="h" style="position:absolute;left:180px;top:150px;font-size:76px">Көбіне <span class="ink">«ет»</span> көмекші етістігімен тіркеседі</div>
<div id="s5-f" style="position:absolute;left:180px;top:330px;display:flex;align-items:center;gap:36px">
  <div class="box">еліктеу сөз</div><div class="op">+</div><div class="box ink" style="border-color:#1f3fbf">ет</div>
</div>
<div id="s5-e1" class="h" style="position:absolute;left:180px;top:600px;font-size:100px"><span class="ink">қарқ</span> <span class="hl">етті</span></div>
<div id="s5-e2" class="h" style="position:absolute;left:900px;top:600px;font-size:100px"><span style="color:#d92d20">дір-дір</span> <span class="hl">етеді</span></div>
""", """
  .box{padding:22px 44px;border:4px solid #18202e;border-radius:6px;background:#fff;font-family:"Geologica";font-weight:800;font-size:64px}
  .op{font-family:"Geologica";font-weight:800;font-size:80px}
""", """
tl.fromTo("#s5-t",{opacity:0,y:20},{opacity:1,y:0,duration:.45,ease:"power3.out"},0.25);
tl.fromTo("#s5-f",{opacity:0,x:-30},{opacity:1,x:0,duration:.5,ease:"power3.out"},2.4);
tl.fromTo("#s5-e1",{opacity:0,y:30},{opacity:1,y:0,duration:.4,ease:"back.out(2)"},5.05);
tl.fromTo("#s5-e2",{opacity:0,y:30},{opacity:1,y:0,duration:.4,ease:"back.out(2)"},6.55);
""")

# 6. Енді тексерейік — 45.40 … 59.07
scene("s6", 45.40, 13.67, f"""
<div id="s6-t" class="hand" style="position:absolute;left:180px;top:110px;font-size:96px">Енді тексерейік!</div>
<div id="s6-s" class="h" style="position:absolute;left:180px;top:300px;font-size:76px;line-height:1.35;width:1560px">
  <span id="s6-p1">«Қарға <span id="s6-k" class="wd">қарқ</span> етті,</span>
  <span id="s6-p2">ірімшік аузынан <span id="s6-z" class="wd">салп</span> етті».</span>
</div>
<div id="s6-a1" class="ans" style="left:180px;top:600px;border-color:#1f3fbf">
  <div class="ic">{EAR.format(w=90,h=112)}</div><div><b>қарқ</b> — естіледі<br><span class="ink">еліктеуіш</span></div></div>
<div id="s6-a2" class="ans" style="left:980px;top:600px;border-color:#d92d20">
  <div class="ic">{EYE.format(w=130,h=78)}</div><div><b>салп</b> — көрінеді<br><span style="color:#d92d20">бейнелеуіш</span></div></div>
""", """
  .wd{position:relative;padding:0 8px;border-radius:6px}
  .ans{position:absolute;width:760px;height:260px;border:4px solid;border-radius:6px;background:#fff;display:flex;align-items:center;gap:34px;padding:0 40px;font-size:50px;font-weight:700;line-height:1.35}
  .ans b{font-family:"Geologica";font-weight:800}
  .ans .ic{flex:none;width:130px;display:flex;justify-content:center}
  .ans span{display:inline-block;font-family:"Geologica";font-weight:800;font-size:64px}
""", """
tl.fromTo("#s6-t",{opacity:0,rotation:-4,scale:1.2},{opacity:1,rotation:-2,scale:1,duration:.35,ease:"back.out(2)"},0.25);
tl.fromTo("#s6-p1",{opacity:0},{opacity:1,duration:.4},2.1);
tl.fromTo("#s6-p2",{opacity:0},{opacity:1,duration:.4},4.05);
tl.to("#s6-k",{backgroundColor:"#e6ecfb",color:"#1f3fbf",duration:.25},6.65);
tl.fromTo("#s6-a1",{opacity:0,y:30},{opacity:1,y:0,duration:.4,ease:"power3.out"},6.75);
tl.fromTo("#s6-a1 span",{scale:1},{scale:1.15,duration:.2,yoyo:true,repeat:1,transformOrigin:"left center"},8.65);
tl.to("#s6-z",{backgroundColor:"#fde8e6",color:"#d92d20",duration:.25},10.35);
tl.fromTo("#s6-a2",{opacity:0,y:30},{opacity:1,y:0,duration:.4,ease:"power3.out"},10.45);
""")

# 7. Есте сақта — 59.07 … 66.53
scene("s7", 59.07, 7.46, f"""
<div id="s7-t" class="h" style="position:absolute;left:180px;top:150px;font-size:96px">Есте сақта</div>
<div id="s7-ul" style="position:absolute;left:180px;top:268px;width:560px;height:8px;background:#d92d20;border-radius:4px;transform-origin:left;rotate:-1deg"></div>
<div id="s7-r1" class="rw" style="top:380px"><div class="ic">{EAR.format(w=96,h=120)}</div><b>естілсе</b><i>→</i><span class="ink">еліктеуіш</span></div>
<div id="s7-r2" class="rw" style="top:640px"><div class="ic">{EYE.format(w=140,h=84)}</div><b>көрінсе</b><i>→</i><span style="color:#d92d20">бейнелеуіш</span></div>
""", """
  .rw{position:absolute;left:180px;right:180px;height:200px;border-bottom:3px solid #d6deeb;display:flex;align-items:center;gap:44px}
  .rw .ic{width:150px;display:flex;justify-content:center;flex:none}
  .rw b{font-family:"Geologica";font-weight:800;font-size:96px;width:440px}
  .rw i{font-style:normal;font-family:"Geologica";font-weight:800;font-size:96px;color:#5b6579}
  .rw span{font-family:"Geologica";font-weight:800;font-size:110px}
""", """
tl.fromTo("#s7-t",{opacity:0,y:20},{opacity:1,y:0,duration:.45,ease:"power3.out"},0.25);
tl.fromTo("#s7-ul",{scaleX:0},{scaleX:1,duration:.5,ease:"power2.out"},0.6);
tl.fromTo("#s7-r1",{opacity:0,x:-40},{opacity:1,x:0,duration:.45,ease:"power3.out"},1.5);
tl.fromTo("#s7-r1 span",{opacity:0,scale:1.3},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},2.6);
tl.fromTo("#s7-r2",{opacity:0,x:-40},{opacity:1,x:0,duration:.45,ease:"power3.out"},3.95);
tl.fromTo("#s7-r2 span",{opacity:0,scale:1.3},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},4.9);
""")

TOTAL = 66.5
hosts = "\n".join(
    f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" data-duration="{du}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>'
    for sid, st, du in SCENES)
index = f"""<!doctype html>
<html lang="kk">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #ffffff; }}
      #paper {{ position: absolute; inset: 0; background-color: #ffffff;
        background-image: linear-gradient(#e4ebf6 2px, transparent 2px), linear-gradient(90deg, #e4ebf6 2px, transparent 2px);
        background-size: 60px 60px; }}
      #margin {{ position: absolute; top: 0; bottom: 0; left: 120px; width: 3px; background: #f1b3ad; }}
    </style>
  </head>
  <body>
    <div id="main" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1920" data-height="1080">
      <div id="paper"></div>
      <div id="margin"></div>
{hosts}
      <audio id="vo" class="clip" src="assets/vo.mp3" data-start="0" data-track-index="2" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(index)
print("ok", len(SCENES), "scenes")
