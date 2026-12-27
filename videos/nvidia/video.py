"""CEO de Nvidia por un dia, en plastilina: 28 planos.  PLANO=c1 blender -b --factory-startup -P video.py -- --escena 3
(la escena es la linea del guion; usa render.py, que pone las dos cosas). POSES="0,.5" (fracciones) y PCT=40 para pruebas."""
import os, sys
from pathlib import Path
__file__=str(Path(__file__).resolve()); sys.path.insert(0,str(Path(__file__).parent))
import planos
exec((Path(__file__).parent.parent/'inca'/'inca_base.py').read_text(encoding='utf-8'),globals())
PLANO=os.environ['PLANO']; IDX=[f for _,_,f in planos.PLANOS].index(PLANO); assert planos.PLANOS[IDX][0]==N
C0,C1=planos.CORTES[IDX:IDX+2]; DUR=(C1-C0)/PPS     # q() y boca() usan C0: el tiempo t es relativo al plano
random.seed(5 if PLANO in ('a1','l1') else 100+IDX)
chico=None; AGARRA=[]   # (objeto, mano 0/1, desfase): objetos que siguen la mano del chico

# ---------- materiales ----------
CREMA,TEAL,LADRI,GRIS,BILLE,MURO_,MORADO,VINO,CAFE,SILI,PISO1,NOCHE_=[clay(*a) for a in (('crema','#F3E3C3'),('teal','#2F9C98'),('ladri','#B5563C'),('gris','#6E7686'),('bille','#5FB36A'),
    ('muro_','#C9D6E3'),('morado','#5B3E8F'),('vino','#8E1F33'),('cafe','#4A2A18'),('sili','#2E7D4F'),('piso1','#D9463B'),('noche_','#1B2447'))]
NEON=mat('neon',rgb('#FF4F7B'),glow=3.5); LV=mat('lv',rgb('#39E66B'),glow=3); LR=mat('lr',rgb('#FF2A2A'),glow=2.6); LA=mat('la',rgb('#36B7FF'),glow=2.6); LC=mat('lc',rgb('#FFD27A'),glow=3); LOFF=mat('loff',rgb('#20242E'),rough=.6)
HAZ=bpy.data.materials.new('haz'); HAZ.use_nodes=True; HAZ.surface_render_method='BLENDED'
_n=HAZ.node_tree.nodes['Principled BSDF'].inputs; _n['Base Color'].default_value=(1,.95,.7,1); _n['Emission Color'].default_value=(1,.92,.65,1); _n['Emission Strength'].default_value=1.4; _n['Alpha'].default_value=.045

# ---------- utilidades ----------
def pared(y,m,z=4.5,al=4.8,an=7): return caja((0,y,z),(an,.15,al),m,None,.1,.14)
def ajedrez(m1,m2,l=.8,y0=-7,y1=3.2,x1=5.6):
    b=bmesh.new(); ny=int((y1-y0)/l); nx=int(2*x1/l); G_=[[b.verts.new((-x1+i*l,y0+j*l,0)) for i in range(nx+1)] for j in range(ny+1)]
    for j in range(ny):
        for i in range(nx): b.faces.new((G_[j][i],G_[j][i+1],G_[j+1][i+1],G_[j+1][i])).material_index=(i+j)%2
    d=bpy.data.meshes.new('piso'); b.to_mesh(d); b.free(); d.materials.append(m1); d.materials.append(m2); return obj((0,0,.01),None,d)
def punto(p,e,c,g=None,radio=.3):
    l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=radio; obj(p,g,l); return l
def cono(p,h,r0,r1):   # haz de luz hacia abajo desde p
    b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=False,segments=40,radius1=r1,radius2=r0,depth=h); d=bpy.data.meshes.new('haz'); b.to_mesh(d); b.free(); d.materials.append(HAZ); o=obj((p[0],p[1],p[2]-h/2),None,d); o.visible_shadow=False; return o
def oculta(o,si):
    o.hide_render=si
    for c in o.children: oculta(c,si)
def tam(o,k): o.scale=(max(.001,k),)*3
def tinte(o,m):
    for s in o.material_slots: s.link='OBJECT'; s.material=m
def gente(p,col,size=.6,giro=0,piel=None,pelo=None,capucha=False):
    """Persona generica moderna: la figura de los videos incas sin vincha ni franja."""
    g=Inca(p,col,size,piel,giro); g.pelo=None
    for o in list(g.h.children)+list(g.cab.children):
        if o.data in (_CACHE['vincha'],_CACHE['franja']): bpy.data.objects.remove(o,do_unlink=True)
        elif o.data==_CACHE['pelo']: g.pelo=o; tinte(o,pelo or NEGRO)
    if capucha:
        g.pelo.scale=(1.12,1.12,1.12); g.pelo.location.z=-.04; masa([((0,.05,.05),(.4,.34,.16))],col,.03,3,g.cab)
        caja((0,-.33,.13),(.2,.05,.11),CELE,g.cab,.05,.02); g.boca.hide_render=True
    return g
def lentes(g):
    for i in (-1,1): ring((i*.12,-.37,.36),.1,.014,NEGRO,g.cab)
def grafico(p,an,al,m,g=None,n=9,r=.055):
    """Linea que cae; devuelve [(objeto, fraccion)] para irla mostrando con traza()."""
    rr=random.Random(3); o=obj(p,g); P_=[(-an+2*an*k/n,0,al*(.8-1.7*(k/n)**1.3)+rr.uniform(-.22,.22)*al*(0<k<n)) for k in range(n+1)]; S_=[(tubo(a,b,r,m,o),(k+.5)/n) for k,(a,b) in enumerate(zip(P_,P_[1:]))]
    a,b=V(P_[-2]),V(P_[-1]); f=(b-a).normalized(); S_.append((masa(chain(b,b+f*.34,r*3.6,.02,8),m,.02,2,o),1)); return S_
def traza(S_,u):
    for o,f in S_: o.hide_render=u<f
def silla(x,lado,m=VINO):   # banca de diner de perfil; lado=-1 respaldo a la izquierda
    caja((x,.35,.42),(.55,.75,.42),m,None,.15); caja((x+lado*.55,.35,1.15),(.17,.8,1.15),m,None,.14); caja((x+lado*.55,.35,2.34),(.2,.83,.08),CREMA,None,.06)
def taza(p,g=None,s=1):
    o=obj(p,g); scale(o,s); masa([((0,0,.16),(.17,.17,.17)),((0,0,.28),(.17,.17,.06))]+[((.2+.05*sin(a),0,.17+.09*cos(a)),.035) for a in [k*pi/6 for k in range(7)]],MARFIL,.02,3,o); ell((0,0,.335),(.12,.12,.02),CAFE,o); return o
def mesa(x=-.35,y=-.35,an=1.3):
    caja((x,y,1.3),(an,.62,.07),CREMA,None,.07); caja((x,y,1.22),(an-.03,.6,.05),ACERO,None,.04); caja((x,y,.62),(.12,.12,.6),ACERO,None,.05); caja((x,y,.06),(.5,.4,.06),ACERO,None,.05)
def diner(brillo=.75,noche=True,bancas=True):
    ciclo('#2C2140' if noche else '#D9B98A',brillo=brillo); ajedrez(PISO1,CREMA); pared(3.2,TEAL,1.3,1.4); pared(3.25,CREMA,6,3.4); caja((0,3.05,2.72),(7,.12,.08),ACERO,None,.05,.05)
    caja((.2,3.05,3.95),(1.75,.1,.95),ACERO,None,.08,.06); caja((.2,2.98,3.95),(1.6,.08,.8),NOCHE_ if noche else M['sea'],None,.05,.06)
    if noche:
        ell((1.35,2.86,4.4),(.2,.05,.2),LC)
        for _ in range(14): ell((rnd(-1.25,1.6),2.87,rnd(3.3,4.6)),(.025,.02,.025),LC)
    caja((.2,2.9,3.95),(.05,.06,.8),ACERO,None,.03)
    g=obj((1.0,2.8,5.4)); caja(Z,(1.15,.1,.36),VINO,g,.16); letra('DINER',(0,-.16,0),1.65,NEON,g); path([(x,-.12,z) for x,z in ((-1.09,-.31),(-1.09,.31),(1.09,.31),(1.09,-.31),(-1.09,-.31))],.025,LA,g)
    if bancas: silla(-1.85,-1); silla(1.35,1)
    mesa(); tubo((-.7,-.1,9),(-.7,-.1,5.3),.025,NEGRO); masa(chain((-.7,-.1,5.3),(-.7,-.1,4.95),.1,.36),ROJO,.03,2); ell((-.7,-.1,4.82),(.17,.17,.12),LC); punto((-.35,-.6,4.7),190,(1,.78,.45))
    caja((-.75,-.2,1.52),(.13,.11,.16),ACERO,None,.05); caja((-.75,-.32,1.53),(.09,.02,.1),MARFIL,None,.02)     # servilletero
    ell((-.5,-.05,1.5),(.07,.07,.14),ROJO); ell((-.36,-.02,1.5),(.07,.07,.14),M['gold'])
