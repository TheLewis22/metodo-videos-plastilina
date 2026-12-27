"""La semilla de sandia por dentro del cuerpo, en plastilina: 15 planos.  Usa render.py (pone PLANO y la escena).
Pruebas: POSES="0,.5" (fracciones), PCT=40, SAL=carpeta, HASTA=n poses, VISTA=A|B (arranque: hacia la camara | desde atras)."""
import os, sys
from pathlib import Path
__file__=str(Path(__file__).resolve()); sys.path.insert(0,str(Path(__file__).parent))
import planos
exec((Path(__file__).parent.parent/'inca'/'inca_base.py').read_text(encoding='utf-8'),globals())
_v=(Path(__file__).parent.parent/'nvidia'/'video.py').read_text(encoding='utf-8')     # materiales y utilidades del video de Nvidia
exec(_v[_v.index('# ---------- materiales'):_v.index('# ---------- actuacion')],globals())
PLANO=os.environ['PLANO']; IDX=[f for _,_,f in planos.PLANOS].index(PLANO); assert planos.PLANOS[IDX][0]==N
C0,C1=planos.CORTES[IDX:IDX+2]; DUR=(C1-C0)/PPS     # q() y boca() usan C0: el tiempo t es relativo al plano
random.seed(200+IDX)
chico=None; VUELO=[None]   # VUELO: funcion t -> (posicion, objetivo) que sustituye a la camara normal

exec((Path(__file__).parent/'cuerpo.py').read_text(encoding='utf-8'),globals())     # chico encogido, garganta, esofago, estomago, intestino

# ---------- 4: bano ----------
def bano():
    ciclo('#BFE6EA'); ajedrez(TEAL,MARFIL,.8); pared(2.6,MARFIL,5,5.2)
    for f in range(4):
        for k in range(8): caja((-3.2+.92*k,2.42,.5+.92*f),(.42,.05,.42),CELE if (k+f)%2 else HIELO,None,.05,.05)
    caja((0,2.35,3.75),(6,.1,.09),TEAL,None,.05,.05)
    caja((-1.75,2.35,5.2),(.75,.1,.95),M['gold'],None,.1,.05); caja((-1.75,2.24,5.2),(.62,.06,.82),HIELO,None,.08,.05)                       # espejo
    tubo((1.1,2.2,5.2),(2.6,2.2,5.2),.05,ACERO); masa([((1.85+.12*sin(z),2.1,z),(.5,.09,.2)) for z in np.arange(4.1,5.25,.15)],M['shirt'],.04,3)   # toalla
    caja((-2.0,-.2,.05),(.9,.8,.05),MORA,None,.05,.04)
def inodoro(p):
    o=obj(p); masa([((0,0,.25),(.62,.72,.28)),((0,.05,.75),(.5,.55,.5))],MARFIL,.05,4,o); masa([((.88*cos(a),.95*sin(a)-.1,1.35),(.24,.24,.3)) for a in np.linspace(0,2*pi,26)]+[((0,-.05,1.05),(.85,.9,.25))],MARFIL,.045,4,o)
    ell((0,-.1,1.38),(.78,.84,.06),M['sea'],o); caja((0,1.15,2.35),(1.05,.35,.75),MARFIL,o,.15); caja((0,1.15,3.15),(1.15,.42,.09),MARFIL,o,.08); tubo((.55,.75,2.8),(.85,.7,2.8),.05,ACERO,o)
    masa([((0,0,.75),(.85,.09,.85))],MARFIL,.045,3,o,(0,.78,1.5)).rotation_euler.x=-.12
def e1():
    bano(); inodoro((-.35,.7,0)); cam(8.4,3.0,0,2.3,1.6); monta(.66,.55); GO=gotas(34,HIELO,.12); GO2=gotas(12,HIELO,.1); h=.1; at=.75
    X=dict(x=.75,y=-1.7,z=.25); CL=[K(0,GRI,ARR,x=-.35,y=.55,z=.95,s=.85),K(h+.28,GRI,ARR,x=-.1,y=-.1,z=3.3,s=1.18,lado=.15),K(at,X,GRI,ARR,s=.76),K(at+.2,X,HOMB,s=1.08),K(q('no')-.1,X,HOMB,s=.97,cz=.35,mx=.06),K(q('no')+.12,X,HOMB,mIz=2.1,mDz=2.1,s=1.05,ceja=.16,cy=.16),K(DUR,X,HOMB,s=.98,cy=.12)]
    def est(t,J): salpica(GO,t-h,(-.35,.5,1.5),.85); salpica(GO2,t-at,(.75,-1.9,.15),.5); golpe(t,h,.1); golpe(t,at,.06)
    return CL,est
