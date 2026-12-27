"""Pollería en el Imperio Inca, en plastilina. blender -b --factory-startup -P escenas.py -- --escena 3"""
from pathlib import Path
__file__=str(Path(__file__).resolve())
exec((Path(__file__).parent.parent/'inca_base.py').read_text(encoding='utf-8'),globals())

def mostrador(letrero=True):
    caja((0,-.75,.55),(2.5,.42,.55),MADERA,None,.12); caja((0,-1.18,.55),(2.3,.03,.12),ROJO,None,.03)
    if letrero:
        for x in (-2.1,2.1): tubo((x,-.6,1.1),(x,-.6,4.6),.07,MADERA)
        g=obj((0,-.6,4.45)); caja(Z,(2.05,.1,.42),MADERA,g,.1); letra('POLLERÍA',(0,-.12,0),3.2,MARFIL,g,NEGRO)
def plaza(gente=True,letrero=True,muro_=True):
    andes(); terrazas(-3.8,3.2,4); terrazas(3.8,3.4,4)
    if muro_: muro(-3.4,3.4,4.6,3)
    G=[]
    if gente:
        for x,y,c,gi in ((-2.7,2.4,AZUL,.4),(-1.3,3.0,VERDE,.1),(1.5,2.8,MORA,-.2),(2.8,2.2,ROJO,-.5)): G.append(Inca((x,y,0),c,.62,giro=gi))
    mostrador(letrero); P_,LL=parrilla((1.35,-.75,1.12)); return G,P_,LL
def gente(G,t,J,f=1):
    for k,p in enumerate(G): p.pose(t+k,J,((.2*f*sin(3*t+k),.1),(.2*f*sin(3*t+k+1),.1)),salta=.04*f)

X0=dict(x=-.35,y=.4)
INI=K(0,X0,s=1.03,mIx=-.85,mIy=-.5,mIz=1.6,mDx=1.0,mDy=-.45,mDz=2.65,ola=1,ceja=.1,ojo=1.1,mz=.03)   # pose del bucle
def e1():   # ¿Y si abrieras una polleria en el Imperio Inca?
    global chico; G,P_,LL=plaza(); chico=Chico(.95); cu=cuy((1.35,-.75,1.6),ASADO,s=.42); HU=humo()
    CL=[INI,K(.55,X0,s=.96,mIx=-.85,mIy=-.5,mIz=1.6,mDx=1.0,mDy=-.45,mDz=2.4,ola=1,ceja=.08),K(q('Imperio'),X0,s=1.04,cz=.25,mx=.05,mIx=-.85,mIy=-.5,mIz=1.6,mDx=1.0,mDy=-.45,mDz=2.65,ola=1,ceja=.12),
        K(DUR,X0,s=1.0,cz=.1,mIx=-.85,mIy=-.5,mIz=1.6,mDx=1.0,mDy=-.45,mDz=2.55,ola=1,ceja=.1)]
    def est(t,J): gente(G,t,J); llamas(LL,t,J); humea(HU,(1.35,-.75,1.9),t); cu.rotation_euler.x=t*2
    return CL,est