def gorrito(m): masa(chain((-.2,0,.86),(.2,0,.86),.12,.12)+[((0,0,.94),(.26,.2,.1))],MARFIL,.025,3,m.cab)
CAMS={}
def cam(H=8.6,cz=3.1,cx=0,alto=1.2,fstop=1.1): CAMS.update(H=H,cz=cz,cx=cx,alto=alto,fstop=fstop)

# ---------- actuacion ----------
MES=dict(mIx=-.55,mIy=-.8,mIz=1.62,mDx=.55,mDy=-.8,mDz=1.62)      # manos sobre la mesa
TRI=dict(animo=1,pena=.5); MIE=dict(animo=1,pena=.45,ojo=1.2,ceja=.16,iris=.75); IZQ=dict(cz=-.45,mx=-.07)

XA=dict(x=.72,y=.35,z=.12,giro=-.3)
A0=K(0,XA,MES,cz=-.4,mx=-.08,s=1.0,ceja=.1,pena=.3,ojo=1.12,cx=.02)
def set_a():
    global chico; diner(); chico=Chico(.92); taza((.55,-.55,1.37)); taza((-1.2,-.5,1.37)); cono((-1.6,0,8),7.2,.3,1.15); punto((-1.7,-.7,4),130,(1,.85,.55))
    m=gente((-.95,1.7,0),CELE,.84,.25,pelo=M['hair']); gorrito(m); caja((0,-.4,.75),(.36,.08,.5),MARFIL,m.h,.08)
    li=caja(Z,(.16,.03,.22),M['gold'],None,.03); cam(8.4,3.0,-.1); return m,li
def est_a(m,li,t,J):
    m.pose(t,J,((-1.25,.1),(-1.35,.35)),cejas=.8,ojos=1.35,boca=.35,cz=.35+.12*sin(2*t),incl=.03); li.location=m.mano(0)+V((.05,-.12,.12)); li.rotation_euler=(-.4,0,.2)
def a1():
    m,li=set_a()
    CL=[A0,K(q('CEO'),XA,MES,cz=.15,s=1.04,ceja=.12,ojo=1.1),K(q('Nvidia'),XA,MES,cz=.2,s=.97,ceja=.08),K(q('primero'),XA,HOMB,cz=.1,s=1.03,ceja=.14),K(q('sentarte'),XA,MES,cz=-.45,mx=-.08,s=.95),
        K(q('Dennys'),XA,MES,cz=-.45,mx=-.08,s=1.02,ceja=.12,pena=.3),K(DUR,XA,MES,cz=-.4,mx=-.08,s=1,pena=.35)]
    return CL,lambda t,J: est_a(m,li,t,J)
def l1():
    m,li=set_a()
    CL=[K(0,XA,MES,cz=.2,s=.98,ceja=.1),K(q('dia'),XA,HOMB,cz=.1,s=1.04,ceja=.15,ojo=1.12),K(q('CEO'),XA,MES,cz=.2,s=.98,ceja=.12),(DUR-.3,dict(A0[1])),(DUR,dict(A0[1]))]
    return CL,lambda t,J: est_a(m,li,t-DUR,J)
def a2():   # la mesa vacia, de cerca
    global chico; diner(.45); cam(5.6,2.35,-.75,1.0); chico=Chico(.92); taza((-1.25,-.45,1.37),None,1.25); cono((-1.7,0,7),6.2,.25,1.0); punto((-1.7,-.7,3.6),170,(1,.85,.55)); HU=humo(5)
    X=dict(x=1.0,y=.35,z=.12,giro=-.55); CL=[K(0,X,MES,cz=-.5,mx=-.08),K(q('mesa'),X,MES,cz=-.5,mx=-.08,s=.96,ceja=.14,pena=.4),K(DUR,X,MES,cz=-.45,mx=-.08,mz=-.03,s=1.02,pena=.45,cy=-.12)]
    def est(t,J):
        humea(HU,(-1.25,-.45,1.75),t)
        for o,_,_ in HU: o.scale=o.scale*.35
    return CL,est

def b1():   # el asistente lo saca a rastras por la puerta
    global chico; ciclo('#F3B98B'); caja((0,-4.6,-.02),(9,5.2,.08),MURO_,None,.05,.14); muro(-4.2,4.2,2.6,14,.55,(LADRI,PISO1)); nubes(8); cam(8.8,3.0,-.1)
    caja((1.5,2.25,1.75),(.95,.12,1.8),VINO,None,.08); caja((1.5,2.12,1.8),(.78,.08,1.6),NOCHE_,None,.05); g=obj((0,2.0,6.0)); caja(Z,(1.9,.14,.55),TEAL,g,.2); letra('DINER',(0,-.2,0),2.4,NEON,g)
    for k in range(9): masa(chain((-2.4+k*.6,2.1,4.75),(-2.4+k*.6,1.1,4.2),.31,.31),ROJO if k%2 else CREMA,.05,2)
    caja((-1.6,2.25,2.3),(1.0,.1,1.0),ACERO,None,.06); caja((-1.6,2.15,2.3),(.88,.08,.88),LC,None,.05)
    chico=Chico(.92); a=gente((-1.5,-.2,0),TRAJE,.78,.5,pelo=M['wood']); lentes(a); caja((0,-.37,.95),(.06,.03,.24),ROJO,a.h,.02); PV=polvo(12)
    CL=[K(0,MIE,x=1.5,y=.2,lado=.1,mIx=-1.15,mIy=-.4,mIz=1.75,mDx=1.1,mDz=2.4,o=.8,cz=.3)]
    for k in range(1,6): CL.append(K(DUR*k/5,MIE,x=1.5-.2*k,y=.0,lado=-.22 if k%2 else -.1,z=.12*(k%2),s=1.05 if k%2 else .94,mIx=-1.17,mIy=-.35,mIz=1.75,mDx=1.05,mDz=2.55 if k%2 else 2.0,o=.8 if k%2 else .3,cz=.25,cy=.12*(-1)**k))
    def est(t,J):
        a.p0=V((-.15-1.05*t/DUR,-.25,0)); a.pose(t,J,((.9*sin(11*t),.1),(-.35,1.15)),salta=.12,incl=.04,cejas=-.6,boca=.5,ojos=1.05,cz=.5); a.h.rotation_euler.y=-.2; puf(PV,(t*1.6)%1*.6,(1.4-1.0*t/DUR,-.5,.1),.2,.9)
    return CL,est
def b2():   # dentro del auto: la accion abrio en rojo
    global chico; ciclo('#B8433F',brillo=.85); cam(7.4,3.0,0,.7)
    for x in (-1.5,1.35): caja((x,1.5,2.0),(1.3,.4,1.75),CAFE,None,.35,.08); caja((x,1.35,4.15),(.6,.25,.42),CAFE,None,.2,.06)
    caja((0,2.6,5.6),(4.5,.1,1.35),HIELO,None,.1,.1); caja((0,2.45,7.1),(5,.3,.3),NEGRO,None,.1,.1); ED=[caja((x,2.4,5.0),(.35,.05,rnd(.4,1.1)),(GRIS,TRAJE,LADRI)[k%3],None,.05) for k,x in enumerate(np.arange(-4,5,1.0))]
    chico=Chico(1.05); ph=obj((-.72,-1.3,3.15)); caja(Z,(.95,.13,1.7),NEGRO,ph,.2,.05); caja((0,-.12,0),(.83,.05,1.52),NOCHE_,ph,.1,.04); S_=grafico((-.08,-.22,.1),.48,.75,LR,ph,7,.055); letra('NVDA',(0,-.22,1.15),1.15,LR,ph)
    AG=dict(mIx=-.9,mIy=-.8,mIz=1.9); X=dict(x=1.2,y=-.3,z=-.35); CL=[K(0,X,IZQ,AG),K(q('accion'),X,IZQ,AG,s=.95,mz=.02),K(q('rojo'),X,IZQ,CACH,MIE,o=1,s=1.1),K(DUR,X,IZQ,CACH,MIE,o=.7,s=.96)]
    def est(t,J):
        traza(S_,.15+t/q('rojo')); ph.rotation_euler=(0,J(.02),.12); tam(ph,1+.06*asoma(t,q('rojo')))
        for k,o in enumerate(ED): o.location.x=((k*1.0-3*t)%9)-4.5
    return CL,est