def e2():
    bano(); inodoro((-1.1,1.2,0)); cam(4.7,3.2,.2,.3,.9); monta(1.0,.55); X=dict(x=.2,y=-1.0,z=.05)
    return [K(0,X,cz=.45,mx=.08,s=.96),K(.22,X,cz=0,mx=0,s=1.05,ceja=.17,pena=-.15,cy=.12,incl=.1,ojo=1.12),K(DUR,X,cz=0,s=1.0,ceja=.15,pena=-.15,cy=.15,incl=.14,ojo=.85)],lambda t,J:None
# ---------- 5: hospital ----------
def doctor(p,size,giro,pelo,piel=None,gafas=False):
    m=gente(p,MARFIL,size,giro,piel,pelo); path([(.2*cos(a),-.32-.05*abs(sin(a)),1.02+.38*sin(a)) for a in np.linspace(pi,2*pi,14)],.028,TRAJE,m.h); ell((0,-.4,.63),(.07,.04,.07),ACERO,m.h)
    if gafas: lentes(m)
    return m
def f1():
    ciclo('#CFEBE4'); ajedrez(MURO_,MARFIL,1.0); pared(3.0,BILLE,1.2,1.5); pared(3.05,MARFIL,6,3.6); caja((0,2.85,2.75),(6,.1,.08),TEAL,None,.05,.05); cam(8.2,3.1,0,1.2)
    caja((-1.3,2.9,5.2),(1.0,.1,1.1),ACERO,None,.08,.05); caja((-1.3,2.8,5.2),(.88,.06,.98),CIELO_,None,.05,.05); cr=obj((1.5,2.8,5.6)); caja(Z,(.6,.08,.6),MARFIL,cr,.12); caja((0,-.1,0),(.42,.06,.13),TEAL,cr,.04); caja((0,-.1,0),(.13,.06,.42),TEAL,cr,.04)
    caja((-.6,1.75,1.9),(1.35,.12,1.35),ACERO,None,.2); caja((-.6,.1,.75),(1.3,1.7,.28),MARFIL,None,.18,.07); masa([((-.6+.55*x,1.35,2.35),(.5,.28,.5)) for x in (-1,0,1)],MARFIL,.05,3); p=gente((-.6,.75,.75),CELE,.86,.1,pelo=ACERO)
    masa([((-.6+x*.45,-.3+y*.4,1.12+.1*(x%2)),(.42,.45,.32)) for x in range(-2,3) for y in range(-2,3)],AZUL,.06,3)
    for i in (-1,1): tubo((-.6+i*1.2,-1.4,0),(-.6+i*1.2,-1.4,.7),.08,ACERO)
    tubo((-2.1,.9,0),(-2.1,.9,4.6),.05,ACERO); masa([((-2.0,.85,4.1),(.24,.13,.36))],HIELO,.03,2); d=doctor((1.35,-.3,0),.92,-.4,M['hair'],PIEL2,True)
    mo=obj((1.05,1.9,3.9)); caja(Z,(.75,.2,.52),TRAJE,mo,.1); caja((0,-.18,0),(.64,.05,.41),NEGRO,mo,.05,.03); PT=[ell(Z,.045,LV,mo) for _ in range(26)]; ta=caja(Z,(.24,.03,.32),M['wood'],None,.03); ho=q('hospital')
    def est(t,J):
        tos=t>ho-.7 and sin(9*t)>.2; p.pose(t,J,((-1.0,-.75),(-1.0,-.75)),cejas=.8,ojos=.75 if tos else 1.0,boca=.8 if tos else .15,incl=.14 if tos else .02,cz=.12)
        d.pose(t+1,J,((-1.1,-.1),(-1.35,.15)),cejas=.6,ojos=1.25,cz=-.15+.2*sin(2.5*t),boca=.35*abs(sin(8*t))); ta.location=d.mano(0)+V((.1,-.1,.15)); ta.rotation_euler=(-.4,0,-.3)
        for k,o in enumerate(PT): u=(k/26-t*.9)%1; o.location=(-.55+1.1*k/26,-.27,.3*exp(-((u-.4)/.04)**2)-.18*exp(-((u-.5)/.04)**2)-.02)
    return [K(0),K(DUR)],est
