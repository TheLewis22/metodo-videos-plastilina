"""Base comun de los Shorts del Imperio Inca en plastilina.
Cada video (polleria/, celular/) tiene su escenas.py que hace exec de este archivo,
define e1..e9 y luego exec de inca_fin.py. Reutiliza el personaje y las utilidades del video del centavo."""
_c=(next(p for p in Path(__file__).resolve().parents if (p/'centavo-3d').is_dir())/'centavo-3d'/'plasti_escenas.py').read_text(encoding='utf-8')
exec(_c[_c.index('from pathlib'):_c.index('# ---------- escenas')],globals())

# ---------- materiales andinos ----------
PIEDRA,PIEDRA2,PASTO,PASTO2,MONTE,MONTE2,TIERRA_,BARRO,CUY,CUYB,ASADO,CRUDO,PAPA,PAPA2,PAPA3,AJI,MAIZ,HOJA,LANA,MADERA,ORO2,PIEL2,BARBA=[clay(*a) for a in (
    ('piedra','#A39C90'),('piedra2','#8A8378'),('pasto','#79B556'),('pasto2','#5C9E4C'),('monte','#4F8F63'),('monte2','#3B7558'),('tierra','#B98A5B'),
    ('barro','#B8653A'),('cuy','#8B5A35'),('cuyb','#F3E7D3'),('asado','#A8501E'),('crudo','#F2A6A0'),('papa','#F2C744'),('papa2','#7B3F86'),('papa3','#C0503E'),
    ('aji','#F5A21B'),('maiz','#F7D23E'),('hoja','#9CC46A'),('lana','#F5F0E6'),('madera','#8A5A36'),('oro2','#F2B51E'),('piel2','#F4C6A6'),('barba','#3A2418'))]
for m in (ORO2,): setm(m,Metallic=.5,Roughness=.3)
FUEGO=mat('fuego',rgb('#FF7A1A'),glow=7); BRASA=mat('brasa',rgb('#FF4A10'),glow=3); PANTALLA=mat('pantalla',rgb('#3FA9F5'),glow=1.2)
HUMO=mat('humo',rgb('#E9E4DC'),rough=.9)
CH=['shirt','jeans']   # el chico viajero conserva su polo naranja

def suelo(m=None,y0=-12,y1=6.5):
    caja((0,(y0+y1)/2,-.3),(13,(y1-y0)/2,.3),m or TIERRA_,None,.2,.12)
def montana(x,y,h,w,m,pico=False):
    if pico: parts=chain((x,y,-1),(x+.25*w,y,h),w,w*.22,40)
    else: parts=[((x,y,h*.35),(w,w*.7,h*.75)),((x+w*.25,y,h*.75),(w*.55,w*.5,h*.4))]
    return masa(parts,m,max(.06,w*.06),3)
def terrazas(x,y,n,an=2.2,paso=.45,alto=.42,z0=0):
    for k in range(n):
        caja((x,y+k*paso,z0+alto*(k+.5)),(an-.1*k,paso*.6,alto*.5),PASTO if k%2 else PASTO2,None,.12)
        caja((x,y+k*paso-paso*.55,z0+alto*(k+.5)),(an-.1*k,.08,alto*.5),PIEDRA2,None,.06)
def muro(x0,x1,y,filas=3,b=.42,m=(PIEDRA,PIEDRA2)):
    for f in range(filas):
        x=x0+(b*.5 if f%2 else 0)
        while x<x1:
            w=rnd(.36,.52); caja((x+w/2,y,b*(f+.5)),(w/2-.02,.28,b/2-.02),m[(f+int(x*3))%2],None,.09); x+=w
def andes(cielo_hex='#8FCBE3',brillo=1,picos=True):
    ciclo(cielo_hex,brillo=brillo); suelo(); nubes(7.4)
    montana(-4.6,6.6,7.5,3.2,MONTE); montana(4.8,7,8.5,3.4,MONTE2); montana(.2,8.2,6.5,3.8,MONTE2)
    if picos: montana(1.9,6.2,8,1.3,MONTE,True)
def machu():
    andes('#9AD0E6'); terrazas(-3.6,3.2,5); terrazas(3.4,3.4,4)
    muro(-2.6,2.6,5.2,3)
    for x in (-1.6,1.6): caja((x,5.2,1.6),(.75,.3,.08),PIEDRA2,None,.05)   # dinteles
    montana(1.0,6.4,9,1.5,MONTE,True)

# ---------- gente de la epoca ----------
_CACHE={}
def _m(k,f):
    if k not in _CACHE: _CACHE[k]=f()
    return _CACHE[k]