def c1():   # oficina en Santa Clara, pantalla gigante
    global chico; ciclo('#8FC7E8'); caja((0,-3,-.03),(8,6.5,.08),CREMA,None,.05,.14); cam(8.8,3.35,0)
    for x in (-3.1,0,3.1): caja((x,3.0,4.5),(.1,.12,4.6),ACERO,None,.05,.06)
    montana(-3,7,3.6,2.8,PASTO); montana(3,7.5,4.2,3,PASTO2); nubes(8)
    for x in (-1.9,2.2):
        tubo((x,5.2,0),(x+.15,5.2,4.6),.13,M['wood'])
        for a in [k*pi/3 for k in range(6)]: masa(chain((x+.15,5.2,4.6),(x+.15+1.0*cos(a),5.2+.4*sin(a),4.5+.35*sin(a*2)),.14,.03),VERDE,.03,2)
    p=obj((-.1,1.7,4.9)); caja(Z,(2.05,.13,1.15),NEGRO,p,.12,.05); caja((0,-.12,0),(1.92,.05,1.03),NOCHE_,p,.06,.05); S_=grafico((0,-.22,-.05),1.55,.75,LR,p,10,.06)
    for z in (-.6,0,.6): tubo((-1.7,-.18,z),(1.7,-.18,z),.012,GRIS,p)
    for x in (-1.3,1.1): tubo((x,1.8,0),(x,1.8,3.8),.07,ACERO)
    caja((-.9,.1,1.2),(1.15,.5,.08),M['wood'],None,.06); caja((-1.0,.1,1.65),(.45,.05,.32),NEGRO,None,.05); taza((-.2,-.1,1.27))
    for x in (-1.85,.05): caja((x,.1,.55),(.07,.4,.6),M['wood'],None,.04)
    chico=Chico(.92); X=dict(x=.95,y=-.5); CL=[K(0,X,IZQ,s=1,mz=.08,cx=-.15),K(q('ciento'),X,CACH,MIE,cz=-.45,mx=-.07,s=.94,mz=.09,cx=-.18),K(q('Nvidia'),X,CACH,MIE,o=.8,s=1.08),K(DUR,X,CACH,MIE,o=.4,s=.95)]
    def est(t,J): traza(S_,.1+1.05*t/DUR)
    return CL,est
def billete(p,g=None):
    o=obj(p,g); obj(Z,o,_m('bil',lambda:fija(caja(Z,(.62,.33,.05),BILLE,None,.04,.02)))); ell((0,0,.05),(.17,.17,.02),MARFIL,o); return o
def c2():   # boveda: los billetes se derriten
    global chico; ciclo('#3E4C74',brillo=.9); cam(8.4,3.1,0); pared(2.9,GRIS); chico=Chico(.9)
    d=obj((-.1,2.5,4.9)); masa([(Z,(1.75,.3,1.75))],ACERO,.06,3,d); masa([((0,-.25,0),(1.2,.2,1.2))],CELE,.05,3,d); tim=obj((0,-.5,0),d); ell(Z,(.28,.15,.28),M['gold'],tim)
    for k in range(3): tubo((-.95*cos(k*pi/3),0,-.95*sin(k*pi/3)),(.95*cos(k*pi/3),0,.95*sin(k*pi/3)),.08,TRAJE,tim)
    PI=[]
    for k,(x,y,n) in enumerate(((-1.75,.6,16),(-.65,.9,20),(-1.2,-.5,11),(.35,.6,12))):
        g=obj((x,y,0))
        for j in range(n): billete((rnd(-.05,.05),rnd(-.05,.05),.08+.13*j),g).rotation_euler.z=rnd(-.15,.15)
        ch=masa([((0,0,0),(.8,.6,.09))]+[((.7*cos(a),.5*sin(a),0),(rnd(.2,.34),rnd(.18,.3),.07)) for a in [j*pi/4 for j in range(8)]],BILLE,.03,3,None,(x,y-.1,.03)); PI.append((g,ch,k,n))
    GO=[(ell(Z,.1,BILLE),k%4,rnd(-.6,.6),rnd(0,1)) for k in range(22)]
    X=dict(x=1.35,y=-.7); CL=[K(0,X,IZQ,HOMB,MIE,o=.5),K(q('cuatro'),X,IZQ,CACH,MIE,s=1.08,o=1,z=.2),K(q('millones'),X,IZQ,CACH,MIE,s=.92,o=.6),K(q('menos'),X,HOMB,TRI,s=1.03),K(DUR,X,HOMB,TRI,s=.95,cx=.12)]
    def est(t,J):
        tim.rotation_euler.y=t
        for g,ch,k,n in PI: v=ease((t/DUR-.06*k)/.85); g.scale=(1+.35*v,1+.3*v,max(.06,1-.93*v)); g.rotation_euler=(.12*sin(3*t+k)*v,.18*sin(2*t+k)*v,0); e=.3+1.15*v; ch.scale=(e,e,1)
        for o,k,dx,f in GO:
            g,ch,_,n=PI[k]; h=(t*1.4+f)%1; o.location=(g.location.x+dx*1.1,g.location.y-.42,.13*n*g.scale.z*(1-h*h)); o.scale=(.07,.07,.13); o.hide_render=h<.05
    return CL,est
def c3():   # bolsa de valores
    global chico; ciclo('#232B45',brillo=.8); cam(8.6,3.2,0); chico=Chico(.95); g=obj((0,2.2,5.0)); caja(Z,(2.5,.15,1.35),NEGRO,g,.12,.06); b=letra('-3 %',(0,-.25,-.15),3.0,LR,g); b0=b.scale.x
    for k in range(5):
        for j,z in enumerate((1.9,-1.7,-2.2)): caja((-2.3+k*1.15,0,z),(.48,.08,.15),(LR,LV,LR,LR,LR)[(k+j)%5],g,.05,.03)
    GE=[gente((x,y,0),c,.6,gi,pelo=pe) for x,y,c,gi,pe in ((-1.9,.9,AZUL,.3,M['hair']),(1.95,1.0,VERDE,-.3,M['wood']),(-1.0,1.7,MORA,.1,NEGRO),(1.0,1.7,ROJO,-.1,M['hair']))]; PA=[(caja(Z,(.13,.01,.17),MARFIL,None,.01,.02),rnd(-2.4,2.4),rnd(-1.5,1.5),rnd(0,6)) for _ in range(22)]
    X=dict(x=0,y=-.7); CL=[K(0,X,CACH,MIE,o=1),K(q('menos'),X,CACH,MIE,s=1.08,cz=.2),K(q('tres'),X,HOMB,TRI,s=.9,cy=.15),K(DUR,X,HOMB,TRI,s=1,cy=.18)]
    def est(t,J):
        for k,p in enumerate(GE): p.pose(t+k,J,((-2.7+.3*sin(9*t+k),.4),(-2.7+.3*cos(9*t+k),.4)),salta=.15,boca=.9,ojos=1.4,cejas=.8)
        for o,x,y,f in PA: o.location=(x+.2*sin(4*t+f),y,(f-2.2*t)%6.5); o.rotation_euler=(3*t+f,2*t,f)
        tam(b,b0*(1+.06*sin(14*t)))
    return CL,est

