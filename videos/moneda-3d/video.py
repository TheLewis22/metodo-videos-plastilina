"""La moneda por dentro del cuerpo, en plastilina: 15 planos.  Usa render.py (pone PLANO y la escena).
Reutiliza semilla-3d/cuerpo.py (chico, tubos, lago) y trozos de semilla-3d/video.py (bano, doctores, cierre de render).
Pruebas: POSES="0,.5" (fracciones), PCT=40, SAL=carpeta, HASTA=n poses, VISTA=A|B (arranque: moneda de frente | desde arriba tapando la luz)."""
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
random.seed(400+IDX)
chico=None; VUELO=[None]
exec((RAIZ/'semilla-3d'/'cuerpo.py').read_text(encoding='utf-8'),globals())
exec(trozo('semilla-3d/video.py','def bano()','def e1()')+trozo('semilla-3d/video.py','def doctor(','def f1()'),globals())

# ---------- moneda, pila, reloj ----------
PLATA,PLATA2,QUEMA,SUELO_C=[clay(*a) for a in (('plata','#C9CED6'),('plata2','#8E97A3'),('quema','#3A1418'),('suelo_c','#E9D3B0'))]
for m in (PLATA,PLATA2): setm(m,Metallic=.45,Roughness=.3)
def disco(p,r_,h,m,g=None):   # cilindro con el eje en Y: la cara mira a la camara
    b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=64,radius1=r_,radius2=r_,depth=2*h); bmesh.ops.rotate(b,cent=Z,matrix=Matrix.Rotation(pi/2,3,'X'),verts=b.verts)
    d=bpy.data.meshes.new('disco'); b.to_mesh(d); b.free(); d.materials.append(m); o=obj(Z,None,d)
    v=o.modifiers.new('R','REMESH'); v.mode='VOXEL'; v.voxel_size=max(.02,min(.035,h*.4)); v.use_smooth_shade=True; o.modifiers.new('S','SMOOTH').iterations=4; return obj(p,g,fija(o))
def mon(p,g=None,s=1,m=None):   # moneda generica: borde y estrella, sin pais ni valor
    m=m or ORO2; o=obj(p,g); scale(o,s); disco(Z,1,.11,m,o); [ring((0,y,0),.88,.07,m,o) for y in (-.11,.11)]
    prisma([((.52 if k%2==0 else .23)*sin(k*pi/5),(.52 if k%2==0 else .23)*cos(k*pi/5)) for k in range(10)],.16,MAIZ if m==ORO2 else PLATA2,o); return o
def pila(p,g=None,s=1):   # pila de boton generica: escalon y signo +
    o=obj(p,g); scale(o,s); disco(Z,1,.12,PLATA,o); disco((0,-.16,0),.8,.08,PLATA,o); ring((0,-.13,0),.86,.03,PLATA2,o)
    for a in ((.26,.03,.07),(.07,.03,.26)): caja((0,-.25,0),a,NEGRO,o,.03,.02)
    return o
def reloj(p):
    g=obj(p); masa([(Z,(.95,.17,.95))],ROJO,.04,2,g); masa([((0,-.12,0),(.8,.12,.8))],MARFIL,.035,2,g); MN=[]
    for k in range(12): a=k*pi/6; ell((.63*sin(a),-.25,.63*cos(a)),(.05,.03,.05) if k%3 else (.08,.03,.08),NEGRO,g)
    for i in (-1,1): ell((i*.6,0,.9),(.27,.16,.24),M['gold'],g)
    for l_,r_ in ((.55,.045),(.36,.06)): m=obj((0,-.27,0),g); masa(chain(Z,(0,0,l_),r_,r_*.8),NEGRO,.018,2,m); MN.append(m)
    ell((0,-.3,0),(.08,.05,.08),ROJO,g); return g,MN
def gira(MN,t,v=14): MN[0].rotation_euler.y=v*t; MN[1].rotation_euler.y=v*t/12
def destello(n=10,m=None): return [ell(Z,.08,m or LC) for _ in range(n)]
def brilla(RA,u,c,r0=1,k=1):   # estallido de puntitos en el plano de la camara
    for j,x in enumerate(RA): a=j*2*pi/len(RA); x.hide_render=not 0<u<.5; d=r0*(1+k*u); x.location=(c[0]+d*cos(a),c[1],c[2]+d*sin(a)); tam(x,.1*(1-2*u) if u<.5 else .001)
def chispas(CH_,c,r0,J,on=True):
    for x in CH_: a=J(pi); d=r0*(1.05+abs(J(.45))); x.hide_render=not on; x.location=(c[0]+d*cos(a),c[1]+J(.2),c[2]+d*sin(a)); x.scale=(.03+abs(J(.05)),.03,.03+abs(J(.05)))
