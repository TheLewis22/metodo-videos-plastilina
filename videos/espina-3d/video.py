"""La espina en la garganta, en plastilina: 14 planos.  Usa render.py (pone PLANO y la escena).
Reutiliza semilla-3d/cuerpo.py y trozos de semilla-3d/video.py y moneda-3d/video.py.
Pruebas: POSES="0,.5" (fracciones), PCT=40, SAL=carpeta, HASTA=n poses, VISTA=A|B (arranque: la espina cae al lado | viene desde la camara)."""
import os, sys
from pathlib import Path
__file__=str(Path(__file__).resolve()); RAIZ=Path(__file__).parent.parent; sys.path.insert(0,str(Path(__file__).parent))
import planos
exec((RAIZ/'inca'/'inca_base.py').read_text(encoding='utf-8'),globals())
def trozo(f,a,b=None):   # texto de otro video entre dos marcas
    s=(RAIZ/f).read_text(encoding='utf-8'); i=s.index(a); return s[i:s.index(b,i) if b else None]
exec(trozo('nvidia/video.py','# ---------- materiales','# ---------- actuacion'),globals())
PLANO=os.environ['PLANO']; IDX=[f for _,_,f in planos.PLANOS].index(PLANO); assert planos.PLANOS[IDX][0]==N
C0,C1=planos.CORTES[IDX:IDX+2]; DUR=(C1-C0)/PPS     # q() y boca() usan C0: el tiempo t es relativo al plano
random.seed(600+IDX)
chico=None; VUELO=[None]
exec((RAIZ/'semilla-3d'/'cuerpo.py').read_text(encoding='utf-8'),globals())
exec(trozo('semilla-3d/video.py','def doctor(','def f1()')+trozo('moneda-3d/video.py','def destello(','def chispas('),globals())

GAR,GAR2,GAR3,AMI,AMI2,PAN,MIGA,HUESO,MUS,MUS2,TUBOA,FONDOC,PEZ,PEZ2,NOCHE2,MANTEL,ESO,ESO2=[clay(*a) for a in (('gar','#D4587E'),('gar2','#A83A63'),('gar3','#F08FA6'),('ami','#E88A5A'),('ami2','#F6C08A'),('pan','#D08A35'),('miga','#F8E2B0'),('hueso','#FBF7EA'),
    ('mus','#C4484A'),('mus2','#E27A6C'),('tuboa','#4C74C9'),('fondoc','#5B2338'),('pez','#7FB3C8'),('pez2','#D7ECF2'),('noche2','#24345E'),('mantel','#F4F0E4'),('eso','#A96BB0'),('eso2','#7C4488'))]
setm(HUESO,Roughness=.35,Emission_Strength=.12)

# ---------- espina, pan ----------
def espina(s=1,g=None):   # punta en el origen, cola hacia +Z
    o=obj(Z,g); scale(o,s); masa(chain((0,0,0),(.13,0,1.4),.025,.1,22)+chain((.13,0,1.4),(0,0,2.9),.1,.12,18)+[((0,0,3.0),(.24,.2,.17))],HUESO,.022,2,o)
    for k in range(3):
        for i in (-1,1): z=1.75+.42*k; masa(chain((.09-.03*k,0,z),(i*(.52-.07*k),0,z+.42),.07,.025,9),HUESO,.02,2,o)
    return o
def apunta(o,p,d): o.location=V(p); o.rotation_mode='QUATERNION'; o.rotation_quaternion=V(d).normalized().to_track_quat('Z','Y')
def barra(p,s=1,g=None):   # pan de barra a lo largo de X, cortes arriba
    o=obj(p,g); scale(o,s); masa(chain((-1.5,0,0),(0,0,.08),.42,.6,12)+chain((0,0,.08),(1.5,0,0),.6,.42,12),PAN,.045,4,o)
    for k in range(5): masa(chain((-1.15+.52*k,-.45,.18),(-.95+.52*k,-.12,.62),.07,.09,7),MIGA,.025,2,o)
    return o
def bola(p,s=1,g=None):   # hogaza redonda con cruz
    o=obj(p,g); scale(o,s); masa([(Z,(1.05,.95,.9)),((0,0,.15),(.85,.8,.85))],PAN,.05,4,o)
    for a in (.7,-.7): path([(.62*u*cos(a),-.93*sqrt(max(.05,1-.55*u*u)),.1+.62*u*sin(a)) for u in np.linspace(-1,1,11)],.075,MIGA,o)
    return o
def linterna(): 
    o=obj(Z); tubo((0,.45,0),(0,-.1,0),.12,NEGRO,o); masa([((0,-.22,0),(.2,.16,.2))],M['gold'],.025,2,o); ell((0,-.37,0),(.16,.04,.16),LUZ,o); l=bpy.data.lights.new('lin','SPOT'); l.energy=1500; l.color=(1,.94,.78); l.spot_size=.75; l.spot_blend=.4; l.shadow_soft_size=.08; return o,obj((0,-.45,0),o,l)
