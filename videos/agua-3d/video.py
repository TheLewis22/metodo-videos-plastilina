"""El agua por el otro lado, en plastilina: 16 planos.  Usa render.py (pone PLANO y la escena).
Reutiliza semilla-3d/cuerpo.py.
Pruebas: POSES="0,.5" (fracciones), PCT=40, SAL=carpeta, HASTA=n poses, VISTA=A|B (arranque: la ola lo arrastra al hueco | de cerca, de frente)."""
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
random.seed(900+IDX)
chico=None; VUELO=[None]
exec((RAIZ/'semilla-3d'/'cuerpo.py').read_text(encoding='utf-8'),globals())


AGUA,AGUA2,ESPU,GARG,GARG2,GARG3,CUER,LAVA,ROCA,ROCA2,CORA,CORA2,PULN,PULN2,PULN3,NOCHE2,SAB,SAB2,MANT,PASTO3,MOST=[clay(*a) for a in (('agua','#3FA9F0'),('agua2','#2478D0'),('espu','#E6F7FF'),('garg','#D9708A'),('garg2','#9C3557'),('garg3','#F2A0AE'),('cuer','#FBE9DC'),('lava','#FF6A2A'),('roca','#8A5148'),('roca2','#5E3338'),
    ('cora','#E2344A'),('cora2','#A81E38'),('puln','#8C7FC4'),('puln2','#6A5CA8'),('puln3','#A99BDD'),('noche2','#26305C'),('sab','#5B7FC7'),('sab2','#F4F1FA'),('mant','#F6D27A'),('pasto3','#7CC05A'),('most','#E8B23A'))]
for m in (AGUA,AGUA2): setm(m,Roughness=.18,Emission_Strength=.1)
SIRENA=mat('sirena',rgb('#FF2A2A'),glow=4)

# ---------- agua ----------
def gota(s=1,g=None,p=Z,cara=False):   # gota con punta arriba
    o=obj(p,g); scale(o,s); masa(chain((0,0,0),(0,0,.75),.42,.05,16),AGUA,.035,3,o)
    if cara:
        for i in (-1,1): ell((i*.15,-.37,.08),(.09,.05,.12),M['eye'],o); ell((i*.15,-.41,.07),(.045,.03,.06),M['pupil'],o)
        ell((0,-.41,-.12),(.06,.04,.04),M['mouth'],o)
    return o
def chorro(n,r_=.5): return [(ell(Z,1,(AGUA,AGUA2,AGUA,ESPU)[k%4]),k/n,rnd(-1,1),rnd(-1,1),rnd(.6,1.15)*r_*(.45 if k%4==3 else 1)) for k in range(n)]
def corre(CH,cam_,t,v=1.2,an=.35,si=True):   # bolas de agua que recorren cam_(u) sin parar
    for o,p,a,b,r_ in CH:
        u=(p+v*t)%1; c=cam_(u); o.hide_render=not si; o.location=(c[0]+an*a,c[1]+an*b,c[2]+an*.5*a*b); tam(o,r_*(1+.12*sin(20*u+9*p)))
def boca_hueco(x,z,r_,m,g=None):   # entrada de tunel en la pared del fondo
    ell((x,2.25,z),(r_,.12,r_),clay('hueco'+str(x),'#3A0E1E')); masa([((x+(r_+.15)*cos(a),2.1,z+(r_+.15)*sin(a)),(.3,.4,.3)) for a in np.linspace(0,2*pi,26)[:-1]],m,.05,3)
def cruce(brillo=1.0,z=2.6):
    ciclo('#B24C6B',brillo=brillo); pared(2.5,GARG,5,6); caja((0,-2,-.05),(7,5,.12),GARG2,None,.05,.12); boca_hueco(-1.15,z,.85,GARG3); boca_hueco(1.15,z,.85,CELE); [masa([((x*.75,1.6,8.0-.3*abs(x)),(.55,.7,1.1)) for x in range(-5,6)],GARG2,.08,3)]