MOR=dict(mIx=-.6,mIy=-.8,mIz=1.75,mDx=.95,mDy=-.85,mDz=2.25,cz=.35)
PUSH=dict(mIx=-.75,mIy=-.3,mIz=.8,mDx=.75,mDy=-.3,mDz=.8)

# ---------- 0: boca por dentro ----------
def a1():
    global chico; B_=os.environ.get('VISTA','A')=='B'; luces('#7A2430',.7,.22); zc=4.3
    pon=tunel(ROSA,-7,6.6,lambda y,a,t:3.05+.17*np.maximum(y,0)+.1*np.sin(2*pi*(y+.6*t)/1.6),lambda y,t:(0*y,3.05+.19*np.maximum(y,0)))
    ell((0,16,6),(14,.3,14),mat('cieloboca',rgb('#4FB4EE'),glow=.8)); masa([((3.95*cos(a),7.0,zc+3.85*sin(a)),(.75,.6,.75)) for a in np.linspace(0,2*pi,36)],ROSA2,.09,3)
    for s_ in (1,-1):       # dientes de arriba y de abajo
        for k in range(8):
            a=s_*(pi/2+(k-3.5)*.27); d=caja((3.15*cos(a),6.3,zc+3.05*sin(a)),(.39,.3,.62),MARFIL,None,.18,.05); d.rotation_euler.y=pi/2-a if s_>0 else -pi/2-a
    masa([((x*.62,y,-.15+.05*max(0,y)-.13*abs(x)+.05*(x%2)),(.62,.75,.5)) for x in range(-3,4) for y in np.arange(-2.5,6.3,.7)],M['tongue'],.07,4)
    punto((1.6,.6,4.6),260,(1,.95,.8),radio=.5); luz=punto((.5,5.2,6.4),1000,(1,.92,.75),radio=.6); punto((0,-3.8,3.8),190,(1,.85,.75)); chico=Chico(.78); m=mon(Z,None,1.55); cae_=q('Por')
    X=dict(x=-.9,y=-.2,z=.35)
    CL=[K(0,X,GRI,ARR,giro=.25,s=1.05,lado=.1),K(.35,X,GRI,ARR,giro=.2,s=.96,lado=-.08),K(.8,X,GRI,CACH,giro=.35,s=1.07,cz=.45,mx=.08,mz=.05),K(cae_-.1,X,GRI,CACH,s=.95,lado=.12),K(cae_+.3,X,MIE,HOMB,s=1.05,cz=-.35,mx=-.08),K(cae_+.7,X,MIE,HOMB,s=.98,cz=.35,mx=.08),K(DUR,X,GRI,ARR,s=.86)]
    def est(t,J):
        pon(t); u=t/DUR
        if B_: m.location=(.2,5.4,10.5-6.0*ease(t/1.1)); tam(m,2.75); luz.energy=1000-800*ease(t/1.1); m.rotation_euler=(.12*sin(3*t),.25*sin(2*t),.15)
        else: m.location=(1.15-.45*u,4.6-4.9*u**1.4,4.35+.22*abs(sin(5*t))-.1*u); m.rotation_euler=(.18*sin(4*t),1.3*t,.45*sin(3.2*t+.4)); golpe(t,.02,.05)
    cam(7.6,3.1,0,-.2,None,26); return CL,est

# ---------- 1: esofago ----------
def esofago(alerta=False):   # corte frontal: pliegues a los lados que aprietan lo atorado
    ciclo('#5E1822' if alerta else '#A83B48',brillo=.6 if alerta else .9); pared(2.6,ROSA2,5,6)
    me=fija(pieza([(Z,(1.35,1.1,.5)),((.2,.1,.1),(1.2,1.0,.45))],ROSA,.06,3)); mr=fija(pieza([((x*.7,0,.05*(x%2)),(.6,.35,.22)) for x in range(-5,6)],ROSA3,.07,3))
    P1=[(obj(Z,None,me),i,k) for i in (-1,1) for k in range(15)]; [obj((0,2.3,1.6*k-1.5),None,mr) for k in range(8)]
    def est(t,J,z0,r_,ap=0):
        for o,i,k in P1:
            z=.85*k-1.2; d=abs(z-z0); w=1.9-sqrt(max(.0,(r_+.12)**2-d*d)) if d<r_ else 1.25*exp(-((d-r_)/1.3)**2); o.location=(i*(3.25-w*(1+.06*ap*sin(7*t+k))),.2,z+J(.02))
    return est