def alumbra(L_,p,m): o,l=L_; o.location=V(p); d=(V(m)-V(p)).normalized(); o.rotation_euler=d.to_track_quat('-Y','Z').to_euler(); l.rotation_euler=(pi/2,0,pi)   # el foco mira a -Y local
CORRE=lambda k:dict(mIx=-1.0,mDx=1.0,mIy=-.6,mDy=-.6,mIz=2.4 if k%2 else 1.4,mDz=1.4 if k%2 else 2.4)

# ---------- 0: garganta ----------
def garganta(viento=False):
    luces('#5A1838',.75,.25); pon=tunel(GAR,-7,11,lambda y,a,t:2.9+.13*np.maximum(y,0)+.22*np.sin(4*a+.8*y)+.13*np.sin(2*pi*(y+(6*t if viento else .5*t))/1.9),lambda y,t:((.12*np.sin(9*t) if viento else 0)+0*y,3.0+.05*np.maximum(y,0)),130)
    ell((0,12,3.6),(5.5,.3,5.5),mat('luzgar',rgb('#FFD9B0'),glow=.9)); masa([((x*.6,7.2,8.0-.35*abs(x)),(.7,.7,1.5)) for x in range(-6,7)],GAR2,.09,3)
    uv=masa(chain((0,0,0),(0,0,-1.3),.42,.3)+[((0,0,-1.65),(.46,.42,.5))],GAR3,.05,4,None,(0,6.4,7.3)); [masa([((i*2.75,3.4,2.6),(.75,1.0,1.25)),((i*2.55,3.0,3.1),(.6,.6,.6))],AMI,.06,3) for i in (-1,1)]
    punto((0,7,4.2),900,(1,.85,.65),radio=.6); punto((0,-3.8,4.2),200,(1,.88,.8)); return pon,uv
def a1():
    global chico; B_=os.environ.get('VISTA','A')=='B'; pon,uv=garganta(); chico=Chico(.8); e=espina(1.15); h=.3; PV=polvo(8); pa=q('pan'); bo=bola(Z,1.5); d=V((.12,.25,1)) if not B_ else V((.25,-1,.55)); tip=V((1.05,.2 if not B_ else .6,.35 if not B_ else 1.6)); cam(7.6,3.1,0,-.2,None,26)
    X=dict(x=-.75,y=-.2,z=.3); CL=[K(0,X,GRI,ARR,cz=.35,mx=.07,s=1.05,lado=-.1),K(h,X,GRI,CACH,cz=.3,mx=.07,s=.82),K(h+.28,X,GRI,ARR,z=.75,s=1.12,lado=-.14),K(h+.6,X,GRI,CACH,cz=.45,mx=.08,s=.95),K(1.4,X,MIE,HOMB,cz=.45,mx=.08,s=1.03),K(pa-.1,X,MIE,HOMB,cz=-.1,mz=.08,s=.96),K(pa+.3,X,MIE,HOMB,cz=.15,mz=.09,s=1.05),K(DUR,X,MIE,HOMB,cz=-.1,s=1.0)]
    def est(t,J):
        pon(t); u=min(1,.5+.5*t/h); w=exp(-5*max(0,t-h))*sin(38*(t-h))*(t>h); apunta(e,tip+d.normalized()*2.9*(1-u),d+V((.16*w,0,0))); golpe(t,h,.16); puf(PV,t-h,(1.0,-.1,.45),.2,.6)
        a=ease((t-pa+.1)/.45); bo.location=(-.15,8.5-3.2*a,9.5-4.0*a); bo.rotation_euler=(0,.3*sin(3*t),0); oculta(bo,t<pa-.1); uv.rotation_euler.y=.25*sin(8*t)*(1 if t<1 else .4)
    return CL,est
# ---------- 1: cueva de la amigdala, y mas abajo ----------
def b1():
    global chico; ciclo('#4A2030',brillo=.42); cam(8.2,3.3,0,.8,1.6); pared(3.2,GAR2,5,6); caja((0,0,-.2),(5,4,.25),GAR2,None,.1,.09); chico=Chico(.78); aq=q('aqui')
    masa([((.75,1.9,3.0),(1.55,1.1,1.75)),((.9,1.6,4.3),(1.1,.9,.9))]+[((.75+1.35*cos(a)*sin(b_),1.9-1.0*sin(b_)*0-1.0*cos(b_),3.0+1.6*sin(a)*sin(b_)),.33) for a,b_ in [(k*2.4,.35+1.0*sqrt(k/26)) for k in range(26)]],AMI,.055,4)
    [ell((.75+x,.72,3.0+z),(.15,.1,.2),FONDOC) for x,z in ((-.7,.5),(.1,1.1),(.75,.2),(-.35,-.75),(.55,-.8))]; [masa([((i*2.6+.1*sin(z*2),1.4,z),(.55,.8,.55)) for z in np.arange(0,8,.55)],GAR,.06,3) for i in (-1,1)]
    for k in range(9): masa(chain((-2.3+.58*k,1.6,8.0),(-2.3+.58*k,1.5,6.9-.35*(k%3)),.28,.12),GAR3,.04,3)
    e=espina(.8); apunta(e,(1.05,.75,3.05),(.55,-.9,.75)); L_=linterna(); X=dict(x=-1.0,y=-.9,giro=.3)
    CL=[K(0,X,HOMB,mDx=.95,mDy=-.8,mDz=1.75,cz=.3),K(aq-.05,X,HOMB,mDx=.95,mDy=-.7,mDz=1.9,cz=.35,mx=.07),K(aq+.15,X,GRI,ARR,mDx=.95,mDy=-.7,mDz=1.95,s=1.12,cz=.4,mx=.08),K(aq+.5,X,MIE,HOMB,mDx=.95,mDy=-.7,mDz=1.95,s=.96,cz=.4,mx=.08),K(DUR,X,MIE,HOMB,mDx=.95,mDy=-.7,mDz=1.95,s=1.02,cz=.4,mx=.08)]
    def est(t,J):
        k=actua(t,CL); v=ease((t-aq+.35)/.3); m=V((-.6+.9*sin(5*t),1.2,5.0)).lerp(V((1.1,.6,3.3)),v); alumbra(L_,(-1.0+.78*.95+.05,-1.55,.78*k['mDz']*k['s']),m); golpe(t,aq,.05)
    return CL,est