def e2():   # Dia uno: no hay gallinas -> asas cuy
    global chico; G,P_,LL=plaza(); chico=Chico(.95); ga=q('gallina'); es=q('espanoles'); cu_=q('cuy')
    gb=globo_txt((1.45,-.4,3.55),s=.95); gl=gallina((1.45,-.9,3.45),s=.85); ex=equis((1.45,-1.15,3.55),s=.75)
    cu=cuy((1.35,-.75,1.6),ASADO,s=.42); HU=humo(); PV=polvo(12)
    X=dict(x=-.6,y=.4); PI=dict(cz=.4,mx=.06,mz=.07)
    CL=[K(0,X,s=1,cx=.05),K(.35,X,PI,s=1.02,mDx=.55,mDy=-.8,mDz=2.3,cy=.15,ceja=.12),K(ga-.15,X,PI,s=.96,mDx=.55,mDy=-.8,mDz=2.3,cy=.18),
        K(ga+.2,X,CACH,PI,s=1.1,o=1,ojo=1.2,iris=.7,ceja=.18,animo=1),K(ga+.6,X,CACH,PI,s=.92,animo=1,pena=.45),K(es-.1,X,HOMB,s=.97,cy=.15,animo=1,pena=.4),
        K(q('Asi'),X,s=.95,cx=.05,cz=.3,mx=.06),K(cu_-.15,X,s=.9,o=.4),K(cu_+.15,X,ARR,z=.3,s=1.12,ojo=1.15,ceja=.14),K(DUR,X,s=1.0,mDx=.85,mDy=-.7,mDz=2.0,ceja=.1)]
    def est(t,J):
        gente(G,t,J,.5); llamas(LL,t,J,1.3 if t>cu_ else .6); humea(HU,(1.35,-.75,1.9),t,t>cu_)
        e=asoma(t,.15); gb.scale=gl.scale=(max(.001,e*.9),)*3; gl.scale=(max(.001,e*.75),)*3
        ex.hide_render=t<ga; ex.scale=(max(.001,asoma(t,ga)*1.0),)*3; golpe(t,ga,.08)
        gb.hide_render=gl.hide_render=ex.hide_render=t>cu_-.05 or (t<.15)
        z,ee=cae(t,cu_,4); cu.location.z=1.6+z; aplasta(cu,ee,.42); cu.hide_render=t<cu_-.3; puf(PV,t-cu_,(1.35,-1.2,1.5),.4,.7)
    return CL,est

def e3():   # Dia tres: el ayudante quiere hervirlo; tu lo pones a la brasa
    global chico; G,P_,LL=plaza(gente=False); chico=Chico(.95); br=q('brasa'); ag=q('agua')
    ay=Inca((-1.75,.2,0),VERDE,.7,giro=.35); ol=olla((-1.75,-.75,1.1)); cu=cuy((0,0,0),ASADO,s=.42); HU=humo(8); gota=ell(Z,(.05,.05,.08),HIELO)
    X=dict(x=.9,y=.4); IZ=dict(cz=-.45,mx=-.07)
    CL=[K(0,X,IZ,s=1,mDx=.6,mDy=-.8,mDz=1.8),K(q('hervirlo'),X,IZ,s=.97,cy=.15,ceja=.1,mDx=.6,mDy=-.8,mDz=1.8),K(q('barro')+.1,X,IZ,s=1.03,cx=.1,animo=1,pena=.4,mDx=.6,mDy=-.8,mDz=1.8),
        K(q('Tu')-.05,X,s=.92,mDx=.55,mDy=-.85,mDz=2.1),K(br,X,s=1.08,mDx=.5,mDy=-.9,mDz=1.75,ceja=.12,ojo=1.1),K(q('carbon'),X,ARR,z=.2,s=1.1,ojo=1.15,ceja=.14),
        K(q('aji')+.1,X,s=.95,mDx=.5,mDy=-.9,mDz=1.8),K(ag,X,IZ,s=1.04,ceja=.12,mDx=.5,mDy=-.9,mDz=1.8),K(DUR,X,IZ,HOMB,s=1.0,cy=.15,ceja=.12)]
    def est(t,J):
        ponla=t>br-.1; f=1.9 if br<t<br+.6 else 1.3 if ponla else .7
        llamas(LL,t,J,f); humea(HU,(1.35,-.75,1.9),t,ponla); golpe(t,br,.06)
        if not ponla: cu.location=V((-1.75,-.75,2.05+.25*abs(sin(5*t))))+V((0,0,J(.01))); cu.rotation_euler=(0,.5*sin(4*t),0)
        else: u=min(1,(t-br+.1)/.3); cu.location=V((-1.75,-.75,2.2)).lerp(V((1.35,-.75,1.62)),ease(u))+V((0,0,.8*sin(pi*u))); cu.rotation_euler=(t*2,0,0)
        babea=t>ag
        ay.pose(t,J,((-.9 if not ponla else -.2,.25),(-.9 if not ponla else .1,.25)),salta=.03,boca=.9 if babea else .2,cejas=.6 if babea else -.3,ojos=1.4 if babea else 1,cz=-.5 if ponla else 0)
        gota.hide_render=not babea; u=(t-ag)%.7; gota.location=ay.cab.matrix_world@V((.05,-.36,.1-.5*u)) if babea else Z
    return CL,est