def b1():
    global chico; fo=esofago(); cam(8.4,3.5,0,.3,1.4); chico=Chico(.66); m=mon(Z,None,1.3); h=.5; at=q('atora'); ab=q('aqui'); PV=polvo(8)
    X=dict(x=0,y=-.1,z=4.05); CL=[K(0,X,GRI,HOMB,z=4.6,s=1.05),K(h,X,GRI,HOMB,s=.8),K(h+.25,X,MIE,HOMB,s=1.05),K(at,X,MIE,ARR,z=4.4,s=1.05),K(at+.2,X,GRI,HOMB,s=.82),K(ab+.1,X,MIE,ARR,z=4.4,s=1.05),K(ab+.3,X,GRI,HOMB,s=.82),K(DUR-.35,X,MIE,HOMB,s=1.05,cz=.3),K(DUR,X,MIE,HOMB,s=1.0,cz=-.3)]
    def est(t,J):
        z=2.75+.6*max(0,1-t/h)**1.2; m.location=(0,-.25,z); m.rotation_euler=(0,.5+.05*sin(9*t),.35-.1*ease(t/h)); fo(t,J,2.75,1.3,1); puf(PV,t-h,(0,-.6,2.7),1.1,.4,True)
        for x,f in ((h,.14),(at+.2,.09),(ab+.3,.09)): golpe(t,x,f)
    return CL,est
def b2():
    global chico; luces('#8A2F3A',.75,.25); pon=tunel(ROSA2,-7,12,lambda y,a,t:2.3+.22*np.sin(2*pi*(y+.5*np.sin(5*t)*.3)/1.35)+.03*np.maximum(y,0),lambda y,t:(0*y,3.0+0*y),110); ell((0,12.5,3),(4,.3,4),HUECO)
    punto((0,-3.6,4.2),210,(1,.85,.75)); punto((0,.3,5.0),90,(1,.8,.6)); m=mon(Z,None,1.95); chico=Chico(.72); g,MN=reloj((-.72,-.9,4.5)); cam(7.6,3.1,0,-.1,None,28); d_,me=q('dia'),q('medico')
    PI=obj(Z); tubo((0,0,.75),(0,0,5),.13,NEGRO,PI); masa([((0,0,.7),(.3,.25,.22))],ACERO,.03,2,PI); F_=[obj((i*.12,0,.6),PI) for i in (-1,1)]
    for i,f in zip((-1,1),F_): masa(chain(Z,(i*.38,0,-.45),.1,.09)+chain((i*.38,0,-.45),(i*.08,0,-1.0),.09,.06),ACERO,.025,3,f)
    X=dict(x=.2,y=.3,z=.62); CL=[K(0,X,MIE,PUSH,s=.95,lado=.1)]+[K(.32*k,X,MIE,PUSH,s=1.07 if k%2 else .92,lado=.14*(-1)**k,ojo=.5 if k%2 else 1.1,y=.3+.12*(k%2)) for k in range(1,int(me/.32))]+[K(me+.1,X,HOMB,s=1.08,cz=.2,mz=.08),K(DUR,X,ARR,s=1.0,ceja=.15,mz=.08)]
    def est(t,J):
        pon(t); tam(g,.6*asoma(t,-.3)*(1+.03*sin(18*t))); g.rotation_euler.y=.08*sin(20*t); gira(MN,t); e=ease((t-me+.15)/.35); c=ease((t-me-.2)/.15); s_=1.0*ease((t-me-.45)/.6)
        m.location=(.3,1.9,2.95+s_); m.rotation_euler=(0,.3+.03*sin(12*t),.25); PI.location=(.5,1.35,9.2-3.6*e+s_)
        for i,f in zip((-1,1),F_): f.rotation_euler.y=-i*.45*(1-c)
        golpe(t,me+.3,.05)
    return CL,est
# ---------- 2: estomago ----------
def balsa(s):   # moneda acostada: el grupo mantiene la cara hacia arriba
    o=obj(Z); m=mon(Z,o,s); m.rotation_euler.x=-pi/2; return o,m
def c1():
    global chico; fondo=lago(); cam(8.8,2.55,0,1.8,None,34); chico=Chico(.72); o,m=balsa(1.45); h=.42; GO=gotas(34,ACID)
    X=dict(y=-.4,z=1.2); CL=[K(0,X,GRI,ARR,z=3.3,s=1.08),K(h,X,GRI,ARR,z=1.05,s=.8),K(h+.25,X,MIE,HOMB,z=1.3,s=1.08),K(q('estomago'),X,MIE,HOMB,s=.97,lado=.14,cz=.3),K(DUR,X,MIE,HOMB,s=1.02,lado=-.12,cz=-.3)]
    def est(t,J):
        fondo(t); b=actua(t,CL); o.location=(0,-.4,b['z']-.18 if t<h+.25 else 1.02+.06*sin(4*t)); o.rotation_euler=(.18+.08*sin(4*t),.1*sin(3.3*t),0); salpica(GO,t-h,(0,-.6,.8),1.15); golpe(t,h,.14)
    return CL,est