# ---------- 0: la ola ----------
def a1():
    global chico; B_=os.environ.get('VISTA','A')=='B'; cruce(); cam(5.8 if B_ else 7.8,2.8 if B_ else 3.5,.2 if B_ else 0,.9,1.6); chico=Chico(.8); de,ca=q('donde'),q('cayo'); CH=chorro(46,.5); ola=masa([((x*.42,0,.1*(x%2)),(.42,.6,.45)) for x in range(-4,5)],AGUA,.05,4); es=masa([((x*.36,-.25,.42+.08*(x%2)),(.24,.3,.17)) for x in range(-5,6)],ESPU,.04,3,ola); GO=[gota(.3) for _ in range(12)]; GA=[(o,rnd(-1,1),rnd(1.5,3.2),rnd(0,1)) for o in GO]
    P_=lambda t:V((-1.1,-1.0,2.1)).lerp(V((.75,-.4,1.7)),ease(t/max(.1,de-.35)))
    n=int((de-.25)/.17); CL=[K(.17*k,GRI,ARR if k%2 else CACH,lado=.28*(-1)**k+.1,cy=-.12*(-1)**k,s=1.07 if k%2 else .95,ojo=1.3) for k in range(n)]+[K(de-.2,GRI,ARR,s=1.0,lado=.3),K(de+.15,GRI,ARR,s=.8,lado=.45),K(DUR,GRI,ARR,s=.75,lado=.5)]
    def est(t,J):
        p=P_(t); u=ease((t-de+.25)/.45); q_=p.lerp(V((1.15,2.0,2.4)),u); chico.root.location=q_+V((0,0,.3*sin(9*t)*(1-u)+.7*sin(pi*u))); chico.root.scale=chico.root.scale*(1-.72*u); u<1 or oculta(chico.root,True)
        ola.location=(p.x+.1,p.y+.25,p.z-.55+.22*sin(9*t)); ola.rotation_euler.y=.22*sin(9*t+1)+.12; ola.scale=(1.1*(1-.55*u),1,1*(1-.6*u))
        corre(CH,lambda v:(-3.4+4.5*min(1,v/.8),-.6+(2.6*max(0,v-.8)/.2),1.0+.45*sin(7*v+5*t)*(v<.8)+(1.25*max(0,v-.62)/.38)),t,1.35,.42)
        for o,a,v,p0 in GA: w=(1.5*t+p0)%1; o.location=(p.x+1.9*a*w,p.y-.4,p.z+v*w-3.4*w*w); tam(o,.3*(1-.5*w))
        SAC[0]=max(SAC[0],.05*(1-u))
    return CL,est
# ---------- 1: los dos tuneles ----------
def letrero(tx,x,z,m,w_):
    g=obj((x,1.35,z)); caja(Z,(1.0,.1,.34),m,g,.1); letra(tx,(0,-.18,0),w_,MARFIL,g); return g
def b1():
    global chico; cruce(1.05,4.1); cam(7.8,3.1,0,1.0,1.4); do=q('dos'); FL=[masa(chain((0,0,1.0),(0,0,.35),.13,.13,8)+chain((0,0,.42),(0,0,0),.36,.03,10),MOST,.04,3,None,(x,.9,3.6)) for x in (-1.15,1.15)]; chico=Chico(.74); X=dict(y=-.8)
    CL=[K(0,X,HOMB,s=.95,cz=-.35,mx=-.08,mz=.03),K(.4,X,HOMB,s=1.05,cz=.35,mx=.08,mz=.03),K(do-.1,X,MIE,HOMB,s=.94),K(do+.12,X,GRI,mIx=-1.1,mIy=-.4,mIz=2.5,mDx=1.1,mDy=-.4,mDz=2.5,s=1.1),K(DUR,X,GRI,mIx=-1.1,mIy=-.4,mIz=2.5,mDx=1.1,mDy=-.4,mDz=2.5,s=1.0,cz=.2)]
    def est(t,J):
        for k,o in enumerate(FL): a=asoma(t,do+.1*k); oculta(o,a<=0); tam(o,max(.001,a)); o.location.z=3.5+.2*abs(sin(9*t+k))
    return CL,est
def b2():
    global chico; cruce(1.05,4.1); cam(8.0,3.2,0,1.0,1.4); un,ot=q('uno'),q('otro'); LE=[(letrero('ESTÓMAGO',-1.13,5.55,VERDE,1.75),un),(letrero('PULMONES',1.13,5.55,AZUL,1.75),ot)]; chico=Chico(.74); X=dict(y=-1.0); IZ=dict(mIx=-1.1,mIy=-.4,mIz=2.6,mDx=.6,mDy=-.6,mDz=1.4); DE_=dict(mDx=1.1,mDy=-.4,mDz=2.6,mIx=-.6,mIy=-.6,mIz=1.4); g1_,g2_=gota(.55,None,Z,True),gota(.55,None,Z,True)
    CL=[K(0,X,HOMB,s=.95),K(un+.1,X,IZ,cz=-.4,mx=-.08,mz=.05,s=1.08,ceja=.12),K(un+.5,X,IZ,cz=-.35,mx=-.08,mz=.05,s=.98),K(ot-.05,X,HOMB,s=.94),K(ot+.12,X,DE_,GRI,cz=.4,mx=.08,mz=.05,s=1.1),K(ot+.5,X,DE_,MIE,cz=.4,mx=.08,mz=.05,s=.98),K(DUR,X,DE_,MIE,cz=.3,mx=.08,s=1.03)]
    def est(t,J):
        for (g,h) in LE: a=asoma(t,h); oculta(g,a<=0); tam(g,max(.001,a)); g.rotation_euler.y=.03*sin(12*t)
        for o,h,x in ((g1_,un,-1.15),(g2_,ot,1.15)): u=ease((t-h-.15)/.7); oculta(o,t<h+.15 or u>=1); o.location=(x*(.25+.75*u),-1.0+3.1*u,1.3+2.8*u+.9*sin(pi*u)); tam(o,.55*(1-.3*u))
    return CL,est