def e4():   # Semana uno: papas andinas con aji y huacatay; el curaca pide tres platos
    global chico; G,P_,LL=plaza(gente=False); chico=Chico(.95); am=q('amarilla'); ba=q('banas'); cu_=q('curaca'); tr=q('tres')
    pi_=papas((-.5,-.75,1.1),26,r=.9); grande=ell(Z,(.15,.12,.1),PAPA); AGARRA.append((grande,1,(0,-.05,0)))
    pl=plato((.35,-.85,1.15)); ca=Inca((-2.1,.4,0),MORA,.68,giro=.3); mascapaicha_=[ell((i*.37,0,.3),(.04,.1,.1),ORO2,ca.cab) for i in (-1,1)]
    PL=[plato((-2.1,-.85,1.15+.13*k)) for k in range(3)]; PV=polvo(10)
    X=dict(x=.45,y=.4); IZ=dict(cz=-.4,mx=-.06)
    CL=[K(0,X,s=1,cx=.15,mz=-.05),K(q('miles'),X,HOMB,s=1.04,cx=.12,ceja=.12),K(am-.15,X,s=.92,mDx=.4,mDy=-.85,mDz=1.4),K(am+.2,X,s=1.08,mDx=.75,mDy=-.6,mDz=2.55,ojo=1.15,ceja=.14),
        K(ba-.05,X,s=.96,mDx=.5,mDy=-.85,mDz=1.75),K(q('huacatay'),X,s=1.02,mDx=.35,mDy=-.95,mDz=1.55,cx=.12),K(cu_,X,IZ,s=1.0),K(tr+.1,X,IZ,ARR,z=.25,s=1.1,ojo=1.15,ceja=.15,o=.6),K(DUR,X,IZ,HOMB,s=.97,ceja=.12)]
    def est(t,J):
        grande.hide_render=not am-.1<t<ba+.15; scale(grande,1)
        pl.hide_render=t<ba+.1; e=asoma(t,ba+.1); pl.scale=(max(.001,e),)*3
        ca.h.hide_render=False; e=asoma(t,cu_-.1); ca.h.scale=(.68*max(.001,e),)*3
        ca.pose(t,J,((-.4,.1),(-1.9 if t>tr else -.3,.2)),boca=.6 if cu_<t<tr+.6 else .1,cejas=.5 if t>tr else 0,cz=.3)
        for k,p in enumerate(PL):
            h=tr+.18*k; z,ee=cae(t,h,4); p.location.z=1.15+.13*k+z; aplasta(p,ee); p.hide_render=t<h-.3
        puf(PV,t-tr,(-2.1,-1.3,1.2),.4,.7)
    return CL,est

