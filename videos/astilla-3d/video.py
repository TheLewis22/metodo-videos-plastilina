"""La astilla que se queda dentro, en plastilina: 14 planos.  Usa render.py (pone PLANO y la escena).
Reutiliza semilla-3d/cuerpo.py y trozos de semilla-3d/video.py y moneda-3d/video.py.
Pruebas: POSES="0,.5" (fracciones), PCT=40, SAL=carpeta, HASTA=n poses, VISTA=A|B (arranque: la astilla cae al lado | viene desde el centro)."""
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
random.seed(800+IDX)
chico=None; VUELO=[None]
exec((RAIZ/'semilla-3d'/'cuerpo.py').read_text(encoding='utf-8'),globals())

exec(trozo('semilla-3d/video.py','def doctor(','def f1()')+trozo('moneda-3d/video.py','def destello(','def chispas('),globals())

CARNE,CARNE2,CARNE3,DEDO,UNA,DEF_,CASCO,LAD,LAD2,PASTO3,SALA,SALA2,QUIR,QUIR2,ASTI,ASTI2,LILA,HOJA2=[clay(*a) for a in (('carne','#E0736C'),('carne2','#B9474B'),('carne3','#F2A79A'),('dedo','#F0B48C'),('una','#FAD9CC'),('def_','#F4F1FA'),('casco','#4E8F5A'),('lad','#D9D3F0'),('lad2','#B7ACDD'),
    ('pasto3','#7CC05A'),('sala','#E9C46A'),('sala2','#F4E3B5'),('quir','#8FD3C7'),('quir2','#D7F1EC'),('asti','#A8713C'),('asti2','#6E4322'),('lila','#8E7CC3'),('hoja2','#4E9F5B'))]
SIRENA=mat('sirena',rgb('#FF2A2A'),glow=4)

# ---------- la astilla y las defensas ----------
def astilla(s=1,g=None):   # punta en el origen, cola hacia +Z
    o=obj(Z,g); scale(o,s); masa(chain((0,0,0),(.05,0,1.5),.035,.2,24)+chain((.05,0,1.5),(0,0,3.4),.2,.27,18)+[((.12,0,3.6),(.12,.16,.3)),((-.12,0,3.55),(.1,.14,.22))],ASTI,.03,2,o)
    for x,z0,z1 in ((-.07,.9,2.9),(.1,1.5,3.4),(.02,2.0,3.3)): masa(chain((x*.6,-.13-.05*z0/2,z0),(x*1.4,-.24,z1),.025,.035,16),ASTI2,.02,2,o)
    masa(chain((.18,0,1.9),(.42,0,2.35),.07,.025,8),ASTI,.02,2,o); return o
def apunta(o,p,d): o.location=V(p); o.rotation_mode='QUATERNION'; o.rotation_quaternion=V(d).normalized().to_track_quat('Z','Y')
_S=None
def soldado(p=Z,g=None):   # defensa del cuerpo: bolita blanca con casco
    global _S; _S=_S or (fija(pieza([(Z,(.5,.44,.5))]+[((.42*cos(a),-.05,.42*sin(a)),(.16,.2,.16)) for a in np.linspace(0,2*pi,11)[:-1]],DEF_,.04,3)),fija(pieza([((0,.02,.3),(.5,.46,.3)),((0,-.02,.22),(.6,.56,.07))],CASCO,.04,3)))
    o=obj(p,g); obj(Z,o,_S[0]); obj((0,0,.12),o,_S[1])
    for i in (-1,1): ell((i*.17,-.42,.08),(.1,.05,.13),M['eye'],o); ell((i*.17,-.465,.07),(.05,.03,.07),M['pupil'],o); ell((i*.2,-.05,-.5),(.15,.2,.1),CASCO,o)
    ell((0,-.43,-.15),(.1,.05,.05),M['mouth'],o); return o
def cueva(m1,m2,brillo=.95,techo=6.0):   # bajo la piel: piso y techo de carne
    ciclo('#8E3A3C',brillo=brillo); pared(3.0,m2,5,6); masa([((x*.75,y,-.15+.12*((x+y)%2)),(.65,.8,.35)) for x in range(-5,6) for y in (-3,-2,-1,0,1,2)],m1,.08,3)
    return masa([((x*.7,y*.9,.1*((x*3+y)%3)),(.62,.75,.5)) for x in range(-5,6) for y in (-1,0,1,2)],m1,.08,3,None,(0,0,techo))
CORRE=lambda k:dict(mIx=-1.0,mDx=1.0,mIy=-.6,mDy=-.6,mIz=2.4 if k%2 else 1.4,mDz=1.4 if k%2 else 2.4)