def b2():
    global chico; ciclo('#180A18',brillo=.75); cam(8.6,3.5,0,.6,1.8); chico=Chico(.62); pared(4.5,FONDOC,5,7)
    for i,x0 in ((-1,-3.1),(1,3.35)): masa([((x0+.2*sin(1.7*z),.9,z),(1.45,1.1,.6)) for z in np.arange(-1,(4.0 if i<0 else 8.2),.62)],GAR if i<0 else GAR2,.08,4)
    masa([((-1.9,.4,3.75),(.95,1.0,.4)),((-1.3,.3,3.8),(.6,.8,.32))],GAR3,.05,4); L_=linterna(); ya=q('ya'); n=letra('?',(.6,-.5,3.95),1.25,M['num'],None,M['ink']); u0=n.scale.x; AN=[ring((.55,.9+.5*k,3.0-.75*k),1.25-.16*k,.13,GAR2) for k in range(4)]
    for k,r_ in enumerate(AN): r_.rotation_euler.x=.95
    X=dict(x=-1.35,y=-.2,z=4.05); MA=dict(mDx=1.05,mDy=-.6,mDz=1.4); CL=[K(0,X,MIE,HOMB,MA,lado=.12,cz=.3,mx=.07,mz=-.08),K(.45,X,MIE,HOMB,MA,lado=.3,cz=.4,mx=.08,mz=-.09,s=1.04),K(ya-.05,X,MIE,HOMB,MA,lado=.22,cz=.4,mx=.08,mz=-.09,s=.96),K(ya+.2,X,GRI,HOMB,MA,lado=.05,s=1.1,cz=.1),K(DUR,X,MIE,HOMB,MA,lado=.1,cz=.35,mx=.08,mz=-.08)]
    def est(t,J):
        k=actua(t,CL); alumbra(L_,(-1.35+.62*1.12,-.65,4.05+.62*k['mDz']*k['s']),(.55+.55*sin(4*t),.6,1.5)); a=asoma(t,ya); oculta(n,a<=0); tam(n,u0*max(.001,a)*(1+.05*sin(10*t))); L_[1].data.energy=1700*(1 if t<ya else .55+.45*(sin(31*t)>0))
    return CL,est
# ---------- 2: la tos ----------
def c1():
    global chico; pon,uv=garganta(True); cam(7.6,3.1,0,-.2,None,26); chico=Chico(.76); e=espina(1.15); d=V((.12,.25,1)); tip=V((1.05,.2,.35)); tr,yy=q('tragas'),q('sigue'); RY=[(masa(chain((0,-1.1,0),(0,1.1,0),.035,.05,20),M['cloud'],.02,1),rnd(0,6.28),rnd(.9,2.4),rnd(0,1)) for _ in range(26)]; GO=[(ell(Z,1,M['sea']),rnd(-1.9,1.9),rnd(.3,3.0),rnd(0,.35),rnd(.12,.26)) for _ in range(40)]
    AG_=dict(mIx=.35,mIy=-.35,mIz=2.3,mDx=1.15,mDy=-.2,mDz=2.5); X=dict(x=-.35,y=-.1,z=.45)
    CL=[K(0,X,GRI,AG_,lado=-.35,z=.9,s=1.05)]+[K(.12*k,X,GRI,AG_,lado=-.75+.22*(-1)**k,z=1.15+.2*(k%2),s=1.08 if k%2 else .95,ojo=1.3 if k%2 else .4) for k in range(1,int((tr-.05)/.12))]+[K(tr+.05,X,MIE,AG_,lado=-.05,s=.88),K(tr+.35,X,MIE,AG_,ojo=.1,s=1.03),K(yy-.15,X,MIE,HOMB,x=-.7,s=.92,cz=.3),K(yy+.15,X,MIE,HOMB,x=-.7,s=1.06,cz=.45,mx=.08,ceja=.18),K(DUR,X,MIE,HOMB,x=-.7,s=1.0,cz=.45,mx=.08)]
    def est(t,J):
        f=1 if t<tr-.05 else max(0,1-(t-tr+.05)/.15); pon(t*f+(1-f)*tr); w=.12*sin(33*t)*f; apunta(e,tip,d+V((w,0,0))); uv.rotation_euler.y=.8*sin(26*t)*f+.2*sin(6*t); SAC[0]=max(SAC[0],.13*f); 
        for o,a,r_,p in RY: u=(p+3.2*t)%1; o.hide_render=f<.5; o.location=(r_*cos(a),9-14*u,3.1+r_*sin(a))
        for o,x,y,p,s_ in GO: u=(t-tr-.1-p)/.5; o.hide_render=not 0<u<1; o.location=(x,y,7.0-7.0*u*u*.95); o.scale=(s_*.8,s_*.8,s_*1.5)
        golpe(t,yy,.06)
    return CL,est