# ---------- 2: la tapa ----------
def tapa(m):
    ciclo('#7E3050',brillo=1.0); pared(2.6,GARG2,5,6); cam(8.2,3.2,0,.8,1.5); [masa([((i*(2.75-.25*sin(z)),1.0,z),(.65,.9,.55)) for z in np.arange(0,8.8,.55)],GARG,.06,3) for i in (-1,1)]
    boca_hueco(.0,1.9,1.0,CELE); h=obj((0,1.75,3.15)); masa([((0,0,-1.15),(1.12,.16,1.15)),((0,-.06,-1.15),(.95,.2,.98)),((0,0,-.1),(.6,.22,.18))],m,.05,4,h); [ell((i*.62,-.12,.02),(.12,.12,.12),ACERO,h) for i in (-1,1)]
    g=obj((0,2.3,5.25)); caja(Z,(.8,.1,.36),AZUL,g,.1); letra('AIRE',(0,-.18,0),1.05,MARFIL,g); return h
def c1():
    global chico; h=tapa(GARG3); chico=Chico(.72); ci,ca,tr=q('cierra'),q('cada'),q('tragas'); G_=[ci,ca+.1,tr+.05]; GO=[gota(.5,None,Z,True) for _ in range(3)]; X=dict(x=1.15,y=-.9); AB=dict(mIx=-1.05,mIz=2.4,mIy=-.4)
    CL=[K(0,X,HOMB,cz=-.4,mx=-.08,s=1.0),K(ci-.1,X,AB,cz=-.4,mx=-.08,s=.95),K(ci+.1,X,HOMB,cz=-.4,mx=-.08,s=1.08,ceja=.14,o=.6),K(ca,X,AB,cz=-.4,mx=-.08,s=.96),K(ca+.25,X,ARR,cz=-.35,mx=-.08,s=1.06,ceja=.14),K(tr-.1,X,AB,cz=-.4,mx=-.08,s=.96),K(tr+.15,X,ARR,cz=-.3,s=1.08,ceja=.15),K(DUR,X,ARR,s=1.0,ceja=.14)]
    def est(t,J):
        c=0
        for g in G_: c=max(c,ease((t-g+.12)/.12)*(1-ease((t-g-.32)/.15)) if g!=G_[-1] else ease((t-g+.12)/.12)); golpe(t,g,.05)
        h.rotation_euler.x=-1.65*(1-c)
        for o,g in zip(GO,G_): u=(t-g+.45)/.95; o.hide_render=not 0<u<1; [setattr(x,'hide_render',not 0<u<1) for x in o.children]; x_=-.0-2.6*ease((u-.5)/.5); o.location=(x_*.8,.2-.6*(u>.45),7.0-4.6*min(1,u/.5)+(.9*sin(pi*(u-.5)/.5)-2.2*(u-.5)/.5 if u>.5 else 0)); tam(o,.55)
    return CL,est
def c2():
    global chico; h=tapa(GARG3); chico=Chico(.78); re,ta=q('reiste'),q('tarde'); CH=chorro(26,.42); X=dict(x=1.1,y=-1.0); GO=gotas(14,AGUA,.1)
    CL=[K(0,X,HOMB,s=1.0,o=.5,ojo=.2),K(re-.05,X,REP,s=.92,cx=.1,ojo=.1,o=1),K(re+.12,X,HOMB,s=1.07,cx=-.18,ojo=.1,o=1),K(re+.26,X,HOMB,s=.95,cx=-.1,ojo=.1,o=1),K(re+.4,X,HOMB,s=1.05,cx=-.18,ojo=.1,o=1),K(re+.62,X,GRI,CACH,cz=-.4,mx=-.08,s=.95),K(ta,X,GRI,CACH,cz=-.4,mx=-.08,s=1.06),K(ta+.2,X,MIE,CACH,cz=-.4,mx=-.08,s=.94),K(DUR,X,MIE,CACH,cz=-.1,s=1.0)]
    def est(t,J):
        c=ease((t-ta+.05)/.1); h.rotation_euler.x=-1.65*(1-c)+.12*exp(-6*max(0,t-ta))*sin(30*(t-ta))*(t>ta); golpe(t,ta,.12); on=re+.25; f=(t-on)/.3
        for o,p,a,b,r_ in CH: u=(p+1.6*t)%1; vis=on+.45*u<t<ta+.12 or (t<ta and u<f); o.hide_render=not(vis and t<ta+.02); o.location=(-1.3+1.3*u+.25*a,-.5+2.5*max(0,u-.55)/.45,7.2-5.2*min(1,u/.6)+.2*b); tam(o,r_)
        salpica(GO,t-ta,(0,.6,1.6),.6)
    return CL,est