def d1():   # avion cruzando el mar
    global chico; ciclo('#79C6EE'); nubes(7.5); cam(8.6,3.4,0)
    OL=[(masa([((x*.9,0,.12*(x%2)),(.62,.5,.3)) for x in range(-5,6)],M['sea'] if k%2 else AZUL,.07,3,None,(0,-3+k*1.25,-.1)),k) for k in range(7)]
    montana(2.6,6.2,3.4,1.5,MONTE,True); montana(1.3,6.4,2.3,1.6,MONTE2)
    a=obj((0,0,3.3)); masa(chain((-1.5,0,0),(1.2,0,0),.5,.55,14)+chain((1.2,0,0),(1.75,0,-.05),.5,.28)+chain((-1.5,0,0),(-2.1,0,.25),.42,.14),MARFIL,.045,4,a); masa(chain((-1.75,0,.1),(-2.2,0,1.05),.24,.14),ROJO,.03,3,a)
    for s in (-1,1): masa(chain((.25,s*.3,-.1),(-.55,s*1.9,-.05),.3,.14),ACERO,.04,3,a); ell((.1,s*1.0,-.3),(.32,.17,.17),ROJO,a)
    for k in range(5): ell((-1.2+k*.45,-.5,.12),(.11,.05,.13),NOCHE_,a)
    chico=Chico(.62); chico.root.parent=a; [setattr(o,'hide_render',True) for o in chico.root.children if o!=chico.tronco]; ES=[(ell(Z,.15,M['cloud']),k/9) for k in range(9)]
    X=dict(x=.45,y=.05,z=-1.0,cz=.4,mx=.07); CL=[K(0,X,ARR),K(DUR*.5,X,ARR,s=1.06,ceja=.14,o=.6),K(DUR,X,ARR)]
    def est(t,J):
        a.location=(-1.1+1.6*t/DUR,0,3.3+.15*sin(5*t)); a.rotation_euler=(.05*sin(4*t),-.1+.04*sin(5*t),.12)
        for o,k in OL: o.location.x=.45*sin(2.6*t+k*1.7); o.location.z=-.1+.1*sin(4*t+k)
        for o,f in ES: u=(t*1.5+f)%1; o.location=a.location+V((-2.3-1.6*u,0,.1*sin(9*f))); tam(o,.22*(1-u))
    return CL,est
def chip(p,g=None,s=1):
    o=obj(p,g); scale(o,s); caja(Z,(.5,.5,.07),SILI,o,.05,.03); caja((0,0,.09),(.3,.3,.06),NEGRO,o,.04,.025); t=letra('CHIP',(0,0,.17),.42,M['num'],o); t.rotation_euler.x=0
    for k in range(5):
        for i in (-1,1): ell((-.36+.18*k,i*.52,0),(.05,.07,.04),M['gold'],o); ell((i*.52,-.36+.18*k,0),(.07,.05,.04),M['gold'],o)
    return o
def fabrica(alarma):
    ciclo('#7E2F3A' if alarma else '#DCEBF5',brillo=.55 if alarma else 1.05); caja((0,-3,-.03),(8,6.5,.08),MURO_,None,.05,.14); pared(3.0,MURO_)
    for x in (-2.2,0,2.2): caja((x,2.8,5.2),(.85,.08,.95),CELE,None,.12,.05)
    for z in (6.8,7.25): tubo((-5,2.5,z),(5,2.5,z),.13,ACERO)
    for x in (-1.3,1.2): caja((x,1.6,3.5),(.42,.4,.9),ACERO,None,.12); tubo((x,1.0,3.1),(x,.3,2.4),.1,GRIS); ell((x,.3,2.3),(.16,.16,.1),M['gold'])
    caja((0,.2,1.15),(4.2,.62,.12),NEGRO,None,.1,.05); caja((0,.2,.6),(4.0,.45,.45),GRIS,None,.1,.07)
    for x in np.arange(-3,3.1,.75): ell((x,-.45,1.15),(.13,.05,.13),ACERO)
    return [chip((-3+1.2*k,.15,1.36),None,.72) for k in range(6)]
def d2():
    global chico; CH_=fabrica(False); cam(8.4,3.1,0); chico=Chico(.92); OB=[gente((x,1.0,0),MARFIL,.72,gi,pelo=MARFIL,capucha=True) for x,gi in ((-1.75,.2),(-.35,0))]
    X=dict(x=1.35,y=-.9); CL=[K(0,X,IZQ,s=1,mz=-.04),K(q('chips'),X,IZQ,mIx=-1.0,mIy=-.7,mIz=1.7,s=1.04,ceja=.13),K(q('otra'),X,HOMB,s=.96,cz=.1),K(q('empresa'),X,HOMB,s=1.03,ceja=.12),K(q('mundo'),X,IZQ,HOMB,TRI,s=.97),K(DUR,X,IZQ,s=1)]
    def est(t,J):
        for k,o in enumerate(CH_): o.location.x=(1.35*k+1.5*t)%8.1-4
        for k,p in enumerate(OB): p.pose(t+k,J,((-1.0+.25*sin(8*t+k),.1),(-1.0+.25*cos(8*t+k),.1)),cz=.2*sin(3*t+k),incl=.08)
    return CL,est
def d3():
    global chico; CH_=fabrica(True); cam(7.4,3.1,0,.8); chico=Chico(.98); OB=[gente((x,1.0,0),MARFIL,.72,gi,pelo=MARFIL,capucha=True) for x,gi in ((-1.9,.3),(-.6,.1))]
    al=obj((0,.4,5.0)); ell(Z,(.34,.3,.4),LR,al); caja((0,0,.4),(.45,.35,.12),NEGRO,al,.05); tubo((0,0,.4),(0,0,3),.06,GRIS,al); l=punto((0,-.8,4.8),0,(1,.12,.08))
    X=dict(x=1.0,y=-1.0); r1=q('retraso'); CL=[K(0,X,CACH,MIE,o=1,s=1.1,z=.15),K(r1-.05,X,CACH,MIE,s=.92,cz=-.2),K(r1+.25,X,HOMB,TRI,s=1.03),K(DUR,X,HOMB,TRI,s=.97)]
    def est(t,J):
        l.energy=700*(.5+.5*sin(12*t)); tam(al,1+.1*sin(12*t))
        for k,p in enumerate(OB): p.pose(t+k,J,((-2.6,.3),(-2.6,.3)),ojos=1.5,cejas=.8)
    return CL,est

def centro():   # pasillo de servidores
    ciclo('#141B3A',brillo=.5); caja((0,-3,-.03),(8,6.5,.08),NOCHE_,None,.05,.14); LU=[]
    for k in range(5):
        for i in (-1,1):
            y=-1.2+1.5*k; x=i*2.35; caja((x,y,3.1),(.62,.62,3.1),TRAJE,None,.1,.08)
            for z in range(9):
                caja((x-i*.02,y-.64,.55+z*.62),(.5,.03,.2),NEGRO,None,.03,.03)
                for j in range(3): LU.append((ell((x-.3+.28*j,y-.7,.55+z*.62),(.055,.04,.055),(LV,LA,LV)[j]),k+rnd(0,.7),rnd(0,6)))
                LU.append((ell((x-i*.64,y-.2+.3*(z%2),.55+z*.62),(.04,.07,.07),LA if z%2 else LV),k+rnd(0,.7),rnd(0,6)))
    pared(6.4,NOCHE_); return LU
def e1():
    global chico; LU=centro(); cam(8.4,3.1,0); chico=Chico(.95); punto((0,1.5,5),420,(.35,.7,1)); punto((0,-3.5,4),260,(.6,.8,1)); c=chip((0,-.6,5.4),None,1.35); c.rotation_euler.x=1.25
    X=dict(y=-.2); CL=[K(0,X,HOMB),K(q('media'),X,ARR,s=1.05,z=.2,ceja=.14),K(q('inteligencia'),X,HOMB,s=.96),K(q('artificial'),X,ARR,s=1.04,z=.15,ceja=.12),K(q('planeta'),X,HOMB,s=.97,cz=.2),K(DUR,X,s=1)]
    def est(t,J):
        for o,_,f in LU: o.hide_render=sin(7*t+f*3)<-.55
        c.location.z=5.4+.1*sin(4*t); c.rotation_euler.z=.25*sin(2.5*t)
    return CL,est
def e2():   # el planeta enchufado a un chip
    ciclo('#5A3C99'); cam(8.6,3.3,0); g=mundo((0,.6,4.25),1.75); chip((0,.4,.35),None,3.1); RU=[]
    for _ in range(50): ell((rnd(-6,6),7.5,rnd(0,11)),rnd(.03,.07),LC)
    for a in range(8):
        w_=a*pi/4+.2; p=[V((1.45*cos(w_),.3+1.2*sin(w_),.7)),V((2.3*cos(w_),.4+1.5*sin(w_),1.7)),V((1.5*cos(w_),.6+1.4*sin(w_),3.3))]; bz=lambda u,p=p:p[0]*(1-u)**2+p[1]*2*u*(1-u)+p[2]*u*u
        path([tuple(bz(k/14)) for k in range(15)],.05,NEGRO); RU+=[(ell(Z,.11,LV),bz,j/3) for j in range(3)]
    def est(t,J):
        g.rotation_euler=(.2,0,1.25+.9*t)
        for o,bz,f in RU: o.location=bz((t*1.3+f)%1)
    return [K(0),K(DUR)],est
