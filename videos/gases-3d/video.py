"""El gas aguantado, en plastilina: 13 planos.  Usa render.py (pone PLANO y la escena).
Reutiliza semilla-3d/cuerpo.py y trozos de semilla-3d/video.py.
Pruebas: POSES="0,.5" (fracciones), PCT=40, SAL=carpeta, HASTA=n poses, VISTA=A|B (arranque: ascensor entero | de cerca)."""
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
random.seed(700+IDX)
chico=None; VUELO=[None]
exec((RAIZ/'semilla-3d'/'cuerpo.py').read_text(encoding='utf-8'),globals())

GAS,GAS2,SANG,SANG2,VENA,AIRE,PULM,PULM2,MOST,CAMA,NOCHE2,PASTO3=[clay(*a) for a in (('gas','#8FD14A'),('gas2','#6DB338'),('sang','#E0454B'),('sang2','#B32634'),('vena','#8E1E30'),('aire','#BFE4F2'),('pulm','#F4A9B4'),('pulm2','#E27F92'),
    ('most','#E8B23A'),('cama','#5B7FC7'),('noche2','#26305C'),('pasto3','#7CC05A'))]
setm(GAS,Emission_Strength=.12)
PIEL_CHICO=tuple(P(M['skin'])['Base Color'].default_value)
def rubor(u): r_=rgb('#F0604A'); P(M['skin'])['Base Color'].default_value=(*[a+(b-a)*u for a,b in zip(PIEL_CHICO[:3],r_[:3])],1)

# ---------- la nubecita de gas y el globulo ----------
_G=None
def gasito(p=Z,g=None):
    global _G; _G=_G or fija(pieza([(Z,(.6,.42,.5)),((-.5,0,-.12),(.38,.33,.34)),((.5,0,-.12),(.38,.33,.34)),((-.25,0,.34),(.34,.3,.3)),((.28,0,.3),(.3,.28,.28))],GAS,.045,4))
    o=obj(p,g); obj(Z,o,_G);
    for i in (-1,1): ell((i*.2,-.4,.08),(.12,.06,.15),M['eye'],o); ell((i*.2,-.455,.07),(.055,.03,.075),M['pupil'],o)
    ell((0,-.42,-.17),(.09,.04,.055),M['mouth'],o); return o
def globulo(m=None): return fija(pieza([((.27*cos(k*pi/5),0,.27*sin(k*pi/5)),(.2,.17,.2)) for k in range(10)]+[(Z,(.26,.08,.26))],m or SANG,.035,4))

# ---------- 0 y 8: ascensor ----------
def ascensor():
    ciclo('#8D93A6',brillo=1.0); pared(2.6,ACERO,5,6); caja((0,-2,-.03),(7,5,.08),TRAJE,None,.05,.12); [caja((x,2.42,3.4),(.05,.06,3.4),NEGRO,None,.02) for x in (-1.75,0,1.75)]; caja((0,2.4,6.75),(3,.1,.12),GRIS,None,.05)
    caja((0,2.3,4.95),(.75,.08,.42),NEGRO,None,.08); letra('7',(0,2.16,4.95),.45,LR); masa(chain((-2.6,2.1,2.3),(2.6,2.1,2.3),.08,.08),MOST,.03,2); punto((0,-1.0,7.5),260,(1,.95,.85),radio=.8)
    return [gente((-1.6,.9,0),MORA,.98,.15,PIEL2,NEGRO),gente((-.55,1.6,0),AZUL,1.05,0,PIEL2,MADERA),gente((.75,1.7,0),VERDE,1.0,-.1,PIEL2,ACERO),gente((1.65,.7,0),CELE,1.02,-.35,PIEL2,CAFE)]