# ---------- 3: cuerdas vocales y alarma ----------
def cuerdas():
    pared(2.6,GARG2,5,6); caja((0,-2,-.05),(7,5,.12),GARG2,None,.05,.12); ell((0,2.3,3.4),(1.75,.12,2.5),NOCHE_); masa([((1.95*cos(a),1.9,3.4+2.75*sin(a)),(.42,.6,.42)) for a in np.linspace(0,2*pi,34)[:-1]],GARG,.06,3)
    me=[obj((i*.95,1.55,3.4)) for i in (-1,1)]; [masa(chain((0,0,2.35),(-i*.35,0,0),.2,.42,14)+chain((-i*.35,0,0),(0,0,-2.35),.42,.2,14),CUER,.05,4,g) for i,g in zip((-1,1),me)]; return me
def vibra(me,t,k): [setattr(g,'location',V((i*(.75+.22*k*sin(38*t)+.12*(1-k)),1.55,3.4))) for i,g in zip((-1,1),me)]
def d1():
    global chico; ciclo('#7E3050',brillo=1.0); me=cuerdas(); cam(8.0,3.3,0,.8,1.5); go=gota(.95,None,Z,True); to=q('toca'); GO=gotas(16,AGUA,.1); chico=Chico(.7); X=dict(x=-1.1,y=-1.1)
    CL=[K(0,X,GRI,HOMB,cz=.4,mx=.08,mz=.09,s=1.0),K(to-.05,X,GRI,CACH,cz=.4,mx=.08,mz=.06,s=.92),K(to+.12,X,GRI,CACH,cz=.35,mx=.08,s=1.1),K(q('cuerdas'),X,MIE,mDx=1.1,mDy=-.5,mDz=2.3,cz=.35,mx=.08,s=1.0),K(DUR,X,MIE,mDx=1.1,mDy=-.5,mDz=2.4,cz=.4,mx=.08,s=1.04)]
    def est(t,J):
        vibra(me,t,0 if t<to else 1); u=min(1,t/to); oculta(go,t>to+.04); go.location=(.05,.7,6.6-2.9*u*u); go.scale=(.95*(1-.15*u),.95,.95*(1+.2*u)); salpica(GO,t-to,(.05,.4,3.5),.7); golpe(t,to,.05)
    return CL,est
def d2():
    global chico; ciclo('#5A1428',brillo=.8); me=cuerdas(); cam(8.2,3.15,0,.8,1.5); lz=punto((0,-1.2,5.6),500,(1,.15,.12),radio=.5); SI=[]
    for x in (-1.3,1.3): g=obj((x,.6,6.0)); caja((0,.05,-.42),(.42,.3,.12),NEGRO,g,.06); masa([(Z,(.36,.32,.4))],SIRENA,.03,3,g); SI.append(g)
    chico=Chico(.7); X=dict(y=-1.0); CL=[K(0,X,GRI,CACH,s=1.1)]+[K(.14*k,X,GRI,CACH if k%3 else ARR,s=.93 if k%2 else 1.07,z=.18*(k%2),lado=.09*(-1)**k,ojo=1.35) for k in range(1,int(DUR/.14))]+[K(DUR,X,GRI,CACH)]
    def est(t,J):
        vibra(me,t,1); u=.5+.5*sin(18*t); lz.energy=120+1100*u; SAC[0]=.05
        for k,g in enumerate(SI): tam(g,1+.2*(u if k else 1-u)); g.rotation_euler.y=.2*sin(30*t+k)
    return CL,est
# ---------- 4: volcan, corazon, expulsion ----------
def e1():
    global chico; ciclo('#F19A5C',brillo=1.0); caja((0,-2,-.05),(8,7,.12),ROCA2,None,.05,.14); cam(8.8,3.7,0,.6,1.6); vo=masa(chain((0,1.9,-.4),(0,1.9,3.5),2.5,.75,18),ROCA,.09,4); ell((0,1.75,4.05),(.62,.55,.12),AGUA2); masa([((.72*cos(a),1.85+.6*sin(a),4.02),(.26,.26,.2)) for a in np.linspace(0,2*pi,16)[:-1]],ROCA2,.05,3); [masa(chain((x,1.35-.02*k,3.9),(x*2.3,.2-.1*k,1.4+.4*k),.17,.24,14),AGUA,.05,3) for k,x in enumerate((-.45,.1,.5))]
    CH=[(ell(Z,1,(AGUA,ESPU,AGUA2)[k%3]),rnd(0,2*pi),rnd(.2,1.3),rnd(0,1),rnd(.16,.42)) for k in range(54)]; vl=q('volcan'); chico=Chico(.78); X=dict(x=-.95,y=-1.3)
    CL=[K(0,X,GRI,CUE,s=.95,cz=.2),K(.16,X,GRI,CUE,s=1.08,cx=.2,ojo=.1),K(.32,X,GRI,CUE,s=.94,cx=-.1),K(vl,X,GRI,ARR,cz=.35,mz=.09,s=1.1),K(DUR,X,GRI,ARR,cz=.35,mz=.09,s=1.0)]
    def est(t,J):
        f=.45+.75*ease((t-vl+.15)/.3); SAC[0]=.03*f
        for o,a,v,p,r_ in CH: u=(1.35*t+p)%1; o.location=(1.7*v*cos(a)*u*f,1.6+.9*v*sin(a)*u,4.0+(6.4*u-5.6*u*u)*f); tam(o,r_*(1-.4*u))
        vo.scale=(1+.015*sin(40*t),1,1+.02*sin(33*t))
    return CL,est