class Inca:
    def __init__(s,p,tun,size=.55,piel=None,giro=0):
        size*=1.8; piel=piel or M['skin']; s.h=h=obj(p); scale(h,size); h.rotation_euler.z=giro; s.p0=V(p); s.size=size
        obj(Z,h,_m(('cuerpo',tun.name),lambda:fija(pieza([((0,0,.62),(.46,.36,.62)),((0,0,1.08),(.4,.31,.3))],tun,.04,3))))
        obj(Z,h,_m('franja',lambda:fija(pieza([((x*.14,-.34,.62),(.07,.03,.07)) for x in range(-2,3)],M['gold'],.02,1))))
        obj(Z,h,_m(('pies',piel.name),lambda:fija(pieza(chain((-.16,0,.1),(-.16,-.08,-.05),.11,.12)+chain((.16,0,.1),(.16,-.08,-.05),.11,.12),piel,.03,2))))
        s.cab=c=obj((0,0,1.32),h)
        obj(Z,c,_m(('cara',piel.name),lambda:fija(pieza([((0,0,.32),(.36,.32,.38)),((0,-.3,.28),(.07,.06,.07))],piel,.03,3))))
        obj(Z,c,_m('pelo',lambda:fija(pieza([((0,.06,.46),(.39,.35,.3)),((0,.12,.25),(.38,.3,.3))]+[((x*.09,-.24,.58),(.08,.1,.07)) for x in range(-3,4)],NEGRO,.03,2))))
        obj(Z,c,_m('vincha',lambda:fija(pieza([((.35*cos(a*pi/10),.32*sin(a*pi/10),.5),.05) for a in range(20)],ROJO,.025,2))))
        s.ojos=[ell((i*.12,-.31,.36),(.05,.025,.065),M['pupil'],c) for i in (-1,1)]
        s.cejas=[ell((i*.12,-.32,.47),(.07,.02,.02),NEGRO,c,(0,i*.2,0)) for i in (-1,1)]
        s.boca=ell((0,-.33,.17),(.08,.02,.04),M['mouth'],c)
        s.brazos=[]
        for i in (-1,1):
            b=obj((i*.42,0,1.15),h); obj(Z,b,_m(('brazo',tun.name,piel.name,i),lambda i=i:fija(pieza(chain(Z,(i*.08,0,-.32),.13,.13)+chain((i*.08,0,-.32),(i*.1,-.02,-.62),.1,.09)+[((i*.1,-.02,-.68),.1)],piel,.03,2))))
            obj(Z,b,_m(('manga',tun.name,i),lambda i=i:fija(pieza(chain(Z,(i*.05,0,-.22),.16,.15),tun,.03,2)))); s.brazos.append(b)
    def mano(s,j):   # punta del brazo en mundo
        bpy.context.view_layer.update(); return s.brazos[j].matrix_world@V((-.1+.2*j,-.02,-.7))
    def pose(s,t,J,brazo=((0,0),(0,0)),salta=0,boca=0,cejas=0,ojos=1,dx=0,dz=0,incl=0,cz=0):
        s.h.location=s.p0+V((dx+J(.01),0,dz+salta*abs(sin(7*t))))
        s.h.rotation_euler.x=incl; s.cab.rotation_euler=(J(.03),J(.03),cz)
        for b,(ax,ay),i in zip(s.brazos,brazo,(-1,1)): b.rotation_euler=(ax+J(.03),-i*ay,0)
        s.boca.scale=(.08+.04*boca,.02,.04+.11*boca)
        for c,i in zip(s.cejas,(-1,1)): c.location.z=.47+.06*abs(cejas); c.rotation_euler.y=i*.2*(-1 if cejas<0 else 1)*(1+2*abs(cejas))
        for o in s.ojos: o.scale=(.05*ojos,.025,.065*max(.12,ojos))
def mascapaicha(p):   # el Inca: borla roja, orejeras de oro y pluma
    c=p.cab; ell((0,-.36,.52),(.2,.04,.07),ROJO,c)
    for i in (-1,1): ell((i*.37,0,.3),(.04,.11,.11),ORO2,c)
    masa(chain((0,.05,.7),(.06,.1,1.15),.07,.03),MARFIL,.02,2,c)
    obj(Z,c,_m('corona',lambda:fija(pieza([((.36*cos(a*pi/10),.33*sin(a*pi/10),.55),.06) for a in range(20)],ORO2,.025,2))))
def conquistador(p):
    c=p.cab; masa([((0,.02,.6),(.42,.4,.24)),((0,0,.48),(.62,.55,.05))]+chain((0,-.2,.75),(0,.25,.75),.05,.05),ACERO,.025,3,c)
    masa([((0,-.3,.1),(.2,.12,.16)),((0,-.33,-.05),(.12,.08,.12))]+chain((-.1,-.33,.22),(-.22,-.3,.26),.04,.02)+chain((.1,-.33,.22),(.22,-.3,.26),.04,.02),BARBA,.02,2,c)