def e3():   # se apagan los servidores
    global chico; LU=centro(); cam(7.8,3.1,0); chico=Chico(1.0); l=punto((0,1.5,5),420,(.35,.7,1)); punto((0,-3.2,3.6),150,(.6,.7,1))
    CL=[K(0,CACH,MIE,o=.4),K(q('acaban'),CACH,MIE,s=1.08,o=1,cz=.3,mx=.06),K(DUR,CACH,MIE,s=.95,o=.8,cz=-.3,mx=-.06)]
    def est(t,J):
        f=5.2*(1-t/(DUR*.85)); l.energy=420*max(0,f/5.2)
        for o,k,_ in LU:
            if k>f: tinte(o,LOFF)
    return CL,est
def robot(p,m,s=1,giro=0):
    r_=obj(p); scale(r_,s); r_.rotation_euler.z=giro; caja((0,0,1.0),(.45,.34,.5),m,r_,.14); caja((0,-.36,1.05),(.25,.03,.2),NEGRO,r_,.04,.02); h=obj((0,0,1.95),r_); caja(Z,(.5,.38,.36),MARFIL,h,.14); caja((0,-.36,0),(.4,.05,.24),NEGRO,h,.08,.02); O=[ell((i*.17,-.42,.02),(.09,.03,.09),LA,h) for i in (-1,1)]; tubo((0,0,.35),(0,0,.65),.035,ACERO,h); ell((0,0,.7),.09,LR,h)
    B=[]
    for i in (-1,1): b=obj((i*.52,0,1.3),r_); masa(chain(Z,(i*.12,-.05,-.6),.11,.1)+[((i*.12,-.05,-.7),.15)],ACERO,.025,3,b); B.append(b); masa(chain((i*.22,0,.55),(i*.22,0,.1),.12,.13)+[((i*.22,-.08,.07),(.17,.24,.1))],ACERO,.03,3,r_)
    return r_,h,B,O
def e4():   # robots congelados en el parque
    ciclo('#9ADBC0'); suelo(PASTO); nubes(7.6); cam(8.4,3.2,0); fr=q('frena')
    for x,y in ((-2.7,4),(2.6,4.4),(0,5)): tubo((x,y,0),(x,y,2.4),.2,M['wood']); masa([((x,y,3.4),(1.1,.9,1.0)),((x+.5,y,4.1),(.7,.6,.7)),((x-.5,y,4.0),(.7,.6,.7))],VERDE,.07,3)
    RO=[robot(*a) for a in (((-1.35,.0,0),CELE,1.25,.2),((1.35,-.1,0),M['shirt'],1.25,-.2),((0,1.5,0),MORA,1.45,0))]; ba=obj((-1.35,-1.1,2.1)); caja(Z,(.6,.35,.05),ACERO,ba,.04); taza((-.25,0,.05),ba); taza((.25,0,.05),ba)
    HI=[masa([((x*.3,0,0),(.25,.25,.12)) for x in (-1,0,1)]+sum([chain((x*.22,-.2,0),(x*.22,-.22,-.5),.08,.02) for x in (-1,0,1)],[]),HIELO,.025,3,r_,(0,0,2.35)) for r_,_,_,_ in RO]
    def est(t,J):
        tt=min(t,fr); fz=t>fr
        for k,(r_,h,B,O) in enumerate(RO):
            for i,b in enumerate(B): b.rotation_euler=(-1.3+.8*sin(15*tt+k+i*pi) if k else -1.45,0,0)
            h.rotation_euler=(0,.15*sin(12*tt+k),.4*sin(9*tt+k)); r_.location.z=.12*abs(sin(12*tt+k)); r_.rotation_euler.y=J(.03) if fr<t<fr+.25 else 0
            for o in O: tinte(o,LOFF if fz else LA)
            oculta(HI[k],not fz); tam(HI[k],asoma(t,fr))
        golpe(t,fr,.12)
    return [K(0),K(DUR)],est

def tarima(H,cz,cerca):
    ciclo('#251638',brillo=.42); cam(H,cz,0,.6 if cerca else 1.6); caja((0,2.0,.5),(3.6,1.8,.5),M['wood'],None,.08,.08)
    for i in (-1,1): masa([((i*(1.9+.42*k),3.3-.1*k,4.6),(.32,.3,4.4)) for k in range(5)],VINO,.08,3)
    p=obj((0,3.5,6.9 if cerca else 5.1)); caja(Z,(1.75,.1,1.25),NEGRO,p,.08,.06); caja((0,-.1,0),(1.62,.05,1.12),AZUL,p,.05,.06); return grafico((0,-.2,0),1.25,.85,LR,p,8,.075) if cerca else p
def f1():
    global chico; p=tarima(9.0,3.3,False); chip((0,-.3,0),p,1.5).rotation_euler.x=1.4; chico=Chico(.72); cono((0,1.4,9),8.0,.2,1.3); punto((0,-.2,6.5),520,(1,.92,.75)); punto((0,-6,4),160,(.7,.5,1))
    PU=[]; CO=[M['shirt'],CELE,ROJO,AZUL,VERDE,MORA,GRIS]
    cu={c:fija(pieza([((0,0,.55),(.42,.32,.6))],c,.06,2)) for c in CO}; ca=[fija(pieza([((0,0,1.35),(.33,.33,.36))],m,.05,2)) for m in (NEGRO,M['hair'],M['wood'],M['gold'])]
    for f in range(4):
        for k in range(8-f%2): g=obj((-2.95+.84*k+.42*(f%2),-3.3+.95*f,-.55)); obj(Z,g,cu[CO[(k*3+f*2)%7]]); obj(Z,g,ca[(k*5+f)%4]); PU.append((g,rnd(0,6)))
    X=dict(y=1.5,z=1.0); NER=dict(mIx=-.35,mIy=-.7,mIz=1.6,mDx=.35,mDy=-.7,mDz=1.6)
    CL=[K(0,X,mDx=.9,mDz=2.5,ola=1),K(q('escenario'),X,ARR,s=1.06,z=1.15),K(q('frente'),X,HOMB,MIE,s=.95),K(q('miles'),X,MIE,NER),K(DUR,X,MIE,NER,s=.96)]
    def est(t,J):
        chico.tiembla=J(.03) if t>q('miles') else 0
        for g,f in PU: g.location.z=-.55+.1*abs(sin(5*t+f)); g.rotation_euler.z=.1*sin(3*t+f)
    return CL,est
def f2():
    global chico; S_=tarima(6.6,4.35,True); chico=Chico(1.12); punto((-1,-3,6),420,(1,.92,.75)); punto((1.5,1,5.5),220,(1,.3,.3)); mi=masa(chain((0,0,-.45),(0,0,.2),.06,.08),NEGRO,.02,2); masa([((0,0,.36),(.19,.19,.21))],ACERO,.02,2,mi); AGARRA.append((mi,1,(-.05,-.22,.2)))
    MIC=dict(mDx=.42,mDy=-.95,mDz=1.65); FRN=dict(mIx=-.95,mIy=-.6,mIz=2.35); GO=[(ell(Z,.1,HIELO),x,f) for x,f in ((-.95,0),(.95,.4),(-.75,.6),(.8,.15),(1.05,.75),(-1.05,.3))]
    X=dict(y=.5,z=.75); a=q('accion'); CL=[K(0,X,MIC,MIE,cz=.2,mx=.07),K(q('palabra'),X,MIC,MIE,o=.5,cz=-.1),K(q('mal'),X,MIC,TRI,s=.93,cz=-.2,mx=-.07),K(q('dicha')+.1,X,MIC,MIE,o=1,s=1.08),K(a,X,MIC,IZQ,MIE,mz=.06),K(q('hunde'),X,MIC,TRI,FRN,s=.93),K(DUR,X,MIC,TRI,FRN,s=.97,cy=.12)]
    def est(t,J):
        chico.tiembla=J(.02); traza(S_,.25+.3*t/a if t<a else .55+.5*(t-a)/(DUR-a-.3)); golpe(t,q('hunde'),.05)
        for o,x,f in GO: u=(t*1.1+f)%1; o.location=(x+.25*u*(1 if x>0 else -1),-.75,4.85+.35*sin(pi*u)-1.7*u*u); o.scale=(.07,.07,.11)
    return CL,est