def f2():
    ciclo('#26365E',brillo=.6); cam(8.0,3.6,0,.8); g=obj((0,1.6,4.35)); caja(Z,(2.0,.16,2.0),ACERO,g,.15,.06); caja((0,-.14,0),(1.82,.05,1.82),NOCHE_,g,.08,.05); setm(HIELO,Emission_Strength=.55)
    tubo((0,-.25,-1.5),(0,-.25,1.55),.1,HIELO,g)
    for k in range(5):
        for i in (-1,1): path([(i*(.08+1.3*sin(u)),-.26,1.15-.52*k-.32*(1-cos(u))) for u in np.linspace(0,pi/2,12)],.05,HIELO,g)
    pu=clay('pu','#5C86C9'); masa([((-.72,-.2,.35),(.4,.05,.65)),((-.8,-.2,-.35),(.5,.05,.6))],pu,.04,3,g); co=masa([((.55,-.2,.1),(.3,.05,.42)),((.6,-.2,-.3),(.32,.05,.3))],pu,.04,3,g)
    ma=obj((.6,-.32,-.1),g); masa([(Z,(.2,.07,.17)),((.1,0,.09),(.13,.06,.12))],MARFIL,.025,2,ma); an=ring((.6,-.36,-.1),.42,.045,LR,g); in_=letra('?',(.6,-.45,.72),.42,M['num'],g,M['ink']); u0=in_.scale.x
    ds=[doctor((-1.35,-.3,0),.88,.45,NEGRO),doctor((1.35,-.3,0),.88,-.45,M['gold'],PIEL2,True)]; punto((0,-.8,4.4),170,(.6,.8,1)); ca,co_=q('cancer'),q('colapsado')
    def est(t,J):
        sorp=t>ca
        for k,d in enumerate(ds):
            d.pose(t+k,J,((-2.7,.35),(-2.7,.35)) if sorp else ((-2.2+.1*sin(5*t),-.15),(-.4,.1))[::1 if k else -1],cejas=.9 if sorp else .4,ojos=1.45 if sorp else 1.1,boca=.8 if sorp else .3*abs(sin(8*t+k)),cz=0 if sorp else (.5,-.5)[k],salta=.1 if sorp else 0)
        co.scale=(1,1,1-.22*ease((t-co_)/.5)); m=q('medicos'); tam(ma,1+.12*sin(8*t)); oculta(an,t<m); tam(an,asoma(t,m)*(1+.07*sin(12*t))); oculta(in_,t<ca); tam(in_,u0*asoma(t,ca)); golpe(t,ca,.05)
    return [K(0),K(DUR)],est
# ---------- 6: pulmon por dentro ----------
def g1():
    luces('#2A0E18',.12,.16); pon=tunel(ROSA,-7,9,lambda y,a,t:3.0+.22*np.sin(5*a+2*y)+.14*np.sin(2*pi*y/1.8)-.05*np.maximum(y,0),lambda y,t:(0*y,3.1+0*y),90); al=fija(pieza([((.42*cos(a)*(j>0),.12*(j>0),.42*sin(a)*(j>0)),.3) for j,a in enumerate(np.linspace(0,2*pi,8))],ROSA3,.04,3))
    for k in range(70): a=k*2.4; d=2.75*sqrt((k+.5)/70); o=obj((d*cos(a),5.5-.5*d+rnd(-.3,.3),3.1+d*sin(a)),None,al); o.scale=(rnd(.7,1.15),)*3; o.rotation_euler=(rnd(-.4,.4),rnd(0,6),0)
    masa([((x*.4,3.0,.95+.1*(x%2)),(.5,.7,.4)) for x in range(-5,6)],ROSA,.06,3); br=brote((.45,2.3,1.75),None,1.9); ell((.45,2.25,1.55),(.42,.4,.4),HOJA); cam(7.6,3.1,0,.3,None,40)
    sl=bpy.data.lights.new('lin','SPOT'); sl.energy=3200; sl.color=(1,.95,.8); sl.spot_size=.55; sl.spot_blend=.35; sl.shadow_soft_size=.08; so=obj(Z,None,sl); TU=[ell(Z,.17,NEGRO) for _ in range(30)]; ca=masa([(Z,(.27,.36,.27)),((0,-.3,0),(.23,.2,.23))],ACERO,.03,2); ell((0,-.5,0),(.17,.06,.17),LUZ,ca); pl=q('planta')
    lb=punto((.45,.6,3.6),0,(.8,1,.6),radio=.5)
    def est(t,J):
        pon(0); e=ease(t/.5); cab=V((-1.55+.25*sin(3*t)-1.6*(1-e),-.4,4.75+.15*sin(4*t)))
        fin=V((.45,2.3,2.6)); bus=V((1.5*sin(4.2*t+2.4),4.5,3.2+1.3*cos(3.1*t))); m=fin if t>pl-.12 else bus.lerp(fin,ease((t-pl+.45)/.33)); dr=(m-cab).normalized()
        ca.location=cab; ca.rotation_euler=dr.to_track_quat('-Y','Z').to_euler(); so.location=cab+dr*.6; so.rotation_euler=dr.to_track_quat('-Z','Y').to_euler(); ini=V((-3.4,-.8,6.9))
        for k,o in enumerate(TU): u=k/29; o.location=ini*(1-u)**2+V((-3.0,-.6,4.2))*2*u*(1-u)+(cab-dr*.35)*u*u
        a=asoma(t,pl); lb.energy=300*a; tam(br,1.9*(.85+.22*a)); oculta(br,t<pl-.15); br.rotation_euler.y=.1*sin(5*t); golpe(t,pl,.06)
    return [K(0),K(DUR)],est
