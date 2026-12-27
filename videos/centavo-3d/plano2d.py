"""Estilo 4: ilustracion vectorial plana (SVG) -> muestras/4.png con Edge sin ventana."""
import ast, math, random, subprocess, time
from pathlib import Path
random.seed(11)
src=Path('escenas.py').read_text(encoding='utf-8-sig'); i=src.index('lands=['); lands=ast.literal_eval(src[i+6:src.index('def globe(')].strip())
O=[]; a=O.append
def circ(x,y,r,f,e=''): a(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{f}" {e}/>')
def pth(d,f='none',e=''): a(f'<path d="{d}" fill="{f}" {e}/>')
def tr(d,c,w): pth(d,e=f'stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"')
INK='#2B1B5A'
a('<rect width="1080" height="1920" fill="#6C3BFF"/>')
for k in range(18):       # rayos
    t0,t1=math.radians(k*20),math.radians(k*20+10)
    pth(f'M540 800L{540+2200*math.cos(t0):.0f} {800+2200*math.sin(t0):.0f}L{540+2200*math.cos(t1):.0f} {800+2200*math.sin(t1):.0f}Z','#7D50FF')
# globo con continentes reales en proyeccion ortografica
R,gx,gy=430,540,790; circ(gx,gy,R+26,'#8F68FF'); a(f'<clipPath id="g"><circle cx="{gx}" cy="{gy}" r="{R}"/></clipPath>'); circ(gx,gy,R,'#19C3FB')
a('<g clip-path="url(#g)">')
for pol in lands:
    P=[]
    for (x1,y1),(x2,y2) in zip(pol,pol[1:]+pol[:1]):
        for q in range(6):
            lo,la=math.radians(x1+(x2-x1)*q/6+62),math.radians(y1+(y2-y1)*q/6); z=math.cos(la)*math.cos(lo)
            x,y=math.cos(la)*math.sin(lo),math.sin(la)
            if z<0: n=math.hypot(x,y) or 1; x,y=x/n*1.02,y/n*1.02
            P.append((gx+R*x,gy-R*y,z))
    if any(p[2]>0 for p in P): pth('M'+'L'.join(f'{p[0]:.1f} {p[1]:.1f}' for p in P)+'Z','#2EE59D','stroke="#2EE59D" stroke-width="16" stroke-linejoin="round"')
pth(f'M{gx+R} {gy-R}V{gy+R}H{gx-120}A{R*1.15:.0f} {R*1.15:.0f} 0 0 0 {gx+R-70} {gy-R}Z','#2B1B5A','opacity=".14"'); a('</g>')
for x,y,s in ((90,560,1),(930,470,1.1),(60,1010,.8),(1000,960,.9),(820,120,.8),(190,130,.7)):
    a(f'<g transform="translate({x} {y}) scale({s})"><rect x="-130" y="-6" width="260" height="62" rx="31" fill="#fff"/><circle cx="-40" cy="-8" r="52" fill="#fff"/><circle cx="36" cy="-22" r="66" fill="#fff"/><rect x="-130" y="28" width="260" height="28" rx="14" fill="#DCD2FF"/></g>')
def coin(x,y,r,sq=1,rot=0):
    a(f'<g transform="translate({x:.0f} {y:.0f}) rotate({rot:.0f}) scale({sq:.2f} 1)">'); circ(r*.13/max(sq,.4),0,r,'#F08A00'); circ(0,0,r,'#FFC61A'); circ(0,0,r*.76,'#FFE066')
    a(f'<text y="{r*.40:.1f}" font-size="{r*1.12:.1f}" text-anchor="middle" fill="#F08A00">¢</text></g>')
n=0
while n<46:
    x,y=random.uniform(20,1060),random.uniform(20,1300)
    if (290<x<790 and 520<y<1400) or (40<x<1040 and 215<y<420): continue
    coin(x,y,random.uniform(30,52),random.choice((1,.8,.55,.3)),random.uniform(-35,35)); n+=1
# montana de monedas
pth('M-40 1920V1700Q200 1370 540 1350Q880 1370 1120 1700V1920Z','#F08A00')
filas=[]
for y in range(1385,2000,52):
    an=min(620,math.sqrt(max(0,(y-1340)/560))*640)
    for k in range(-9,10):
        x=540+k*88+(44 if (y//52)%2 else 0)
        if abs(x-540)<an: filas.append((x+random.uniform(-9,9),y+random.uniform(-7,7)))
for x,y in filas: coin(x,y,random.uniform(50,57),1,random.uniform(-25,25))
# ---- chico ----
S,SD,PO,POD,JE,JED,PE='#FFC49B','#F5A67A','#FF6B1A','#E04F05','#2457E6','#1A41B4','#5B2A16'
for q in (-1,1):
    tr(f'M{540+q*38} 1180L{540+q*56} 1350',JE if q<0 else JED,86)
    x=540+q*66; pth(f'M{x-58} 1398Q{x-62} 1340 {x} 1338Q{x+62} 1340 {x+58} 1398Z','#fff'); a(f'<rect x="{x-64}" y="1388" width="128" height="20" rx="10" fill="#FF6B1A"/>')
for q in (-1,1):   # brazos
    tr(f'M{540+q*95} 1010Q{540+q*215} 1060 {540+q*268} 880',S if q<0 else SD,56)
    hx,hy=540+q*276,846; circ(hx,hy,42,S if q<0 else SD)
    for dx,dy in ((-40,-62),(-12,-82),(20,-78),(46,-52)): tr(f'M{hx+q*dx*.4:.0f} {hy-14}L{hx+q*dx:.0f} {hy+dy}',S if q<0 else SD,24)
    tr(f'M{hx-q*18} {hy+8}L{hx-q*58} {hy-18}',S if q<0 else SD,24)
    tr(f'M{540+q*88} 1008L{540+q*168} 1032',PO if q<0 else POD,92)
pth('M452 975Q540 940 628 975Q662 1090 648 1200Q540 1226 432 1200Q418 1090 452 975Z',PO); pth('M560 950Q600 955 628 975Q662 1090 648 1200Q612 1212 560 1214Q600 1080 560 950Z',POD)
a('<rect x="506" y="920" width="68" height="66" rx="30" fill="#F5A67A"/>')
pth('M478 962L540 1022L520 950Z','#FFE7D6'); pth('M602 962L540 1022L560 950Z','#FFD3B5'); circ(540,1050,6,'#fff'); circ(540,1082,6,'#fff')
for q in (-1,1): circ(540+q*168,782,36,S if q<0 else SD); circ(540+q*168,782,17,SD if q<0 else '#E58F62')
a('<clipPath id="c"><path d="M376 740Q376 590 540 590Q704 590 704 740Q704 950 540 950Q376 950 376 740Z"/></clipPath><g clip-path="url(#c)"><rect x="370" y="580" width="340" height="380" fill="#FFC49B"/><path d="M640 570Q690 800 560 960H720V570Z" fill="#F5A67A"/></g>')
for q in (-1,1):
    x=540+q*68; a(f'<ellipse cx="{x}" cy="778" rx="45" ry="54" fill="#fff"/>'); circ(x-q*4,772,27,PE); circ(x-q*4,772,15,'#1B0C22'); circ(x-q*4-9,761,9,'#fff')
    tr(f'M{x-34} {704+(-q)*4}Q{x} {678} {x+34} {704+q*4}',PE,15); a(f'<ellipse cx="{540+q*112}" cy="848" rx="25" ry="14" fill="#FF8A73"/>')
a('<ellipse cx="540" cy="822" rx="15" ry="11" fill="#F0936A"/>')
a('<clipPath id="b"><path d="M492 862Q540 846 588 862Q594 934 540 936Q486 934 492 862Z"/></clipPath><g clip-path="url(#b)"><rect x="480" y="840" width="120" height="110" fill="#7A1230"/><rect x="480" y="840" width="120" height="30" fill="#fff"/><circle cx="540" cy="944" r="36" fill="#FF6F7F"/></g>')
pth('M366 760Q340 610 440 560Q430 520 480 528Q520 488 566 520Q620 486 650 540Q706 538 700 590Q746 640 714 760Q700 742 694 690Q672 682 660 650Q628 676 596 646Q556 684 520 648Q486 684 450 654Q430 690 394 690Q380 728 366 760Z',PE)
pth('M440 590Q500 540 570 560',e='stroke="#8A4A28" stroke-width="15" stroke-linecap="round"'); pth('M610 572Q640 580 652 604',e='stroke="#8A4A28" stroke-width="15" stroke-linecap="round"')
# contador
for dx,c in ((10,INK),(0,'#FFE03A')):
    a(f'<text x="540" y="{352+dx}" font-size="136" textLength="940" lengthAdjust="spacingAndGlyphs" text-anchor="middle" fill="{c}" stroke="{INK}" stroke-width="34" stroke-linejoin="round" paint-order="stroke">$82.000.000</text>')
Path('muestras/4.html').write_text('<!doctype html><meta charset="utf-8"><style>*{margin:0}svg{display:block}text{font-family:"Arial Black"}</style><svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">'+''.join(O)+'</svg>',encoding='utf-8')
edge=next(p for p in (r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',r'C:\Program Files\Google\Chrome\Application\chrome.exe') if Path(p).exists())
t=time.time(); subprocess.run([edge,'--headless','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1','--window-size=1080,1920',f'--screenshot={Path("muestras/4.png").resolve()}',Path('muestras/4.html').resolve().as_uri()],check=True,capture_output=True)
print('2D',round(time.time()-t,2),'s con arranque del navegador')