# ---------- 3: la abuela y el pan ----------
def comedor():
    ciclo('#F2C98B',brillo=1.0); caja((0,0,-.05),(8,6,.08),M['wood'],None,.05,.12); pared(2.9,MUSGO,5,5.4)
    for k in range(9): caja((-3.6+.9*k,2.72,5.2),(.1,.03,3.2),CREMA,None,.03,.05)
    for x,z,a_,c in ((-1.45,6.0,.55,M['gold']),(1.6,5.9,.62,MADERA)): caja((x,2.6,z),(a_,.08,a_*.85),c,None,.08,.04); caja((x,2.5,z),(a_-.12,.04,a_*.85-.12),MARFIL,None,.04,.04); ell((x,2.45,z-.06),(.17,.03,.2),ROSA3); ell((x,2.44,z+.12),(.2,.03,.11),ACERO)
    caja((0,-.9,1.28),(2.3,.85,.1),MANTEL,None,.08,.05)
    for x in np.arange(-2.0,2.1,.5): caja((x,-1.76,1.05),(.12,.03,.3),ROJO,None,.03,.03)
    caja((0,-1.72,1.05),(2.3,.04,.3),MANTEL,None,.05,.04); [tubo((x,-.9,0),(x,-.9,1.2),.1,MADERA) for x in (-2.0,2.0)]; tubo((0,.6,8.6),(0,.6,7.2),.03,NEGRO); masa(chain((0,.6,7.2),(0,.6,6.85),.12,.55),ROJO,.04,2); punto((0,-.2,6.4),240,(1,.8,.5),radio=.4)
MUSGO=clay('musgo','#7E9A6B')
def abuela(p,size=.95,giro=.2):
    m=gente(p,MORA,size,giro,PIEL2,ACERO); ell((0,.12,.8),(.2,.2,.2),ACERO,m.cab); lentes(m); caja((0,-.4,.62),(.3,.05,.42),MARFIL,m.h,.08); return m
def d1():
    global chico; comedor(); cam(8.2,3.2,0,1.2,1.3); a=abuela((-1.15,.9,.75),1.05,.25); b=barra(Z,1.2); chico=Chico(.85); ep,en=q('pan'),q('enorme'); X=dict(x=.95,y=.2,z=.75)
    CL=[K(0,X,HOMB,cz=-.35,mx=-.07),K(.35,X,HOMB,cz=-.35,mx=-.07,s=1.04,o=.4),K(ep,X,GRI,CACH,cz=-.4,mx=-.08,s=.94),K(ep+.3,X,GRI,CACH,cz=-.2,s=1.1,mz=.07),K(DUR,X,MIE,HOMB,s=1.0,o=.9,cz=-.1)]
    def est(t,J):
        u=ease((t-.15)/(ep+.05)); r_=t-ep-.05; b.location=(-1.6+1.55*u,-1.0,5.6-3.75*u+.12*max(0,sin(12*r_))*exp(-5*r_)*(r_>0)); b.rotation_euler=(0,.5*(1-u)-.06,0); golpe(t,ep+.05,.12); tam(b,1.2)
        a.pose(t,J,((-2.0+.6*u,.1),(-2.0+.6*u+.25*sin(9*t),.2)),cejas=.5,ojos=1.0,boca=.5+.3*sin(9*t),cz=.35,incl=.05)
    return CL,est
def d2():
    global chico; comedor(); cam(5.6,3.0,.25,.5,1.0); a=abuela((-1.25,1.3,.35),1.0,.35); chico=Chico(1.0); b=barra(Z,1.15); X=dict(x=.55,y=.1); BO=dict(mIx=-.75,mIy=-.95,mIz=1.95,mDx=.75,mDy=-.95,mDz=1.95); GO=gotas(10,MIGA,.05)
    CL=[K(0,X,BO,o=1,s=.96,ojo=1.2)]+[K(.2*k,X,BO,o=1 if k%2 else .1,s=1.05 if k%2 else .97,ojo=.4 if k%2 else 1.1,cy=.06*(-1)**k) for k in range(1,int(DUR/.2))]+[K(DUR,X,BO,MIE,s=1.0,ojo=1.25)]
    def est(t,J):
        b.location=(.55,-1.12,1.72+.05*sin(16*t)); b.rotation_euler=(.35,.05*sin(8*t),0); salpica(GO,t%.4,(.55,-1.5,2.1),.3); a.pose(t,J,((-1.9+.4*sin(10*t),.1),(-.5,.1)),cejas=.4,boca=.5*abs(sin(9*t)),cz=.25,ojos=1.0)
    return CL,est