def c2():
    global chico; fondo=lago(); cam(7.0,2.15,0,2.2,None,40); chico=Chico(.8); o,m=balsa(1.6); ac,ve=q('ataca'),q('casi'); RA=destello(12); GO=[(gotas(12,ACID,.11),t0,x) for t0,x in ((.1,-1.5),(ac-.05,1.5),(ac+.35,-1.4))]
    X=dict(y=-.3,z=1.05); CL=[K(0,X,MIE,HOMB,lado=.12),K(.2,X,GRI,CACH,s=.94,lado=-.14,cz=-.4,mx=-.08),K(ac+.1,X,GRI,CACH,s=1.06,lado=.16,cz=.4,mx=.08),K(ac+.5,X,GRI,CACH,s=.93,lado=-.12,cz=-.4,mx=-.08),K(ve+.1,X,HOMB,s=1.05,mz=-.06),K(ve+.45,X,ARR,s=1.12,ceja=.15,z=1.25),K(DUR,X,ARR,s=1.0,ceja=.13)]
    def est(t,J):
        fondo(t); o.location=(0,-.3,.88+.07*sin(4*t)); o.rotation_euler=(.3+.07*sin(4*t),.13*sin(3.3*t),0); m.rotation_euler.z=.5*t
        for G,t0,x in GO: salpica(G,t-t0,(x,-1.1,.8),.8); golpe(t,t0,.04)
        brilla(RA,t-ve-.2,(0,-1.2,2.4),1.3,.8)
    return CL,est
# ---------- 3: intestino, de lado ----------
def d1():
    global chico; ciclo('#B9603F',brillo=.95); cam(8.6,3.4,0,.5,1.6); pared(3.0,NARAN2,5,6); al=lambda x,t:.35*sin(.8*x+2.6*t)+.15*sin(1.7*x+5.2*t)
    ms=fija(pieza([(Z,(.62,1.5,.8)),((.05,-.2,.15),(.5,1.2,.75))],NARAN,.06,3)); mt=fija(pieza([((0,0,z*.8),(.42,.3,.55)) for z in range(-4,5)],ROSA3,.07,3)); PL=[(obj(Z,None,ms),k,i) for k in range(11) for i in (0,1)]; FO=[(obj(Z,None,mt),k) for k in range(7)]
    SE=[]
    for k in range(1,7): s=obj(Z); caja((0,0,.0),(.7,.09,.38),MARFIL,s,.1); letra(f'{k} m',(0,-.17,0),.95,NEGRO,s); tubo((0,.06,.3),(0,.06,2.0),.06,M['wood'],s); SE.append((s,k))
    m=mon(Z,None,1.12); chico=Chico(.68); v=5.4; X=dict(x=-.1,y=-.4,giro=.35,mIx=-1.0,mIy=-.6,mDx=1.0,mDy=-.6); n=int(DUR/.17); CL=[K(DUR*k/n,X,MIE,s=1.07 if k%2 else .94,lado=.16*(-1)**k,z=.16*(k%2),mIz=2.3 if k%2 else 1.2,mDz=1.2 if k%2 else 2.3,ojo=1.2) for k in range(n+1)]
    suelo_=lambda t:.95+al(0,t)
    def est(t,J):
        for o,k,i in PL: x=(k*.95-v*t)%10.45-5.2; o.location=(x,.2,(.25+al(x,t)) if i==0 else 8.0+.3*sin(.9*x+2*t)+J(.02))
        for o,k in FO: o.location=((k*1.5-.55*v*t)%10.5-5.2,2.5,3.6)
        for s,k in SE: s.location=(2.4+2.05*k-1.25*k*0-v*t*.95,1.0,6.55+al(0,t)*.3); s.hide_render=False
        m.location=(0,-.4,suelo_(t)+1.12); m.rotation_euler.y=v*t/1.12*1.0; chico.root.location.z+=suelo_(t)+2.24
    return CL,est
# ---------- 4: bano ----------
def e1():
    global chico; bano(); inodoro((-.75,.7,0)); cam(8.4,3.0,0,2.0,1.6); chico=Chico(.72); m=mon(Z,None,.62); GO=gotas(26,HIELO,.11); RA=destello(12); cl=q('clin'); h=.3
    X=dict(x=1.2,y=-.5); CL=[K(0,X,MIE,CUE,cz=-.4,mx=-.08,s=.97),K(h+.1,X,GRI,HOMB,cz=-.4,mx=-.08,mz=.06,s=1.1),K(cl,X,HOMB,cz=-.3,mx=-.06,mz=-.06,s=.95),K(DUR,X,ARR,s=1.07,ceja=.15,cz=-.2,mx=-.06,mz=-.05)]
    def est(t,J):
        u=max(0,min(1,(t-h)/(cl-h))); m.location=(-.75+.5*u,.4-1.9*u,1.0+(.62-1.0)*u+4.0*4*u*(1-u)); m.hide_render=t<h; oculta(m,t<h); m.rotation_euler=(0,.3*sin(18*(t-cl))*exp(-4*(t-cl)) if t>cl else 2*t,9*u if u<1 else 9+7*(t-cl)*0+.5*sin(12*(t-cl))*exp(-3*(t-cl)))
        salpica(GO,t-h,(-.75,.4,1.5),.75); brilla(RA,t-cl,(-.25,-1.8,.8),.8,1); golpe(t,cl,.05)
    return CL,est