APRIETA=dict(mIx=.35,mIy=-.95,mIz=1.35,mDx=1.15,mDy=-.8,mDz=1.75); XASC=dict(x=-.45,y=-.9); PNUBE=V((.72,-1.0,.95))
def a1():
    global chico; B_=os.environ.get('VISTA','A')=='B'; G_=ascensor(); cam(5.6 if B_ else 7.6,2.6 if B_ else 3.15,.1,.9,1.6); chico=Chico(.95); nb=gasito(); GO=gotas(12,M['sea'],.06); do=q('donde'); PV=polvo(10)
    CL=[K(0,XASC,MIE,APRIETA,s=.95,lado=.08,cz=.2,mz=.05)]+[K(.16*k,XASC,MIE,APRIETA,s=.92 if k%2 else 1.0,lado=.08+.03*(-1)**k,cz=.2,ojo=1.3 if k%2 else .5) for k in range(1,int((do-.05)/.16))]+[K(do,XASC,GRI,HOMB,s=1.1,cz=.3,mx=.08,mz=-.06),K(do+.4,XASC,MIE,HOMB,s=.97,cz=-.35,mx=-.08,mz=-.06),K(DUR,XASC,MIE,HOMB,s=1.02,cz=.3,mx=.08,mz=-.05)]
    def est(t,J):
        w=1 if t<do-.04 else 0; rubor(1 if w else max(.15,1-(t-do)/.5)); oculta(nb,not w); e=.13*sin(20*t); nb.location=PNUBE+V((J(.03),0,.1*e)); nb.scale=(.98*(1-e),.95,.98*(1+e)); puf(PV,t-do+.04,tuple(PNUBE),.2,.8,True)
        salpica(GO,(t%.6)*.8,(-.45,-1.2,2.7),.35); SAC[0]=max(SAC[0],.015*w)
        for k,m in enumerate(G_): m.pose(t,J,cz=(.25 if k<2 else -.25) if t>do+.2 else 0,cejas=.3,boca=0)
    return CL,est
def i1():
    global chico; G_=ascensor(); cam(7.6,3.15,.1,.9,1.6); chico=Chico(.95); nb=gasito(); al=gasito(); ce,ca=q('cerca'),q('cara'); fi=DUR-.3; X=dict(XASC,x=-.8,giro=.35)
    CL=[K(0,X,HOMB,cz=.3,s=1.0),K(.4,X,HOMB,cz=.4,mz=-.03,s=1.04),K(ce,X,HOMB,cz=.45,mx=.05,mz=-.03,s=.98),K(ca,X,MIE,CACH,cz=.4,mx=.06,s=1.05),K(fi,X,MIE,CACH,cz=.2,s=.98),K(DUR-1/PPS,XASC,MIE,APRIETA,s=.95,lado=.08,cz=.2,mz=.05)]
    def est(t,J):
        f=ease((t-fi)/.25); rubor(f)
        u=(t-.45)/(ca-.35); oculta(al,not 0<u<1.25); al.location=(-.4+1.45*min(1,u),-1.35+.75*min(1,u),2.35+.75*min(1,u)+.06*sin(11*t)); tam(al,.14+.36*max(0,min(1,u)))
        oculta(nb,f<=.05); tam(nb,.98*max(.01,f)); nb.location=PNUBE
        ac=.35*ease(t/.8)*(1-f); r_=ease((t-ca+.1)/.15)*(1-f)
        for k,m in enumerate(G_):
            if k<3: m.pose(t,J,cz=(.2 if k<2 else -.3)*(t>ca),cejas=.3)
            else: m.pose(t,J,((-.2,.1),(-.3,.1)) if r_<.5 else ((-2.3,-.3),(-2.3,-.3)),dx=-.55*ac+.35*r_,cejas=.4-1.4*r_,ojos=1.0-.55*r_,boca=(.6*abs(sin(10*t)) if t<ca-.1 else .15),incl=.12*ac-.2*r_,cz=-.35*(1-r_))
    return CL,est