def e5():   # Mes uno: la fila hasta la plaza; nadie paga; cobras en lana y maiz
    global chico; G,P_,LL=plaza(gente=False,muro_=False); chico=Chico(.95); na=q('nadie'); mo=q('monedas'); la=q('lana'); ma=q('maiz')
    FI=[Inca((-1.9-.35*k,-.1+1.15*k,0),(AZUL,VERDE,MORA,ROJO,CELE,M['shirt'])[k%6],.62,giro=.5-.05*k) for k in range(7)]
    mon=obj((-.9,-1.1,3.0)); m_=moneda(Z,.42,(pi/2,0,0)); m_.parent=mon; m_.location=Z; ex=equis(Z,mon,.6); ex.location.y=-.2
    LA=[ell((-.4+rnd(-.35,.35),-.75+rnd(-.2,.2),1.25),rnd(.14,.2),LANA) for _ in range(7)]
    MA=[masa(chain((0,0,0),(.42,0,0),.11,.08,6),MAIZ,.025,2,None,(.4+rnd(-.2,.2),-.8+rnd(-.2,.2),1.25)) for _ in range(5)]
    X=dict(x=.6,y=.4); IZ=dict(cz=-.45,mx=-.07)
    CL=[K(0,X,IZ,ARR,s=1.05,ojo=1.12,ceja=.13),K(q('plaza'),X,IZ,s=.97,mDx=.6,mDy=-.7,mDz=1.8),K(na-.1,X,IZ,s=.95,mIx=-.45,mIy=-1.0,mIz=1.65),K(na+.3,X,IZ,s=1.03,mIx=-.45,mIy=-1.0,mIz=1.65,ceja=.1),
        K(mo,X,IZ,HOMB,s=.97,animo=1,pena=.45),K(q('asi'),X,s=.95,cx=.05),K(la,X,s=1.05,mIx=-.6,mIy=-.8,mIz=1.6,mDx=.6,mDy=-.8,mDz=1.6,ceja=.1),K(ma+.1,X,ARR,s=1.1,z=.25,ojo=1.15,ceja=.15),K(DUR,X,s=1.0,mDx=.85,mDy=-.6,mDz=2.0)]
    def est(t,J):
        for k,p in enumerate(FI): p.pose(t+k*.7,J,((-.3,.1),(-.3 if not (k==0 and na<t<la) else -1.3,.3 if k==0 and na<t<la else .1)),salta=.03,cejas=.4 if (k==0 and na<t<la) else 0)
        e=asoma(t,mo-.05); mon.scale=(max(.001,e),)*3; mon.hide_render=not mo-.05<t<la; mon.rotation_euler.z=.3*sin(4*t); ex.hide_render=t<mo+.2
        for k,o in enumerate(LA): z,ee=cae(t,la+.07*k,3); o.location.z=1.25+z; o.hide_render=t<la+.07*k-.25
        for k,o in enumerate(MA): z,ee=cae(t,ma+.08*k,3); o.location.z=1.25+z+.05*k; o.hide_render=t<ma+.08*k-.25
        llamas(LL,t,J)
    return CL,est

def e6():   # Mes tres: el cocinero del palacio te copia... y le sale crudo
    global chico; G,P_,LL=plaza(gente=False); chico=Chico(.95); co=q('copia'); cr=q('crudo')
    ri=Inca((-1.9,.3,0),ROJO,.72,giro=.3); P2,L2=parrilla((-1.9,-.75,1.12)); crudo=cuy(Z,CRUDO,s=.45); PV=polvo(14); HU=humo(); bo=cuy((1.35,-.75,1.6),ASADO,s=.42)
    X=dict(x=.9,y=.4); IZ=dict(cz=-.45,mx=-.07)
    CL=[K(0,X,s=1,mDx=.5,mDy=-.9,mDz=1.8),K(q('palacio'),X,IZ,s=1.0,mDx=.5,mDy=-.9,mDz=1.8),K(q('celoso'),X,IZ,s=.97,cy=.15,ceja=.1),K(co,X,IZ,CACH,s=1.05,animo=1,pena=.4,o=.5),
        K(q('receta')+.1,X,IZ,s=.96,cx=.05,animo=1,pena=.3),K(cr-.1,X,IZ,s=.9,o=.4),K(cr+.2,X,IZ,ARR,z=.3,s=1.12,o=1,ojo=.3,ceja=.15),K(cr+.45,X,IZ,HOMB,s=.9,o=1,ojo=.3,cx=.15),K(DUR,X,IZ,HOMB,s=1.06,o=1,ojo=.3,cx=-.05)]
    def est(t,J):
        llamas(LL,t,J); llamas(L2,t,J,.35); humea(HU,(1.35,-.75,1.9),t)
        crudo.hide_render=t<co-.2
        if t<cr: crudo.location=V((-1.9,-.75,1.62))+V((0,0,J(.01))); crudo.rotation_euler=(0,0,0)
        else:
            u=t-cr; crudo.location=V((-1.9+1.2*u,-1.0,1.62+max(0,2.2*u-4*u*u)+.25*abs(sin(9*u)))); crudo.rotation_euler=(0,0,pi)   # sale corriendo vivo
        ri.pose(t,J,((-.9 if co<t<cr+.3 else -.3,.2),(-.9 if co<t<cr+.3 else -.3,.2)),boca=1 if t>cr else .2,cejas=-.6 if t<cr else .7,ojos=1.4 if t>cr else .8,cz=.4 if t<co else 0)
        puf(PV,t-cr,(-1.9,-1.1,1.7),.4,.9); golpe(t,cr,.06); bo.rotation_euler.x=t*2
    return CL,est