# ---------- 7: cruce de la garganta ----------
def h1():
    ciclo('#C65560',brillo=.95); cam(8.4,3.3,0,1.0,1.8); pared(2.6,ROSA,5,5.6); masa([((x*.6,.6,-.05+.07*(x%2)),(.6,2.6,.35)) for x in range(-6,7)],ROSA3,.08,3)
    for x in np.arange(-3,3.1,.75): masa([((x,2.45,z),(.42,.16,.3)) for z in np.arange(4.6,8.2,.55)],ROSA2,.06,3)
    for x,tx,c in ((-1.15,'ESTÓMAGO',ACID),(1.15,'PULMÓN',CELE)):
        ell((x,2.4,1.75),(.92,.12,1.25),HUECO); masa([((x+.98*cos(a),2.3,1.75+1.32*sin(a)),(.2,.25,.2)) for a in np.linspace(0,2*pi,30)],ROSA2,.045,3)
        s=obj((x,1.9,3.75)); caja(Z,(1.02,.09,.32),c,s,.1); letra(tx,(0,-.17,0),1.6,NEGRO,s); tubo((0,.05,-.3),(0,.05,-.7),.05,M['wood'],s)
    o,c,O,b=arveja(Z,.98); es,po=q('estomago'),q('por')-.26; PV=polvo(10)
    P_=[(0,(0,-.9,6.4)),(.3,(0,-.9,.85)),(.55,(0,-.9,1.35)),(.75,(0,-.9,.85)),(1.0,(-.1,-.9,.85)),(es,(-1.0,.3,.85)),(es+.5,(-.95,.35,.85)),(po,(.1,-.2,1.25)),(po+.25,(.95,.5,.85)),(DUR,(1.15,2.9,1.1)),(DUR+1,(1.15,2.9,1.1))]
    assert all(a[0]<z[0] for a,z in zip(P_,P_[1:])),P_
    def est(t,J):   # cae, rueda hacia el estomago, se frena y se va por el otro lado
        for (a_,p),(b_,w_) in zip(P_,P_[1:]):
            if t<=b_: o.location=V(p).lerp(V(w_),ease((t-a_)/(b_-a_))); break
        c.rotation_euler=(-1.6*o.location.y,1.6*o.location.x,0); o.rotation_euler.z=-.5 if es-.4<t<po-.1 else .5 if t>=po-.1 else 0; o.scale=(.98,.98,.98*(.75 if .28<t<.4 else 1)); b.scale=(.1,.04,.13 if t<.4 or t>po else .05)
        puf(PV,t-.3,(0,-.9,.4),.5,.6); golpe(t,.3,.06)
        for e in O: e.scale=(1.15,1,1.2) if t>po or t<.4 else (1,1,1)
    return [K(0),K(DUR)],est