# ---------- 1: la puerta de salida, como una caja fuerte ----------
def b1():
    global chico; ciclo('#A4503A',brillo=.95); pared(2.6,NARAN2,5,6); caja((0,-2,-.03),(7,5,.1),NARAN,None,.05,.12); cam(8.2,3.25,0,.9,1.5); zc=3.1; R_=1.5
    [masa([((i*2.75+.1*sin(z*2),1.5,z),(.6,.8,.55)) for z in np.arange(0,8.4,.6)],NARAN,.06,3) for i in (-1,1)]
    ell((0,2.45,zc),(R_,.06,R_),mat('salida',rgb('#BDEBFF'),glow=1.6)); masa([(((R_+.12)*cos(a),2.2,zc+(R_+.12)*sin(a)),(.24,.3,.24)) for a in np.linspace(0,2*pi,30)[:-1]],ROSA2,.05,3); caja((0,2.0,5.75),(.95,.08,.3),VERDE,None,.08); letra('SALIDA',(0,1.86,5.75),1.35,MARFIL)
    H_=obj((R_,1.95,zc)); disc=masa([((R_*.62*sqrt(k/40)*cos(2.4*k)*1.35,0,R_*.62*sqrt(k/40)*sin(2.4*k)*1.35),(.3,.16,.3)) for k in range(41)],ACERO,.05,4,H_,(-R_,0,0)); ru=obj((-R_,-.32,0),H_); [tubo((-.5*cos(a),0,-.5*sin(a)),(.5*cos(a),0,.5*sin(a)),.06,MOST,ru) for a in (0,pi/3,2*pi/3)]; ring(Z,.52,.07,MOST,ru)
    chico=Chico(.85); nb=[gasito() for _ in range(3)]; pu,ci,to,fu=q('puerta'),q('cierras'),q('todas'),q('fuerzas'); X0=dict(x=1.35,y=-.6); X=dict(x=.05,y=.55)
    CL=[K(0,X0,HOMB,cz=-.45,mx=-.08,s=1.0),K(.45,X0,GRI,ARR,cz=-.45,mx=-.08,s=1.08),K(pu+.1,X0,MIE,CACH,cz=-.4,mx=-.08,s=.95),K(ci-.3,X,GRI,ARR,s=1.06,lado=.15),K(ci,X,MIE,HOMB,s=.88,ojo=.4)]+[K(ci+.18*k,X,MIE,HOMB,s=.92 if k%2 else 1.03,ojo=.3 if k%2 else 1.25,lado=.05*(-1)**k) for k in range(1,int((DUR-ci)/.18))]+[K(DUR,X,MIE,HOMB,s=.95)]
    def est(t,J):
        c=ease((t-ci+.3)/.3); H_.rotation_euler.z=1.75*(1-c)+J(.01)*c; ru.rotation_euler.y=5*max(0,t-ci); golpe(t,ci,.12); golpe(t,pu,.05); rubor(.9*ease((t-ci)/.6))
        for k,o in enumerate(nb):
            u=ease((t-.12*k)/(pu+.1)); p=V((-2.6-.8*k,-1.6,1.3+.5*k)).lerp(V((-1.15+.85*k,.2-.5*(k%2),(1.5,4.6,4.4)[k])),u); r_=max(0,t-ci); em=.28*max(0,sin(9*r_+k))*(r_>0)
            o.location=p+V((-.25*(k-1)*em*2,.7*em,-.4*em*(1 if k else -1)+.06*sin(9*t+2*k))); o.scale=(.75*(1+.25*em),.75,.75*(1-.25*em)); o.rotation_euler.z=.4*(1-u)
    return CL,est
# ---------- 2: vuelta atras y barriga ----------
def c1():
    global chico; pon=tripa(); cam(7.6,3.1,0,.2,None,28); at=q('atrapado'); chico=Chico(.62); nb=gasito(); X=dict(y=-.2,z=2.2); n=int(at/.2); V_=.95; GO=[gasito() for _ in range(3)]
    CL=[K(at*k/n,X,GRI if k%3 else MIE,ARR if k%2 else HOMB,lado=.2*(-1)**k,cy=-.12*(-1)**k,s=1.06 if k%2 else .95) for k in range(n)]+[K(at,X,GRI,ARR,s=.8,z=2.0),K(at+.2,X,MIE,HOMB,s=1.1),K(at+.5,X,MIE,HOMB,cz=.45,mx=.08,s=.97),K(DUR,X,MIE,HOMB,cz=-.4,mx=-.08,s=1.02)]
    def est(t,J):
        pon(6-(min(t,at)+.12*ease((t-at)/.5))*V_); f=1 if t<at else exp(-7*(t-at)); a=1.1*(1+.25*ease((t-at)/.6)); e=.12*sin(16*t)*f+.25*(1-f)*sin(20*(t-at))*exp(-5*max(0,t-at))
        nb.location=(.12*sin(7*t)*f,-.3,1.55+.1*sin(9*t)*f); nb.scale=(1.35*a*(1-e),1.1*a,a*(1+e)); nb.rotation_euler.z=pi*(1-ease(t/.55)); golpe(t,at,.14)
        for k,o in enumerate(GO): u=ease((t-at-.12*k)/.3); o.location=((-1.55,1.6,-1.4)[k],1.2+3*(1-u),(1.6,2.0,4.3)[k]); tam(o,max(.01,.8*u))
    return CL,est