# ---------- 4: el pan en el esofago ----------
def e1():
    global chico; luces('#3A1C48',.8,.28); pon=tunel(ESO,-7,14,lambda y,a,t:2.55+.2*np.sin(2*pi*(y+1.2*t)/1.5)+.18*np.sin(6*a)-.03*np.maximum(y,0),lambda y,t:(.2*np.sin(.5*y+t)*np.minimum(1,np.maximum(y,0)),3.0+0*y),120); ell((0,14.5,3),(4,.3,4),FONDOC); punto((0,-3.6,4.2),210,(1,.88,.85)); punto((0,2.5,5.0),160,(1,.8,.6))
    cam(7.6,3.1,0,-.1,None,28); chico=Chico(.72); b=bola(Z,1.95); X=dict(y=-.4,z=.75); pr=q('pruebas')
    CL=[K(0,X,HOMB,s=.97,lado=.08),K(pr-.05,X,HOMB,cz=.45,mIz=2.1,mDz=2.1,ceja=.17,s=1.05),K(pr+.3,X,HOMB,cz=-.45,mIz=2.1,mDz=2.1,ceja=.17,s=.97),K(pr+.65,X,GRI,CACH,s=1.08),K(DUR,X,GRI,ARR,s=.92)]
    def est(t,J): pon(t); u=t/DUR; b.location=(.15*sin(4*t),7.5-5.4*u,3.3); b.rotation_euler=(.12*sin(6*t),.6*t,0)
    return CL,est
def e2():
    global chico; ciclo('#4C2560',brillo=.85); cam(8.4,3.5,0,.3,1.4); pared(2.6,ESO2,5,6); me=fija(pieza([(Z,(1.35,1.1,.5)),((.2,.1,.1),(1.2,1.0,.45))],ESO,.06,3)); P1=[(obj(Z,None,me),i,k) for i in (-1,1) for k in range(15)]
    b=bola(Z,1.35); e=espina(.62); chico=Chico(.6); em,ta=q('empujarla'),q('taparte'); X=dict(x=-.25,y=-.3)
    def zb(t): return 5.6-.5*ease(t/.4)-1.2*ease((t-em)/.55)
    CL=[K(0,X,GRI,ARR,z=1.7,s=1.0)]+[K(em+.0,X,GRI,ARR,z=1.7,s=1.05),K(em+.35,X,GRI,ARR,z=.75,s=.85),K(em+.6,X,GRI,CACH,z=.75,s=1.04),K(ta,X,MIE,CACH,z=.75,s=.95),K(ta+.25,X,GRI,CUE,z=.75,s=1.08,mz=.08),K(DUR,X,GRI,CUE,z=.75,s=.97,mz=.08)]
    def est(t,J):
        z0=zb(t); b.location=(J(.01),-.3,z0); b.rotation_euler=(0,.1*sin(7*t),0); g_=1+.05*ease((t-ta)/.2)*(1+sin(10*t)); tam(b,1.35*g_); apunta(e,(1.0,-.55,z0-3.0),(-.35,-.1,1)); golpe(t,ta,.12); golpe(t,em+.4,.06)
        for o,i,k in P1: z=.85*k-1.2; d=abs(z-z0); w=1.9-sqrt(max(0,1.5**2-d*d)) if d<1.4 else (1.2 if z>z0 else .55); o.location=(i*(3.25-w),.2,z+J(.02))
    return CL,est
# ---------- 5: atraviesa la pared; dentro del cuello ----------
def f1():
    global chico; ciclo('#7A2F55',brillo=.9); cam(8.4,3.2,-.36,.5,1.5); pared(3.0,GAR2,5,6); caja((-2,0,-.2),(4,3,.3),GAR,None,.1,.09); chico=Chico(.72); e=espina(.5); mu=q('muy'); hz=1.55
    MU=[masa([((1.55+.1*sin(k*2.1),.3,.3+.62*k),(.62,1.5,.42))],GAR3 if k%2 else GAR,.055,4) for k in range(13)]; [masa([((2.6+.25*sin(z+j),1.0-.3*j,z),(.3,.4,.6)) for z in np.arange(-.5,8.5,.55)],MUS,.06,3) for j in range(2)]
    CL=[K(0,x=-1.3,y=-.5,**{k:v for k,v in {**MIE,'mIx':.6,'mIy':-.75,'mIz':2.05,'mDx':.8,'mDy':-.3,'mDz':2.2}.items()})]; X=dict(CL[0][1]); CL+=[K(.18*k,X,s=1.05 if k%2 else .95,lado=-.18+.08*(-1)**k,x=-1.3-.05*(k%2),ojo=.4 if k%2 else 1.25) for k in range(1,int(DUR/.18)-1)]+[K(DUR,X,GRI,mIx=.6,mIy=-.75,mIz=2.05,mDx=.8,mDy=-.3,mDz=2.2,s=1.05)]
    def est(t,J):
        x=.75+.42*ease((t-mu)/1.0)+.75*ease((t-DUR+.3)/.3)+.03*sin(30*t); e.location=(x,-.75,hz); chico.root.location.x+=x-.75; e.rotation_mode='XYZ'; e.rotation_euler=(0,-pi/2-.08+.05*sin(22*t),0)
        for k,o in enumerate(MU): d=abs(.3+.62*k-hz); o.scale=(1+.18*exp(-d*d)*ease((t-mu)/.8),1,1); o.location.x=.12*exp(-d*d)*sin(24*t)*(t>mu)
        SAC[0]=max(SAC[0],.02)
    return CL,est