def e7():   # Mes seis: delivery con chasquis hasta el Cusco
    global chico; andes(picos=True); terrazas(-3.8,2.8,3); chico=Chico(.75); ch=q('chasquis'); re=q('relevos'); cu_=q('Cusco')
    camino=masa([((x*.5,-.2+.08*sin(x),.02),(.55,.5,.05)) for x in range(-9,10)],PIEDRA,.06,2)
    for x,y in ((2.4,3.2),(3.1,4.4),(1.6,4.8)): g=obj((x,y,0)); caja((0,0,.45),(.5,.42,.45),PIEDRA,g,.1); masa([((0,0,1.05),(.62,.52,.3))],HOJA,.05,3,g)
    A=Inca((-4.6,-.2,0),M['shirt'],.62,giro=-1.3); B=Inca((-.4,-.2,0),CELE,.62,giro=-1.3)
    pa=obj(Z); caja(Z,(.2,.16,.14),LANA,pa,.06); ell((0,0,.16),(.12,.1,.05),ROJO,pa); HU=humo(5)
    T1,T2=ch-.2,re+.2
    X=dict(x=-1.7,y=-2.2);
    CL=[K(0,X,s=.97,mDx=.5,mDy=-.9,mDz=1.8,ceja=.1),K(q('delivery'),X,ARR,s=1.08,z=.2,ojo=1.15,ceja=.15),K(ch+.2,X,s=.97,cz=.35,mx=.06,ola=1,mDx=1.0,mDy=-.45,mDz=2.6),
        K(re+.4,X,s=1.02,cz=-.1,ola=1,mDx=1.0,mDy=-.45,mDz=2.6),K(cu_-.2,X,s=.97,cz=.45,mx=.07),K(cu_+.25,X,ARR,s=1.1,z=.25,cz=.4,ojo=1.15,ceja=.15),K(DUR,X,s=1.0,cz=.3,mx=.05)]
    def est(t,J):
        corre=lambda p,x0,x1,a,b:(min(1,max(0,(t-a)/(b-a))))
        uA=corre(A,-4.6,-.6,T1,T1+2.2); uB=corre(B,-.4,1.9,T1+2.2,cu_)
        A.p0=V((-4.6+4.1*uA,-.2,0)); B.p0=V((-.5+2.6*uB,-.2,0))
        sw=lambda u:(.9*sin(14*t),-.9*sin(14*t)) if 0<u<1 else (0,0)
        a1,a2=sw(uA); A.pose(t,J,((a1,.1),(a2,.1)),salta=.12 if 0<uA<1 else 0,boca=.5)
        b1,b2=sw(uB); B.pose(t,J,((b1,.1),(b2,.1)),salta=.12 if 0<uB<1 else 0,boca=.5,cz=.6 if uB>=1 else 0)
        quien=A if uA<1 else B; pa.location=quien.mano(1)+V((0,-.1,.1)); humea(HU,tuple(pa.location),t,t>cu_)
    return CL,est

