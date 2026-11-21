#!/usr/bin/env python3
"""Генератор: SPEC.md бойынша compositions/*.html және index.html жазады.
Уақыттар timing.json-нан (сахна басы) және Whisper сөз уақыттарынан (W кестесі) алынады.
Сахналарды өзгерту үшін осы файлды түзетіп, `python3 build.py` іске қосыңыз."""
import json, re

T = json.load(open('timing.json'))
FONTS = open('fonts.css').read()
LEAD = T['lead']

RED, CREAM, BLACK, TEAL = '#7A1F1C', '#EFE3C8', '#221C1B', '#1F7F78'
INK_L, INK_D, GOLD, STRIKE = '#F6EBD3', '#3A1410', '#E8B04A', '#D2533C'

# Whisper word timings (seconds inside each voice clip); +LEAD = scene time
def w(t): return round(t + LEAD, 2)

HORN = ("M0,200 C0,110 70,40 150,40 C240,40 290,120 255,190 C228,242 160,240 150,196 "
        "C142,160 180,140 200,165")

BASE_CSS = f"""
{FONTS}
#root{{position:absolute;inset:0;overflow:hidden;font-family:'Montserrat',sans-serif;color:{INK_L}}}
.g{{position:absolute;inset:0}}
.felt{{position:absolute;inset:0;background:url('assets/felt.png') center/cover;mix-blend-mode:overlay;opacity:.34;pointer-events:none}}
.patch{{position:absolute;border-radius:22px;box-shadow:0 8px 0 rgba(0,0,0,.28)}}
.patch::after{{content:'';position:absolute;inset:11px;border:3px dashed {GOLD};border-radius:14px;pointer-events:none}}
.cream{{background:{CREAM};color:{INK_D}}}
.black{{background:{BLACK};color:{INK_L}}}
.teal{{background:{TEAL};color:{INK_L}}}
.redp{{background:#9B2A22;color:{INK_L}}}
.kick{{position:absolute;font-weight:800;font-size:30px;letter-spacing:.3em;color:{GOLD}}}
.wd{{display:inline-block;margin-right:.24em}}
svg.orn path{{fill:none;stroke:{GOLD};stroke-width:10;stroke-linecap:round;stroke-linejoin:round}}
"""

def horn_pair(id_, cls=''):
    """Екі мүйіз (қошқар мүйіз) — ортасы 0,0; pathLength=1 сызылу үшін."""
    return (f'<svg id="{id_}" class="orn {cls}" viewBox="-320 -20 640 300" width="640" height="300">'
            f'<path id="{id_}-r" pathLength="1" d="{HORN}"/>'
            f'<path id="{id_}-l" pathLength="1" d="{HORN}" transform="scale(-1,1)"/>'
            f'<path id="{id_}-s" pathLength="1" d="M0,200 L0,280"/></svg>')

def words(text, cls='wd', prefix=''):
    out = []
    for i, t in enumerate(text.split()):
        out.append(f'<span class="{cls}" id="{prefix}{i}">{t}</span>')
    return ' '.join(out)