def f2():
    global chico; ciclo('#6E2A2C',brillo=.95); cam(8.6,3.5,0,.6,1.6); chico=Chico(.56); e=espina(1.05)
    for j,(x,y,m) in enumerate(((-2.5,.6,MUS),(-1.75,1.7,MUS2),(1.75,1.8,MUS2),(2.55,.6,MUS),(-.6,2.5,MUS),(.65,2.5,MUS))): masa([((x+.22*sin(.55*z+j),y,z),(.48+.14*sin(.8*z+j),.5,.62)) for z in np.arange(-1.5,9,.5)],m,.07,5)
    VE=[(masa([((0,0,0),(.62,.4,.38)),((-.45,.1,.1),(.3,.2,.2)),((.45,.1,.1),(.3,.2,.2))],HUESO,.045,3),k) for k in range(8)]; [masa([((x+.12*sin(z*1.1),.9,z),(.2,.2,.4)) for z in np.arange(-1.5,9,.38)],m,.05,3) for x,m in ((-1.15,TUBOA),(1.2,ROJO))]
    X=dict(x=.0,y=-.75); n=int(DUR/.2); CL=[K(DUR*k/n,X,GRI if k%2 else MIE,mIx=-.95,mIz=2.6 if k%2 else 1.7,mIy=-.5,mDx=.55,mDy=-.3,mDz=1.6,lado=.15*(-1)**k,s=1.05 if k%2 else .96) for k in range(n+1)]
    def est(t,J):
        u=t/DUR; x=-.55+1.1*u+.28*sin(5*t); z=1.2+3.0*u; d=V((-.35-.25*cos(5*t),0,-1)); apunta(e,(x,-.55,z+2.6),d); chico.root.location.x+=x-.1; chico.root.location.z+=z-.1
        for o,k in VE: o.location=(.05,2.9,(1.05*k-1.0*t)%8.4-.5)
    return CL,est
# ---------- 6: consultorio ----------
def g1():
    global chico; ciclo('#BFE3D0',brillo=1.0); ajedrez(HIELO,MARFIL,1.1); pared(3.0,CELE,1.3,1.6); pared(3.05,HIELO,6,3.4); cam(8.0,3.3,0,.9,1.3)
    caja((-1.5,2.8,5.4),(.8,.06,1.15),MARFIL,None,.06,.04); [letra(s,(-1.5,2.66,z),w_,NEGRO) for s,z,w_ in (('E',6.0,.42),('F P',5.45,.6),('T O Z',5.0,.75),('L P E D',4.6,.85))]
    caja((1.6,2.7,4.7),(1.1,.35,.07),M['wood'],None,.04); [masa([((.9+.5*k,2.6,5.05),(.17,.17,.28)),((.9+.5*k,2.6,5.36),(.13,.13,.06))],(ROJO,M['gold'],VERDE,MORA)[k],.03,2) for k in range(4)]
    caja((.95,.6,.9),(.85,.8,.22),TEAL,None,.14); caja((.95,1.35,2.2),(.85,.2,1.3),TEAL,None,.18); tubo((.95,.6,0),(.95,.6,.8),.16,ACERO); chico=Chico(.84); d=doctor((-1.15,-.1,0),1.0,.55,M['hair'],None,True); ell((0,-.4,.62),(.11,.06,.11),LUZ,d.cab)
    lu,pi_,sa=q('luz'),q('pinza'),q('saca'); so=bpy.data.lights.new('fr','SPOT'); so.energy=0; so.color=(1,.96,.8); so.spot_size=.5; so.shadow_soft_size=.05; sp=obj((-.9,-1.2,3.9),None,so); sp.rotation_euler=(V((.95,-.3,2.6))-V((-.9,-1.2,3.9))).to_track_quat('-Z','Y').to_euler()
    PZ=obj(Z); [masa(chain(Z,(1.1,0,i*.13),.05,.04,14)+chain((1.1,0,i*.13),(1.5,0,i*.02),.04,.03,6),ACERO,.02,2,PZ) for i in (-1,1)]; e=espina(.36); RA=destello(12); X=dict(x=.95,y=.15,z=.45)
    CL=[K(0,X,MIE,REP,cz=-.3,s=.98),K(lu-.15,X,GRI,REP,cz=-.35,mz=.05,o=1,s=1.03),K(pi_,X,GRI,REP,cz=-.35,mz=.05,o=1,s=.96),K(sa-.05,X,GRI,CACH,cz=-.35,mz=.05,o=1,s=1.08),K(sa+.25,X,ARR,cz=-.1,ceja=.16,s=1.08),K(DUR,X,ARR,ceja=.15,s=1.0)]
    def est(t,J):
        so.energy=700*ease((t-lu)/.1); d.pose(t,J,((-1.0,-.1),(-1.75+.1*sin(4*t),.25)),cejas=.4,ojos=1.1,boca=.3*abs(sin(8*t)),cz=.4,incl=.05)
        a=ease((t-pi_+.2)/.35); b=ease((t-sa+.05)/.25); p=V((-1.6,-1.0,1.9)).lerp(V((-.75,-1.0,2.3)),a).lerp(V((-1.35,-1.1,3.6)),b); PZ.location=p; PZ.rotation_euler=(0,-.12*a-.5*b,0)
        tp=p+V((1.45*cos(.12*a+.5*b),0,1.45*sin(.12*a+.5*b))); oculta(e,t<sa-.05); apunta(e,tp-V((0,0,.5)),(.15,0,1)); brilla(RA,t-sa-.1,tuple(tp),.6,1.2); golpe(t,sa,.05)
    return CL,est