def c2():
    global chico; ciclo('#9ED7F0',brillo=1.05); caja((0,-2,-.05),(8,8,.1),PASTO3,None,.05,.14); nubes(7.0); cam(8.0,3.2,0,.8,1.6)
    for x,y,s_ in ((-2.5,3.0,1.1),(2.6,2.6,1.0)): tubo((x,y,0),(x,y,1.8*s_),.18,MADERA); masa([((x,y,2.6*s_),(.95,.7,.85)),((x-.5,y,2.3*s_),(.6,.5,.5)),((x+.5,y,2.35*s_),(.6,.5,.5))],VERDE,.07,4)
    caja((0,1.6,.75),(1.7,.32,.09),M['wood'],None,.05); caja((0,1.95,1.35),(1.7,.08,.3),M['wood'],None,.05); [caja((x,1.7,.35),(.09,.3,.35),NEGRO,None,.03) for x in (-1.3,1.3)]
    chico=Chico(.92); ba=masa([(Z,(1.0,.85,.9))],M['shirt'],.05,3,chico.root); bt=[ell((0,-.86,z),(.045,.03,.045),MARFIL,ba) for z in (.25,-.1)]; hi=q('hinchas'); X=dict(y=-.2)
    CL=[K(0,X,MIE,HOMB,cy=-.12,mz=-.08),K(hi-.05,X,MIE,HOMB,s=.93,mz=-.08),K(hi+.15,X,GRI,HOMB,mIx=-1.6,mDx=1.6,mIz=2.1,mDz=2.1,s=1.1,z=.35),K(DUR,X,GRI,HOMB,mIx=-1.6,mDx=1.6,mIz=2.0,mDz=2.0,s=1.0,z=.8,lado=.12)]
    def est(t,J): u=.45+.2*ease(t/hi)+.6*asoma(t,hi); ba.location=(0,-.12-.1*u,1.25); tam(ba,u*(1+.03*sin(18*t))); golpe(t,hi,.05); rubor(.4)
    return CL,est
# ---------- 3: la pared del intestino y la sangre ----------
def frontera():
    pared(3.0,NARAN2,5,6); caja((3.9,2.7,4),(3.55,.2,6),VENA,None,.1,.1); caja((-2.4,-1,-.2),(2.6,4,.25),NARAN,None,.1,.1); PA_=[masa([(Z,(.5,1.5,.4)),((.12,-.3,.05),(.36,1.1,.34))],ROSA3 if k%2 else ROSA,.055,4) for k in range(15)]; gl=globulo(); GL=[(obj(Z,None,gl),rnd(1.2,3.0),rnd(-.6,1.9),rnd(0,1),rnd(0,6)) for _ in range(20)]
    def est(t,z0=None,ab=0):   # ab: cuanto se abre la pared en la altura z0
        for k,o in enumerate(PA_): z=.62*k-.4; d=z-(z0 or 0); o.location=(.35+.05*sin(5*t+k),.2,z+(ab*.55*np.sign(d)*exp(-(d/1.3)**2) if z0 else 0)); o.scale=(1,1,1-.45*ab*exp(-(d/.9)**2) if z0 else 1)
        for o,x,y,p,g_ in GL: u=(p+.42*t)%1; o.location=(x+.15*sin(6*u+g_),y,9.2-10.5*u); o.rotation_euler=(.6*sin(3*t+g_),.4,g_+1.5*t)
    return est