def e2():
    global chico; ciclo('#7A1E38',brillo=1.05); pared(2.8,CORA2,5,6); cam(8.0,3.4,0,.7,1.5); co=obj((0,1.0,3.9)); masa([((-.62,0,.5),(.85,.7,.8)),((.62,0,.5),(.85,.7,.8)),((0,0,.05),(1.05,.7,.85)),((0,0,-.65),(.68,.55,.7)),((0,0,-1.25),(.32,.35,.45))],CORA,.05,5,co); [masa(chain((x,0,1.0),(x*1.6,.1,2.2),.28,.24,12),m,.05,3,co) for x,m in ((-.45,AZUL),(.35,CORA2))]
    for i in (-1,1): ell((i*.34,-.68,.3),(.19,.1,.26),M['eye'],co); ell((i*.34,-.76,.28),(.09,.05,.12),M['pupil'],co)
    ell((0,-.7,-.22),(.17,.07,.13),M['mouth'],co); chico=Chico(.68); X=dict(y=-1.1); n=int(DUR/.15); CL=[K(DUR*k/n,X,GRI if k%2 else MIE,ARR if k%2 else HOMB,z=.35*(k%2),s=1.08 if k%2 else .9,lado=.1*(-1)**k) for k in range(n+1)]; ONDAS=[ring((0,1.9,3.9),1.6,.06,ROSA3) for _ in range(3)]; ac=q('acelera')
    def est(t,J):
        fa=2*pi*(1.8*t+1.6*max(0,t-ac+.2)**1.2); b_=max(0,sin(fa))**2+.5*max(0,sin(fa+1.1))**4; tam(co,1.02+.2*b_); SAC[0]=.02*b_
        for k,o in enumerate(ONDAS): u=(1.9*t+k/3)%1; tam(o,.9+.75*u); o.hide_render=u>.85
    return CL,est
def e3():
    global chico; ciclo('#A7DDF2',brillo=1.05); caja((0,-2,-.05),(8,7,.1),M['wood'],None,.05,.12); pared(2.7,CELE,5,1.9); caja((0,2.5,1.95),(7,.14,.09),MARFIL,None,.05,.05); caja((-1.75,2.3,1.0),(.95,.6,1.0),MARFIL,None,.1); caja((-1.75,2.1,2.07),(1.05,.75,.09),ACERO,None,.05); masa(chain((-1.75,2.3,2.1),(-1.75,2.3,3.0),.09,.09)+chain((-1.75,2.3,3.0),(-1.75,1.7,3.05),.09,.09)+chain((-1.75,1.7,3.05),(-1.75,1.7,2.75),.09,.09),ACERO,.03,3); caja((1.4,2.62,4.9),(.95,.08,1.0),MARFIL,None,.05); caja((1.4,2.54,4.9),(.82,.05,.87),AGUA,None,.04)
    cam(7.6,3.1,0,.8,1.4); chico=Chico(.95); ex=q('expulsa'); g=gota(.55,None,Z,True); GO=[(ell(Z,.1,AGUA),rnd(-.5,.5),rnd(-.4,.6),rnd(0,.12)) for _ in range(22)]; X=dict(x=-.55,y=-.3,giro=.55)
    CL=[K(0,X,MIE,CUE,s=.96,ojo=.4),K(.25,X,GRI,CUE,s=1.06,cx=.15,ojo=.1),K(.5,X,GRI,CUE,s=.93,cx=-.1),K(ex-.12,X,MIE,CUE,s=.9,cx=-.25,ojo=.1),K(ex+.06,X,GRI,HOMB,s=1.12,cx=.12,lado=.15,ojo=.15),K(ex+.45,X,GRI,HOMB,s=.97,cx=.05),K(DUR-.05,X,ARR,s=1.05,ceja=.15)]
    def est(t,J):
        bpy.context.view_layer.update(); c=chico.boca.matrix_world.translation; u=t-ex; oculta(g,u<0); g.location=c+V((.25+3.0*u,-.35,.6*u-1.6*u*u)); g.rotation_euler.y=1.35+.8*u; tam(g,.55*min(1,.3+4*u) if u>0 else .001); golpe(t,ex,.08)
        for o,a,b,p in GO: v=u-p; o.hide_render=not 0<v<.6; o.location=c+V((.2+(2.6+a)*v*1.6,-.3+a*v,(.9+2*b)*v-2.6*v*v)); tam(o,.1*(1-v))
    return CL,est