def e2():
    global chico; bano(); cam(7.0,3.35,0,.9,1.2); chico=Chico(.86); m=mon(Z,None,.95); RA=destello(14); PL_=[(caja(Z,(.09,.02,.13),(ROJO,CELE,M['gold'],VERDE,MORA)[k%5],None,.02,.02),rnd(-1.9,1.9),rnd(-1,1.2),rnd(0,6),rnd(1.6,2.6)) for k in range(34)]
    A_=dict(mIx=-1.0,mIy=-.4,mIz=3.1,mDx=1.0,mDy=-.4,mDz=3.1); X=dict(y=-.2); im=q('imaginas'); CL=[K(0,X,A_,s=.88,ceja=.12),K(.25,X,A_,s=1.08,ceja=.15),K(.6,X,A_,s=.97,lado=.08,ceja=.12),K(im,X,A_,s=1.05,lado=-.08,ceja=.15),K(im+.25,X,A_,s=.98,ojo=.1,ceja=.15),K(DUR,X,A_,s=1.03,ceja=.15,lado=.05)]
    def est(t,J):
        k=actua(t,CL); m.location=(k['lado']*-2.2,-1.02,.86*k['s']*(k['mIz']+k['mDz'])/2+1.14); m.rotation_euler=(0,.1*sin(6*t),.35*sin(5*t)); brilla(RA,(t-.25)%.75,(0,-.3,m.location.z),1.15,.7)
        for o,x,y,a,v_ in PL_: o.location=(x+.15*sin(4*t+a),y,7.6-v_*(t+a*.3)%8); o.rotation_euler=(3*t+a,2*t,a)
    return CL,est
# ---------- 5: cajon ----------
def f1():
    global chico; ciclo('#D9C3A0',brillo=.95); cam(8.0,3.0,0,2.6,1.6); caja((0,0,-.1),(3.4,3.4,.14),SUELO_C,None,.05,.07); caja((0,3.0,2.6),(3.4,.18,2.8),M['wood'],None,.1,.07)
    for i in (-1,1): caja((i*2.75,0,1.4),(.2,3.2,1.6),MADERA,None,.1,.07)
    caja((0,2.7,5.6),(3.4,.4,.2),MADERA,None,.1,.07); tubo((-2.1,2.2,.25),(1.0,2.5,.3),.2,M['gold']); masa(chain((1.0,2.5,.3),(1.6,2.55,.3),.2,.05),MARFIL,.03,2)
    path([(1.6+.3*cos(a)*(1 if k<9 else .7),-2.0+.7*sin(a),.12) for k,a in enumerate(np.linspace(0,1.8*pi,18))],.05,ACERO)
    for x,y,c in ((-2.1,-1.7,ROJO),(-1.6,-2.2,AZUL)): ell((x,y,.13),(.27,.27,.08),c)
    masa([((-1.5+.7*k,2.5,2.0+.1*(k%2)),(.5,.2,.8)) for k in range(5)],CREMA,.05,3)
    m=mon((-1.25,.5,2.35),None,1.12,PLATA); p=pila((1.25,.5,2.35),None,1.12); chico=Chico(.56); ig=q('igual'); no=q('no'); N_=[letra('?',(i*1.25,.2,4.15),.42,M['num'],None,M['ink']) for i in (-1,1)]; u0=N_[0].scale.x
    X=dict(y=-1.1); CL=[K(0,X,HOMB,s=.95),K(.35,X,HOMB,cz=-.6,mx=-.1,x=-.15,s=1.05),K(q('se'),X,HOMB,cz=.6,mx=.1,x=.15,s=.97),K(ig,X,MIE,CACH,cz=-.6,mx=-.1,x=-.15,s=1.07),K(ig+.4,X,MIE,CACH,cz=.6,mx=.1,x=.15,s=.95),K(no+.35,X,MIE,HOMB,s=1.07),K(DUR,X,MIE,HOMB,s=1,cz=.15)]
    def est(t,J):
        for o,i,f in ((m,-1,0),(p,1,1.5)): b=asoma(t+.12,.0 if i<0 else .1); tam(o,1.12*(.8+.2*b)); o.rotation_euler=(-.1,.08*sin(6*t+f),i*-.22+.12*sin(4*t+f)); o.location.z=1.35+.12*abs(sin(5*t+f))
        for k,n in enumerate(N_): a=asoma(t,ig+.1*k); oculta(n,a<=0); tam(n,u0*max(.001,a)); n.location.z=3.35+.1*sin(8*t+k)
    return CL,est