def gpu(p,g=None,s=1):
    o=obj(p,g); scale(o,s); caja(Z,(1.35,.22,.62),NEGRO,o,.12,.04); caja((0,-.05,.6),(1.38,.2,.07),VERDE,o,.04); caja((-1.42,0,-.05),(.06,.3,.75),ACERO,o,.03); caja((.1,.02,-.7),(.75,.06,.1),M['gold'],o,.03); FA=[]
    for x in (-.65,.65):
        ring((x,-.25,0),.5,.045,ACERO,o); f=obj((x,-.26,0),o); ell(Z,(.13,.07,.13),VERDE,f); FA.append(f)
        for k in range(7): a=k*2*pi/7; masa(chain((.1*cos(a),0,.1*sin(a)),(.42*cos(a+.35),0,.42*sin(a+.35)),.07,.09,5),GRIS,.025,2,f)
    return o,FA
def cartel(txt,w):
    o=obj(Z); tubo((0,0,-.7),(0,0,.5),.04,M['wood'],o); caja((0,-.03,.75),(w,.06,.36),MARFIL,o,.05,.04); letra(txt,(0,-.13,.75),w*1.7,ROJO,o); return o
def g1():   # calle con gamers furiosos
    global chico; ciclo('#F0C36B'); caja((0,-3,-.03),(9,3.6,.08),GRIS,None,.05,.14); caja((0,1.9,.06),(9,1.3,.12),MURO_,None,.05,.12); nubes(8.6); cam(8.8,3.2,0)
    for k,(x,an,h,m) in enumerate(((-3.0,1.1,5.6,LADRI),(-.9,.95,4.3,TEAL),(1.1,1.0,6.0,MORADO),(3.2,1.05,4.9,CREMA))):
        caja((x,3.6,h/2),(an,.5,h/2),m,None,.08,.09)
        for zz in np.arange(1.2,h-.5,1.05):
            for dx in (-.42,.42): caja((x+dx*an,3.05,zz),(.2,.05,.3),HIELO if (k+int(zz))%3 else LC,None,.04,.04)
    GA=[]
    for k,(x,y,c,txt) in enumerate(((-1.75,.6,VERDE,'¡MUY CARO!'),(-.5,1.1,MORA,'¿POR QUÉ?'),(.6,.9,ROJO,'$$$'),(-.95,-.7,AZUL,None))):
        p=gente((x,y,0),c,.66,.25,pelo=(NEGRO,M['hair'],M['gold'],M['wood'])[k]); path([(.43*cos(a),.05,.38+.43*sin(a)) for a in [pi*j/14 for j in range(15)]],.05,NEGRO,p.cab)
        for i in (-1,1): ell((i*.42,0,.33),(.09,.14,.16),LV,p.cab)
        GA.append((p,cartel(txt,.55 if k==2 else .85) if txt else None,k))
    chico=Chico(.88); X=dict(x=1.6,y=-1.0); FRE=dict(mIx=-.7,mIy=-1.0,mIz=2.0,mDx=.7,mDy=-1.0,mDz=2.0)
    CL=[K(0,X,HOMB,cz=-.2),K(q('gamers'),X,FRE,IZQ,MIE,o=1,s=1.08,z=.15),K(q('furiosos')+.1,X,FRE,IZQ,MIE,s=.92,incl=-.12),K(DUR,X,FRE,IZQ,MIE,s=1,incl=-.12)]
    def est(t,J):
        for p,c,k in GA:
            p.pose(t+k*.4,J,((-2.8+.25*sin(10*t+k),.25),(-1.5+.8*sin(12*t+k),.3))[::-1 if k==0 else 1],salta=.16,boca=.9,cejas=-.9,ojos=.95); 
            if c: c.location=p.mano(1 if k==0 else 0)+V((0,-.05,(.5,1.45,.55)[k])); c.rotation_euler=(0,.14*sin(9*t+k),0)
    return CL,est
def g2():   # tienda: una tarjeta = una moto
    global chico; ciclo('#4FB6C9'); ajedrez(MURO_,CREMA,1.0); pared(3.4,MORADO); cam(8.8,3.25,0)
    for x in (-2.2,0,2.2): caja((x,3.1,6.9),(.9,.12,.12),LC,None,.05,.05)
    caja((-.55,1.2,1.55),(1.75,.7,1.55),CREMA,None,.12,.09); g,FA=gpu((-.55,1.1,4.05),None,1.12); caja((-1.0,-1.0,.14),(1.75,.75,.14),ROJO,None,.1,.06); m=obj((-1.0,-1.0,.3))
    for x in (-.95,.95): masa([((x+.42*cos(a),0,.45+.42*sin(a)),.13) for a in [j*pi/10 for j in range(20)]],NEGRO,.03,2,m); ell((x,0,.45),(.2,.1,.2),ACERO,m)
    masa(chain((-.9,0,.55),(-.2,0,.7),.12,.2)+chain((-.2,0,.7),(.45,0,1.05),.24,.27)+chain((.45,0,1.05),(.95,0,.5),.12,.07),M['shirt'],.03,4,m); masa(chain((-1.0,0,1.02),(-.15,0,1.0),.13,.17),NEGRO,.03,3,m); masa([((0,0,.45),(.32,.2,.24))],ACERO,.03,2,m); tubo((.6,-.3,1.5),(.6,.3,1.5),.05,NEGRO,m); tubo((.75,0,.9),(.6,0,1.5),.05,ACERO,m); ell((.88,0,1.12),(.15,.14,.15),LC,m)
    PR=[]
    for p,h in (((1.0,.4,4.9),q('video')),((.35,-1.9,2.2),q('moto')-.15)): o=obj(p); caja(Z,(.55,.06,.3),M['num'],o,.08,.03); letra('$$$$',(0,-.12,0),.85,NEGRO,o); PR.append((o,h))
    ig=obj((-.75,.2,2.65)); [caja((0,0,z),(.5,.1,.12),ROJO,ig,.05,.03) for z in (-.2,.2)]
    chico=Chico(.9); X=dict(x=1.55,y=-.9); CL=[K(0,X,IZQ,mz=.09,cx=-.12),K(q('video'),X,CACH,MIE,o=1,s=1.07,cz=-.45,mx=-.07,cx=-.12),K(q('mismo'),X,HOMB,IZQ,TRI,s=.95,mz=-.03),K(q('moto'),X,HOMB,TRI,s=1.05),K(DUR,X,HOMB,TRI,s=.97,cy=.15)]
    def est(t,J):
        for f in FA: f.rotation_euler.y=9*t
        for o,h in PR+[(ig,q('mismo'))]: tam(o,asoma(t,h)); oculta(o,t<h)
        m.rotation_euler.y=J(.012)
    return CL,est

def h1():   # flash de la mesa vacia
    diner(.32); cam(7.0,3.0,-.3,1.0); taza((-1.25,-.5,1.37),None,1.1); taza((.55,-.55,1.37),None,1.1); cono((-.35,0,8.6),7.6,.2,1.7); punto((-.35,-2.2,5.6),260,(1,.85,.55)); HU=humo(6)
    m=gente((1.35,1.9,0),CELE,.74,-.35,pelo=M['hair']); gorrito(m)
    QS=[(letra(tx,(x,-.4,z),w,M['num'],None,M['ink']),x,z,h) for tx,x,z,w,h in (('¿',-1.5,3.3,.5,q('nadie')),('?',.65,3.0,.5,q('que')),('¿?',-.4,4.0,1.3,q('hacias')))]; US=[o.scale.x for o,_,_,_ in QS]; fl=punto((0,-3.5,4),0,(1,1,1))
    def est(t,J):
        fl.energy=2200*max(0,1-t/.2); humea(HU,(-1.25,-.5,1.8),t)
        for o,_,_ in HU: o.scale=o.scale*.4
        m.pose(t,J,((-.3,.1),(-2.5+.2*sin(10*t),-.1)),cejas=.8,ojos=1.3,cz=-.5+.2*sin(2*t))
        for (o,x,z,h),u in zip(QS,US): tam(o,u*asoma(t,h)); oculta(o,t<h); o.location.z=z+.1*sin(4*t+x); o.rotation_euler.y=.18*sin(3*t+x)
    return [K(0),K(DUR)],est