# ---------- 7: urgencias ----------
def h1():
    global chico; ciclo('#1D2B55',brillo=.7); caja((0,-3,-.03),(8,6.5,.08),NOCHE2,None,.05,.14); pared(2.4,MURO_,5,3.9); cam(8.6,3.4,0,1.3,1.6)
    caja((0,2.15,1.9),(1.45,.12,1.95),ACERO,None,.08,.05); P_=[caja((i*.65,2.0,1.85),(.6,.06,1.75),HIELO,None,.05,.05) for i in (-1,1)]; ell((0,2.3,1.9),(1.2,.05,1.7),LUZ); g=obj((0,1.8,4.65)); caja(Z,(2.0,.14,.45),ROJO,g,.12); letra('URGENCIAS',(0,-.2,0),3.3,MARFIL,g)
    CV=mat('cv',rgb('#22D46A'),glow=2.6); c=obj((0,1.8,6.2)); caja((0,.05,0),(.85,.1,.85),MARFIL,c,.15); caja((0,-.12,0),(.6,.06,.2),CV,c,.05); caja((0,-.12,0),(.2,.06,.6),CV,c,.05); lv=punto((0,.6,6.1),260,(.4,1,.6),radio=.4); punto((0,.9,2.6),260,(1,.95,.8),radio=.6)
    for i in (-1,1): masa([((i*2.5,1.2,.45),(.45,.4,.45)),((i*2.5,1.2,1.0),(.38,.35,.4))],VERDE,.05,3); caja((i*2.35,2.2,2.6),(.42,.08,.6),LC,None,.05,.04)
    d=doctor((1.65,1.3,0),.9,-.3,NEGRO,PIEL2); chico=Chico(.82); ag,co=q('agua'),q('corre'); X=dict(x=-.35,y=-1.0); GO=gotas(10,M['sea'],.07); va=obj(Z); masa([((.3*cos(a),.3*sin(a),z),.07) for a in np.linspace(0,2*pi,18) for z in np.arange(-.35,.36,.12)],HIELO,.03,2,va); ell((0,0,.05),(.24,.24,.3),M['sea'],va)
    CL=[K(0,X,MIE,CUE,mDx=.95,mDz=2.0,cz=.2),K(.5,X,MIE,CUE,mDx=.6,mDy=-1.0,mDz=2.2,o=.6,s=.97),K(ag+.15,X,GRI,CUE,mDx=1.05,mDz=1.9,s=1.08),K(1.6,X,MIE,CUE,s=.94,ojo=.5),K(2.0,X,GRI,CUE,s=1.06,mz=.07)]+[K(co+.17*k,GRI,CORRE(k),x=-.35+.12*k,y=-1.0+.42*k,s=1.05 if k%2 else .95,lado=.12*(-1)**k,z=.12*(k%2),giro=2.5 if k>1 else .8) for k in range(0,int((DUR-co)/.17)+1)]
    CL.append(K(DUR+.1,GRI,CORRE(1),x=.3,y=1.2,giro=2.5))
    def est(t,J):
        k=actua(t,CL); o_=ease((t-co+.1)/.35); [setattr(p,'location',(i*(.65+.75*o_),2.0,1.85)) for p,i in zip(P_,(-1,1))]; va.location=(k['x']+.82*k['mDx'],k['y']+.82*k['mDy']-.25,.82*k['mDz']+.1); oculta(va,t>1.45); va.rotation_euler=(0,-.5*(1 if .3<t<ag+.1 else 0),0); salpica(GO,t-ag-.1,(-.35,-1.6,1.9),.4)
        lv.energy=260*(1+.4*sin(9*t)); d.pose(t,J,((-.4,.1),(-2.4+.5*sin(12*t),.4)) if t>co-.3 else ((0,.1),(0,.1)),cejas=.5,boca=.5 if t>co-.3 else .1,cz=-.2)
    return CL,est