# ---------- 6: esofago en alerta ----------
def g1():
    global chico; fo=esofago(True); cam(8.4,3.5,0,.3,1.4); chico=Chico(.62); p=pila(Z,None,1.25); at=q('Atorada'); CH_=destello(26); PV=polvo(8); lu=punto((0,-2.6,3.2),0,(1,.25,.15),radio=.5); lz=punto((0,-1.6,2.8),0,(1,.9,.5),radio=.2); h=.4
    X=dict(y=-.1,z=4.0); CL=[K(0,X,HOMB,z=4.6,s=1.05),K(h,X,MIE,HOMB,s=.82),K(h+.3,X,MIE,HOMB,s=1.05,mz=-.09),K(at-.1,X,MIE,HOMB,s=.97,mz=-.09,cz=.2),K(at+.12,X,GRI,ARR,z=4.4,s=1.08),K(at+.45,X,GRI,CACH,s=.88),K(at+.8,X,GRI,ARR,z=4.2,s=1.1,lado=.15),K(DUR,X,GRI,CACH,s=.92,lado=-.12)]
    def est(t,J):
        z=2.75+.6*max(0,1-t/h)**1.2; p.location=(J(.03)*(t>at),-.25,z); p.rotation_euler=(0,.12*sin(7*t),.3-.2*ease(t/h)); fo(t,J,2.75,1.25,1); a=ease((t-at+.15)/.2); lu.energy=a*420*(.5+.5*sin(11*t)); lz.energy=a*(50+J(40)); chispas(CH_,(0,-.6,2.75),1.25,J,t>at-.1); puf(PV,t-h,(0,-.6,2.7),1.0,.35,True)
        e=a*(.3+.4*t/DUR); P(ROSA)['Base Color'].default_value=(*(V(rgb('#EE8F8C')[:3]).lerp(V(rgb('#7A2A30')[:3]),e)),1); golpe(t,h,.1); golpe(t,at,.12)
    return CL,est
def g2():
    global chico; luces('#3A0E16',.5,.2); pon=tunel(ROSA2,-7,12,lambda y,a,t:2.5+.22*np.sin(2*pi*(y+1.5*t)/1.35),lambda y,t:(.25*np.sin(.4*y+2*t)*np.minimum(1,np.maximum(y,0)),3.0+0*y),110); ell((0,12.5,3),(4,.3,4),QUEMA)
    cam(7.6,3.1,0,-.1,None,28); p=pila(Z,None,1.75); CH_=destello(34); chico=Chico(.74); do=q('dos'); lu=punto((0,.6,4.6),0,(1,.25,.12),radio=.5); punto((0,-3.6,4.0),190,(1,.8,.7))
    MA=[(masa([(Z,(.62,.5,.4)),((.3,.1,.1),(.4,.4,.3))],QUEMA,.05,3),k) for k in range(16)]; a0,a1_=V(rgb('#D9686E')[:3]),V(rgb('#5A1A22')[:3])
    X=dict(x=-.1,y=-.3,z=.7); n=int((DUR-.2)/.18); CL=[K(0,X,GRI,CACH,y=.5,s=.95,cz=.4)]+[K(.18*k,X,GRI,y=.5-1.2*k/n,s=1.08 if k%2 else .94,lado=.16*(-1)**k,mIx=-1.05,mDx=1.05,mIy=-.6,mDy=-.6,mIz=2.6 if k%2 else 1.4,mDz=1.4 if k%2 else 2.6,z=.7+.15*(k%2),cz=.25 if k%4<2 else -.1) for k in range(1,n)]+[K(DUR,X,GRI,ARR,y=-.75,s=1.08)]
    def est(t,J):
        pon(t); u=ease(t/DUR); P(ROSA2)['Base Color'].default_value=(*a0.lerp(a1_,.25+.75*u),1); p.location=(.1+J(.04),2.6,3.75+J(.04)); p.rotation_euler=(0,.2*sin(5*t),.2); chispas(CH_,(.1,2.1,3.75),1.75,J); lu.energy=500*(.55+.45*sin(12*t)); golpe(t,do,.12); SAC[0]=max(SAC[0],.03)
        for o,k in MA: a=k*2*pi/16; s_=max(.001,1.35*ease((t-.05*(k%5))/1.3)); o.location=(.1+2.2*cos(a),2.7,3.1+2.2*sin(a)); tam(o,s_); o.rotation_euler.y=-a
    return CL,est