# ---------- 0: bajo la piel ----------
def a1():
    global chico; B_=os.environ.get('VISTA','A')=='B'; te=cueva(CARNE3,CARNE); cam(7.8,3.1,0,.5,1.6); chico=Chico(.85); e=astilla(1.35); PV=polvo(10); h=.3; qe=q('que')
    ell((1.1 if not B_ else 0,.6,6.9),(1.6,.8,.5),LUZ); punto((1.0,-.6,5.0),240,(1,.9,.7)); d=V((-.02,-.12,1)) if not B_ else V((-.05,-.3,1)); tip=V((.88,-.5,.35) if not B_ else (.25,-.8,.35)); X=dict(x=-.75 if not B_ else -1.1,y=-.4,z=.3)
    CL=[K(0,X,GRI,ARR,cz=.35,mx=.07,mz=.05,s=1.06,lado=-.1),K(h,X,GRI,CACH,cz=.3,mx=.07,s=.82),K(h+.25,X,GRI,ARR,z=.8,s=1.12,lado=-.14),K(h+.6,X,GRI,CACH,cz=.4,mx=.08,s=.95),K(1.2,X,MIE,HOMB,cz=.45,mx=.08,mz=.06,s=1.04),K(qe-.1,X,MIE,HOMB,cz=.45,mx=.08,mz=.08,s=.96),K(qe+.15,X,GRI,HOMB,cz=-.1,s=1.08),K(DUR,X,MIE,HOMB,cz=.1,s=1.0)]
    def est(t,J):
        u=min(1,.55+.45*t/h); w=exp(-5*max(0,t-h))*sin(38*(t-h))*(t>h); apunta(e,tip+d.normalized()*4.6*(1-u),d+V((.12*w,0,0))); golpe(t,h,.17); puf(PV,t-h,(tip.x,-.6,.4),.2,.7); te.location.z=6.0+.12*w
    return CL,est
# ---------- 1: alarma y ejercito ----------
def b1():
    global chico; ciclo('#5A1420',brillo=.7); pared(2.6,CARNE2,5,6); cam(7.6,3.3,0,.8,1.5); caja((0,-2,-.03),(7,5,.1),VINO,None,.05,.12)
    g=obj((0,1.6,5.1)); caja((0,.15,-.75),(1.0,.4,.2),NEGRO,g,.1); masa([((0,0,0),(.8,.6,.8)),((0,0,-.4),(.85,.62,.35))],SIRENA,.04,3,g); lz=punto((0,-.3,5.2),600,(1,.15,.1),radio=.5); BR=[caja(Z,(.42,.05,.07),SIRENA,None,.03) for _ in range(8)]
    chico=Chico(.85); X=dict(y=-.8); CL=[K(0,X,GRI,CACH,s=1.08)]+[K(.14*k,X,GRI,CACH,s=.93 if k%2 else 1.07,z=.15*(k%2),lado=.08*(-1)**k,ojo=1.35) for k in range(1,int(DUR/.14))]+[K(DUR,X,GRI,CACH)]
    def est(t,J):
        u=.5+.5*sin(16*t); lz.energy=150+950*u; tam(g,1+.08*u); g.rotation_euler.y=.1*sin(32*t); SAC[0]=.03
        for k,o in enumerate(BR): a=k*pi/4+pi/8; r_=1.35+.3*u; o.location=(r_*cos(a),1.5,5.1+r_*sin(a)); o.rotation_euler.y=-a; o.hide_render=u<.3
    return CL,est