def i1():   # medianoche en la ciudad
    global chico; ciclo('#18204A',brillo=.34); caja((0,-3,-.03),(9,4.5,.08),TRAJE,None,.05,.14); cam(9.0,3.4,0); ell((-1.5,7.2,7.6),(.75,.2,.75),LC)
    for _ in range(40): ell((rnd(-5,5),7.6,rnd(5,11)),(.035,.03,.035),LC)
    for k in range(8):
        x=-3.9+1.1*k; h=(4.5,6.2,3.6,5.4,6.9,4.1,5.8,4.6)[k]; caja((x,4.6+.5*(k%2),h/2),(.5,.4,h/2),(NOCHE_,TRAJE,MORADO)[k%3],None,.06,.09)
        for zz in np.arange(.8,h-.4,.55):
            for dx in (-.22,.22):
                if random.random()<.55: caja((x+dx,4.15+.5*(k%2),zz),(.1,.04,.15),LC,None,.02,.03)
    caja((1.75,2.3,1.6),(1.35,.8,1.6),TEAL,None,.12,.08); caja((1.75,2.2,3.3),(1.5,.95,.14),CREMA,None,.08,.06); caja((1.3,1.45,1.7),(.65,.06,.65),LC,None,.06,.04); caja((2.4,1.45,1.25),(.36,.06,1.1),VINO,None,.05,.04); o=obj((1.5,1.6,3.95)); caja(Z,(1.05,.1,.4),VINO,o,.15); letra('DINER',(0,-.16,0),1.6,NEON,o); punto((1.4,.4,2.6),260,(1,.6,.45))
    tubo((-2.0,1.0,0),(-2.0,1.0,4.6),.07,ACERO); tubo((-2.0,1.0,4.6),(-1.3,.8,4.75),.06,ACERO); ell((-1.25,.8,4.62),(.24,.2,.13),LC); punto((-1.25,.3,4.3),330,(1,.82,.5)); cono((-1.25,.8,4.6),4.5,.15,1.0)
    chico=Chico(.88); punto((-.6,-3.2,3.4),170,(.75,.82,1)); CAE=dict(mIx=-.6,mIy=-.35,mIz=.95,mDx=.6,mDy=-.35,mDz=.95,ojo=.5,animo=1,pena=.5,cx=.2)
    return [K(DUR*k/6,CAE,x=-1.5+.24*k,y=-.7,giro=.5,s=.95 if k%2 else 1.0,lado=.08*(-1)**k,cy=.1*(-1)**k) for k in range(7)],lambda t,J: None
def i2():   # vuelve a la misma mesa
    global chico; diner(.6); cam(8.0,3.0,-.1); chico=Chico(.92); taza((-1.2,-.5,1.37)); cono((-1.6,0,8),7.2,.3,1.15); punto((-1.7,-.7,4),120,(1,.85,.55))
    X=dict(x=.72,y=.35,z=.12,giro=-.25); CL=[K(0,TRI,x=1.7,y=.9,z=.25,giro=-.5,ojo=.6),K(q('esa'),X,MES,TRI,s=1.05,z=.35,ojo=.6),K(q('misma'),X,MES,TRI,s=.84,ojo=.5),K(q('mesa'),X,MES,TRI,s=1.02,cz=-.4,mx=-.08,ojo=.9),K(DUR,X,MES,s=.98,cz=-.4,mx=-.08,ojo=.85,pena=.3)]
    return CL,lambda t,J: golpe(t,q('misma'),.03)

def j1():   # 1993: tres amigos genericos en la mesa. El sepia se aplica en montaje.py
    diner(1.0,noche=False,bancas=False); cam(7.6,3.0,-.3,1.3); caja((-.35,1.5,1.2),(2.1,.3,1.35),VINO,None,.2,.07); na=q('nacio')
    AM=[gente((x,.75,.1),c,.8,gi,piel=pi_,pelo=pe) for x,c,gi,pi_,pe in ((-1.55,AZUL,.35,None,M['hair']),(-.35,VERDE,0,PIEL2,M['wood']),(.85,M['collar'],-.35,None,NEGRO))]; lentes(AM[0])
    for x,y,gi in ((-1.1,-.6,.3),(-.45,-.65,-.15),(.2,-.5,.4),(-.75,-.4,-.4)):
        pa=caja((x,y,1.4),(.26,.18,.015),MARFIL,None,.01,.02); pa.rotation_euler.z=gi
        for k in range(3): tubo((-.17,-.09+.07*k,.025),(.15,-.09+.07*k,.025),.009,GRIS,pa)
    for x,y in ((-1.5,-.55),(.75,-.5),(-.05,-.2)): taza((x,y,1.37),None,1.1)
    c=chip(Z,None,1.35); RA=[ell(Z,.07,LC) for _ in range(12)]; l=punto((-.35,-1.2,4.1),0,(1,.85,.4))
    def est(t,J):
        n=t>na
        for k,p in enumerate(AM): p.pose(t+k,J,((-1.15+.2*sin(5*t+k),0),(-1.15+.2*cos(5*t+k),0)) if not n else ((-2.8,.3),(-2.8,.3)),salta=.12 if n else 0,boca=abs(sin(8*t+2*k)) if (int(t*1.5)%3==k or n) else 0,cz=(.35,0,-.35)[k]*(1 if not n else .3),ojos=1.3 if n else 1,cejas=.6 if n else .2,incl=.06)
        e=asoma(t,na); oculta(c,not n); tam(c,1.35*e); c.location=(-.35,-.75,1.7+2.2*ease((t-na)/.5)); c.rotation_euler=(1.15,0,.4*sin(3*t)); l.energy=180*e
        for k,o in enumerate(RA): a=k*pi/6+t; d=.95+.12*sin(9*t+k); o.hide_render=not n; o.location=(-.35+d*cos(a),-.8,3.9+d*sin(a))
        golpe(t,na,.05)
    return [K(0),K(DUR)],est
def j2():   # cocina: un joven lavando platos
    ciclo('#CFE0D8'); ajedrez(GRIS,MURO_); pared(2.6,CREMA); cam(7.4,2.9,0,1.0); la=q('lavaba')
    for f in range(7):
        for k in range(9): caja((-3.3+.82*k+.41*(f%2),2.42,3.1+.42*f),(.38,.04,.18),(HIELO,MARFIL)[(k+f)%2],None,.04,.05)
    caja((0,2.1,6.3),(3,.4,.08),M['wood'],None,.05,.05)
    for x,m in ((-1.6,ROJO),(-.6,ACERO),(.6,TEAL),(1.6,ACERO)): masa([((x,2.0,6.55),(.3,.25,.2))],m,.03,2)
    caja((0,-.3,.8),(2.6,.65,.8),ACERO,None,.12,.07); caja((0,-.3,1.6),(1.05,.5,.06),GRIS,None,.05,.04); path([(1.0,.25,1.6),(1.0,.25,2.35),(.95,.1,2.5),(.85,-.1,2.4),(.8,-.12,2.25)],.06,ACERO)
    ESP=[ell((rnd(-.9,.9),-.35+rnd(-.35,.35),1.66),rnd(.12,.24),M['cloud']) for _ in range(26)]
    PD=fija(pieza([((0,0,0),(.42,.42,.05)),((0,0,.03),(.27,.27,.04))],MARFIL,.025,2))
    for x,n in ((-1.75,17),(1.75,9)):
        for k in range(n): obj((x+rnd(-.04,.04),-.3,1.67+.095*k),None,PD).rotation_euler.z=k
    p=gente((0,.65,.15),MARFIL,.98,0,pelo=NEGRO); caja((0,-.4,.62),(.36,.06,.55),TEAL,p.h,.08); masa(chain((-.25,0,.72),(.25,0,.72),.17,.17)+[((0,-.02,.82),(.32,.28,.14))],ROJO,.03,3,p.cab); w=obj(Z,None,PD); tinte(w,CELE); BU=[(ell(Z,1,HIELO),rnd(-1.4,1.4),rnd(0,1),rnd(.05,.13)) for _ in range(24)]; es=masa([(Z,(.16,.08,.11))],M['gold'],.025,2)
    def est(t,J):
        p.pose(t,J,((-1.25,-.25),(-1.25+.22*sin(12*t),-.3+.1*cos(12*t))),cejas=.15,cz=.08*sin(3*t),incl=.05,boca=.04); m=(p.mano(0)+p.mano(1))/2; w.location=(m.x-.1,m.y-.3,m.z+.25); w.rotation_euler=(1.25,0,.1*sin(6*t)); es.location=p.mano(1)+V((-.18+.12*sin(12*t),-.42,.2+.12*cos(12*t)))
        for o,x,f,s in BU: u=(t*.45+f)%1; o.location=(x+.15*sin(6*u+f*9),1.4,1.9+3.4*u); tam(o,s*min(1,u*6,(1-u)*6))
        for k,o in enumerate(ESP): o.location.z=1.66+.04*sin(6*t+k)
    return [K(0),K(DUR)],est