# ---------- 5: cena con amigos ----------
def f1():
    global chico; ciclo('#E9B384',brillo=1.02); pared(2.9,LADRI,5,6); caja((0,-2,-.03),(7,5,.08),M['wood'],None,.05,.12); cam(8.2,3.3,0,1.2,1.5); path([(x,2.5,7.0-.5*sin((x+3)*pi/3)**2) for x in np.linspace(-3,3,30)],.025,NEGRO); [ell((x,2.5,6.85-.5*sin((x+3)*pi/3)**2),(.14,.14,.18),(LC,LR,LV,LA)[k%4]) for k,x in enumerate(np.linspace(-2.6,2.6,10))]
    for x,m in ((-1.6,MORADO),(1.6,TEAL)): caja((x,2.7,4.9),(.55,.08,.7),MARFIL,None,.05); caja((x,2.6,4.9),(.43,.05,.57),m,None,.04)
    G_=[gente((-1.65,.7,.25),MORA,.95,.35,PIEL2,CAFE),gente((-.62,1.35,.35),AZUL,.98,.1,None,NEGRO),gente((1.7,.7,.25),VERDE,.95,-.35,PIEL2,MADERA)]; chico=Chico(.88); caja((0,-.75,1.35),(2.35,.8,.1),MANT,None,.08,.05); [tubo((x,-.75,0),(x,-.75,1.3),.1,MADERA) for x in (-2.0,2.0)]
    for x in (-1.5,-.35,1.45): masa([((x,-.85,1.5),(.38,.3,.05))],MARFIL,.03,2); masa(chain((x-.12,-.85,1.6),(x+.14,-.85,1.6),.13,.1,5),(ROJO,VERDE,LADRI)[int(x+2)%3],.03,3)
    VA=[]
    for x in (-.95,.95,2.0): o=obj((x,-1.1,1.72)); masa([((.17*cos(a),.17*sin(a),z),.045) for a in np.linspace(0,2*pi,14)[:-1] for z in np.arange(-.24,.26,.09)],HIELO,.025,2,o); ell((0,0,-.04),(.15,.15,.17),AGUA,o); VA.append(o)
    es,ri=q('espera'),q('ries'); X=dict(x=.55,y=.35,z=.35); n=int((es-.1)/.2); CL=[K(.2*k,X,HOMB if k%4<2 else ARR,o=.9,ojo=.12 if k%3 else 1.0,s=1.06 if k%2 else .95,cx=-.15 if k%2 else .02,cy=.08*(-1)**k) for k in range(n)]+[K(es-.05,X,HOMB,s=.95,o=.4),K(es+.12,X,MIE,HOMB,s=1.04,ojo=1.35,iris=.6),K(DUR,X,MIE,HOMB,s=1.0,ojo=1.3,iris=.6,cz=-.1)]
    def est(t,J):
        r_=t<es
        for k,m in enumerate(G_): m.pose(t if r_ else es,J if r_ else (lambda a:0),((-.6+.5*sin(12*t+k),.2),(-.6-.5*sin(12*t+k),.2)) if r_ else ((-.3,.1),(-.3,.1)),boca=.9*abs(sin(11*t+k)) if r_ else .1,cejas=.5,ojos=.4 if r_ and sin(4*t+k)>0 else 1.15,cz=(.2 if k<2 else -.2),dz=.06*abs(sin(12*t+k))*r_)
        for k,o in enumerate(VA): o.location.z=1.72+.05*abs(sin(12*t+k))*r_
        golpe(t,es,.03)
    return CL,est
# ---------- 6: diez camas ----------
def cama(p,s=1,m=None,pelo=None,piel=None):
    o=obj(p); scale(o,s); caja((0,0,.28),(.62,1.0,.2),MADERA,o,.06); caja((0,.98,.65),(.62,.08,.55),MADERA,o,.08); caja((0,.55,.56),(.42,.3,.12),SAB2,o,.1); masa([((x*.24,y*.3-.42,.55),(.26,.28,.22)) for x in (-2,-1,0,1,2) for y in (-1,0,1)],m or SAB,.05,3,o)
    c=obj((0,.45,.86),o); masa([(Z,(.27,.25,.27))],piel or M['skin'],.03,3,c); masa([((0,.08,.1),(.3,.24,.24)),((0,-.05,.2),(.24,.16,.12))],pelo or NEGRO,.03,3,c); [ell((i*.1,-.235,.02),(.055,.02,.014),M['pupil'],c) for i in (-1,1)]; bo=ell((0,-.24,-.1),(.05,.02,.035),M['mouth'],c); return o,c,bo
def dormi(brillo=.6):
    ciclo('#1E2856',brillo=brillo); caja((0,1,-.05),(8,11,.1),NOCHE2,None,.05,.14)