def e8():   # Año uno: el Inca prueba tu cuy y te nombra cocinero del imperio
    global chico; andes(); muro(-3.4,3.4,4.0,4,b=.45); chico=Chico(.92); pr=q('prueba'); no=q('nombra')
    tr=obj((-1.5,.6,0)); caja((0,0,.5),(.95,.65,.5),ORO2,tr,.15); caja((0,.55,1.9),(.95,.12,1.4),ORO2,tr,.15); masa([((0,.6,3.4),(.7,.12,.4))],ROJO,.04,3,tr)
    rey=Inca((-1.5,.25,.95),AZUL,.72); mascapaicha(rey); cu=cuy(Z,ASADO,s=.32); gorro=obj(Z); masa([((0,0,.15),(.42,.4,.18)),((-.22,0,.42),.25),((.22,0,.42),.25),((0,0,.5),.28)],ORO2,.04,3,gorro)
    CO=[(ell(Z,(.06,.02,.06),ORO2 if k%2 else ROJO),rnd(-3,3),rnd(-2,1),rnd(0,6),rnd(0,6)) for k in range(40)]
    X=dict(x=1.15,y=.2); IZ=dict(cz=-.45,mx=-.07); PL=dict(mIx=-.35,mIy=-.9,mIz=1.7,mDx=.35,mDy=-.9,mDz=1.7)
    CL=[K(0,X,IZ,PL,s=1,ceja=.1),K(pr-.2,X,IZ,PL,s=.96,o=.3),K(pr+.3,X,IZ,s=1.0,ceja=.14,mz=.05),K(q('brasa')+.1,X,IZ,CACH,s=.98,ojo=1.15,ceja=.15),
        K(no,X,IZ,s=.92,o=.4),K(no+.3,X,ARR,z=.4,s=1.15,o=1,ojo=1.2,ceja=.18),K(q('imperio'),X,ARR,s=.92,o=1),K(DUR,X,HOMB,s=1.05,ceja=.15,ojo=1.1)]
    def est(t,J):
        come=pr<t<no; m=rey.mano(1); bpy.context.view_layer.update()
        if t<pr: cu.location=V((.75,-.75,1.6))
        else: cu.location=m+V((0,-.1,.1)); cu.rotation_euler.z=1.5
        cu.hide_render=t>no+.2
        rey.pose(t,J,((-.3,.2),(-1.8 if come else -.4,.15)),boca=abs(sin(8*t)) if come else .5 if t>no else .1,cejas=.5 if t>q('brasa') else 0,ojos=.3 if q('brasa')<t<no else 1,cz=.35)
        gorro.hide_render=t<no+.2; u=t-no-.2; bpy.context.view_layer.update()
        gorro.location=chico.cab.matrix_world@V((0,0,1.45))+V((0,0,max(0,3*(.25-u)))) ; gorro.scale=(chico.size*1.35,)*3; gorro.rotation_euler=chico.cab.matrix_world.to_euler()
        for o,x,y,z,r0 in CO: zz=8-2.5*(t-no)-z*.4; o.hide_render=t<no or zz<-.5; o.location=(x+.2*sin(3*t+r0),y,zz); o.rotation_euler=(r0+4*t,r0,0)
        golpe(t,no+.2,.05)
    return CL,est

def e9():   # Pizarro no vino por el oro, vino por tu cuy. Y todo empezo con una pregunta:
    global chico; G,P_,LL=plaza(); chico=Chico(.95); vi=q('Vino'); to=q('todo')
    pz=Inca((-2.35,-.2,0),ACERO,.78,piel=PIEL2,giro=.25); conquistador(pz); monton((-2.6,1.6,0),.9,.7,40,.22)
    pl=plato((-2.3,-.85,1.15)); cu=cuy(Z,ASADO,s=.3); cu2=cuy((1.35,-.75,1.6),ASADO,s=.42); HU=humo(); PV=polvo(14)
    X=dict(x=.3,y=.4); IZ=dict(cz=-.45,mx=-.07)
    CL=[K(0,X,IZ,s=1,ceja=.1),K(q('oro'),X,IZ,HOMB,s=1.03,ceja=.12,cy=.12),K(vi,X,IZ,s=.96,mDx=.5,mDy=-.9,mDz=1.8),K(q('papitas'),X,IZ,CACH,s=1.05,ojo=1.15,ceja=.14),
        K(to-.3,X,s=.98,cx=.05),K(to+.25,dict(x=-.1,y=.4),s=1.0),(DUR-.5,dict(INI[1])),(DUR,dict(INI[1]))]
    def est(t,J):
        gente(G,t,J,.5); llamas(LL,t,J); humea(HU,(1.35,-.75,1.9),t); cu2.rotation_euler.x=t*2
        sale=t>to; pz.h.hide_render=pl.hide_render=cu.hide_render=sale
        come=t>vi-.2
        pz.pose(t,J,((-.3,.2),(-1.7 if come else -.3,.15)),boca=abs(sin(8*t)) if come else .1,cejas=.6 if come else -.2,ojos=.3 if come else 1,cz=-.4 if t<vi-.2 else .3)
        cu.location=pz.mano(1)+V((0,-.1,.12)); cu.rotation_euler.z=1.5
        puf(PV,t-to,(-2.35,-.6,1.5),.5,1.2,True)
    return CL,est

exec((Path(__file__).parent.parent/'inca_fin.py').read_text(encoding='utf-8'),globals())