def scene(cid, dur, css, body, js):
    return f"""<template>
  <style>{BASE_CSS}{css}</style>
  <div id="root" data-composition-id="{cid}" data-width="1920" data-height="1080">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const IN = (sel, t, extra={{}}) => tl.fromTo(sel, {{opacity:0, filter:'blur(6px)'}}, {{opacity:1, filter:'blur(0px)', duration:.14, ease:'power2.out', ...extra}}, t);
    const POP = (sel, t) => tl.fromTo(sel, {{opacity:0, scale:.92, y:24}}, {{opacity:1, scale:1, y:0, duration:.55, ease:'expo.out'}}, t);
    const DRAW = (sel, t, d=1.1) => tl.fromTo(sel, {{strokeDasharray:1, strokeDashoffset:1}}, {{strokeDashoffset:0, duration:d, ease:'power2.inOut'}}, t);
    const OUT = (sel, t) => tl.to(sel, {{opacity:0, filter:'blur(8px)', duration:.3, ease:'power3.in'}}, t);
{js}
    tl.set({{}}, {{}}, {dur});
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""

def word_in(prefix, times, extra=''):
    return '\n'.join(f"    IN('#{prefix}{i}', {t});" for i, t in enumerate(times))

S = {}
L = T['lens']

# ---------- 1. Сұрақ ----------
q1 = 'Адам болу үшін'.split(); q2 = 'неден қашу керек?'.split()
S['s1'] = scene('s1', L[0], f"""
#s1-q{{position:absolute;left:170px;top:470px;font-weight:900;font-size:128px;line-height:1.08;letter-spacing:-.015em}}
#s1-q .gold{{color:{GOLD}}}
#s1-orn{{position:absolute;left:1200px;top:110px;width:640px;height:300px}}
#s1-name{{position:absolute;left:1510px;top:430px;width:300px;height:96px;font-weight:800;font-size:36px;display:flex;align-items:center;justify-content:center}}
#s1-flood{{position:absolute;left:1660px;top:478px;width:60px;height:60px;margin:-30px 0 0 -30px;border-radius:50%;background:{CREAM}}}
""", f"""
    <div class="g" style="background:{RED}"></div><div class="felt"></div>
    <div id="s1-q">{' '.join(f'<span class="wd" id="s1-a{i}">{t}</span>' for i,t in enumerate(q1))}<br>{' '.join(f'<span class="wd{" gold" if i<2 else ""}" id="s1-b{i}">{t}</span>' for i,t in enumerate(q2))}</div>
    {horn_pair('s1-orn')}
    <div id="s1-name" class="patch cream">Абай</div>
    <div id="s1-flood"></div>
""", f"""
{chr(10).join(f"    IN('#s1-a{i}', {w(0.05+i*0.33)});" for i in range(3))}
{chr(10).join(f"    IN('#s1-b{i}', {w(1.1+i*0.38)});" for i in range(3))}
    DRAW('#s1-orn-r', 0.3, 1.4); DRAW('#s1-orn-l', 0.3, 1.4); DRAW('#s1-orn-s', 1.3, .5);
    POP('#s1-name', {w(2.9)});
    tl.fromTo('#s1-flood', {{scale:0}}, {{scale:75, duration:.75, ease:'power3.in'}}, {L[0]-0.78});
""")

# ---------- 2. Атау ----------
S['s2'] = scene('s2', L[1], f"""
#s2-t{{position:absolute;left:160px;top:250px;font-weight:900;font-size:150px;line-height:1.02;letter-spacing:-.02em;color:{INK_D}}}
#s2-t .wd{{transform-origin:50% 60%}}
#s2-line{{position:absolute;left:160px;top:600px}}
#s2-line path{{fill:none;stroke:#9B2A22;stroke-width:6;stroke-dasharray:.018 .012}}
#s2-by{{position:absolute;left:160px;top:650px;font-weight:700;font-size:50px;color:{INK_D}}}
#s2-by b{{color:#9B2A22}}
#s2-tag{{position:absolute;left:160px;top:760px;padding:22px 40px;font-weight:700;font-size:40px}}
#s2-orn{{position:absolute;left:1180px;top:640px;width:640px;height:300px;transform:scale(.8)}}
#s2-orn path{{stroke:#9B2A22}}
#s2-flood{{position:absolute;inset:0;background:{RED};transform-origin:0 50%}}
""", f"""
    <div class="g" style="background:{CREAM}"></div><div class="felt" style="opacity:.22"></div>
    <div id="s2-t"><span class="wd" id="s2-w0">«Ғылым</span> <span class="wd" id="s2-w1">таппай</span><br><span class="wd" id="s2-w2">мақтанба»</span></div>
    <svg id="s2-line" width="900" height="20"><path id="s2-line-p" pathLength="1" d="M0,10 L900,10"/></svg>
    <div id="s2-by"><span id="s2-by0">Абай Құнанбайұлы</span> · <b id="s2-by1">1886</b></div>
    <div id="s2-tag" class="patch redp">жастарға өсиет</div>
    {horn_pair('s2-orn')}
    <div id="s2-flood"></div>