# ---------- 7: rayos X ----------
def placa(g,x,doble,r_=.42):   # radiografia: columna, costillas y el circulo tragado
    caja((x,-.14,0),(.93,.05,1.5),NOCHE_,g,.08,.05); tubo((x,-.24,-1.3),(x,-.24,1.3),.07,HIELO,g)
    for k in range(4):
        for i in (-1,1): path([(x+i*(.06+.68*sin(u)),-.24,1.05-.5*k-.26*(1-cos(u))) for u in np.linspace(0,pi/2,10)],.038,HIELO,g)
    return circulo((x,-.36,.25),doble,r_,g)
def circulo(p,doble,r_,g=None):
    o=obj(p,g); scale(o,r_)
    if doble: disco(Z,1,.07,HIELO,o); ring((0,-.1,0),.84,.05,NOCHE_,o); disco((0,-.08,0),.72,.08,MARFIL,o)
    else: disco(Z,1,.1,MARFIL,o)
    return o
def h1():
    ciclo('#26365E',brillo=.6); cam(8.0,3.6,0,.8); setm(HIELO,Emission_Strength=.55); setm(MARFIL,Emission_Strength=.12); g=obj((0,1.6,4.5)); caja(Z,(2.12,.16,1.75),ACERO,g,.15,.06); CI=[placa(g,-1.02,False),placa(g,1.02,True)]
    ds=[doctor((-1.35,-.3,0),.88,.45,NEGRO),doctor((1.35,-.3,0),.88,-.45,M['gold'],PIEL2,True)]; punto((0,-.8,4.4),170,(.6,.8,1)); bu,de=q('buscan'),q('detalle'); LU=obj((0,.6,4.75)); ring(Z,.62,.075,ORO2,LU); tubo((.44,0,-.44),(1.0,0,-1.05),.09,M['wood'],LU)
    def est(t,J):
        for k,d in enumerate(ds): d.pose(t+k,J,((-2.2+.1*sin(5*t),-.15),(-.4,.1))[::1 if k else -1],cejas=.6,ojos=1.3 if t>bu else 1.1,boca=.35*abs(sin(8*t+k)),cz=(.5,-.5)[k]+.15*sin(3*t))
        x=-1.02 if t<bu else -1.02+2.04*ease((t-bu)/.3) if t<de else 1.02-2.04*ease((t-de)/.3) if t<de+.45 else -1.02+2.04*ease((t-de-.45)/.25)
        LU.location=(x+.08*sin(6*t),.6,4.72+.08*cos(6*t)); tam(LU,max(.001,asoma(t,.25))); oculta(LU,t<.25)
    return [K(0),K(DUR)],est
def h2():
    global chico; ciclo('#1E2C50',brillo=.6); cam(7.4,3.3,0,.6); setm(HIELO,Emission_Strength=.5); setm(MARFIL,Emission_Strength=.1); g=obj((0,1.2,4.45)); caja(Z,(2.0,.16,1.3),ACERO,g,.15,.06); caja((0,-.14,0),(1.85,.05,1.15),NOCHE_,g,.08,.05)
    a=circulo((-.95,-.3,.2),False,.72,g); b=circulo((.95,-.3,.2),True,.72,g); [letra(s,(x,-.25,-.86),w_,MARFIL,g) for s,x,w_ in (('MONEDA',-.95,1.25),('PILA',.95,.7))]; do=q('doble'); an=[ring((.95,-.62,.2),r_,.045,LR,g) for r_ in (.74,.5)]; chico=Chico(.5); caja((-.1,-.6,.44),(.75,.55,.46),ACERO,None,.1,.05); punto((0,-1.0,4.4),150,(.7,.85,1))
    SEN=dict(HOMB,mDx=1.0,mDy=-.5,mDz=2.75); X=dict(x=-.1,y=-.6,z=.92); CL=[K(0,X,HOMB,cz=-.4,mx=-.08,mz=.08,s=.96),K(.3,X,HOMB,cz=.4,mx=.08,mz=.08,s=1.05),K(do,X,SEN,MIE,cz=.35,mx=.08,mz=.08,s=1.1),K(do+.4,X,SEN,MIE,s=.98),K(DUR,X,SEN,MIE,s=1.04,cz=.2)]
    def est(t,J):
        for k,o in enumerate(an): z=asoma(t,do+.18*k); oculta(o,z<=0); tam(o,max(.001,z)*(1+.04*sin(14*t)))
        tam(b,.72*(1+.07*max(0,sin(9*(t-do)))*(t>do))); golpe(t,do,.05)
    return CL,est