def d1():
    global chico; ciclo('#8A3F2C',brillo=.95); fr=frontera(); cam(7.0,3.0,-.75,.6,1.6); chico=Chico(.85); X=dict(x=-1.35,y=-.6,giro=.25); ra=q('rarisimo'); BU=[(gasito(),rnd(-1.9,-.6),rnd(.2,1.0),1.0+.75*k,rnd(0,6)) for k in range(6)]
    CL=[K(0,X,HOMB,cz=.4,mx=.07,s=1.0),K(.35,X,HOMB,cz=.45,mx=.08,s=1.05),K(ra,X,MIE,CACH,cz=.45,mx=.08,s=.94),K(ra+.2,X,GRI,CACH,cz=.45,mx=.08,s=1.1),K(DUR,X,GRI,CACH,cz=.4,mx=.08,s=1.0)]
    def est(t,J):
        fr(t)
        for o,x,y,z,g_ in BU: u=ease(t/ra); o.location=(x+(-.45-x)*u+.06*sin(14*t+g_),y,z+.12*sin(6*t+g_)); o.rotation_euler.z=.5; tam(o,.5+.04*sin(12*t+g_))
    return CL,est
def d2():
    global chico; ciclo('#8A3F2C',brillo=.95); fr=frontera(); cam(8.2,3.2,.35,.6,1.6); chico=Chico(.62); me,sa=q('mete'),q('sangre'); hz=3.0; nb=gasito(); BU=[(gasito(),.3+.28*k,(1.35,4.9,5.7,2.0,4.4)[k]) for k in range(5)]
    x0=lambda t:-1.25+.95*ease(t/.55)+1.75*ease((t-me+.1)/.35); X=dict(x=0,y=-1.0,z=1.95); n=int(DUR/.18)
    CL=[K(DUR*k/n,X,GRI if k%2 else MIE,ARR if k%3 else CACH,s=1.06 if k%2 else .94,lado=.12*(-1)**k) for k in range(n+1)]
    def est(t,J):
        x=x0(t); ab=max(0,1-abs(x-.35)/1.1); fr(t,hz,ab); z=-.9*ease((t-me-.2)/.8); chico.root.location.x+=x; chico.root.location.z+=z; nb.location=(x,-.75,1.75+z+.05*sin(12*t)); a=.75*(1-.25*ab); nb.scale=(a*(1+.5*ab),a,a); golpe(t,me,.06)
        for o,h,zz in BU: u=ease((t-h)/.7); o.location=(-1.5+3.6*u,-.4,zz-1.2*max(0,u-.6)+.08*sin(9*t+h*9)); tam(o,.42-.1*u); o.rotation_euler.z=.4
    return CL,est
# ---------- 4: tobogan de sangre ----------
def e1():
    global chico; luces('#6E1626',.85,.28); cx_=lambda y,t:1.7*np.sin(.3*y+2.4*t); ce=lambda y,t:((cx_(y,t)-cx_(0*y,t))*np.minimum(1,np.maximum(y,0)/3)*1.2,3.0-.012*np.maximum(y,0)**2+.6*np.sin(.25*y+1.9*t)*np.minimum(1,np.maximum(y,0)/4))
    pon=tunel(SANG2,-6,26,lambda y,a,t:2.5+.1*np.sin(2*pi*(y+7*t)/2.4)+.12*np.sin(4*a+.4*y),ce,170); punto((0,-3.6,3.9),200,(1,.88,.85)); [punto((0,y,3.4),e,(1,.5,.45),radio=.6) for y,e in ((5,260),(11,420))]; ell((0,27,-2),(6,.3,6),VENA); cam(7.6,3.1,0,.3,None,28)
    chico=Chico(.72); nb=gasito(); gl=globulo(); GL=[(obj(Z,None,gl),k/22,rnd(0,2*pi),rnd(1.1,1.75),rnd(0,6)) for k in range(22)]; n=int(DUR/.2); X=dict(y=-.3,z=1.75)
    CL=[K(DUR*k/n,X,GRI if k%3 else dict(animo=1),ARR,lado=.24*(-1)**k,cy=-.14*(-1)**k,x=.28*(-1)**k,s=1.06 if k%2 else .95) for k in range(n+1)]
    def est(t,J):
        pon(t); nb.location=(chico.root.location.x*.9,-.35,1.3+.08*sin(13*t)); nb.scale=(1.25,1.1,.8+.06*sin(17*t)); nb.rotation_euler.y=.25*sin(7*t)
        for o,p,a,r_,g_ in GL:
            y=22-27*((p+.75*t)%1); x,z=(float(v) for v in ce(np.float64(y),t)); a2=a if y>2 or sin(a)>-.2 else -a; o.location=(x+r_*cos(a2),y,z+r_*sin(a2)); o.rotation_euler=(3*t+g_,g_,2*t); tam(o,.95); o.hide_render=y<.7
    return CL,est