def b2():
    global chico; luces('#8E3A3C',.95,.3); pon=tunel(CARNE,-7,24,lambda y,a,t:2.9+.12*np.sin(3*a+.8*y)+.1*np.sin(2*pi*(y+3*t)/2.2),lambda y,t:(.9*np.sin(.22*y)*np.minimum(1,np.maximum(y,0)/5),3.0+.02*np.maximum(y,0)),150); ell((0,24.5,3.4),(4,.3,4),VINO); punto((0,-3.7,4.4),220,(1,.9,.85)); [punto((0,y,4.4),e,(1,.7,.6),radio=.6) for y,e in ((5,300),(12,420))]
    cam(7.8,3.0,0,.3,None,28); chico=Chico(.88); SO=[(soldado(),((k%4)-1.5)*.98+.2*((k//4)%2),1.2+1.7*(k//4),rnd(0,6)) for k in range(20)]; ba=obj(Z); tubo((0,0,0),(0,0,1.7),.04,MADERA,ba); caja((.45,0,1.4),(.42,.03,.27),ROJO,ba,.05); n=int(DUR/.17); X=dict(x=-.55,y=-.3,z=.2)
    CL=[K(DUR*k/n,X,GRI if k%3 else MIE,CORRE(k),z=.2+.18*(k%2),s=1.05 if k%2 else .95,lado=.12*(-1)**k,cz=.25*sin(k)) for k in range(n+1)]
    def est(t,J):
        pon(t)
        for o,x,y,g_ in SO: yy=y+5.5*(1-ease(t/1.6)); o.location=(x+.05*sin(9*t+g_),yy,min(1,.62+.17*x*x)+.25*abs(sin(11*t+g_))); o.rotation_euler=(0,.18*sin(11*t+g_),0); tam(o,.95)
        p=SO[1][0].location; ba.location=(p.x+.35,p.y,p.z+.3); ba.rotation_euler.y=.15*sin(11*t); SAC[0]=.015
    return CL,est
# ---------- 2: no caben en la boca; hinchan ----------
def c1():
    global chico; cueva(LILA,CARNE2,.9,6.6); cam(8.0,3.2,0,.6,1.6); e=astilla(1.5); apunta(e,(.25,.3,.2),(.08,.05,1)); SO=[(soldado(),x,y,z,s_) for x,y,z,s_ in ((-.75,-.1,1.0,1.1),(1.25,-.2,1.0,1.15),(-.55,.3,2.6,.95),(1.05,.3,3.0,1.0),(1.75,-1.0,.6,.8))]; BO=[ell((0,-.42,-.2),(.2,.08,.2),M['mouth'],o) for o,*_ in SO]
    chico=Chico(.66); pu,gr=q('pueden'),q('grande'); X=dict(x=-1.2,y=-1.1,z=.28); CL=[K(0,X,HOMB,cz=.4,mx=.07,s=1.0),K(pu+.2,X,HOMB,cz=.45,mx=.08,mz=.05,s=1.05),K(gr-.1,X,MIE,HOMB,cz=.4,mx=.07,mz=.08,s=.95),K(gr+.1,X,GRI,ARR,cz=.35,mz=.09,s=1.1),K(DUR,X,GRI,ARR,cz=.3,mz=.08)]
    def est(t,J):
        for k,((o,x,y,z,s_),b) in enumerate(zip(SO,BO)):
            c=max(0,sin(13*t+k*1.3))*(t<gr); f=ease((t-gr)/.25); dx=(1 if x>.3 else -1)*(.25*(1-c)*(t<gr)+.42*f); o.location=(x+dx,y,z+.08*sin(8*t+k)-.25*f*(z>2)); o.rotation_euler.y=.25*sin(13*t+k)*(1-f)+(.5 if x>.3 else -.5)*f; tam(o,s_); b.scale=(.2,.08,.05+.18*c)
        golpe(t,gr,.08); w=.03*sin(26*t)*(t<gr); apunta(e,(.25,.3,.2),(.08+w,.05,1))
    return CL,est
def c2():
    global chico; te=cueva(CARNE3,CARNE2,1.0,6.3); cam(8.4,3.3,0,.6,1.6); e=astilla(1.15); hi,em=q('hinchan'),q('empujarla'); chico=Chico(.7); GL=[(masa([(Z,(1,.8,.85)),((.3,-.1,.3),(.6,.6,.5))],(CARNE,CARNE3,CARNE2)[k%3],.06,4),x,y,z,r_) for k,(x,y,z,r_) in enumerate(((-2.0,.6,.4,1.2),(1.9,.6,.5,1.25),(0,1.2,.1,1.3),(-1.1,.9,-.1,1.0),(1.1,.9,-.1,1.05),(-2.5,1.2,2.3,1.2),(2.5,1.2,2.4,1.2),(-2.5,1.4,4.4,1.1),(2.5,1.4,4.5,1.1)))]
    SO=[soldado() for _ in range(4)]; X=dict(x=-.95,y=-1.0,z=.3); pi=masa([(Z,(.8,.65,.45)),((0,.1,-.7),(.65,.55,.6)),((0,.1,-1.4),(.8,.6,.6))],CARNE3,.05,4); alt=lambda t:.75*ease((t-hi)/.5)+.95*ease((t-em)/.6)
    CL=[K(0,X,MIE,HOMB,cz=.3,s=1.0),K(hi,X,MIE,HOMB,s=.92),K(hi+.3,X,GRI,ARR,s=1.1,lado=-.12),K(em,X,GRI,CACH,s=.95),K(em+.3,X,GRI,ARR,s=1.1,mz=.08),K(DUR,X,GRI,ARR,s=1.0,mz=.09,cz=.25,mx=.06)]
    def est(t,J):
        u=.55+.35*ease((t-hi)/.5)+.35*ease((t-em)/.6); h=alt(t)
        for k,(o,x,y,z,r_) in enumerate(GL): tam(o,r_*(u+.04*sin(9*t+k))); o.location=(x*(1.05-.12*u),y,z+(.5*h if z<2 else 0))
        chico.root.location.z+=.55*h; pi.location=(-.95,-.95,-.13+.55*h); apunta(e,(.75,-.1,.9+1.6*h+.05*sin(20*t)),(.06+.03*sin(17*t),.05,1)); te.location.z=6.3+.35*h; golpe(t,em,.07)
        for k,o in enumerate(SO): o.location=(.1+.45*k,-.35-.35*(k%2),.55+1.35*h+.12*abs(sin(10*t+k))-.1*(k%2)); tam(o,.62)
    return CL,est
# ---------- 3: sale sola ----------
def d1():
    global chico; ciclo('#BFE6F2',brillo=1.05); caja((0,-1,-.1),(8,6,.12),CREMA,None,.05,.14); cam(8.0,3.2,0,.9,1.5); caja((-1.9,2.2,1.3),(.55,.35,1.2),AZUL,None,.08); caja((-1.0,2.3,1.1),(.35,.35,1.0),ROJO,None,.08); caja((2.3,2.2,.7),(.6,.5,.65),VERDE,None,.12); masa([((2.3+.25*cos(a),2.2,1.9+.3*sin(a)),(.25,.2,.45)) for a in np.linspace(0,2*pi,8)],HOJA2,.05,3)
    masa(chain((4.4,.3,1.1),(.6,.1,1.2),1.15,1.08,16)+chain((.6,.1,1.2),(-1.5,0,1.15),1.08,.88,14),DEDO,.05,4); masa([((-1.75+.22*k,-.0,1.75+.055*k),(.36,.62,.1)) for k in range(5)],UNA,.03,3); [masa(chain((1.4+.22*k,-.75,2.0),(1.4+.22*k,-1.05,1.3),.045,.03,10),CARNE3,.02,2) for k in range(3)]
    ro=masa([(Z,(.42,.4,.16))],CARNE,.04,3,None,(.55,-.25,2.2)); e=astilla(.72); sa,so=q('sale'),q('sola'); RA=destello(12); chico=Chico(.62); X=dict(x=-.65,y=-.2,z=2.15)
    CL=[K(0,X,MIE,HOMB,cz=.4,mx=.08,s=1.0),K(sa-.1,X,MIE,CUE,cz=.4,mx=.08,s=.88),K(sa+.12,X,GRI,ARR,cz=.3,mz=.09,s=1.15,z=2.6),K(sa+.4,X,ARR,s=.95,ceja=.15,mz=.08),K(DUR-.2,X,ARR,s=1.08,z=2.35,ceja=.15),K(DUR,X,ARR,s=1.0,ceja=.15)]
    def est(t,J):
        u=max(0,t-sa); z=1.55+.35*ease(t/sa)+.05*sin(22*t)*(u==0)+(6.2*u-5.2*u*u if u else 0); apunta(e,(.55+1.0*u,-.3,z),(.12+2.6*u,-.1,1-1.6*u)); tam(ro,1+.12*sin(12*t)*(u==0)-.35*min(1,2*u)); brilla(RA,t-sa,(.55,-.9,2.5),.4,2.2); golpe(t,sa,.07)
    return CL,est
# ---------- 4: cambio de plan y muro ----------
def e1():
    global chico; ciclo('#2B3350',brillo=.9); pared(2.7,TRAJE,5,6); caja((0,-2,-.03),(7,5,.08),NOCHE_,None,.05,.12); cam(8.0,3.2,0,.9,1.5); caja((0,2.45,4.7),(1.75,.1,1.2),M['wood'],None,.1); caja((0,2.32,4.7),(1.58,.05,1.03),VERDE,None,.05)
    pl=obj((0,2.15,4.7)); e=astilla(.42,pl); e.location=(0,0,-.75); ANI=[ell((.95*cos(a),-.05,.78*sin(a)),(.13,.05,.13),MARFIL,pl) for a in np.linspace(pi/2,pi/2-2*pi,19)[:-1]]; tubo((0,.6,9),(0,.6,7.1),.03,NEGRO); masa(chain((0,.6,7.1),(0,.6,6.75),.12,.5),MOST_,.04,2); punto((0,-.4,6.4),260,(1,.85,.6))
    caja((0,-.4,1.2),(1.95,.75,.1),MADERA,None,.08); [tubo((x,-.4,0),(x,-.4,1.1),.12,MADERA) for x in (-1.6,1.6)]; caja((0,-.5,1.33),(1.2,.5,.02),MARFIL,None,.02,.03); SO=[(soldado(),x,y) for x,y in ((-1.55,.7),(-.65,1.0),(1.65,.6))]; chico=Chico(.85); X=dict(x=.65,y=.55); ca=q('cambian'); SE=dict(mIx=-.95,mIy=-.1,mIz=2.85,mDx=.8,mDy=-.75,mDz=1.65)
    CL=[K(0,X,MIE,CACH,s=.98),K(ca-.05,X,MIE,CACH,s=.93),K(ca+.15,X,SE,s=1.08,cz=-.3,ceja=.15,o=.4),K(ca+.7,X,SE,s=.98,cz=-.2,ceja=.12),K(DUR,X,SE,s=1.03,cz=-.3)]
    def est(t,J):
        for k,o in enumerate(ANI): tam_=asoma(t,ca+.04*k); o.scale=(max(.001,.13*tam_),.05,max(.001,.13*tam_))
        for k,(o,x,y) in enumerate(SO): o.location=(x,y,2.0+.16*abs(sin(9*t+k))*(t>ca)); tam(o,1.05); o.rotation_euler=(0,.1*sin(6*t+k),.3 if x<0 else -.3)
        golpe(t,ca,.04)
    return CL,est
def e2():
    global chico; cueva(CARNE2,VINO,.95,6.8); cam(8.2,3.2,0,.7,1.6); e=astilla(1.2); apunta(e,(0,.7,.3),(.05,0,1)); la=[fija(pieza([(Z,(.46,.3,.32)),((.08,-.05,.05),(.36,.27,.26))],m,.04,3)) for m in (LAD,LAD2)]; mu=q('muro'); BL=[]
    for f in range(8):
        for k in range(5): BL.append((obj(Z,None,la[(f+k)%2]),(k-2+.25*(-1)**f)*.86,.42+.6*f,.02+.055*(f*5+k)*DUR/2.35))
    chico=Chico(.7); SO=[soldado() for _ in range(2)]; X=dict(x=1.1,y=-1.4,z=.3); CL=[K(0,X,GRI,HOMB,cz=-.4,mx=-.08,s=1.0),K(.5,X,MIE,CACH,cz=-.4,mx=-.08,mz=.04,s=1.06),K(mu,X,MIE,CACH,cz=-.35,mx=-.08,mz=.08,s=.95),K(mu+.25,X,GRI,ARR,cz=-.3,mz=.09,s=1.08),K(DUR,X,MIE,HOMB,cz=.1,s=1.0)]
    def est(t,J):
        for o,x,z,h in BL: u=(t-h)/.16; o.hide_render=u<=0; v=1-min(1,max(0,u)); o.location=(x,-.35-1.6*v,z+1.4*v); tam(o,1.02)
        SAC[0]=.012
        for k,o in enumerate(SO): o.location=(-1.35+.75*k,-1.3-.2*k,.55+.3*abs(sin(10*t+k))); tam(o,.8); o.rotation_euler.z=.5
    return CL,est
# ---------- 5: los anos ----------
def calendario(p,s=1):
    o=obj(p); scale(o,s); caja(Z,(1.15,.08,1.25),MARFIL,o,.06); caja((0,-.05,1.0),(1.15,.08,.32),ROJO,o,.06); [ring((i*.5,-.1,1.32),.12,.035,ACERO,o) for i in (-1,1)]; return o
def f1():
    global chico; ciclo('#7FB7A6',brillo=1.0); pared(2.7,TEAL,5,6); caja((0,-2,-.03),(7,5,.08),CREMA,None,.05,.12); cam(7.4,3.2,0,.7,1.4); c=calendario((0,2.3,4.5),1.25); [caja((-.75+.5*k,-.1,.35-.42*j),(.17,.04,.13),AZUL if (k+j)%4 else ROJO,c,.04,.03) for k in range(4) for j in range(3)]
    HO=[(caja(Z,(.55,.015,.6),MARFIL,None,.01,.03),rnd(-1,1),rnd(-1,1),rnd(0,6)) for _ in range(12)]; chico=Chico(.82); an=q('anos'); X=dict(y=-.7); CL=[K(0,X,MIE,HOMB,cz=.1,mz=.08,s=1.0),K(.4,X,MIE,CACH,mz=.08,s=1.06,cz=-.3),K(an,X,GRI,CACH,s=.92),K(an+.2,X,GRI,ARR,s=1.1),K(DUR,X,GRI,CACH,s=1.0)]
    def est(t,J):
        for k,(o,a,b,g_) in enumerate(HO): u=(t-.1*k)/.8; o.hide_render=not 0<u<1.3; o.location=(1.1*a*u*1.6+.2*sin(5*u+g_),2.0-2.4*u,4.3+1.3*u-2.7*u*u+.4*b*u); o.rotation_euler=(2.5*u+g_*.2,.6*sin(6*u+g_),g_*.3)
    return CL,est
def f2():
    global chico; ciclo('#F0C987',brillo=1.02); pared(2.8,SALA2,5,6); caja((0,-2,-.03),(7,5,.08),M['wood'],None,.05,.12); cam(8.2,3.3,0,.9,1.5); caja((0,-1.0,.03),(2.1,1.2,.05),LILA,None,.05); caja((-1.95,2.4,1.2),(.7,.4,1.15),MADERA,None,.08); [caja((-2.3+.23*k,2.05,1.75),(.09,.2,.32),(ROJO,AZUL,VERDE,MOST_)[k%4],None,.03) for k in range(4)]; masa([((-1.95+.22*cos(a),2.3,2.95+.25*sin(a)),(.22,.18,.4)) for a in np.linspace(0,2*pi,8)],HOJA2,.05,3)
    c=calendario((1.35,2.55,5.2),.78); NU=[letra(str(k),(0,-.18,-.2),.55 if k<10 else .85,NEGRO,c) for k in range(1,11)]; mu,di,de=q('mujer'),q('diez'),q('dentro'); w=gente((-.75,.35,0),MORA,1.05,.12,PIEL2,CAFE); masa([((i*.33,.12,.2-.16*k),(.14,.18,.16)) for i in (-1,1) for k in range(5)]+[((x*.12,.26,.15-.16*k),(.16,.14,.16)) for x in (-1,0,1) for k in range(4)],CAFE,.03,3,w.cab)
    lu=obj((.8,-1.35,3.15)); ring(Z,.72,.09,MOST_,lu); ell((0,.06,0),(.7,.04,.7),CARNE3,lu); ea=astilla(.3,lu); apunta(ea,(-.35,-.1,-.32),(.75,0,.7)); tubo((.5,0,-.52),(1.0,0,-1.1),.09,MADERA,lu); chico=Chico(.6); X=dict(x=.75,y=-.9)
    CL=[K(0,X,HOMB,cz=-.35,mx=-.07,s=1.0),K(mu+.1,X,HOMB,cz=-.4,mx=-.08,mz=.05,s=1.06),K(1.5,X,GRI,CACH,s=.95,mz=.08),K(di-.05,X,MIE,CACH,s=.95,mz=.08),K(di+.15,X,GRI,ARR,s=1.12,mz=.08),K(DUR-.3,X,GRI,CACH,s=1.0,mz=.07),K(DUR,X,GRI,CACH,s=1.04,mz=.07)]
    def est(t,J):
        n=min(9,int(10*max(0,t-1.0)/(di+.12-1.0))) if t>1.0 else 0
        for k,o in enumerate(NU): o.hide_render=k!=n
        tam(c,.78*(1+.12*max(0,sin(14*t))*(1.0<t<di+.1))); u=asoma(t,1.35); oculta(lu,u<=0); tam(lu,max(.001,u)); golpe(t,di,.05)
        r_=t>1.45; w.pose(t,J,((-.2,.1),(-1.6,.35)) if not r_ else ((-1.9,-.25),(-1.75,.3)),cejas=.7 if r_ else .2,ojos=1.25 if r_ else 1,boca=.7 if r_ else .1,cz=.35 if r_ else 0,dz=.05*abs(sin(12*t))*r_)
    return CL,est
MOST_=clay('most_','#E8B23A')
# ---------- 6: el escaner no la ve ----------
def g1():
    global chico; ciclo('#CFE3EC',brillo=1.02); ajedrez(HIELO,MARFIL,1.0); pared(2.9,CELE,5,6); cam(8.6,3.35,0,1.0,1.5); to,re,ha=q('tomografia'),q('resonancia'),q('habian')
    masa([((-.75+1.35*cos(a),1.5,2.15+1.35*sin(a)),(.42,.6,.42)) for a in np.linspace(0,2*pi,26)[:-1]],MARFIL,.06,4); masa([((-.75+1.05*cos(a),1.2,2.15+1.05*sin(a)),(.1,.35,.1)) for a in np.linspace(0,2*pi,30)[:-1]],CELE,.04,3); lz=[ell((-.75+1.35*cos(a),.82,2.15+1.35*sin(a)),(.1,.05,.1),LA) for a in np.linspace(0,2*pi,13)[:-1]]
    cm_=obj((-.75,0,0)); caja((0,-.6,1.2),(.55,1.6,.12),AZUL,cm_,.08); caja((0,-.4,.55),(.3,.8,.5),ACERO,cm_,.08); mano=obj((0,-.2,1.62),cm_); masa([(Z,(.36,.5,.17))]+[p for k in range(4) for p in chain((-.27+.18*k,.35,.02),(-.31+.205*k,1.0,.03),.1,.085,8)]+chain((.3,-.1,.02),(.58,.3,.03),.11,.09,8),DEDO,.03,3,mano)
    mo=obj((1.2,1.9,4.9)); caja(Z,(1.05,.14,.82),NEGRO,mo,.1); caja((0,-.12,0),(.92,.05,.68),NOCHE_,mo,.05); ms=masa([(Z,(.3,.05,.28))]+[p for k in range(4) for p in chain((-.24+.16*k,0,.2),(-.27+.18*k,0,.55),.07,.06,6)]+chain((.24,0,-.05),(.42,0,.2),.07,.06,6),LAD2,.02,2,mo,(0,-.2,-.12)); no=letra('?',(.55,-.24,.05),.42,M['num'],mo); u0=no.scale.x; tubo((1.2,2.2,5.7),(1.2,2.2,9),.08,ACERO)
    rg=obj((0,-2.0,3.3)); caja(Z,(1.5,.06,.3),MOST_,rg,.05); [caja((-1.2+.3*k,-.07,.17),(.02,.03,.12 if k%4 else .17),NEGRO,rg,.01,.02) for k in range(9)]; letra('2 cm',(0,-.1,-.1),.95,NEGRO,rg); er=astilla(.66,rg); er.rotation_euler.y=pi/2; er.location=(-1.2,-.05,.62)
    fl=punto((-.75,-1.2,3.2),0,(.7,.9,1),radio=.6); chico=Chico(.72); X=dict(x=1.1,y=-1.0); CL=[K(0,X,HOMB,cz=-.3,mz=.06,s=1.0),K(.5,X,GRI,HOMB,cz=-.3,mz=.08,s=1.06),K(to-.1,X,HOMB,cz=-.45,mx=-.08,s=.95),K(to+.2,X,HOMB,cz=-.45,mx=-.08,s=1.05),K(re+.1,X,HOMB,cz=-.1,mz=.09,s=.96),K(ha,X,MIE,HOMB,cz=.1,mz=.1,s=.94),K(ha+.25,X,GRI,CACH,cz=.05,mz=.1,s=1.08),K(DUR,X,MIE,HOMB,cz=0,s=1.0)]
    def est(t,J):
        u=1-ease((t-to+.35)/.25); oculta(rg,u<=.01); rg.location.z=3.3+3.5*(1-u); er.location.x=-1.2; cm_.location.y=1.3*ease((t-to+.2)/.5)-1.0*ease((t-re+.1)/.25)+1.0*ease((t-re-.2)/.3)
        fl.energy=900*(flash(t,to+.45,.12)+flash(t,re+.35,.12)); a=asoma(t,ha); tam(no,u0*max(.001,a)*(1+.08*sin(12*t))); no.hide_render=a<=0
        for k,o in enumerate(lz): tam(o,.1*(1.5 if (k-int(18*t))%4==0 else .7))
    return CL,est
# ---------- 7: quirofano ----------
def h1():
    global chico; ciclo('#9ADBD0',brillo=1.02); pared(2.8,QUIR,5,6); ajedrez(QUIR2,MARFIL,1.2); cam(8.2,3.3,0,1.0,1.5); g=obj((0,.6,6.6)); tubo((0,0,0),(0,0,2.5),.07,ACERO,g); masa([((.8*cos(a),0,.12*sin(a)-.02),(.3,.45,.16)) for a in np.linspace(0,2*pi,10)[:-1]],MARFIL,.05,3,g); [ell((-.55+.55*k,-.2,-.2),(.2,.2,.08),LUZ,g) for k in range(3)]; punto((0,-.6,5.9),420,(1,.98,.92),radio=.6)
    w=gente((1.35,.8,.0),MORA,.95,-.25,PIEL2,CAFE); masa([((i*.33,.12,.2-.16*k),(.14,.18,.16)) for i in (-1,1) for k in range(5)]+[((x*.12,.26,.15-.16*k),(.16,.14,.16)) for x in (-1,0,1) for k in range(4)],CAFE,.03,3,w.cab)
    d=gente((-1.35,.7,0),QUIR,1.0,.3,None,TEAL); masa([((x*.09,-.3+.03*abs(x),.18),(.09,.07,.12)) for x in range(-3,4)],HIELO,.02,3,d.cab); d.boca.hide_render=True
    tubo((0,-.7,0),(0,-.7,1.35),.09,ACERO); caja((0,-.7,.06),(.5,.4,.05),ACERO,None,.04); masa([((0,-.7,1.42),(.85,.5,.06))]+[((.85*cos(a),-.7+.5*sin(a),1.5),(.1,.1,.07)) for a in np.linspace(0,2*pi,30)[:-1]],ACERO,.03,3); e=astilla(.42); cr,to=q('creia'),q('todas'); RA=destello(12); chico=Chico(.62); X=dict(x=.0,y=-1.5)
    CL=[K(0,X,GRI,CACH,x=1.38,s=1.0,cz=-.45,mx=-.08),K(cr,X,MIE,HOMB,x=1.38,s=1.06,cz=.2,mz=.08),K(to-.1,X,MIE,HOMB,x=1.38,s=.95,cz=-.4,mx=-.08),K(to+.12,X,GRI,CACH,x=1.38,s=1.1,cz=-.45,mx=-.08),K(DUR,X,GRI,CACH,x=1.38,cz=-.4,mx=-.08)]
    def est(t,J):
        u=ease((t-to+.35)/.35); p=V((-.55,-.5,3.6)).lerp(V((-.55,-.95,1.62)),u); apunta(e,p,V((.35,0,-1)).lerp(V((1,0,.08)),u)); golpe(t,to,.05); brilla(RA,t-to,(0,-1.1,1.8),.5,1.8)
        d.pose(t,J,((0,.1),(-1.9+1.0*u,.3)),cejas=.3,ojos=1.1,cz=.35); r_=t>to-.1; w.pose(t,J,((-1.9,-.25),(-1.9,-.25)) if r_ else ((-.7,.4),(-.7,.4)),cejas=.8 if r_ else .3,ojos=1.3 if r_ else 1,boca=.8 if r_ else .5*abs(sin(8*t)),cz=-.35)
    return CL,est
# ---------- 8: parque ----------
def parque():
    ciclo('#8FD0EE',brillo=1.05); caja((0,-2,-.05),(9,8,.1),PASTO3,None,.05,.14); nubes(7.2); masa([((-3.2,5.5,.6),(2.4,1.4,1.2)),((2.8,6,.5),(2.8,1.4,1.4))],HOJA2,.1,3)
    tubo((-1.9,2.4,0),(-1.9,2.4,3.0),.22,MADERA); masa([((-1.9,2.4,4.2),(1.15,.9,1.0)),((-2.6,2.3,3.7),(.75,.7,.65)),((-1.2,2.3,3.75),(.7,.65,.6))],HOJA2,.07,4); [ell((-1.9+.7*cos(k*2.4),1.6,4.0+.7*sin(k*2.4)),(.12,.1,.12),ROJO) for k in range(6)]
    [tubo((x,2.0,0),(1.9,2.0,3.6),.08,AZUL) for x in (1.1,2.7)]; masa(chain((1.75,1.7,3.3),(.75,.2,.5),.22,.24,20)+chain((2.05,1.7,3.3),(1.05,.2,.5),.22,.24,20),ROJO,.05,3); [ell((x,y,.12),(.09,.09,.09),c) for x,y,c in ((-1.4,-1.0,MARFIL),(-1.7,-.2,MOST_),(1.6,-1.1,MARFIL),(1.3,-1.6,ROSA3),(-1.0,-1.8,MOST_))]
MANOS=dict(mIx=-.5,mIy=-1.0,mIz=2.0,mDx=.5,mDy=-1.0,mDz=2.0)
def i1():
    global chico; parque(); cam(7.4,3.15,0,.8,1.4); chico=Chico(.95); mi,ma=q('mirate'),q('manos'); X=dict(y=-.2); CL=[K(0,X,HOMB,s=1.05,ceja=.12),K(mi-.1,X,HOMB,s=.95),K(mi+.15,X,MANOS,cx=.18,mz=-.08,s=1.04,cz=-.2,mx=-.05),K(ma,X,MANOS,cx=.18,mz=-.08,cz=.25,mx=.06,s=.98),K(DUR,X,MANOS,cx=.18,mz=-.08,cz=.1,s=1.02)]
    return CL,lambda t,J:None
def i2():
    global chico; parque(); cam(6.2,3.0,0,.6,1.4); chico=Chico(.95); no=q('no'); X=dict(y=-.2); MU=dict(mIx=-.75,mIy=-.6,mIz=1.6,mDx=.4,mDy=-1.05,mDz=2.0)
    CL=[K(0,X,MANOS,MIE,cx=.15,mz=-.08,s=.96),K(.2,X,MU,GRI,cx=.15,mz=-.07,mx=.05,cz=.15,s=1.06),K(DUR,X,MU,GRI,cx=.12,mz=-.07,mx=.05,cz=.15,s=1.0,ojo=1.35)]
    def vuelo(t):   # la camara entra en la palma y empalma con el plano a1
        u=min(1,(t-no+.05)/(DUR-1/PPS-no+.05))
        if u<=0: return None
        bpy.context.view_layer.update(); k=actua(t,CL); m=chico.root.matrix_world@V((k['mDx']*1.02,k['mDy']*1.06,k['mDz']+.1)); e=u*u*(3-2*u); return CAM.lerp(m+V((0,-.13,0)),e),V((0,0,3.0)).lerp(m,min(1,1.6*e))
    VUELO[0]=vuelo; return CL,lambda t,J:None

exec(trozo('semilla-3d/video.py','# ---------- cierre'),globals())
