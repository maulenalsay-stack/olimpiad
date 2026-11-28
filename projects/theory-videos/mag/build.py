"""Мағжан видеосының сахналарын жасайды: python3 build.py
Уақыттар диктордың үзілістерінен алынған (ffmpeg silencedetect)."""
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
"""

# (id, start, duration, html, css, js)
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

# 1. «Қазақтың Пушкині» — 0 … 5.7
scene("s1", 0, 5.7, """
<div id="s1-q" class="h" style="position:absolute;left:180px;top:250px;font-size:120px">«Қазақтың<br>Пушкині»</div>
<div id="s1-by" class="muted" style="position:absolute;left:186px;top:530px;font-size:40px;font-weight:500">Валерий Брюсов осылай атаған</div>
<div id="s1-line" style="position:absolute;left:180px;top:640px;width:1100px;height:4px;background:#18202e;transform-origin:left"></div>
<div id="s1-name" class="h ink" style="position:absolute;left:180px;top:680px;font-size:96px">Мағжан Жұмабаев</div>
<div id="s1-years" class="muted" style="position:absolute;left:186px;top:800px;font-size:44px;font-weight:700">1893–1938</div>
<div id="s1-hand" class="hand" style="position:absolute;left:1330px;top:300px;font-size:70px">ақын, жазушы</div>
""", "", """
tl.fromTo("#s1-q",{opacity:1,scale:1.04,transformOrigin:"left top"},{opacity:1,scale:1,duration:1.2,ease:"power2.out"},0);
tl.fromTo("#s1-by",{opacity:0},{opacity:1,duration:.4},1.0);
tl.fromTo("#s1-line",{scaleX:0},{scaleX:1,duration:.6,ease:"power2.inOut"},2.7);
tl.fromTo("#s1-name",{opacity:0,y:24},{opacity:1,y:0,duration:.5,ease:"power3.out"},3.1);
tl.fromTo("#s1-years",{opacity:0},{opacity:1,duration:.4},3.6);
tl.fromTo("#s1-hand",{opacity:0,rotation:-8,scale:1.3},{opacity:1,rotation:-5,scale:1,duration:.35,ease:"back.out(2)"},4.1);
""")

# 2–3. Оқу жылдары: Уфа → «Шолпан» → Омбы — 5.7 … 17.0 (бір өсетін уақыт сызығы)
scene("s2", 5.7, 11.3, """
<div id="s2-axis" style="position:absolute;left:160px;right:160px;top:600px;height:4px;background:#18202e;transform-origin:left"></div>
<div id="s2-a" style="position:absolute;left:220px;top:600px">
  <i style="position:absolute;left:-14px;top:-12px;width:28px;height:28px;border-radius:50%;background:#1f3fbf"></i>
  <div class="h ink" style="position:absolute;top:-170px;font-size:60px;white-space:nowrap">1911–1912</div>
  <div style="position:absolute;top:50px;font-size:40px;font-weight:700;white-space:nowrap">Уфа, «Ғалия» медресесі</div>
</div>
<div id="s2-b" style="position:absolute;left:820px;top:600px">
  <i style="position:absolute;left:-14px;top:-12px;width:28px;height:28px;border-radius:50%;background:#1f3fbf"></i>
  <div class="h ink" style="position:absolute;top:-170px;font-size:60px">1912</div>
  <div style="position:absolute;top:50px;font-size:40px;font-weight:700;white-space:nowrap">«Шолпан» жинағы</div>
  <div id="s2-ul" style="position:absolute;top:110px;left:0;width:330px;height:6px;background:#d92d20;border-radius:3px;transform-origin:left;rotate:-1.5deg"></div>
</div>
<div id="s2-book" style="position:absolute;left:1000px;top:250px;width:210px;height:280px;background:#1f3fbf;border-radius:4px 10px 10px 4px;box-shadow:10px 10px 0 #e6ecfb">
  <div class="h" style="color:#fff;font-size:40px;position:absolute;left:24px;top:40px">Шолпан</div>
  <div style="position:absolute;left:24px;right:24px;bottom:34px;height:3px;background:#ffe14d"></div>
</div>
<div id="s2-c" style="position:absolute;left:1340px;top:600px">
  <i style="position:absolute;left:-14px;top:-12px;width:28px;height:28px;border-radius:50%;background:#1f3fbf"></i>
  <div class="h ink" style="position:absolute;top:-170px;font-size:60px;white-space:nowrap">1913–1916</div>
  <div style="position:absolute;top:50px;font-size:40px;font-weight:700;width:420px">Омбы, мұғалімдер семинариясы</div>