def pared_placa():
    ciclo('#7A4A2B',brillo=.7); ajedrez(PISO1,CREMA); cam(7.6,3.25,0,.6)
    for k in range(13): caja((-3.9+.65*k,2.0,4.4),(.31,.12,4.8),M['wood'] if k%2 else CAFE,None,.07,.09)
    caja((0,1.85,1.5),(6,.14,.1),CREMA,None,.05,.05); punto((0,-1.2,6.6),330,(1,.85,.55)); caja((-.35,1.83,4.55),(1.45,.04,.88),clay('marca','#A9744A'),None,.05,.04)
    for x,z,c in ((-2.3,5.3,TEAL),(2.05,5.0,AZUL)): caja((x,1.8,z),(.48,.06,.6),M['gold'],None,.04); caja((x,1.72,z),(.38,.04,.5),c,None,.03)
    p=obj((-.35,1.55,4.55)); caja(Z,(1.5,.1,.92),CAFE,p,.1,.05); caja((0,-.08,0),(1.36,.08,.78),ORO2,p,.06,.04); letra('EN ESTA MESA',(0,-.2,.4),2.0,NEGRO,p); letra('1993',(0,-.2,-.18),1.7,NEGRO,p)
    for i in (-1,1):
        for j in (-1,1): ell((i*1.24,-.18,j*.66),.06,ACERO,p)
    return p
def k1():
    global chico; p=pared_placa(); chico=Chico(.92); X=dict(x=.95,y=-.4); SEN=dict(mIx=-.95,mIy=-.1,mIz=2.75); CL=[K(0,X,IZQ,mz=.08,cx=-.15),K(q('placa'),X,IZQ,SEN,s=1.06,mz=.08,cx=-.12,ceja=.14,o=.5),K(q('mes'),X,SEN,s=.97,cz=.1),K(DUR,X,HOMB,s=1)]
    return CL,lambda t,J: tam(p,1+.04*asoma(t,q('placa')))
def k2():   # la placa se esfuma sola: no se ve quien
    global chico; p=pared_placa(); chico=Chico(.92); de=q('desaparecio')+.15; PV=polvo(18); X=dict(x=.95,y=-.4)
    CL=[K(0,X,HOMB),K(q('renuncio'),X,TRI,s=.96,cz=.1),K(de-.15,X,IZQ,s=.95,mz=.08,cx=-.12),K(de+.15,X,IZQ,CACH,MIE,z=.25,s=1.12,o=1,mz=.08),K(DUR,X,IZQ,CACH,MIE,s=.96,o=.7,mz=.08)]
    def est(t,J): oculta(p,t>=de); p.rotation_euler.y=J(.05) if de-.25<t<de else 0; puf(PV,t-de,(-.35,1.0,4.55),.5,1.8,True)
    return CL,est
def k3():   # calendario: caen 11 hojas, del 12 al 23
    global chico; ciclo('#F2A65A'); ajedrez(TEAL,CREMA,1.0); pared(2.9,M['num']); cam(7.8,3.3,0,.8); g=obj((-.1,1.2,4.6)); caja((0,.08,0),(1.6,.1,1.75),MARFIL,g,.1,.05); caja((0,-.02,1.4),(1.6,.12,.42),ROJO,g,.08,.05); letra('NOVIEMBRE',(0,-.2,1.4),2.6,MARFIL,g); [ring((x,-.05,1.85),.13,.035,ACERO,g,False) for x in (-1,0,1)]
    fino=lambda o: (setattr(o.data,'extrude',.004),setattr(o.data,'bevel_depth',0)); fino(letra('23',(0,-.05,-.35),1.9,NEGRO,g)); HO=[]
    for k in range(11): h=obj((0,-.08,.95),g); caja((0,0,-1.25),(1.45,.02,1.2),MARFIL,h,.02,.05); fino(letra(str(12+k),(0,-.032,-1.3),1.9,NEGRO,h)); HO.append((h,rnd(-.6,.6)))
    chico=Chico(.85); X=dict(x=1.35,y=-.9,mz=.09,cx=-.12); CL=[K(0,X,IZQ,ojo=1.1),K(DUR*.4,X,IZQ,HOMB,s=1.05,ceja=.14),K(DUR*.75,X,IZQ,CACH,s=.95,o=.7,ojo=1.2),K(DUR,X,ARR,s=1.05,ceja=.15,ojo=1.15)]
    paso=(DUR-.35)/11
    def est(t,J):
        for k,(h,dx) in enumerate(HO):
            u=(t-.05-k*paso)/.3; v=max(0,min(1,u)); oculta(h,u>1 or t<-.1+(k-2)*paso); h.location=(dx*v*3,-.08-.05*(11-k)-1.6*v,.95-2.6*v*v); h.rotation_euler=(-1.7*v,dx*v,0)
    return CL,est
def k4():
    global chico; p=pared_placa(); chico=Chico(.92); h=.22; PV=polvo(16); RA=[ell(Z,.08,LC) for _ in range(14)]; X=dict(x=.95,y=-.4)
    CL=[K(0,X,IZQ,mz=.08,cx=-.12,s=.93),K(h+.15,X,IZQ,ARR,z=.4,s=1.14,ceja=.16,ojo=1.15,mz=.08),K(h+.5,X,ARR,s=.93,ceja=.12),K(DUR,X,ARR,z=.2,s=1.06,ceja=.14)]
    def est(t,J):
        oculta(p,t<h); tam(p,asoma(t,h)); golpe(t,h,.08); puf(PV,t-h,(-.35,1.2,4.55),1.0,1.5,True)
        for k,o in enumerate(RA): a=k*2*pi/14+.7*t; o.hide_render=t<h+.1; o.location=(-.35+1.95*cos(a),1.0,4.55+1.35*sin(a)); tam(o,.07+.05*sin(12*t+k))
    return CL,est

# ---------- cierre: arma el plano y renderiza ----------
CL,est=globals()[PLANO]()
CL.sort(key=lambda c:c[0]); CL=[c for k,c in enumerate(CL) if k==len(CL)-1 or CL[k+1][0]-c[0]>.1]
bpy.context.view_layer.update()
NUBES=[(o,o.location.copy()) for o in bpy.data.objects if o.name.startswith('nube')]
camara(H=CAMS['H'],cz=CAMS['cz'],alto=CAMS['alto'],fstop=CAMS['fstop']); cm=sc.camera; cm.location.x=CAMS['cx']; CAM=cm.location.copy(); ROT=cm.rotation_euler.copy()
calidad(); ev.taa_render_samples=48; cm.data.dof.focus_distance+=.9
def estado(i):
    t=i/PPS; j=random.Random((C0+i)*977+5); J=lambda a:j.uniform(-a,a); SAC[0]=0
    for x in RUIDO: x.inputs['W'].default_value=J(.05)
    for x in ONDA: x.inputs['Phase Offset'].default_value=J(.35)
    mueve.location=(J(.025),J(.025),J(.025))
    for o,p in NUBES: o.location=p+V((.18*sin(t*.9+p.x),0,J(.015)))
    est(t,J)
    if chico:
        k=actua(t,CL); b=boca(t); k['cx']+=.07*b+J(.012); k['cy']+=J(.012); k['x']+=getattr(chico,'tiembla',0); chico.pose(k,b)
        if AGARRA:
            bpy.context.view_layer.update()
            for o,m,off in AGARRA: o.location=chico.base.matrix_world@V((k['m'+'ID'[m]+'x'],k['m'+'ID'[m]+'y']-.15,k['m'+'ID'[m]+'z']+.1))+V(off)
    u=ease(t/DUR); s=SAC[0]
    if PLANO=='a1': x,y=.3*sin(t*.5+1),1.0*u            # bucle: l1 acaba donde empieza a1
    elif PLANO=='l1': x,y=.3*sin((t-DUR)*.5+1),1.0*(1-u)
    else: x,y=.25*sin(t*.7+IDX),(.9*u if IDX%2 else .9*(1-u))
    cm.location=CAM+V((x+J(1)*s,y,J(1)*s)); cm.rotation_euler=ROT
r.image_settings.file_format='JPEG'; r.image_settings.quality=95
out=base/('plasti_prueba' if 'PCT' in os.environ else 'plasti'); out.mkdir(exist_ok=True); r.resolution_percentage=int(os.environ.get('PCT',100))
lista=[int(float(x)*(C1-C0-1)) for x in os.environ['POSES'].split(',')] if 'POSES' in os.environ else range(C1-C0)
for i in lista:
    f=out/f'{C0+i:03}.jpg'
    if 'PCT' not in os.environ and f.exists(): continue      # reanudable
    t0=time.time(); estado(i); r.filepath=str(f); bpy.ops.render.render(write_still=True); print(f'POSE {C0+i}: {time.time()-t0:.1f} s',flush=True)