# ---------- 5: pulmones ----------
def f1():
    global chico; ciclo('#7C3350',brillo=1.0); cam(8.6,3.4,0,.6,1.6); chico=Chico(.72); nb=gasito(); GB=[]
    for k in range(64):
        a=k*2.4; r_=1.75+1.75*((k*7)%64)/64; x,z=r_*cos(a)*.95,3.5+r_*1.25*sin(a); GB.append((ell(Z,1,(PULM,PULM2,ROSA3)[k%3]),x,rnd(1.0,2.4)-.5*(r_>2.6),z,rnd(.42,.62),rnd(0,1.2)))
    caja((0,-1.0,.35),(1.4,.8,.3),PULM2,None,.25,.06); punto((0,-1.5,3.6),220,(1,.92,.95),radio=.5); pu=q('pulmones'); X=dict(y=-.9,z=.65)
    CL=[K(0,X,GRI,ARR,s=1.0,z=1.6),K(.3,X,GRI,ARR,s=.85),K(.5,X,HOMB,cz=.45,mz=-.07,s=1.06),K(pu+.2,X,ARR,cz=-.4,mz=-.07,s=1.05,ceja=.14),K(DUR,X,ARR,cz=.2,mz=-.07,s=.98,ceja=.14)]
    def est(t,J):
        i_=.5+.5*sin(2*pi*t/1.0-1.2)
        for o,x,y,z,r_,p in GB: tam(o,r_*(.85+.3*(.5+.5*sin(2*pi*t/1.0-1.2-.5*p)))); o.location=(x*(1+.05*i_),y,3.5+(z-3.5)*(1+.05*i_))
        u=ease(t/.9); nb.location=V((1.9,-.6,7.0)).lerp(V((.95,-.6,4.6)),u)+V((0,0,.1*sin(8*t))); tam(nb,.75); golpe(t,.3,.05)
    return CL,est
# ---------- 6: sale por la boca, en la calle ----------
def g1():
    global chico; ciclo('#F6C98C',brillo=1.05); caja((0,-2,-.05),(8,6.5,.1),GRIS,None,.05,.14); cam(7.0,3.1,0,.8,1.4)
    for x,h,m in ((-3.0,3.4,LADRI),(-1.05,4.6,CREMA),(1.0,3.7,CELE),(2.95,4.8,MORADO)):
        caja((x,3.6,h/2),(.92,.5,h/2+.6),m,None,.08,.08); [caja((x+i*.42,3.05,z),(.2,.05,.27),LC if (z+i)%2<1 else NOCHE_,None,.03,.03) for i in (-1,1) for z in np.arange(1.3,h,.95)]
    tubo((-2.1,1.4,0),(-2.1,1.4,4.6),.08,NEGRO); ell((-2.1,1.4,4.8),(.25,.25,.28),LC); m=gente((-1.5,1.1,0),MORA,.8,.35,PIEL2,NEGRO); chico=Chico(1.0); nb=gasito(); bo,re=q('boca'),q('respiras'); X=dict(x=-.1,y=-.1)
    CL=[K(0,X,HOMB,s=1.0,cz=-.15),K(bo-.12,X,REP,s=.9,cy=.12,ojo=.4),K(bo+.08,X,GRI,HOMB,s=1.12,o=1,cy=-.12,ojo=1.3),K(re-.05,X,GRI,HOMB,s=1.0,o=1,mz=-.05),K(re+.3,X,MIE,CUE,mIz=2.2,mDz=2.2,s=.97,mz=-.05),K(DUR,X,MIE,CUE,mIz=2.2,mDz=2.2,s=1.03,mz=-.06)]
    def est(t,J):
        bpy.context.view_layer.update(); c=chico.boca.matrix_world.translation; u=(t-bo+.02)/1.3; oculta(nb,u<=0); e=ease(min(1,max(0,u))); nb.location=c+V((-.05+1.05*e,-.3-.7*e,.02+1.15*e*e+.05*sin(9*t))); tam(nb,.12+.8*e)
        r_=t>bo+.35; m.pose(t,J,((-2.4,-.3),(-2.4,-.3)) if r_ else ((.1,.1),(.1,.1)),cejas=-.8 if r_ else .2,ojos=.6 if r_ else 1,dx=-.25*ease((t-bo-.35)/.3),incl=-.12*r_,cz=.3)
    return CL,est
