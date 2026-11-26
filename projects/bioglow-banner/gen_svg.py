import random
random.seed(7)
W=806
def pines(y_base, n, hmin, hmax, color, opacity=1, wspread=0.42):
    out=[]; x=-20
    while x<W+20:
        h=random.uniform(hmin,hmax); w=h*wspread
        # 3 ярусты шырша
        pts=[]
        for k,(t,ww) in enumerate([(0,0.55),(0.33,0.8),(0.62,1.0)]):
            top=y_base-h+h*t; bot=y_base-h+h*(t+0.45) if k<2 else y_base-h*0.08
            out.append(f'<polygon points="{x:.1f},{top:.1f} {x-w*ww/2:.1f},{bot:.1f} {x+w*ww/2:.1f},{bot:.1f}" fill="{color}" opacity="{opacity}"/>')
        out.append(f'<rect x="{x-2.5:.1f}" y="{y_base-h*0.1:.1f}" width="5" height="{h*0.1+2:.1f}" fill="{color}" opacity="{opacity}"/>')
        x+=random.uniform(w*0.45,w*0.8)
    return '\n'.join(out)
def flies(n, x0,x1,y0,y1, rmax=3.2):
    o=[]
    for _ in range(n):
        x=random.uniform(x0,x1); y=random.uniform(y0,y1); r=random.uniform(1.2,rmax)
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*4:.1f}" fill="url(#fly)"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r*0.55:.1f}" fill="#f7f3c8"/>')
    return '\n'.join(o)
def stars(n,y1):
    return '\n'.join(f'<circle cx="{random.uniform(0,W):.1f}" cy="{random.uniform(0,y1):.1f}" r="{random.uniform(.5,1.4):.2f}" fill="#f4f0e3" opacity="{random.uniform(.25,.8):.2f}"/>' for _ in range(n))

DEER='''<g fill="none" stroke-linecap="round" stroke-linejoin="round">
 <g stroke="#9ff2b0" stroke-width="12" opacity=".14"><use href="#deerp"/></g>
 <g stroke="#9ff2b0" stroke-width="6" opacity=".22"><use href="#deerp"/></g>
 <g stroke="#d8ffe0" stroke-width="2.8"><use href="#deerp"/></g></g>'''
DEERP='''<g id="deerp"><path d="M20 70 C20 55 40 50 60 52 L85 50 C92 50 96 56 95 64 C94 76 88 84 76 86 L34 86 C24 86 20 80 20 70Z"/>
<path d="M86 54 L96 24 M100 58 L106 26"/><path d="M95 24 C97 15 104 12 110 16 L121 24 C123 27 120 30 116 29 L106 28"/>
<path d="M97 18 L87 12 L96 13"/><path d="M99 14 C97 6 93 2 86 -1 M95 7 L89 6 M104 13 C106 5 110 1 117 -2 M109 5 L114 7"/>
<path d="M32 84 L29 122 M43 86 L45 122 M76 85 L78 122 M86 80 L91 122"/><path d="M22 64 L13 59"/>
<circle cx="111" cy="20" r="1.2" fill="#d8ffe0"/></g>'''

scene=f'''<svg class="scene" viewBox="0 30 806 270" xmlns="http://www.w3.org/2000/svg">
<defs>
 <radialGradient id="fly"><stop offset="0" stop-color="#e9f78a" stop-opacity=".75"/><stop offset="1" stop-color="#e9f78a" stop-opacity="0"/></radialGradient>
 <radialGradient id="halo"><stop offset="0" stop-color="#ffc24a" stop-opacity=".55"/><stop offset=".45" stop-color="#ffb02e" stop-opacity=".18"/><stop offset="1" stop-color="#ffb02e" stop-opacity="0"/></radialGradient>
 <radialGradient id="deerglow"><stop offset="0" stop-color="#7fe3a0" stop-opacity=".28"/><stop offset="1" stop-color="#7fe3a0" stop-opacity="0"/></radialGradient>
 <linearGradient id="beam" x1="1" x2="0"><stop offset="0" stop-color="#fff4c4" stop-opacity=".55"/><stop offset="1" stop-color="#fff4c4" stop-opacity="0"/></linearGradient>
 <linearGradient id="road" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a2f2c"/><stop offset="1" stop-color="#1a1e1c"/></linearGradient>
 {DEERP}
</defs>
{pines(215,0,90,150,'#123a2c',1,0.46)}
{pines(222,0,60,110,'#0c2b20',1,0.5)}
<rect x="0" y="214" width="806" height="12" fill="#0c2a1e"/>
<rect x="0" y="224" width="806" height="58" fill="url(#road)"/>
<rect x="0" y="224" width="806" height="3" fill="#e9e3cf" opacity=".55"/>
<rect x="0" y="279" width="806" height="3" fill="#e9e3cf" opacity=".55"/>
{''.join(f'<rect x="{x}" y="250" width="34" height="5" rx="2" fill="#f3b23a"/>' for x in range(10,806,62))}
<ellipse cx="250" cy="170" rx="120" ry="90" fill="url(#deerglow)"/>
<g transform="translate(190 100)">{DEER}</g>
<!-- сенсор толқындары -->
<g fill="none" stroke="#86e3a6" stroke-linecap="round">
 <path d="M470 138 a26 26 0 0 0 0 44" stroke-width="3.5" opacity=".95"/>
 <path d="M452 126 a44 44 0 0 0 0 68" stroke-width="3.5" opacity=".7"/>
 <path d="M434 114 a62 62 0 0 0 0 92" stroke-width="3.5" opacity=".45"/>
 <path d="M416 102 a80 80 0 0 0 0 116" stroke-width="3.5" opacity=".25"/>
</g>
<!-- белгі -->
<circle cx="520" cy="78" r="120" fill="url(#halo)"/>
<rect x="516" y="92" width="8" height="134" rx="2" fill="#c9c3b0"/>
<rect x="478" y="148" width="22" height="24" rx="4" fill="#2b3a33" stroke="#86e3a6" stroke-width="2.5"/>
<circle cx="489" cy="160" r="5" fill="#86e3a6"/>
<path d="M520 22 L568 106 L472 106 Z" fill="#f3b23a" stroke="#fff2c2" stroke-width="5" stroke-linejoin="round"/>
<rect x="516" y="50" width="8" height="32" rx="4" fill="#1d1a10"/><circle cx="520" cy="93" r="5" fill="#1d1a10"/>
<g transform="translate(552 128) rotate(-18)"><rect width="52" height="32" fill="#1f3c7a" stroke="#dfe6f2" stroke-width="2.5"/>
<path d="M13 0V32M26 0V32M39 0V32M0 11H52M0 21H52" stroke="#9fb6e6" stroke-width="1.2"/></g>
<path d="M548 150 L524 160" stroke="#c9c3b0" stroke-width="4"/>
<!-- көлік -->
<polygon points="672,238 520,212 520,280 672,262" fill="url(#beam)"/>
<g transform="translate(668 218)">
 <path d="M6 30 C6 20 14 16 26 15 L40 2 C44 -1 50 -2 58 -2 L104 -2 C112 -2 118 4 122 12 L130 16 C136 18 138 24 138 30 L138 40 L6 40 Z" fill="#0b1512" stroke="#3d5a4c" stroke-width="2"/>
 <path d="M46 4 L58 3 L58 15 L34 15 Z M64 3 L100 3 C106 3 110 8 112 15 L64 15 Z" fill="#20352c"/>
 <circle cx="34" cy="42" r="11" fill="#06100c" stroke="#3d5a4c" stroke-width="2"/><circle cx="112" cy="42" r="11" fill="#06100c" stroke="#3d5a4c" stroke-width="2"/>
 <ellipse cx="8" cy="26" rx="5" ry="4" fill="#fff4c4"/>
</g>
{flies(14,0,806,20,200)}
</svg>'''

footer=f'''<svg class="foot" viewBox="0 0 806 230" xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="none">
<defs><radialGradient id="fly2"><stop offset="0" stop-color="#e9f78a" stop-opacity=".7"/><stop offset="1" stop-color="#e9f78a" stop-opacity="0"/></radialGradient></defs>
{pines(200,0,110,190,'#103526',1,0.45)}
{pines(232,0,70,130,'#081c14',1,0.5)}
<rect x="0" y="225" width="806" height="10" fill="#081c14"/>
{flies(18,0,806,40,200).replace('url(#fly)','url(#fly2)')}
</svg>'''
skystars=f'<svg class="stars" viewBox="0 0 806 520">{stars(90,520)}<defs><radialGradient id="flyS"><stop offset="0" stop-color="#e9f78a" stop-opacity=".7"/><stop offset="1" stop-color="#e9f78a" stop-opacity="0"/></radialGradient></defs>{flies(10,0,806,0,520).replace("url(#fly)","url(#flyS)")}</svg>'

import sys
LIGHT=len(sys.argv)>1 and sys.argv[1]=='light'
if LIGHT:
    import re as _re
    def leaves(n,x0,x1,y0,y1):
        o=[]
        for _ in range(n):
            x=random.uniform(x0,x1); y=random.uniform(y0,y1); r=random.uniform(5,9); a=random.uniform(0,180)
            c=random.choice(['#6cbf5a','#9bcf4e','#f2b23a','#4fa866'])
            o.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({a:.0f})"><path d="M0 {-r} C{r*.8} {-r*.4} {r*.8} {r*.4} 0 {r} C{-r*.8} {r*.4} {-r*.8} {-r*.4} 0 {-r}Z" fill="{c}" opacity=".85"/><path d="M0 {-r} V{r}" stroke="#2d6b3a" stroke-width=".8" opacity=".5"/></g>')
        return ''.join(o)
    def kill_flies(t):
        return _re.sub(r'<circle cx="[^"]+" cy="[^"]+" r="[^"]+" fill="url\(#fly2?S?\)"/><circle cx="[^"]+" cy="[^"]+" r="[^"]+" fill="#f7f3c8"/>','',t)
    rep={'#123a2c':'#5daa6e','#0c2b20':'#3f8c55','#0c2a1e':'#3f8c55','#103526':'#79bf83','#081c14':'#4c9a5f',
         '#86e3a6':'#e8960f','#7fe3a0':'#5fd08a'}
    for k,v in rep.items():
        scene=scene.replace(k,v); footer=footer.replace(k,v)
    scene=scene.replace('stroke="#9ff2b0" stroke-width="12" opacity=".14"','stroke="#fff" stroke-width="16" opacity=".55"')
    scene=scene.replace('stroke="#9ff2b0" stroke-width="6" opacity=".22"','stroke="#0f5a2e" stroke-width="8" opacity="1"')
    scene=scene.replace('stroke="#d8ffe0" stroke-width="2.8"','stroke="#fff" stroke-width="3.4"').replace('fill="#d8ffe0"','fill="#0f5a2e"')
    scene=scene.replace('<ellipse cx="250" cy="170" rx="120" ry="90" fill="url(#deerglow)"/>','<ellipse cx="250" cy="170" rx="120" ry="90" fill="url(#deerglow)"/><ellipse cx="252" cy="160" rx="92" ry="78" fill="#fff" opacity=".35"/>')
    scene=kill_flies(scene)+''; footer=kill_flies(footer)
    scene=scene.replace('</svg>',leaves(8,0,806,40,190)+'</svg>')
    footer=footer.replace('</svg>',leaves(8,0,806,30,120)+'</svg>')
    def cloud(x,y,s):
        return f'<g transform="translate({x} {y}) scale({s})" fill="#fff" opacity=".92"><ellipse cx="0" cy="0" rx="46" ry="20"/><ellipse cx="-22" cy="-10" rx="24" ry="20"/><ellipse cx="14" cy="-18" rx="28" ry="24"/><ellipse cx="38" cy="-4" rx="20" ry="15"/></g>'
    skystars='<svg class="stars" viewBox="0 0 806 520">'+cloud(560,230,1.1)+cloud(700,330,.8)+cloud(470,120,.6)+cloud(90,300,.55)+'</svg>'

tpl=open('./banner_light.tpl.html' if LIGHT else './banner.tpl.html').read()
out=tpl.replace('{{SCENE}}',scene).replace('{{FOOT}}',footer).replace('{{STARS}}',skystars)
open('./banner_light.html' if LIGHT else './banner.html','w').write(out)
print('ok')