def g1():
    dormi(.75); cam(8.6,1.7,0,14.0,2.8); pared(9.0,NOCHE_,5,8); ci,di,pe=q('cinco'),q('diez'),q('personas'); PE=(NEGRO,CAFE,M['hair'],MADERA,ACERO); CA=[]
    for f in range(5):
        for i in (-1,1): k=len(CA); CA.append((cama((i*1.35,-2.6+2.15*f,0),1.05,(SAB,MORA,TEAL,VINO,VERDE)[(f+(i>0)*2)%5],PE[(k*2+f)%5],PIEL2 if k%3==0 else None),k))
    EL=(1,2,5,6,9); GT=[]
    for j,k in enumerate(EL): p=CA[k][0][0].location; g=gota(.8,None,Z,True); GT.append((g,p.copy(),ci+.05+.11*j)); 
    LU=[punto((x,y,5.0),e,(.7,.8,1),radio=.7) for x,y,e in ((0,-3,330),(0,2,330),(0,6,260))]; en=q('entro')
    def est(t,J):
        for (o,c,b),k in CA: c.scale=(1,1,1+.05*sin(4*t+k)); b.scale=(.05,.02,.035*(1+.7*max(0,sin(4*t+k)))); a=1.05*(1+.03*sin(4*t+k)); o.scale=(1.05,1.05,a)
        for g,p,h in GT: a=asoma(t,h); u=ease((t-en-.1)/.6); oculta(g,a<=0 or u>=1); tam(g,max(.001,.8*a*(1-.6*u))); g.location=(p.x,p.y+.2,2.05-.95*u+.08*sin(7*t+h*9))
    return [K(0),K(DUR)],est
def g2():
    dormi(.8); pared(2.7,NOCHE2,5,7); cam(6.4,2.7,0,1.9,1.4); caja((1.35,2.45,5.2),(.75,.08,.85),MARFIL,None,.05); caja((1.35,2.37,5.2),(.62,.05,.72),NOCHE_,None,.04); ell((1.5,2.3,5.4),(.25,.05,.25),LC); (o,c,b)=cama((0,.2,.2),2.1,VINO,CAFE,PIEL2); g=gota(.62,None,Z,True); punto((.8,-2.0,5.0),260,(.75,.82,1),radio=.7); mi=q('dormian')
    def est(t,J): u=min(1,t/.62); b.scale=(.06,.02,.065*(1 if t<.65 else .35)); oculta(g,u>=1); g.location=(.0,-.15+.45*0,4.9-2.55*u*u); tam(g,.62*(1-.5*max(0,u-.6)/.4)); c.scale=(1,1,1+.05*sin(8*t)); c.rotation_euler.x=.12*exp(-6*max(0,t-.62))*sin(25*(t-.62))*(t>.62)
    return [K(0),K(DUR)],est
# ---------- 7: el pulmon de noche ----------
def h1():
    global chico; ciclo('#221C4A',brillo=.85); cam(8.4,3.4,0,.6,1.6); GB=[]
    for k in range(60): a=k*2.4; r_=1.85+1.7*((k*7)%60)/60; x,z=r_*cos(a)*.95,3.5+r_*1.25*sin(a); GB.append((ell(Z,1,(PULN,PULN2,PULN3)[k%3]),x,rnd(1.0,2.4),z,rnd(.42,.62)))
    caja((0,-1.0,.35),(1.5,.8,.3),PULN2,None,.25,.06); punto((.5,-1.8,5.2),330,(.75,.8,1),radio=.6); punto((-1.5,-1.5,2.0),70,(1,.75,.6)); chico=Chico(.8); GO=[(gota(.3),x,h) for x,h in ((-1.05,.1),(1.05,.45),(.15,.85),(-.8,1.25),(.95,1.5))]; go_,na=q('gotitas'),q('nada'); X=dict(y=-.9,z=.65)
    pa=obj(Z); masa([((.9*sin(b)*cos(a),.9*sin(b)*sin(a),.55*cos(b)),(.2,.2,.07)) for b in np.linspace(0,1.5,7) for a in np.linspace(0,2*pi,18)[:-1]],MOST,.04,3,pa); tubo((0,0,-1.75),(0,0,.5),.035,MADERA,pa); PG=dict(mDx=.62,mDy=-.75,mDz=2.0,mIx=-1.1,mIy=-.5,mIz=1.7)
    CL=[K(0,X,GRI,PG,s=.95,mz=.09),K(.4,X,MIE,PG,s=1.04,mz=.09,cz=-.2),K(go_,X,PG,s=.97,mz=.06,cz=.3,mx=.06),K(na,X,PG,s=1.05,ceja=.1),K(DUR,X,PG,s=1.0,cz=-.15,ceja=.1)]
    def est(t,J):
        for k,(o,x,y,z,r_) in enumerate(GB): tam(o,r_*(.92+.13*sin(4.2*t+.2*k))); o.location=(x,y,z)
        k=actua(t,CL); pa.location=(.8*k['mDx']+.02,-.9+.8*k['mDy'],.65+.8*k['mDz']*k['s']+1.65); pa.rotation_euler=(.12,-.12+.05*sin(5*t),0)
        for o,x,h in GO: u=(t-h)/.7; o.hide_render=not 0<u<1; [setattr(c,'hide_render',not 0<u<1) for c in o.children]; o.location=(x,-1.2,7.2-(3.6 if x>0 else 6.2)*u*u); tam(o,.3)
    return CL,est