def h2():
    luces('#5A2A3A',.7,.25); pon=tunel(ROSA3,-7,16,lambda y,a,t:2.7+.2*np.sin(2*pi*y/1.5)-.07*np.maximum(y,0),lambda y,t:(.03*np.maximum(y,0)**2,2.9+0*y),110); ell((7,17,3),(5,.3,5),HUECO); punto((0,-3.4,4.2),190,(1,.9,.8)); punto((1,6,3.4),200,(.6,.9,1),radio=.6)
    o,c,O,b=arveja((0,-.2,1.35),1.45); br=brote((0,-.2,1.95),None,2.3); RZ=[masa(chain(Z,(i*.75,-.1,-.35),.07,.03)+chain((i*.4,-.05,-.15),(i*.5,-.1,-.5),.05,.02),VERDE,.02,2,None,(i*.45,-.35,.95)) for i in (-1,1)]; h=q('brotó'); RA=[ell(Z,.08,LC) for _ in range(12)]; cam(7.6,3.1,0,.3,None,28)
    def est(t,J):
        pon(0); a=ease((t-h+.1)/.3); r_=asoma(t,h-.1); ya=t>=h-.1; o.location.x=J(.05) if h-.45<t<h else 0; o.scale=(1.45,1.45,1.45*(1 if ya else 1+.1*sin(20*t))); br.scale=(2.3*max(.001,r_),2.3*max(.001,r_),2.3*max(.001,a*(1+.06*sin(9*t)))); oculta(br,not ya); br.rotation_euler.y=.12*sin(8*t)
        for x in RZ: tam(x,r_); oculta(x,not ya)
        for k,x in enumerate(RA): u=(t-h)/.5; an=k*pi/6; x.hide_render=not 0<u<1; x.location=(1.0*cos(an)*(1+u),-.6,3.5+1.0*sin(an)*(1+u)); tam(x,.1*(1-u) if u<1 else .001)
        for e in O: e.scale=(1.25,1,1.3) if ya else (1,1,.6)
        b.scale=(.12,.04,.15 if ya else .03); golpe(t,h-.1,.08)
    return [K(0),K(DUR)],est
# ---------- 8: playa ----------
def playa():
    global chico; ciclo('#8FD8F2',brillo=1.05); caja((0,-3,-.03),(9,6.5,.08),ARENA,None,.05,.14); nubes(8.8); masa([((x*.9,4.6,.35+.1*(x%2)),(.7,.5,.4)) for x in range(-7,8)],M['cloud'],.08,3)
    masa([((x*.9,6.0,.8+.12*(x%2)),(.8,.9,.95)) for x in range(-7,8)],M['sea'],.09,3); ell((-1.55,7.6,7.4),(.8,.2,.8),LUZ)
    masa(chain((2.4,3.2,0),(2.1,3.2,3.0),.24,.19)+chain((2.1,3.2,3.0),(1.55,3.2,5.6),.19,.15),M['wood'],.045,3)
    for k in range(7): a=k*2*pi/7+.3; masa(chain((1.55,3.2,5.7),(1.55+.85*cos(a),3.2+.4*sin(a),6.1),.13,.22,7)+chain((1.55+.85*cos(a),3.2+.4*sin(a),6.1),(1.55+1.6*cos(a),3.2+.7*sin(a),5.2),.22,.05,8),VERDE,.045,3)
    caja((0,-1.0,1.35),(2.15,.75,.09),M['wood'],None,.07); [tubo((x,-1.0,0),(x,-1.0,1.3),.09,M['wood']) for x in (-1.8,1.8)]
    sandia((-1.45,-.85,2.05),.68); p=obj((1.35,-1.2,1.55)); masa([(Z,(.6,.42,.07))],MARFIL,.03,2,p); tajada((-.02,0,.42),p,.52); chico=Chico(.92)
MOR=dict(mIx=-.42,mIy=-1.0,mIz=2.1,mDx=.42,mDy=-1.0,mDz=2.1); BAJ=dict(mIx=-.42,mIy=-.95,mIz=1.9,mDx=.42,mDy=-.95,mDz=1.9)
def i1():
    playa(); cam(7.6,3.2,0,1.0); s=tajada(Z,None,.72); no=q('no'); X=dict(y=.25); GO=gotas(8,PULPA,.04)
    CL=[K(0,X,BAJ,o=.8,s=1.02,ceja=.12),K(.4,X,MOR,o=1,s=1.05,cx=.12,ojo=.8),K(.55,X,MOR,s=.93,cx=.16,ojo=.1),K(.85,X,BAJ,s=1.04,ojo=1.05,ceja=.1),K(no+.1,X,BAJ,s=.97,cz=.25,cy=.1),K(no+.35,X,BAJ,s=1.0,cz=-.25,cy=-.1),K(DUR,X,BAJ,s=1.0,ceja=.12,ojo=1.1)]
    def est(t,J):
        k=actua(t,CL); s.location=(0,.25+.92*(k['mIy']-.22),.92*(k['mIz']+k['mDz'])/2+.12); s.rotation_euler.x=.12; salpica(GO,t-.55,(0,-1.15,2.15),.35)
    return CL,est