# ---------- 7: sofa, dormitorio, fabrica ----------
def h1():
    global chico; ciclo('#5A4A86',brillo=1.0); pared(2.8,MORADO,5,6); caja((0,-2,-.03),(7,5,.08),M['wood'],None,.05,.12); cam(7.8,3.1,0,.9,1.5); caja((0,-1.7,.03),(1.9,1.1,.05),MOST,None,.05)
    caja((0,.9,1.0),(1.9,.75,.38),TEAL,None,.2); caja((0,1.55,2.0),(1.9,.28,1.05),TEAL,None,.2); [caja((i*1.95,.8,1.25),(.27,.85,.75),TEAL,None,.18) for i in (-1,1)]
    caja((-1.2,2.55,5.4),(.65,.07,.5),M['gold'],None,.05); caja((-1.2,2.46,5.4),(.52,.04,.38),CELE,None,.03); tubo((2.35,1.9,0),(2.35,1.9,4.3),.06,NEGRO); masa(chain((2.35,1.9,4.9),(2.35,1.9,4.3),.25,.5),LC,.04,2); punto((2.0,1.0,4.4),160,(1,.8,.5))
    chico=Chico(.85); de=q('descuides'); X=dict(y=.25,z=.62); nb=[gasito() for _ in range(3)]; PX=(-1.35,0,1.3)
    CL=[K(0,X,HOMB,s=.95),K(.4,X,ARR,s=1.04,lado=-.08,mIz=2.5,mDz=2.5,ojo=.12,o=.6),K(de-.1,X,ARR,s=.98,lado=-.1,mIz=2.5,mDz=2.5,ojo=.12),K(de+.15,X,MIE,HOMB,s=1.06,cz=.4,mx=.08,mz=-.05),K(DUR,X,MIE,HOMB,s=1.0,cz=-.45,mx=-.08,mz=-.04)]
    def est(t,J):
        for k,o in enumerate(nb): u=ease((t-.15-.18*k)/.35)-.45*exp(-60*(t-de)**2); o.location=(PX[k]+.05*sin(5*t+k),1.95 if k!=1 else 2.1,2.3+(1.35 if k!=1 else 2.1)*u); tam(o,.8); o.rotation_euler.y=.15*sin(4*t+k)
    return CL,est
def h2():
    global chico; ciclo('#1F2A58',brillo=.55); pared(2.8,NOCHE2,5,6); cam(7.8,3.1,0,1.1,1.5); caja((1.35,2.6,5.3),(.85,.08,.95),MARFIL,None,.05); caja((1.35,2.52,5.3),(.72,.06,.82),NOCHE_,None,.04); ell((1.55,2.44,5.55),(.28,.05,.28),LC); [ell((x,2.44,z),(.035,.02,.035),LC) for x,z in ((.95,5.8),(1.05,5.0),(1.75,4.8))]
    caja((0,1.9,2.1),(1.75,.15,1.5),M['wood'],None,.2); caja((0,1.4,2.25),(1.1,.35,.85),MARFIL,None,.25); chico=Chico(.95); man=masa([((x*.55,-.55+.1*(x%2),.75),(.55,.95,.85)) for x in range(-3,4)],CAMA,.06,4); masa([((x*.5,-.75,1.45+.05*(x%2)),(.42,.55,.22)) for x in range(-3,4)],MARFIL,.05,4)
    punto((1.0,-1.2,5.6),190,(.65,.75,1),radio=.6); punto((-1.5,-2.0,2.5),60,(1,.8,.55)); masa([((0,.05,0),(.9,.84,.3)),((.1,.05,.38),(.7,.62,.38)),((.4,.05,.75),(.42,.38,.36)),((.8,0,.85),(.24,.24,.24))],ROJO,.05,3,chico.cab,(0,0,1.25))   # gorro de dormir
    ZZ=[letra('Z',(0,0,0),.4+.12*k,MARFIL) for k in range(3)]; u0=[z.scale.x for z in ZZ]; X=dict(y=.75,z=.45,lado=.12,cz=.15,mIz=1.5,mDz=1.5,mIy=-.6,mDy=-.6,mIx=-.5,mDx=.5)
    CL=[K(0,X,s=.97,o=.35),K(.45,X,s=1.05,o=.7),K(.95,X,s=.96,o=.2),K(DUR,X,s=1.05,o=.7)]
    for t_,d_ in CL: d_.update(ojo=.1)
    def est(t,J):
        man.scale.z=1+.05*sin(2*pi*t/.95)
        for k,z in enumerate(ZZ): v=(.7*t+k/3)%1; z.location=(-.7-.9*v+.15*sin(6*v),-.6,3.6+2.0*v); tam(z,u0[k]*max(.001,sin(pi*v))); z.rotation_euler.y=.3*sin(5*v)
    return CL,est