</div>
""", "", """
tl.fromTo("#s2-axis",{scaleX:0},{scaleX:1,duration:.8,ease:"power2.inOut"},0);
tl.fromTo("#s2-a",{opacity:0,y:20},{opacity:1,y:0,duration:.45,ease:"power3.out"},.35);
tl.fromTo("#s2-b",{opacity:0,y:20},{opacity:1,y:0,duration:.45,ease:"power3.out"},3.0);
tl.fromTo("#s2-book",{opacity:0,y:40,rotation:6},{opacity:1,y:0,rotation:-3,duration:.6,ease:"back.out(1.6)"},3.9);
tl.fromTo("#s2-ul",{scaleX:0},{scaleX:1,duration:.6,ease:"power2.out"},5.4);
tl.fromTo("#s2-c",{opacity:0,y:20},{opacity:1,y:0,duration:.45,ease:"power3.out"},7.8);
""")

# 4. 1923, Ташкент, «Батыр Баян» — 17.0 … 24.0
scene("s3", 17.0, 7.0, """
<div id="s3-year" class="h ink" style="position:absolute;left:180px;top:200px;font-size:150px">1923</div>
<div id="s3-place" style="position:absolute;left:186px;top:380px;font-size:48px;font-weight:700">Ташкент</div>
<div id="s3-house" class="muted" style="position:absolute;left:186px;top:450px;font-size:40px;font-weight:500">Мұхтар Әуезовтің үйінде</div>
<div id="s3-title" class="h" style="position:absolute;left:180px;top:620px;font-size:140px;z-index:1">«Батыр Баян»</div>
<div id="s3-hl" style="position:absolute;left:170px;top:745px;width:1010px;height:40px;background:#ffe14d;transform-origin:left;z-index:0"></div>
<div id="s3-hand" class="hand" style="position:absolute;left:1250px;top:610px;font-size:64px">поэма</div>
""", "", """
tl.fromTo("#s3-year",{opacity:0,x:-30},{opacity:1,x:0,duration:.5,ease:"power3.out"},.3);
tl.fromTo("#s3-place",{opacity:0},{opacity:1,duration:.4},1.6);
tl.fromTo("#s3-house",{opacity:0},{opacity:1,duration:.4},2.4);
tl.fromTo("#s3-title",{opacity:0,y:30},{opacity:1,y:0,duration:.55,ease:"power3.out"},4.0);
tl.fromTo("#s3-hl",{scaleX:0},{scaleX:1,duration:.5,ease:"power2.out"},4.6);
tl.fromTo("#s3-hand",{opacity:0,scale:1.3},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},5.3);
""")

# 5. Кейіпкерлер мен тартыс — 24.0 … 33.1
scene("s4", 24.0, 9.1, """
<div id="s4-ab" class="card" style="left:160px;top:300px"><b>Абылай</b><span>хан</span></div>
<div id="s4-l1" class="link" style="left:470px;top:380px;width:120px"></div>
<div id="s4-ba" class="card" style="left:600px;top:300px"><b>Баян</b><span>ханның батыры</span></div>
<div id="s4-l2" class="link" style="left:910px;top:380px;width:120px"></div>
<div id="s4-no" class="card" style="left:1040px;top:300px;border-color:#1f3fbf"><b class="ink">Ноян</b><span>Баянның інісі</span></div>
<div id="s4-heart" class="hand" style="position:absolute;left:1365px;top:300px;font-size:90px">♥</div>
<div id="s4-qz" class="card" style="left:1470px;top:300px;width:300px"><b>қалмақ қызы</b><span>Ноян ғашық болады</span></div>
<div id="s4-v1" class="h" style="position:absolute;left:300px;top:640px;font-size:78px">ел намысы</div>
<div id="s4-vs" class="hand" style="position:absolute;left:860px;top:610px;font-size:110px">≠</div>
<div id="s4-v2" class="h ink" style="position:absolute;left:1020px;top:640px;font-size:78px">жеке сезім</div>
""", """
  .card{position:absolute;width:310px;padding:24px 26px;border:3px solid #18202e;background:#fff;border-radius:4px}
  .card b{display:block;font-family:"Geologica";font-weight:800;font-size:46px}
  .card span{font-size:30px;color:#5b6579}
  .link{position:absolute;height:4px;background:#18202e;transform-origin:left}
""", """
tl.fromTo("#s4-ab",{opacity:0,y:20},{opacity:1,y:0,duration:.4},.4);
tl.fromTo("#s4-l1",{scaleX:0},{scaleX:1,duration:.3},1.1);
tl.fromTo("#s4-ba",{opacity:0,y:20},{opacity:1,y:0,duration:.4},1.3);
tl.fromTo("#s4-l2",{scaleX:0},{scaleX:1,duration:.3},2.0);
tl.fromTo("#s4-no",{opacity:0,y:20},{opacity:1,y:0,duration:.4},2.2);
tl.fromTo("#s4-heart",{opacity:0,scale:.3},{opacity:1,scale:1,duration:.4,ease:"back.out(3)"},3.6);
tl.fromTo("#s4-qz",{opacity:0,y:20},{opacity:1,y:0,duration:.4},3.9);
tl.fromTo("#s4-v1",{opacity:0,x:-40},{opacity:1,x:0,duration:.45,ease:"power3.out"},6.3);
tl.fromTo("#s4-vs",{opacity:0,scale:1.6},{opacity:1,scale:1,duration:.3,ease:"back.out(2)"},6.9);
tl.fromTo("#s4-v2",{opacity:0,x:40},{opacity:1,x:0,duration:.45,ease:"power3.out"},7.2);
""")

# 6. 1929 қамалады, 1936 босайды — 33.1 … 41.8
scene("s5", 33.1, 8.7, """
<div id="s5-y1" class="h" style="position:absolute;left:200px;top:260px;font-size:130px">1929</div>
<div id="s5-t1" style="position:absolute;left:206px;top:420px;font-size:46px;font-weight:700">ақын қамалады</div>
<div id="s5-bars" style="position:absolute;left:200px;top:500px;width:520px;height:300px">
  <i class="bar" style="left:0"></i><i class="bar" style="left:110px"></i><i class="bar" style="left:220px"></i><i class="bar" style="left:330px"></i><i class="bar" style="left:440px"></i>
</div>
<div id="s5-y2" class="h ink" style="position:absolute;left:1050px;top:260px;font-size:130px">1936</div>
<div id="s5-t2" style="position:absolute;left:1056px;top:420px;font-size:46px;font-weight:700;width:700px">босайды</div>
<div id="s5-t3" class="muted" style="position:absolute;left:1056px;top:500px;font-size:40px;font-weight:500;width:700px">М.Горький мен Е.Пешкованың араласуымен</div>
""", """
  .bar{position:absolute;top:0;width:14px;height:300px;background:#18202e;border-radius:7px}
""", """
tl.fromTo("#s5-y1",{opacity:0,y:20},{opacity:1,y:0,duration:.45},.3);
tl.fromTo("#s5-t1",{opacity:0},{opacity:1,duration:.4},1.4);
tl.fromTo("#s5-bars .bar",{scaleY:0,transformOrigin:"top"},{scaleY:1,duration:.35,stagger:.08,ease:"power2.out"},1.8);
tl.fromTo("#s5-y2",{opacity:0,y:20},{opacity:1,y:0,duration:.45},4.0);
tl.fromTo("#s5-t2",{opacity:0},{opacity:1,duration:.4},6.6);
tl.fromTo("#s5-t3",{opacity:0},{opacity:1,duration:.4},5.0);
tl.to("#s5-bars .bar",{y:-340,opacity:0,duration:.5,stagger:.06,ease:"power2.in"},6.7);
""")

# 7. Олимпиадаға есте сақта — 41.8 … 51.0
scene("s6", 41.8, 9.2, """
<div id="s6-t" class="h" style="position:absolute;left:180px;top:150px;font-size:76px">Олимпиадада жиі сұралатыны</div>
<div id="s6-r1" class="row" style="top:330px"><i></i><b>«Шолпан»</b><span>өлеңдер жинағы, 1912</span></div>
<div id="s6-r2" class="row" style="top:500px"><i></i><b>«Батыр Баян»</b><span>поэма, 1923, Ташкент</span></div>
<div id="s6-r3" class="row" style="top:670px"><i></i><b>«Қазақтың Пушкині»</b><span>деп атаған — В.Брюсов</span></div>
<div id="s6-c1" class="hand tick" style="top:300px">✓</div>
<div id="s6-c2" class="hand tick" style="top:470px">✓</div>
<div id="s6-c3" class="hand tick" style="top:640px">✓</div>
""", """
  .row{position:absolute;left:180px;right:180px;height:130px;border-bottom:2px solid #d6deeb;display:flex;align-items:center;gap:40px}
  .row i{width:44px;height:44px;border-radius:50%;border:3px solid #18202e;flex:none}
  .row b{font-family:"Geologica";font-weight:800;font-size:60px}
  .row span{font-size:38px;color:#5b6579}
  .tick{position:absolute;left:186px;margin-top:8px;font-size:110px;line-height:1}
""", """
tl.fromTo("#s6-t",{opacity:0,y:20},{opacity:1,y:0,duration:.45},.2);
tl.fromTo("#s6-r1",{opacity:0,x:-30},{opacity:1,x:0,duration:.4},1.6);
tl.fromTo("#s6-r2",{opacity:0,x:-30},{opacity:1,x:0,duration:.4},2.9);
tl.fromTo("#s6-r3",{opacity:0,x:-30},{opacity:1,x:0,duration:.4},4.5);
tl.fromTo("#s6-c1",{opacity:0,scale:1.8},{opacity:1,scale:1,duration:.25,ease:"back.out(2)"},6.3);
tl.fromTo("#s6-c2",{opacity:0,scale:1.8},{opacity:1,scale:1,duration:.25,ease:"back.out(2)"},6.7);
tl.fromTo("#s6-c3",{opacity:0,scale:1.8},{opacity:1,scale:1,duration:.25,ease:"back.out(2)"},7.1);
""")

TOTAL = 51.0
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