# ---------- 8: cocina ----------
def cocina():
    global chico; ciclo('#F6DFA8',brillo=1.0); ajedrez(MARFIL,CELE,.9); pared(2.8,CREMA,5,5.2)
    for x in (-2.6,-.9,.8,2.5): caja((x,2.3,1.1),(.8,.45,1.1),TEAL,None,.08,.05); ell((x+.5,1.8,1.5),.09,M['gold'])
    caja((0,2.2,2.3),(4.4,.6,.1),M['wood'],None,.06,.06); caja((.1,2.65,5.0),(1.1,.1,1.0),M['wood'],None,.08,.05); caja((.1,2.55,5.0),(.95,.06,.86),CIELO_,None,.05,.05); caja((.1,2.48,5.0),(.05,.05,.86),M['wood'],None,.02); masa([((-.3,2.45,4.6),(.3,.05,.2)),((-.05,2.45,4.7),(.3,.05,.25))],M['cloud'],.03,2)
    caja((2.5,2.3,5.3),(.85,.4,1.0),TEAL,None,.08,.05); caja((-2.4,2.3,5.3),(.85,.4,1.0),TEAL,None,.08,.05); masa([((-1.9,2.0,2.65),(.35,.3,.3))]+chain((-1.5,2.0,2.7),(-1.2,2.0,2.95),.08,.05),ROJO,.03,3)
    masa([((1.75,2.0,2.62),(.22,.2,.26))],BARRO,.03,2); [masa(chain((1.75,2.0,2.85),(1.75+.35*cos(a),2.0,3.4+.1*sin(3*a)),.06,.1,6),VERDE,.03,2) for a in (.2,1.2,1.9,2.9)]
    caja((0,-1.0,1.3),(2.2,.7,.09),M['wood'],None,.07); [tubo((x,-1.0,0),(x,-1.0,1.25),.09,M['wood']) for x in (-1.9,1.9)]; chico=Chico(.92)
def control(p,s=1):   # control generico con la bandeja de la pila afuera y vacia
    o=obj(p); scale(o,s); caja((0,0,.45),(.42,.13,.85),NEGRO,o,.14); ell((0,-.15,1.05),(.12,.05,.12),ROJO,o); [ell((x*.22,-.15,.75-.24*k),(.075,.04,.075),(HIELO,CELE,M['gold'])[(x+k)%3],o) for x in (-1,0,1) for k in range(4)]
    caja((0,-.02,-.72),(.36,.09,.4),PLATA2,o,.08); disco((0,-.1,-.75),.28,.03,NEGRO,o); ring((0,-.13,-.75),.29,.04,PLATA,o); return o
def i1():
    cocina(); cam(7.6,3.2,0,1.0); r_=control(Z,.8); bi=q('bien'); X=dict(y=.25); CL=[K(0,X,MOR,s=1.02,ceja=.1,mx=.08),K(.35,X,MOR,MIE,mx=.08,s=.96),K(.62,X,MOR,GRI,mx=.08,s=1.07,ojo=1.35),K(bi,X,MOR,MIE,cz=0,s=.98,ojo=1.3,iris=.6),K(DUR,X,MOR,MIE,cz=0,s=1.0,ojo=1.35,iris=.6,cy=.08)]
    def est(t,J): r_.location=(1.08,-1.0,2.62+.05*sin(5*t)); r_.rotation_euler=(.05,.12+.06*sin(5*t),0)
    return CL,est
def i2():
    cocina(); cam(7.6,3.2,0,1.0); r_=control(Z,.8); er=q('era'); X=dict(y=.25)
    CL=[K(0,X,MOR,MIE,cz=0,s=1.0,ojo=1.35,iris=.6,cy=.08),K(.2,X,CUE,MIE,s=.93,cx=.02),K(er,X,CUE,MIE,s=1.04,o=.6,cx=-.05),K(er+.2,X,CUE,GRI,s=1.0,cx=-.08),K(DUR,X,CUE,GRI,s=1.0,cx=-.08)]
    def est(t,J): v=ease(t/.25); r_.location=(1.08+.25*v,-1.0,2.62-.2*v); r_.rotation_euler=(.05,.12+.15*v,0)
    def vuelo(t):   # la camara entra en la boca y empalma con el plano a1
        u=min(1,(t-er+.05)/(DUR-1/PPS-er+.05))
        if u<=0: return None
        bpy.context.view_layer.update(); m=chico.boca.matrix_world.translation.copy(); chico.boca.scale=chico.boca.scale*(1+.7*u); e=u*u*(3-2*u)
        return CAM.lerp(m+V((0,-.48,0)),e),V((0,0,3.2)).lerp(m,min(1,1.6*e))
    VUELO[0]=vuelo; return CL,est

exec(trozo('semilla-3d/video.py','# ---------- cierre'),globals())
