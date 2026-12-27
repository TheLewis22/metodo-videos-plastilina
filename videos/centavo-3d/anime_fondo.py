"""Fondo pintado (gouache) para el estilo 5 y composicion con el personaje."""
import numpy as np, random, math
from PIL import Image, ImageDraw, ImageFilter
random.seed(4); W,H=1080,1920
def mez(a,b,t): return tuple(int(x+(y-x)*t) for x,y in zip(a,b))
im=Image.new("RGB",(W,H)); d=ImageDraw.Draw(im)
par=[(0,(30,104,196)),(.35,(74,158,228)),(.62,(158,214,240)),(.78,(255,232,200))]
def cielo(t):
    for (a,c),(b,e) in zip(par,par[1:]):
        if t<=b: return mez(c,e,(t-a)/(b-a))
    return par[-1][1]
for y in range(H): d.line([(0,y),(W,y)],fill=cielo(y/H))
def dab(x,y,rx,ry,c,a,ang=0):   # pincelada translucida
    s=int(max(rx,ry)*2+4); t=Image.new("L",(s,s)); ImageDraw.Draw(t).ellipse((s/2-rx,s/2-ry,s/2+rx,s/2+ry),fill=a); t=t.rotate(ang,Image.BICUBIC)
    im.paste(Image.new("RGB",(s,s),c),(int(x-s/2),int(y-s/2)),t)
for _ in range(1500):
    y=random.uniform(0,H*.8); c=cielo(y/H); j=random.randint(-9,9); dab(random.uniform(0,W),y,random.uniform(60,190),random.uniform(9,26),tuple(max(0,min(255,v+j)) for v in c),70,random.uniform(-8,8))
def cumulo(cx,base,ancho,alto,esc=1):
    bolas=[]
    for _ in range(int(85*esc)):
        u=random.uniform(-1,1); top=(1-abs(u)**1.7)*(.75+.25*math.sin(u*7+cx)); v=random.random()**.8*top
        bolas.append((cx+u*ancho,base-v*alto,(.10+.13*(1-v))*ancho*random.uniform(.8,1.3),v))
    bolas.sort(key=lambda b:-b[3])
    for x,y,r_,v in bolas:
        for capa in range(9):      # sombra azul abajo-derecha, luz calida arriba-izquierda
            t=capa/8; rr=r_*(1-.72*t)
            col=mez(mez((158,192,226),(214,229,242),v),mez((255,244,226),(255,255,252),v),t**.7)
            dab(x-r_*.34*t,y-r_*.40*t,rr,rr*.9,col,90 if capa else 170)
        for _ in range(3):
            a=random.uniform(2.6,5.2); dab(x+math.cos(a)*r_*.75,y+math.sin(a)*r_*.72,r_*.2,r_*.14,(255,253,246),110,random.uniform(0,180))
    for _ in range(60): dab(cx+random.uniform(-1,1)*ancho,base+random.uniform(-12,26),random.uniform(50,120),random.uniform(7,18),(176,205,232),110)
cumulo(880,1150,470,760,1.5); cumulo(120,1180,430,560,1.3); cumulo(500,1230,520,300,1); cumulo(230,330,230,120,.5); cumulo(900,250,170,80,.4)
# montanas, colinas y pueblo
def loma(y0,amp,f,fase,c1,c2,n,tam):
    yy=lambda x: y0-amp*math.sin(x/W*f+fase)-amp*.3*math.sin(x/W*f*2.7+fase)
    ImageDraw.Draw(im).polygon([(0,H)]+[(x,yy(x)) for x in range(0,W+1,6)]+[(W,H)],fill=c1)
    for _ in range(n):
        x=random.uniform(0,W); k=random.random(); y=yy(x)+6+k*330; dab(x,y,tam*random.uniform(.6,1.5),tam*.45,mez(c2,c1,min(1,k*1.3+random.uniform(-.2,.2)) if k*1.3<1 else 1),150,random.uniform(-30,30))
loma(1240,50,5,.4,(120,164,204),(160,196,222),500,36)
loma(1330,46,6,2.2,(70,140,130),(120,188,146),900,30)
g=ImageDraw.Draw(im)
for x in list(range(30,330,62))+list(range(770,1060,58)):
    y=1378+random.randint(-14,14); w=random.randint(36,50); h=random.randint(30,44)
    g.rectangle((x,y-h,x+w,y+20),fill=(250,238,214)); g.rectangle((x+w*.62,y-h,x+w,y+20),fill=(206,196,204)); g.polygon([(x-7,y-h),(x+w/2,y-h-28),(x+w+7,y-h)],fill=random.choice([(222,104,76),(198,84,70),(232,136,84)])); g.rectangle((x+9,y-h+12,x+19,y-h+24),fill=(92,122,156))
loma(1400,34,7,.9,(74,156,72),(168,214,92),1500,24)
im=im.filter(ImageFilter.ModeFilter(9)).filter(ImageFilter.GaussianBlur(.8))
rng=np.random.default_rng(2); pap=np.asarray(Image.fromarray((rng.random((H//2,W//2))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))).astype(float)-127
a=np.asarray(im).astype(float)+pap[...,None]*.06
im=Image.fromarray(a.clip(0,255).astype(np.uint8)); im.save("muestras/fondo_anime.png")
p=Image.open("muestras/5.png").convert("RGBA")
# halo de luz suave detras del personaje + rayo calido encima
al=p.getchannel("A").filter(ImageFilter.GaussianBlur(26)).point(lambda v:int(v*.38)); im.paste(Image.new("RGB",im.size,(255,246,214)),(0,0),al)
im.paste(p,(0,0),p)
luz=Image.new("L",(W,H)); ld=ImageDraw.Draw(luz)
for x0,an,v in ((-60,170,34),(210,110,24),(430,200,22)): ld.polygon([(x0,-10),(x0+an,-10),(x0+an+760,H),(x0+500,H)],fill=v)
im.paste(Image.new("RGB",im.size,(255,240,196)),(0,0),luz.filter(ImageFilter.GaussianBlur(30)))
im.save("muestras/5_final.png")