# ---------- cosas ----------
def cuy(p,m=None,g=None,s=.5):
    o=obj(p,g); scale(o,s); m=m or CUY
    masa([((0,0,0),(.55,.36,.34)),((-.5,0,.05),(.3,.28,.27))],m,.03,4,o)
    if m==CUY: masa([((.15,-.2,.05),(.25,.18,.2))],CUYB,.03,2,o)
    for i in (-1,1): ell((-.6,i*.18,.28),(.07,.04,.08),CRUDO if m!=ASADO else ASADO,o); ell((-.75,i*.12,.1),(.04,.04,.045),M['pupil'],o)
    ell((-.82,0,0),(.05,.05,.04),CRUDO,o); return o
def parrilla(p,g=None):
    o=obj(p,g); caja(Z,(.75,.35,.22),NEGRO,o,.08)
    BR=[ell((rnd(-.6,.6),rnd(-.25,.25),.22),rnd(.07,.11),BRASA,o) for _ in range(14)]
    for x in range(-3,4): tubo((x*.2,-.3,.3),(x*.2,.3,.3),.025,ACERO,o)
    LL=[ell((rnd(-.5,.5),rnd(-.1,.1),.45),(.1,.1,.22),FUEGO,o) for _ in range(7)]
    luz=bpy.data.lights.new('brasa','POINT'); luz.energy=120; luz.color=(1,.5,.2); obj((0,0,.8),o,luz)
    return o,LL
def llamas(LL,t,J,f=1):
    for k,l in enumerate(LL): l.scale=(.1*f,.1*f,max(.01,(.18+.08*sin(13*t+k*2))*f+J(.03)))
def humo(n=6): return [(ell(Z,1,HUMO),rnd(0,1),rnd(-.3,.3)) for _ in range(n)]
def humea(HU,c,t,on=True):
    for o,f,dx in HU:
        u=(t*.7+f)%1; o.hide_render=not on; o.location=(c[0]+dx+.2*sin(5*u+f*9),c[1],c[2]+1.6*u); scale(o,.12+.25*u*(1-u)*2)
def olla(p,g=None):
    o=obj(p,g); masa([((0,0,.35),(.5,.5,.42)),((0,0,.72),(.36,.36,.08))]+[((i*.52,0,.55),(.1,.08,.06)) for i in (-1,1)],BARRO,.03,4,o); ell((0,0,.75),(.3,.3,.04),NEGRO,o); return o
def papas(p,n=9,g=None,r=.5):
    o=obj(p,g)
    for k in range(n):
        a=k*2.4; u=sqrt((k+.5)/n)*r; ell((u*cos(a),u*sin(a)*.6,.08+.06*(n-k)/n),(rnd(.1,.15),rnd(.08,.11),rnd(.08,.1)),(PAPA,PAPA2,PAPA3)[k%3],o,(0,0,rnd(0,3)))
    return o
def plato(p,g=None,salsa=True):
    o=obj(p,g); masa([((0,0,0),(.55,.4,.06)),((0,0,.04),(.5,.36,.05))],MARFIL,.025,3,o)
    for k in range(4): ell(((k-1.5)*.2,rnd(-.08,.08),.12),(.13,.1,.09),PAPA,o)
    if salsa: masa([((x*.2,0,.19),(.17,.13,.04)) for x in (-1.5,-.5,.5,1.5)],AJI,.02,2,o)
    ell((.3,-.15,.22),(.06,.05,.03),HOJA,o); return o
def gallina(p,g=None,s=.5):
    o=obj(p,g); scale(o,s)
    masa([((0,0,0),(.45,.35,.4)),((-.35,0,.42),(.24,.22,.25)),((.35,0,.25),(.15,.25,.3))],MARFIL,.03,4,o)
    masa([((-.38+.08*k,0,.7+.04*sin(k)),.07) for k in range(3)],ROJO,.02,2,o); ell((-.6,0,.42),(.1,.05,.05),M['gold'],o)
    for i in (-1,1): ell((-.42,-.22*i,.48),(.035,.02,.04),M['pupil'],o)
    return o
def equis(p,g=None,s=.9):
    o=obj(p,g)
    for a in (.785,-.785): x=caja(Z,(s,.08,.13),ROJO,o,.08); x.rotation_euler.y=a
    return o
def globo_txt(p,g=None,s=1):
    o=obj(p,g); scale(o,s); masa([((x*.45,0,.05*abs(x)),(.62,.2,.55)) for x in (-1,0,1)],MARFIL,.05,4,o)
    for k,(x,z,r) in enumerate(((.55,-.75,.16),(.85,-1.05,.1))): ell((x,0,z),r,MARFIL,o)
    return o
def celular(p,g=None,s=1,texto=None,col=None):
    o=obj(p,g); scale(o,s); caja(Z,(.34,.05,.66),NEGRO,o,.08,.03)
    pa=caja((0,-.05,0),(.29,.02,.6),col or PANTALLA,o,.04,.02)
    t=letra(texto,(0,-.09,.1),.48,MARFIL,o) if texto else None
    return o,pa,t
def flash(t,h,d=.25): return max(0,1-abs(t-h)/d)