# ---------- 8: terraza con pescado ----------
def pescado(p,s=1):
    o=obj(p); scale(o,s); masa([((0,0,.1),(1.25,.5,.32)),((-.95,0,.12),(.5,.4,.3))],PEZ,.04,4,o); masa([((1.45,0,.15),(.28,.12,.4)),((1.3,0,.12),(.25,.2,.18))],PEZ,.04,3,o); ell((-1.1,-.36,.22),(.13,.06,.13),MARFIL,o); ell((-1.12,-.42,.22),(.06,.04,.07),NEGRO,o)
    for k in range(5): masa(chain((-.45+.33*k,-.44,.32),(-.55+.33*k,-.5,.02),.04,.03,6),PEZ2,.02,2,o)
    return o
def terraza():
    global chico; ciclo('#F7A98A',brillo=1.05); caja((0,-3,-.03),(9,6.5,.08),SUELOT,None,.05,.14); masa([((x*.9,6.0,1.3+.12*(x%2)),(.8,.9,1.2)) for x in range(-7,8)],TUBOA,.09,3); ell((1.3,7.6,5.2),(1.1,.2,1.1),LC); [tubo((x,2.6,0),(x,2.6,2.0),.07,MARFIL) for x in np.arange(-3.2,3.3,.65)]; caja((0,2.6,2.05),(4,.12,.08),MARFIL,None,.05,.05)
    path([(x,2.3,7.0-.55*sin((x+3)*pi/6)*1.0) for x in np.linspace(-3,3,24)],.025,NEGRO); [ell((x,2.3,6.86-.55*sin((x+3)*pi/6)),(.13,.13,.17),(LC,LR,LV,LA)[k%4]) for k,x in enumerate(np.linspace(-2.6,2.6,9))]
    caja((0,-1.0,1.28),(2.1,.75,.09),TEAL,None,.07); [tubo((x,-1.0,0),(x,-1.0,1.2),.09,TEAL) for x in (-1.8,1.8)]; masa([((-.25,-1.1,1.44),(1.5,.62,.07))],MARFIL,.04,3); pescado((-.25,-1.1,1.55),.95); masa([((1.65,-1.0,1.6),(.17,.17,.24))],M['gold'],.03,2); chico=Chico(.92)
SUELOT=clay('suelot','#C98A5E')
def i1():
    terraza(); cam(7.6,3.2,0,1.0); b=barra(Z,.62); su,pe=q('suelta'),q('pescado'); X=dict(y=.3); AL_=dict(mIx=-.55,mIy=-.9,mIz=2.0,mDx=.55,mDy=-.9,mDz=2.0)
    CL=[K(0,X,AL_,o=.9,s=1.04,ceja=.1),K(su,X,AL_,MIE,o=.2,s=.96),K(su+.2,X,GRI,HOMB,s=1.07),K(pe-.2,X,HOMB,s=1.0,mz=-.03),K(pe+.1,X,HOMB,mz=-.1,s=.95,cz=-.15,mx=-.03,ceja=.14),K(DUR,X,HOMB,mz=-.1,s=1.03,cz=-.1)]
    def est(t,J): v=max(0,t-su); b.location=(0+1.9*v,-1.1,2.02+2.2*v-6*v*v); b.rotation_euler=(.3,5*v,0); golpe(t,pe,.03)
    return CL,est
def i2():
    terraza(); cam(6.0,3.3,0,.7); pq,si=q('porque'),q('si'); X=dict(y=.3); te=obj(Z); tubo((0,0,-1.0),(0,0,0),.05,ACERO,te); caja((0,0,.1),(.17,.04,.08),ACERO,te,.03,.02); [tubo((i*.12,0,.1),(i*.12,0,.42),.03,ACERO,te) for i in (-1,0,1)]
    TE=dict(mIx=-.75,mIy=-.7,mIz=1.6,mDx=.85,mDy=-.85,mDz=1.9); n=max(2,int(pq/.17)); CL=[K(pq*k/n,X,TE,o=.55 if k%2 else 0,s=1.03 if k%2 else .98,ojo=.5 if k%3==2 else 1.0,ceja=.08,lado=.05*(-1)**k,cy=.05*(-1)**k) for k in range(n)]+[K(pq,X,TE,MIE,s=.98,ojo=1.0),K(pq+.1,X,CUE,GRI,s=1.08,ojo=1.4,iris=.55),K(DUR,X,CUE,GRI,s=1.0,cx=-.06,ojo=1.35,iris=.6)]
    def est(t,J): k=actua(t,CL); te.location=(1.0+.6*ease((t-pq)/.15),-.7,.92*1.9-.9*ease((t-pq)/.2)); te.rotation_euler=(0,.2,0); oculta(te,t>pq+.15); golpe(t,pq,.05)
    def vuelo(t):   # la camara entra en la boca y empalma con el plano a1
        u=min(1,(t-si+.05)/(DUR-1/PPS-si+.05))
        if u<=0: return None
        bpy.context.view_layer.update(); m=chico.boca.matrix_world.translation.copy(); chico.boca.scale=chico.boca.scale*(1+.7*u); e=u*u*(3-2*u)
        return CAM.lerp(m+V((0,-.48,0)),e),V((0,0,3.3)).lerp(m,min(1,1.6*e))
    VUELO[0]=vuelo; return CL,est

exec(trozo('semilla-3d/video.py','# ---------- cierre'),globals())