def h3():
    global chico; ciclo('#3C4A63',brillo=.95); pared(2.9,GRIS,5,6); caja((0,-2,-.03),(7,5,.08),NOCHE_,None,.05,.12); cam(8.2,3.3,0,.9,1.6)
    [tubo((-3,2.5,z),(3,2.5,z),.13,m) for z,m in ((6.9,LADRI),(6.45,TEAL))]; tubo((-1.35,1.6,4.5),(-1.35,1.6,9),.32,ACERO); caja((-1.35,.9,3.1),(.95,.9,1.45),MOST,None,.2); caja((-.38,.5,2.75),(.12,.55,.6),NEGRO,None,.1); [ell((-1.8+.45*k,-.02,4.1),(.12,.08,.12),(LR,LC,LV)[k]) for k in range(3)]
    ENG=[]
    for x,z,r_,s_ in ((-1.6,3.0,.38,1),(-.98,2.55,.27,-1.4)):
        g=obj((x,-.1,z)); masa([((r_*.55*cos(a)*j,0,r_*.55*sin(a)*j),(r_*.42,.1,r_*.42)) for a in np.linspace(0,2*pi,9)[:-1] for j in (.4,1)]+[((r_*1.12*cos(a),0,r_*1.12*sin(a)),(r_*.2,.09,r_*.2)) for a in np.linspace(0,2*pi,9)[:-1]],ACERO,.03,2,g); ell((0,-.1,0),(r_*.25,.06,r_*.25),NEGRO,g); ENG.append((g,s_))
    caja((1.0,.4,1.75),(2.3,.6,.12),NEGRO,None,.08); RO=[masa([(Z,(.2,.55,.2)),((.12,0,0),(.09,.56,.09))],ACERO,.03,2) for _ in range(5)]; [tubo((x,.4,0),(x,.4,1.5),.1,GRIS) for x in (0,2.1)]
    nb=[gasito() for _ in range(6)]; chico=Chico(.6); caja((.3,-1.0,.1),(.9,.55,.12),LADRI,None,.08); X=dict(x=.3,y=-1.1,z=.22); fa=q('fabricando')
    CL=[K(0,X,MIE,HOMB,cz=-.4,mx=-.08,s=1.0),K(.35,X,GRI,CACH,cz=-.4,mx=-.08,s=1.08),K(fa,X,MIE,HOMB,cz=.35,mx=.08,s=.95),K(fa+.25,X,GRI,ARR,cz=.3,s=1.08),K(DUR,X,GRI,CACH,cz=.0,s=1.0)]
    def est(t,J):
        for g,s_ in ENG: g.rotation_euler.y=5*t*s_
        for k,o in enumerate(RO): o.location=(-.9+.95*k,.38,1.55); o.rotation_euler.y=6*t
        for k,o in enumerate(nb):
            v=(k*1.0+1.7*t)%6-.55; o.location=(-.35+v,.3,2.45+.22*max(0,sin(12*t+k))); tam(o,.72*min(1,max(.05,(v+.3)/.6))); o.hide_render=v>3.4
        SAC[0]=max(SAC[0],.012)
    return CL,est

exec(trozo('semilla-3d/video.py','# ---------- cierre'),globals())