""", f"""
    {''.join(f"tl.fromTo('#s2-w{i}', {{opacity:0, scale:1.35}}, {{opacity:1, scale:1, duration:.24, ease:'power4.out'}}, {w(0.4+i*0.45)});" for i in range(3))}
    tl.fromTo('#s2-line-p', {{strokeDashoffset:1}}, {{strokeDashoffset:0, duration:.9, ease:'power2.inOut'}}, {w(2.4)});
    IN('#s2-by0', {w(2.9)}); IN('#s2-by1', {w(3.6)});
    POP('#s2-tag', {w(5.6)});
    DRAW('#s2-orn-r', 0.6, 1.4); DRAW('#s2-orn-l', 0.6, 1.4); DRAW('#s2-orn-s', 1.6, .5);
    tl.fromTo('#s2-flood', {{scaleX:0}}, {{scaleX:1, duration:.45, ease:'power2.inOut'}}, {L[1]-0.47});
""")

# ---------- 3. Өмірбаян ----------
med = [(360, '1845', 'Шыңғыстау<br>баурайында туды', w(2.1)),
       (960, '1886', '«Ғылым таппай<br>мақтанба»', w(5.0)),
       (1560, '1904', 'дүниеден<br>өтті', w(5.6))]
roles = [('ақын', 200, w(6.6), -2), ('ағартушы', 520, w(7.4), 1.5), ('аудармашы', 930, w(8.4), -1), ('ойшыл', 1390, w(9.8), 2)]
S['s3'] = scene('s3', L[2], f"""
#s3-k{{left:160px;top:96px}}
#s3-name{{position:absolute;left:160px;top:140px;font-weight:900;font-size:76px;letter-spacing:-.015em}}
#s3-thread{{position:absolute;left:160px;top:380px}}
#s3-thread path{{fill:none;stroke:{GOLD};stroke-width:6}}
.s3-m{{position:absolute;top:310px;width:150px;height:150px;margin-left:-75px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:44px}}
.s3-m::after{{border-radius:50%}}
.s3-l{{position:absolute;top:480px;width:420px;margin-left:-210px;text-align:center;font-weight:600;font-size:32px;line-height:1.25}}
.s3-r{{position:absolute;top:650px;padding:16px 34px;font-weight:800;font-size:40px}}
#s3-ban{{position:absolute;left:160px;top:790px;padding:24px 44px;font-weight:800;font-size:46px}}
""", f"""
    <div class="g" style="background:{RED}"></div><div class="felt"></div>
    <div class="kick" id="s3-k">АҚЫН ТУРАЛЫ</div>
    <div id="s3-name">Абай Құнанбайұлы</div>
    <svg id="s3-thread" width="1600" height="20"><path id="s3-thread-p" pathLength="1" d="M0,10 L1600,10"/></svg>
    {''.join(f'<div class="s3-m patch cream" id="s3-m{i}" style="left:{x}px">{y}</div><div class="s3-l" id="s3-l{i}" style="left:{x}px">{l}</div>' for i,(x,y,l,t) in enumerate(med))}
    {''.join(f'<div class="s3-r patch {"cream" if i%2==0 else "teal"}" id="s3-r{i}" style="left:{x}px">{r}</div>' for i,(r,x,t,rot) in enumerate(roles))}
    <div id="s3-ban" class="patch black">қазақ жазба әдебиетінің негізін салушы</div>
""", f"""
    IN('#s3-k', 0.2); IN('#s3-name', {w(0.0)});
    tl.fromTo('#s3-thread-p', {{strokeDasharray:'0.012 0.008', strokeDashoffset:1}}, {{strokeDashoffset:0, duration:1.4, ease:'power2.inOut'}}, 0.5);
{chr(10).join(f"    POP('#s3-m{i}', {t}); IN('#s3-l{i}', {t+0.25});" for i,(x,y,l,t) in enumerate(med))}
{chr(10).join(f"    tl.fromTo('#s3-r{i}', {{opacity:0, y:30, rotation:0}}, {{opacity:1, y:0, rotation:{rot}, duration:.55, ease:'expo.out'}}, {t});" for i,(r,x,t,rot) in enumerate(roles))}
    POP('#s3-ban', {w(10.8)});