# ---------- 8: mesa de noche ----------
def alcoba():
    ciclo('#2A2F63',brillo=.75); pared(2.8,SAB,5,6); caja((0,-2,-.03),(7,5,.08),M['wood'],None,.05,.12); caja((-.55,2.0,2.1),(1.6,.15,1.4),MADERA,None,.2); caja((-.55,1.5,2.1),(1.0,.3,.75),SAB2,None,.25); masa([((x*.5-.55,.1+.12*(x%2),.75),(.5,.95,.7)) for x in range(-3,4)],MORADO,.06,4); masa([((x*.45-.55,-.1,1.35+.05*(x%2)),(.4,.55,.2)) for x in range(-3,4)],SAB2,.05,4)
    caja((1.7,.9,.75),(.55,.5,.75),MADERA,None,.08); ell((1.7,.38,.95),(.08,.06,.08),MOST); tubo((1.95,1.1,1.5),(1.95,1.1,2.3),.05,NEGRO); masa(chain((1.95,1.1,2.85),(1.95,1.1,2.35),.2,.42),LC,.04,2); punto((1.7,-.3,2.9),230,(1,.8,.5),radio=.5); punto((-1.5,-2.5,5.0),200,(.7,.8,1),radio=.7); caja((-1.75,2.65,5.6),(.75,.08,.8),MARFIL,None,.05); caja((-1.75,2.57,5.6),(.62,.05,.67),NOCHE_,None,.04); ell((-1.6,2.5,5.75),(.25,.05,.25),LC)
def vaso(p,s=1):
    o=obj(p); scale(o,s); masa([((.26*cos(a),.26*sin(a),z),.06) for a in np.linspace(0,2*pi,18)[:-1] for z in np.arange(-.36,.38,.1)],HIELO,.03,2,o); ell((0,0,-.03),(.24,.24,.3),AGUA,o); return o
def i1():
    global chico; alcoba(); cam(7.6,3.2,0,.9,1.4); chico=Chico(.92); v=vaso((1.4,.45,1.85)); du,ti=q('duermas'),q('ti'); X=dict(x=-.5,y=.45,z=.55); BR=[ell(Z,.05,LC) for _ in range(10)]
    CL=[K(0,X,HOMB,ojo=.6,s=1.0),K(.4,X,mIx=-.5,mIy=-.6,mIz=1.5,mDx=.5,mDy=-.6,mDz=1.5,ojo=.12,s=1.04,lado=.06),K(du,X,ojo=.1,s=.97,lado=.12,cy=.12,mIx=-.5,mIy=-.6,mIz=1.5,mDx=.5,mDy=-.6,mDz=1.5),K(du+.5,X,ojo=.1,s=1.03,lado=.1,cy=.1,mIx=-.5,mIy=-.6,mIz=1.5,mDx=.5,mDy=-.6,mDz=1.5),K(ti-.05,X,MIE,HOMB,s=.93),K(ti+.12,X,GRI,CACH,s=1.12),K(DUR,X,MIE,CACH,s=1.0,cz=.45,mx=.08)]
    def est(t,J):
        for k,o in enumerate(BR): a=k*2*pi/10+t; o.location=(1.4+.55*cos(a),.2,1.9+.6*sin(a)); tam(o,.05*(1 if t>ti else .001)*(1.2+sin(9*t+k)))
        v.rotation_euler.y=.06*sin(16*t)*(t>ti)
    return CL,est
def i2():
    global chico; alcoba(); cam(6.0,3.0,-.2,.8,1.4); chico=Chico(.95); v=vaso(Z,1.0); no=q('no'); X=dict(x=-.35,y=.0,z=.5); BE=dict(mIx=-.5,mIy=-.95,mIz=2.0,mDx=.5,mDy=-.95,mDz=2.0); OL=[(masa([((x*.45,0,.12*(x%2)),(.45,.6,.5)) for x in range(-6,7)],(AGUA,AGUA2,AGUA,ESPU)[k],.06,4),k) for k in range(4)]
    CL=[K(0,X,BE,s=1.0,o=.5,mz=-.06),K(.3,X,BE,s=1.05,cx=-.2,o=.7,ojo=.12),K(no-.05,X,BE,MIE,s=.97,cx=-.1),K(no+.12,X,BE,GRI,s=1.08,ojo=1.4,iris=.6),K(DUR,X,BE,GRI,s=1.0,ojo=1.4,iris=.6)]
    def est(t,J):
        k=actua(t,CL); s_=.95*k['s']; v.location=(-.35,-1.1,.5+s_*k['mIz']+.1); v.rotation_euler.x=.75*ease((t-.1)/.25)*(1-ease((t-no+.1)/.15)); u=ease((t-no-.05)/(DUR-no-.13)); SAC[0]=max(SAC[0],.04*u)
        for o,j in OL: o.location=(.25*sin(9*t+j),-2.1-.35*j,-2.2-.3*j+(5.2+.25*j)*u+.1*sin(14*t+j)); o.scale=(1,1,1+4.5*u*(j<3)); o.hide_render=u<=0
    return CL,est

exec(trozo('semilla-3d/video.py','# ---------- cierre'),globals())