def i2():
    playa(); cam(7.6,3.2,0,1.0); s=tajada((0,-.83,1.87),None,.72); se,ah=q('seguro'),q('ahi'); X=dict(y=.25)
    CL=[K(0,X,BAJ,s=1.0,ojo=1.1,ceja=.12),K(.14,X,BAJ,MIE,s=1.07,ojo=1.35,iris=.6),K(se,X,BAJ,MIE,s=1.0,ojo=1.35,iris=.6),K(se+.2,X,CUE,MIE,s=.93,cx=.02),K(ah,X,CUE,MIE,s=1.04,o=.6,cx=-.05),K(ah+.2,X,CUE,GRI,s=1.0,cx=-.08),K(DUR,X,CUE,GRI,s=1.0,cx=-.08)]
    def est(t,J):
        v=ease((t-.14)/.3); s.location=(.5*v,-.83-.37*v,1.87-.22*v); s.rotation_euler=(-1.3*v,.2*v,0)
    def vuelo(t):   # la camara entra en la boca y empalma con la garganta del plano a1
        u=min(1,(t-ah+.05)/(DUR-1/PPS-ah+.05))
        if u<=0: return None
        bpy.context.view_layer.update(); m=chico.boca.matrix_world.translation.copy(); chico.boca.scale=chico.boca.scale*(1+.7*u); e=u*u*(3-2*u)
        return CAM.lerp(m+V((0,-.48,0)),e),V((0,0,3.2)).lerp(m,min(1,1.6*e))
    VUELO[0]=vuelo; return CL,est

# ---------- cierre: arma el plano y renderiza ----------
CL,est=globals()[PLANO]()
CL.sort(key=lambda c:c[0]); CL=[c for k,c in enumerate(CL) if k==len(CL)-1 or CL[k+1][0]-c[0]>.1]
bpy.context.view_layer.update()
NUBES=[(o,o.location.copy()) for o in bpy.data.objects if o.name.startswith('nube')]
camara(H=CAMS['H'],cz=CAMS['cz'],f=CAMS['f'],alto=CAMS['alto'],fstop=CAMS['fstop']); cm=sc.camera; cm.location.x=CAMS['cx']; CAM=cm.location.copy(); ROT=cm.rotation_euler.copy(); cm.data.clip_start=.02
calidad(); ev.taa_render_samples=48; cm.data.dof.focus_distance+=.9
def estado(i):
    t=i/PPS; j=random.Random((C0+i)*977+5); J=lambda a:j.uniform(-a,a); SAC[0]=0
    for x in RUIDO: x.inputs['W'].default_value=J(.05)
    for x in ONDA: x.inputs['Phase Offset'].default_value=J(.35)
    mueve.location=(J(.025),J(.025),J(.025))
    for o,p in NUBES: o.location=p+V((.18*sin(t*.9+p.x),0,J(.015)))
    if chico: k=actua(t,CL); b=boca(t); k['cx']+=.07*b+J(.012); k['cy']+=J(.012); chico.pose(k,b)
    est(t,J)
    u=ease(t/DUR); s=SAC[0]; tun=CAMS['f']<65
    x,y=(.12 if tun else .25)*sin(t*.7+IDX),(.4 if tun else .9)*(u if IDX%2 else 1-u)
    cm.location=CAM+V((x+J(1)*s,y,J(1)*s)); cm.rotation_euler=ROT
    v=VUELO[0] and VUELO[0](t)
    if v: cm.location,m=v; cm.rotation_euler=(m-cm.location).to_track_quat('-Z','Y').to_euler(); cm.data.dof.focus_distance=max(.05,(m-cm.location).length); cm.data.dof.aperture_fstop=8
r.image_settings.file_format='JPEG'; r.image_settings.quality=95
out=base/os.environ.get('SAL','plasti_prueba' if 'PCT' in os.environ else 'plasti'); out.mkdir(exist_ok=True); r.resolution_percentage=int(os.environ.get('PCT',100))
lista=[int(float(x)*(C1-C0-1)) for x in os.environ['POSES'].split(',')] if 'POSES' in os.environ else range(int(os.environ.get('HASTA',C1-C0)))
for i in lista:
    f=out/f'{C0+i:03}.jpg'
    if out.name=='plasti' and f.exists(): continue      # reanudable
    t0=time.time(); estado(i); r.filepath=str(f); bpy.ops.render.render(write_still=True); print(f'POSE {C0+i}: {time.time()-t0:.1f} s',flush=True)