""")

# ---------- 4. Өлең ----------
poem = [('Ғылым таппай мақтанба,', [2.0, 2.4, 2.9]), ('Орын таппай баптанба,', [3.9, 4.3, 4.8]),
        ('Құмарланып шаттанба,', [6.0, 6.7]), ('Ойнап босқа күлуге.', [7.8, 8.2, 8.7])]
S['s4'] = scene('s4', L[3], f"""
#s4-page{{position:absolute;left:300px;top:110px;width:1320px;height:760px}}
#s4-k{{left:420px;top:180px;color:#9B2A22}}
.s4-ln{{position:absolute;left:420px;font-family:'Lora',serif;font-weight:700;font-size:72px;color:{INK_D}}}
.s4-ln .key{{color:#9B2A22}}
""", f"""
    <div class="g" style="background:{RED}"></div><div class="felt"></div>
    <div id="s4-page" class="patch cream"></div>
    <div class="kick" id="s4-k">ӨЛЕҢНІҢ БАСЫ</div>
    {''.join(f'<div class="s4-ln" style="top:{270+j*130}px">' + ' '.join(f'<span class="wd{" key" if i==0 and j<3 else ""}" id="s4-{j}-{i}">{t}</span>' for i,t in enumerate(line.split())) + '</div>' for j,(line,ts) in enumerate(poem))}
""", f"""
    tl.fromTo('#s4-page', {{opacity:0, y:60, rotation:-2}}, {{opacity:1, y:0, rotation:-.6, duration:.6, ease:'expo.out'}}, 0.1);
    IN('#s4-k', {w(0.0)});
{chr(10).join(f"    IN('#s4-{j}-{i}', {w(t)});" for j,(line,ts) in enumerate(poem) for i,t in enumerate(ts))}
    tl.to(['#s4-page','#s4-k','.s4-ln'], {{y:-50, opacity:0, duration:.35, ease:'power3.in'}}, {L[3]-0.4});
""")

# ---------- 5. Формула ----------
S['s5'] = scene('s5', L[4], f"""
#s5-L{{position:absolute;left:0;top:0;width:960px;height:1080px;background:{BLACK};transform-origin:0 50%}}
#s5-R{{position:absolute;left:960px;top:0;width:960px;height:1080px;background:{TEAL};transform-origin:100% 50%}}
#s5-seam{{position:absolute;left:950px;top:0}}
#s5-seam path{{fill:none;stroke:{GOLD};stroke-width:6}}
#s5-top{{position:absolute;left:660px;top:120px;width:600px;height:96px;font-weight:800;font-size:36px;display:flex;align-items:center;justify-content:center}}
.s5-a{{position:absolute;top:420px;font-weight:600;font-size:52px}}
.s5-b{{position:absolute;top:490px;font-weight:900;font-size:112px;letter-spacing:-.015em;line-height:1}}
""", f"""
    <div class="g" style="background:{RED}"></div>
    <div id="s5-L"></div><div id="s5-R"></div><div class="felt"></div>
    <svg id="s5-seam" width="20" height="1080"><path id="s5-seam-p" pathLength="1" d="M10,0 L10,1080"/></svg>
    <div id="s5-top" class="patch cream">адам болудың жолы</div>
    <div class="s5-a" id="s5-a0" style="left:130px">Бес нәрседен</div>
    <div class="s5-b" id="s5-b0" style="left:130px">ҚАШЫҚ<br>БОЛ</div>
    <div class="s5-a" id="s5-a1" style="left:1090px">Бес нәрсеге</div>
    <div class="s5-b" id="s5-b1" style="left:1090px;color:{CREAM}">АСЫҚ<br>БОЛ</div>
""", f"""
    tl.fromTo('#s5-L', {{scaleX:0}}, {{scaleX:1, duration:.6, ease:'expo.out'}}, 0.15);
    tl.fromTo('#s5-R', {{scaleX:0}}, {{scaleX:1, duration:.6, ease:'expo.out'}}, 0.25);
    tl.fromTo('#s5-seam-p', {{strokeDasharray:'0.02 0.012', strokeDashoffset:1}}, {{strokeDashoffset:0, duration:.9, ease:'power2.inOut'}}, 0.5);
    POP('#s5-top', {w(0.3)});
    IN('#s5-a0', {w(2.8)}); tl.fromTo('#s5-b0', {{opacity:0, scale:1.3}}, {{opacity:1, scale:1, duration:.24, ease:'power4.out'}}, {w(3.5)});
    IN('#s5-a1', {w(4.6)}); tl.fromTo('#s5-b1', {{opacity:0, scale:1.3}}, {{opacity:1, scale:1, duration:.24, ease:'power4.out'}}, {w(5.4)});
    OUT(['#s5-top','#s5-a0','#s5-b0','#s5-a1','#s5-b1','#s5-seam'], {L[4]-0.75});
    tl.to('#s5-L', {{scaleX:2, duration:.5, ease:'power2.inOut'}}, {L[4]-0.52});
""")

# ---------- 6. Бес дұшпан ----------
en = [('Өсек', 'біреуді сыртынан жамандау', 1.3), ('Өтірік', 'шындықты бұрмалау', 2.3),
      ('Мақтаншақ', 'өзін асыра көрсету', 3.2), ('Еріншек', 'еңбектен қашу', 4.3),
      ('Бекер мал шашпақ', 'байлықты ысырап ету', 5.3)]
S['s6'] = scene('s6', L[5], f"""
#s6-k{{left:160px;top:110px;color:{STRIKE}}}
.s6-row{{position:absolute;left:160px;height:110px;display:flex;align-items:center}}
.s6-w{{position:relative;font-weight:900;font-size:70px;letter-spacing:-.01em;white-space:nowrap}}
.s6-d{{position:absolute;left:820px;font-weight:500;font-size:36px;color:#C9BBA3;white-space:nowrap}}
.s6-x{{position:absolute;left:-10px;right:-10px;top:52%;height:8px;background:{STRIKE};transform-origin:0 50%;border-radius:4px}}
#s6-stamp{{position:absolute;left:1380px;top:600px;width:340px;height:340px;border-radius:50%;border:10px solid {STRIKE};color:{STRIKE};display:flex;align-items:center;justify-content:center;text-align:center;font-weight:900;font-size:58px;line-height:1.05}}
#s6-flood{{position:absolute;inset:0;background:{TEAL};clip-path:circle(0% at 50% 50%)}}
""", f"""
    <div class="g" style="background:{BLACK}"></div><div class="felt"></div>
    <div class="kick" id="s6-k">БЕС ДҰШПАН</div>
    {''.join(f'<div class="s6-row" id="s6-r{i}" style="top:{180+i*124}px"><div class="s6-w">{a}<div class="s6-x" id="s6-x{i}"></div></div><div class="s6-d" id="s6-d{i}">{b}</div></div>' for i,(a,b,t) in enumerate(en))}
    <div id="s6-stamp">ІШКІ<br>ЖАУ</div>
    <div id="s6-flood"></div>
""", f"""
    IN('#s6-k', {w(0.0)});
{chr(10).join(f"    tl.fromTo('#s6-r{i}', {{opacity:0, x:-40}}, {{opacity:1, x:0, duration:.5, ease:'expo.out'}}, {w(t)}); IN('#s6-d{i}', {w(t)+0.3});" for i,(a,b,t) in enumerate(en))}
{chr(10).join(f"    tl.fromTo('#s6-x{i}', {{scaleX:0}}, {{scaleX:1, duration:.35, ease:'power2.inOut'}}, {w(7.3)+i*0.12});" for i in range(5))}
    tl.fromTo('#s6-stamp', {{opacity:0, scale:1.6, rotation:0}}, {{opacity:1, scale:1, rotation:-8, duration:.22, ease:'power4.out'}}, {w(8.5)});
    tl.fromTo('#s6-flood', {{clipPath:'circle(0% at 50% 50%)'}}, {{clipPath:'circle(75% at 50% 50%)', duration:.5, ease:'power2.inOut'}}, {L[5]-0.52});
""")

# ---------- 7. Бес асыл іс — баспалдақ ----------
vi = [('Талап', 1.6), ('Еңбек', 2.5), ('Терең ой', 3.4), ('Қанағат', 4.5), ('Рахым', 5.5)]
S['s7'] = scene('s7', L[6], f"""
#s7-k{{left:160px;top:110px;color:{CREAM}}}
.s7-st{{position:absolute;bottom:150px;width:300px;transform-origin:50% 100%;display:flex;justify-content:center;padding-top:34px;font-weight:900;font-size:46px}}
#s7-up{{position:absolute;left:1560px;top:150px;padding:18px 34px;font-weight:900;font-size:48px;letter-spacing:.06em}}
#s7-arrow{{position:absolute;left:300px;top:60px}}
#s7-arrow path{{fill:none;stroke:{GOLD};stroke-width:7;stroke-dasharray:.02 .014;stroke-linecap:round}}
""", f"""
    <div class="g" style="background:{TEAL}"></div><div class="felt"></div>
    <div class="kick" id="s7-k">БЕС АСЫЛ ІС</div>
    {''.join(f'<div class="s7-st patch cream" id="s7-s{i}" style="left:{160+i*330}px;height:{170+i*120}px">{a}</div>' for i,(a,t) in enumerate(vi))}
    <svg id="s7-arrow" width="1260" height="560"><path id="s7-arrow-p" pathLength="1" d="M0,540 C400,520 900,300 1230,20"/></svg>
    <div id="s7-up" class="patch black">БИІККЕ</div>
""", f"""
    IN('#s7-k', {w(0.0)});
{chr(10).join(f"    tl.fromTo('#s7-s{i}', {{scaleY:0}}, {{scaleY:1, duration:.55, ease:'expo.out'}}, {w(t)});" for i,(a,t) in enumerate(vi))}
    tl.fromTo('#s7-arrow-p', {{strokeDashoffset:1}}, {{strokeDashoffset:0, duration:1.0, ease:'power2.inOut'}}, {w(6.7)});
    POP('#s7-up', {w(7.5)});
""")

# ---------- 8. Таңдау ----------
S['s8'] = scene('s8', L[7], f"""
#s8-L{{position:absolute;left:0;top:0;width:960px;height:1080px;background:{BLACK};transform-origin:0 50%}}
#s8-R{{position:absolute;left:0;top:0;width:1920px;height:1080px;background:{TEAL}}}
#s8-t{{position:absolute;left:560px;top:150px;width:800px;height:120px;font-weight:900;font-size:56px;display:flex;align-items:center;justify-content:center}}
#s8-a{{position:absolute;left:160px;top:470px;font-weight:900;font-size:84px;color:#8E8578}}
#s8-b{{position:absolute;left:160px;top:470px;font-weight:900;font-size:110px;letter-spacing:-.015em;line-height:1.05}}
#s8-b span{{color:{CREAM}}}
#s8-flood{{position:absolute;inset:0;background:{RED};transform-origin:50% 100%}}
""", f"""
    <div id="s8-R"></div><div id="s8-L"></div><div class="felt"></div>
    <div id="s8-t" class="patch cream">Таңдау — өз қолыңда</div>
    <div id="s8-a">бес жау</div>
    <div id="s8-b">бес асыл іске<br><span>ұмтыл</span></div>
    <div id="s8-flood"></div>
""", f"""
    POP('#s8-t', {w(0.0)});
    IN('#s8-a', {w(2.2)});
    tl.to('#s8-a', {{x:-200, opacity:0, duration:.4, ease:'power3.in'}}, {w(2.9)});
    tl.to('#s8-L', {{scaleX:0, duration:.7, ease:'power2.inOut'}}, {w(2.9)});
    IN('#s8-b', {w(3.8)});
    tl.fromTo('#s8-flood', {{scaleY:0}}, {{scaleY:1, duration:.45, ease:'power2.inOut'}}, {L[7]-0.47});
""")

# ---------- 9. Қорытынды ----------
cc = [('Білімсіз мақтану — бос әурешілік.', 1.2, 'cream'), ('Жаман әдеттен қаш.', 4.1, 'black'), ('Жақсы іске ұмтыл.', 6.0, 'teal')]
S['s9'] = scene('s9', L[8], f"""
#s9-k{{left:160px;top:120px}}
.s9-c{{position:absolute;padding:30px 48px;font-weight:800;font-size:56px;white-space:nowrap}}
#s9-orn{{position:absolute;left:1240px;top:620px;width:640px;height:300px;transform:scale(.7)}}
""", f"""
    <div class="g" style="background:{RED}"></div><div class="felt"></div>
    <div class="kick" id="s9-k">ҚОРЫТЫНДЫ</div>
    {''.join(f'<div class="s9-c patch {c}" id="s9-c{i}" style="left:{160+i*150}px;top:{230+i*190}px">{a}</div>' for i,(a,t,c) in enumerate(cc))}
    {horn_pair('s9-orn')}
""", f"""
    IN('#s9-k', {w(0.0)});
{chr(10).join(f"    POP('#s9-c{i}', {w(t)});" for i,(a,t,c) in enumerate(cc))}
    DRAW('#s9-orn-r', {w(6.0)}, 1.3); DRAW('#s9-orn-l', {w(6.0)}, 1.3); DRAW('#s9-orn-s', {w(7.0)}, .4);
""")

# ---------- 10. Сұрақтар ----------
qq = [('Бес дұшпанның қайсысы бүгін жиі кездеседі?', 1.8), ('Сен өзіңде қай асыл істі дамытқың келеді?', 5.0)]
S['s10'] = scene('s10', L[9], f"""
#s10-k{{left:160px;top:120px}}
.s10-q{{position:absolute;left:160px;width:1160px;padding:40px 56px;font-weight:800;font-size:54px;line-height:1.2}}
#s10-qm{{position:absolute;left:1440px;top:250px;font-weight:900;font-size:520px;line-height:1;color:transparent;-webkit-text-stroke:8px {GOLD}}}
""", f"""
    <div class="g" style="background:{RED}"></div><div class="felt"></div>
    <div class="kick" id="s10-k">ЕНДІ ОЙЛАНЫП КӨРЕЙІК</div>
    {''.join(f'<div class="s10-q patch {"cream" if i==0 else "teal"}" id="s10-q{i}" style="top:{240+i*300}px">{a}</div>' for i,(a,t) in enumerate(qq))}
    <div id="s10-qm">?</div>
""", f"""
    IN('#s10-k', {w(0.0)});
{chr(10).join(f"    POP('#s10-q{i}', {w(t)});" for i,(a,t) in enumerate(qq))}
    tl.fromTo('#s10-qm', {{opacity:0, scale:.85, rotation:-6}}, {{opacity:1, scale:1, rotation:4, duration:.7, ease:'expo.out'}}, {w(1.0)});
""")

# ---------- 11. Соңы ----------
S['s11'] = scene('s11', L[10], f"""
#s11-ros{{position:absolute;left:220px;top:240px;width:600px;height:600px}}
#s11-ros path{{fill:none;stroke:{GOLD};stroke-width:9;stroke-linecap:round}}
#s11-t{{position:absolute;left:900px;top:380px;font-weight:900;font-size:96px;line-height:1.02;letter-spacing:-.02em}}
#s11-a{{position:absolute;left:900px;top:610px;font-weight:600;font-size:44px;color:{GOLD}}}
""", f"""
    <div class="g" style="background:{RED}"></div><div class="felt"></div>
    <svg id="s11-ros" viewBox="-330 -330 660 660">
      {''.join(f'<g transform="rotate({a})"><path id="s11-h{a}r" pathLength="1" d="{HORN}" transform="translate(0,-300) scale(.55)"/><path id="s11-h{a}l" pathLength="1" d="{HORN}" transform="translate(0,-300) scale(-.55,.55)"/></g>' for a in (0,90,180,270))}
      <path id="s11-c" pathLength="1" d="M0,-90 L90,0 L0,90 L-90,0 Z"/>
    </svg>
    <div id="s11-t">Ғылым таппай<br>мақтанба</div>
    <div id="s11-a">Абай Құнанбайұлы · 1886</div>
""", f"""
{chr(10).join(f"    DRAW('#s11-h{a}r', {0.1+k*0.15}, 1.3); DRAW('#s11-h{a}l', {0.1+k*0.15}, 1.3);" for k,a in enumerate((0,90,180,270)))}
    DRAW('#s11-c', 0.9, .8);
    IN('#s11-t', 0.6); IN('#s11-a', 1.1);
""")

for k, v in S.items():
    open(f'compositions/{k}.html', 'w').write(v)

# ---------- субтитр ----------
narr = json.load(open('narration.json'))
def chunks(t):
    out = []
    for p in re.split(r'(?<=[.?!])\s+', t):
        if len(p) > 60:
            cur = ''
            for s in re.split(r'(?<=[,:])\s+', p):
                if cur and len(cur) + len(s) > 60: out.append(cur); cur = s
                else: cur = (cur + ' ' + s).strip()
            if cur: out.append(cur)
        else: out.append(p)
    return out
subs = []
for i, t in enumerate(narr):
    cs = chunks(t); tot = sum(len(c) for c in cs); t0 = T['starts'][i] + LEAD
    for c in cs:
        d = T['dur'][i] * len(c) / tot; subs.append((round(t0, 2), round(d, 2), c)); t0 += d
cap = f"""<template>
  <style>{FONTS}
#root{{position:absolute;inset:0}}
.cap{{position:absolute;left:50%;bottom:60px;transform:translateX(-50%);white-space:nowrap;background:rgba(20,10,8,.78);color:{INK_L};padding:12px 28px;border-radius:10px;font-family:'Montserrat',sans-serif;font-weight:600;font-size:34px}}
</style>
  <div id="root" data-composition-id="captions" data-width="1920" data-height="1080" data-layout-allow-caption-zone>
{chr(10).join(f'    <div class="clip cap" id="cap{i}" data-start="{a}" data-duration="{d}" data-track-index="0">{c}</div>' for i,(a,d,c) in enumerate(subs))}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.set({{}}, {{}}, {T['T']});
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
open('compositions/captions.html', 'w').write(cap)

# ---------- index ----------
hosts = '\n'.join(
    f'      <div id="s{i+1}" data-composition-id="s{i+1}" data-composition-src="compositions/s{i+1}.html" data-start="{T["starts"][i]}" data-duration="{T["lens"][i]}" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080"></div>'
    for i in range(11))
vos = '\n'.join(
    f'      <audio id="vo{i+1}" src="assets/vo/s{i+1:02d}.mp3" data-start="{round(T["starts"][i]+LEAD,2)}" data-duration="{round(T["dur"][i],2)}" data-track-index="2" data-volume="1"></audio>'
    for i in range(10))
index = f"""<!doctype html>
<html lang="kk">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: {RED}; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{T['T']}" data-width="1920" data-height="1080">
{hosts}
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{T['T']}" data-track-index="1" data-track-kind="captions" data-width="1920" data-height="1080"></div>
{vos}
      <audio id="music" src="assets/music.mp3" data-start="0" data-duration="{T['T']}" data-track-index="3" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open('index.html', 'w').write(index)
print('built', len(S), 'scenes,', len(subs), 'captions, T =', T['T'])
