"""Celular en Machu Picchu en tiempos de los incas, en plastilina. blender -b --factory-startup -P video.py -- --escena 3"""
from pathlib import Path
__file__=str(Path(__file__).resolve())
exec((Path(__file__).parent.parent/'inca_base.py').read_text(encoding='utf-8'),globals())
ROJOL=mat('rojoluz',rgb('#FF2A2A'),glow=2); VERDEL=mat('verdeluz',rgb('#43E35A'),glow=2); SOL=mat('sol',rgb('#FFC93A'),glow=6)
HAZ=bpy.data.materials.new('haz'); HAZ.use_nodes=True; HAZ.surface_render_method='BLENDED'
_n=HAZ.node_tree.nodes['Principled BSDF'].inputs; _n['Base Color'].default_value=(1,.95,.7,1); _n['Emission Color'].default_value=(1,.92,.6,1); _n['Emission Strength'].default_value=4; _n['Alpha'].default_value=.14

TEL=dict(mDx=.42,mDy=-1.0,mDz=2.0)          # celular delante del pecho
ALTO=dict(mDx=.75,mDy=-.55,mDz=2.75)        # celular en alto
def telefono(texto=None,col=None,s=.7,mano=1):
    o,pa,t=celular(Z,None,1,texto,col); scale(o,s); AGARRA.append((o,mano,(0,-.08,.35))); return o,pa,t
def mirones():
    return [Inca((x,y,0),c,.6,giro=g) for x,y,c,g in ((-2.6,2.2,AZUL,.4),(2.7,2.4,ROJO,-.4))]
X0=dict(x=-.3,y=.3)
INI=K(0,X0,ALTO,s=1.04,ceja=.12,ojo=1.12,mz=.04,cz=.15,mx=.04)
def e1():   # ¿Y si llevaras un celular a Machu Picchu en tiempos de los incas?
    global chico; machu(); G=mirones(); chico=Chico(.95); tel,pa,tx=telefono('1450')
    CL=[INI,K(.6,X0,ALTO,s=.97,ceja=.1,cz=.1),K(q('incas'),X0,ALTO,s=1.05,ceja=.14,ojo=1.15,cz=-.15),K(DUR,X0,ALTO,s=1.0,ceja=.12,cz=0)]
    def est(t,J):
        for k,p in enumerate(G): p.pose(t+k,J,((-.4,.1),(-.4,.1)),cz=.4*(1-2*k),ojos=1.3,cejas=.4)
    return CL,est

def e2():   # Dia uno: sin señal
    global chico; machu(); chico=Chico(.95); tel,pa,tx=telefono('SIN SEÑAL',ROJOL); se=q('senal'); sa=q('satelites')
    EL=[]
    for k,(w,h) in enumerate((('ANTENAS',q('antenas')),('INTERNET',q('internet')),('GPS',q('GPS')))):
        g=obj((-1.45,-.9,5.0-.75*k)); caja(Z,(.95,.08,.28),MARFIL,g,.1); letra(w,(0,-.1,0),1.5 if k<2 else .8,NEGRO,g); x=equis((1.05,-.2,0),g,.3); EL.append((g,x,h))
    sat=obj(Z); caja(Z,(.25,.2,.25),ACERO,sat,.08)
    for i in (-1,1): caja((i*.6,0,0),(.35,.03,.18),AZUL,sat,.04)
    X=dict(x=.7,y=.3)
    CL=[K(0,X,TEL,s=1,cx=.15,mz=-.06),K(se-.1,X,TEL,s=.93,cx=.15),K(se+.2,X,ALTO,z=.3,s=1.12,cx=-.1,mz=.08,ojo=1.15,ceja=.15),K(se+.6,X,ALTO,s=.95,cz=.3,mx=.06,mz=.08,animo=1,pena=.4),
        K(q('antenas'),X,ALTO,s=1.02,cz=-.3,mx=-.06,mz=.08,animo=1,pena=.4),K(q('GPS')+.1,X,TEL,CACH,s=.95,animo=1,pena=.5,o=.5),K(sa,X,TEL,s=1,cx=-.2,mz=.1,cz=.3,mx=.05),K(DUR,X,TEL,HOMB,s=.97,animo=1,pena=.55,cy=.15)]
    def est(t,J):
        for g,x,h in EL: e=asoma(t,h-.05); g.scale=(max(.001,e),)*3; x.hide_render=t<h+.15
        u=(t-sa)/(DUR-sa); sat.hide_render=t<sa; sat.location=(-4+8*u,2,6.6+.3*sin(3*t)); sat.rotation_euler=(0,.3*sin(2*t),.2)
        tel.rotation_euler.y=J(.05) if t>se else 0
    return CL,est

def e3():   # Esa noche: antorchas, linterna = un sol en la mano, se arrodillan
    global chico; andes('#1E2752',brillo=.22); terrazas(-3.6,3.2,5); muro(-2.6,2.6,5.2,3); chico=Chico(.95); tel,pa,tx=telefono(None,PANTALLA)
    li=q('linterna'); so=q('Sol'); ar=q('arrodillan')
    GU=[]
    for k,x in enumerate((-2.4,-1.3,-3.3)):
        p=Inca((x,.6+.8*(k==2),0),(ROJO,AZUL,VERDE)[k],.6,giro=.3); an=obj(Z); tubo((0,0,-.5),(0,0,.25),.05,MADERA,an); fl=ell((0,0,.42),(.14,.14,.24),FUEGO,an)
        l=bpy.data.lights.new('antorcha','POINT'); l.energy=150; l.color=(1,.55,.2); obj((0,0,.5),an,l); GU.append((p,an,fl,l,k))
    haz=obj(Z); b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=False,segments=32,radius1=.05,radius2=.75,depth=3.2,matrix=Matrix.Translation((0,0,1.6)))
    d=bpy.data.meshes.new('haz'); b.to_mesh(d); b.free(); d.materials.append(HAZ); obj(Z,haz,d)
    sl=bpy.data.lights.new('linterna','SPOT'); sl.energy=900; sl.spot_size=.9; sl.color=(1,.95,.8); lo=obj(Z,haz,sl); lo.rotation_euler=(pi,0,0)
    sol=ell(Z,.2,SOL); RAY=[masa(chain((0,0,.45),(0,0,.85),.07,.03),SOL,.02,2,sol) for _ in range(1)]
    for k in range(10): r_=obj(Z,sol); r_.rotation_euler=(0,k*pi/5,0); obj(Z,r_,RAY[0].data)
    X=dict(x=1.0,y=.3); IZ=dict(cz=-.45,mx=-.07)
    CL=[K(0,X,IZ,TEL,s=1),K(q('antorchas'),X,IZ,TEL,CACH,s=.95,animo=1,pena=.4,o=.4),K(li-.15,X,IZ,TEL,s=.92),K(li+.15,X,IZ,ALTO,z=.25,s=1.1,ceja=.14,ojo=1.15),
        K(so,X,IZ,ALTO,s=1.0,ceja=.12),K(q('mano')+.1,X,ALTO,s=1.05,cz=.2,ojo=1.15,ceja=.15,mz=.05),K(ar,X,IZ,ALTO,s=.97,o=.6),K(DUR,X,IZ,ALTO,s=1.03,ceja=.15,ojo=1.1)]
    def est(t,J):
        for p,an,fl,l,k in GU:
            u=min(1,t/1.6); p.p0=V((p.p0.x,p.p0.y,0)); dx=-1.5*(1-ease(u))
            rod=ease((t-ar-.06*k)/.3); asust=t>li
            p.pose(t,J,((-1.4 if not asust else -.5,.1),(-.3,.1)),salta=.05 if t<1.6 else 0,dx=dx,dz=-.55*rod,incl=-.45*rod,ojos=1.4 if asust else 1,boca=.8 if asust else 0,cejas=.6 if asust else 0)
            bpy.context.view_layer.update(); an.location=p.mano(0)+V((0,-.05,.3)); fl.scale=(.14+J(.03),.14,.24+J(.06)); l.energy=150+J(40)
        on=t>li; haz.hide_render=not on
        for o in haz.children: o.hide_render=not on
        sl.energy=900 if on else 0
        bpy.context.view_layer.update(); haz.location=tel.matrix_world.translation+V((0,0,.2)); haz.rotation_euler=(-.15,-.65,0)
        sol.hide_render=t<so; e=asoma(t,so); scale(sol,.25*max(.001,e)*(1+.06*sin(9*t))); sol.location=tel.matrix_world.translation+V((0,-.25,.75)); sol.rotation_euler.y=t
    return CL,est

def e4():   # Dia dos: bateria al 1%; cargador solar
    global chico; machu(); chico=Chico(.95); ca=q('cargador'); ll_=q('llena')
    tel,pa,tx=telefono(None,NEGRO,.85); bat=obj((0,-.1,.0),tel); caja(Z,(.2,.03,.36),MARFIL,bat,.04); caja((0,0,.42),(.08,.03,.05),MARFIL,bat,.02)
    nivel=obj((0,-.05,-.32),bat); ni=caja((0,0,.32),(.15,.03,.32),VERDEL,nivel,.03); nr=caja((0,0,.32),(.15,.03,.32),ROJOL,nivel,.03); pct=letra('100%',(0,-.06,-.55),.32,MARFIL,tel)
    pan=obj((-1.9,-.6,0)); pl_=obj((0,0,.9),pan); pl_.rotation_euler.x=-.6; caja(Z,(.75,.05,.5),AZUL,pl_,.05)
    for k in range(-2,3): tubo((k*.3,-.07,-.48),(k*.3,-.07,.48),.02,ACERO,pl_)
    tubo((0,.1,0),(0,.1,.75),.05,ACERO,pan); cable=path([(-1.9,-.6,.6),(-1.2,-.9,.2),(-.2,-.9,1.4)],.03,NEGRO)
    sol=obj((-2.2,1.5,6.2)); ell(Z,.6,SOL,sol); RA=masa(chain((0,0,.75),(0,0,1.2),.1,.04),SOL,.03,2)
    for k in range(12): r_=obj(Z,sol); r_.rotation_euler=(0,k*pi/6,0); obj(Z,r_,RA.data)
    bpy.data.objects.remove(RA,do_unlink=True)
    X=dict(x=.5,y=.3); IZ=dict(cz=-.4,mx=-.06)
    CL=[K(0,X,TEL,s=1,cx=.15,mz=-.07,ojo=1.1),K(q('uno')+.1,X,TEL,CACH,s=.93,animo=1,pena=.5,o=.6,cx=.1),K(ca-.1,X,TEL,s=.95,cz=-.2),K(ca+.2,X,IZ,TEL,ARR,z=.3,s=1.12,ceja=.15,ojo=1.15),
        K(q('Andes'),X,IZ,TEL,s=1.0,cx=-.1,mz=.08),K(ll_+.1,X,TEL,s=1.02,cx=.15,mz=-.07),K(q('horas')+.1,X,ARR,z=.3,s=1.12,ojo=1.15,ceja=.15),K(DUR,X,TEL,s=1.0,ceja=.12)]
    def est(t,J):
        pan.hide_render=pl_.hide_render=t<ca; e=asoma(t,ca); pan.scale=(max(.001,e),)*3; cable.hide_render=t<ca+.3
        for o in pl_.children: o.hide_render=t<ca
        u=ease((t-ll_)/(DUR-ll_-.3)); f=max(.03,u); nivel.scale=(1,1,f); ni.hide_render=u<.05; nr.hide_render=u>=.05
        pct.data.body=f'{max(1,round(100*u))}%'; sol.rotation_euler.y=.5*t; scale(sol,1+.05*sin(6*t)); sol.hide_render=t<ca-.3
    return CL,est

def e5():   # Semana uno: quipus vs calculadora
    global chico; machu(); chico=Chico(.95); sa=q('sacas'); se=q('segundos'); qu=q('quipus')
    tel,pa,tx=telefono('8.240',PANTALLA,.8); co=Inca((-1.7,.2,0),AZUL,.68,giro=.35)
    qp=obj(Z); tubo((-.6,0,0),(.6,0,0),.04,LANA,qp)
    for k in range(9):
        x=-.55+k*.137; c=(ROJO,M['gold'],VERDE,LANA,AZUL)[k%5]; tubo((x,0,0),(x+.03,0,-.9-.1*(k%3)),.025,c,qp)
        for n in range(1+k%3): ell((x+.01,0,-.25-.22*n),.055,c,qp)
    X=dict(x=1.0,y=.3); IZ=dict(cz=-.45,mx=-.07)
    CL=[K(0,X,IZ,TEL,s=1,ceja=.1),K(q('nudos'),X,IZ,TEL,s=.97,cy=.15,ceja=.12),K(qu+.1,X,IZ,TEL,s=1.02,cx=.05),K(sa-.1,X,TEL,s=.93),K(sa+.2,X,TEL,ALTO,s=1.1,z=.2,ceja=.15,ojo=1.15),
        K(q('almacen'),X,TEL,s=1.0,cx=.15,mz=-.07),K(se,X,IZ,ALTO,s=1.05,ceja=.15,mz=.06),K(DUR,X,IZ,HOMB,s=1.02,ceja=.14,ojo=1.1)]
    def est(t,J):
        cae_=t>se+.1; co.pose(t,J,((-1.0,.25),(-1.0,.25)) if not cae_ else ((-.2,.3),(-.2,.3)),boca=.9 if cae_ else .1,ojos=1.5 if cae_ else 1,cejas=.7 if cae_ else 0,cz=.0 if t<sa else .5)
        if not cae_: m=(co.mano(0)+co.mano(1))/2; qp.location=m+V((0,-.15,.05)); qp.rotation_euler=(J(.03),.1*sin(3*t),0)
        else: u=t-se-.1; qp.location.z=max(.95,qp.location.z-u*4)
        u=min(1,max(0,(t-sa-.3)/(se-sa-.3))); tx.data.body=format(round(8240*u**.6),',').replace(',','.') if t>sa else '0'
        golpe(t,se,.05)
    return CL,est

def e6():   # Mes uno: el sacerdote dice que roba almas; selfie con filtro de llama
    global chico; machu(); chico=Chico(.95); sf=q('selfie'); ri=q('rie'); G=mirones()
    sa=Inca((-1.7,.2,0),MARFIL,.7,giro=.35); masa(chain((0,0,.6),(0,0,1.2),.3,.42)+[((0,0,1.25),(.45,.2,.25))],ORO2,.04,3,sa.cab)
    for k in range(5): masa(chain((0,0,1.3),(-.5+.25*k,.1,1.9),.06,.03),(ROJO,VERDE,AZUL,VERDE,ROJO)[k],.02,2,sa.cab)
    LL_=obj(Z,sa.cab); ell((0,-.36,.12),(.22,.16,.14),LANA,LL_); ell((0,-.5,.16),(.06,.03,.04),NEGRO,LL_)
    for i in (-1,1): masa(chain((i*.25,0,.62),(i*.35,0,1.05),.08,.05),LANA,.02,2,LL_)
    tel,pa,tx=telefono(None,PANTALLA); fl=bpy.data.lights.new('flash','POINT'); fl.color=(1,1,1); fo=obj((0,-2,3),None,fl)
    X=dict(x=1.0,y=.3); IZ=dict(cz=-.45,mx=-.07)
    CL=[K(0,X,IZ,TEL,s=1),K(q('celoso'),X,IZ,TEL,s=.97,animo=1,pena=.3),K(q('roba'),X,IZ,TEL,CACH,s=.92,animo=1,pena=.5,o=.6),K(sf-.15,X,IZ,TEL,s=.95,cx=-.1),
        K(sf+.1,X,IZ,ALTO,s=1.08,ceja=.15,mz=.08),K(q('llama')+.1,X,IZ,TEL,s=1.0,cx=.05),K(ri,X,ARR,z=.3,s=1.12,o=1,ojo=.3,ceja=.15),K(ri+.4,X,HOMB,s=.9,o=1,ojo=.3),K(DUR,X,HOMB,s=1.06,o=1,ojo=.3)]
    def est(t,J):
        llama=t>sf+.1; rie=t>ri
        sa.pose(t,J,((-.3,.1),(-1.6 if not llama else -.3,.2)),boca=abs(sin(10*t)) if rie else (.6 if t<sf else .3),cejas=-.7 if not llama else .6,ojos=.3 if rie else (1.3 if llama else .8),salta=.06 if rie else 0)
        LL_.hide_render=not llama; scale(LL_,max(.001,asoma(t,sf+.1)))
        for o in LL_.children: o.hide_render=not llama
        fl.energy=4000*flash(t,sf+.05,.12)
        for k,p in enumerate(G): p.pose(t+k,J,((-.3,.1),(-.3,.1)) if not rie else ((-2.5,.3),(-2.5,.3)),salta=.15 if rie else 0,boca=abs(sin(9*t+k)) if rie else 0,ojos=.3 if rie else 1)
    return CL,est

def e7():   # Mes seis: le muestras al Inca caballos y barcos españoles
    global chico; andes(); muro(-3.4,3.4,4.0,4,b=.45); chico=Chico(.92); sa_=q('sabe'); ca=q('caballos'); ba=q('barcos')
    tr=obj((-1.5,.6,0)); caja((0,0,.5),(.95,.65,.5),ORO2,tr,.15); caja((0,.55,1.9),(.95,.12,1.4),ORO2,tr,.15); masa([((0,.6,3.4),(.7,.12,.4))],ROJO,.04,3,tr)
    rey=Inca((-1.5,.25,.95),AZUL,.72); mascapaicha(rey); tel,pa,tx=telefono(None,PANTALLA)
    barco=obj(Z); masa([((x*.25,0,0),(.32,.16,.14-.02*abs(x))) for x in range(-2,3)],MADERA,.03,3,barco); tubo((0,0,0),(0,0,.9),.03,MADERA,barco); caja((0,0,.55),(.3,.02,.28),MARFIL,barco,.04); ell((0,-.03,.55),(.08,.01,.1),ROJO,barco)
    cab=obj(Z); masa([((0,0,0),(.32,.15,.16)),((.32,0,.2),(.1,.09,.18)),((.42,0,.34),(.14,.08,.08))]+sum([chain((x,0,-.08),(x,0,-.38),.05,.04) for x in (-.22,-.1,.12,.24)],[]),MARFIL,.025,3,cab)
    masa(chain((.25,.0,.3),(0,0,.22),.05,.04),NEGRO,.02,2,cab)
    X=dict(x=1.15,y=.2); IZ=dict(cz=-.45,mx=-.07); MU=dict(mDx=.1,mDy=-1.1,mDz=2.1)
    CL=[K(0,X,IZ,MU,s=1,ceja=.1),K(ca,X,IZ,MU,s=1.03,ceja=.14,mz=.06),K(ba+.1,X,IZ,MU,s=.97,ceja=.1),K(sa_-.1,X,IZ,MU,s=.95,cx=.05,animo=1,pena=.3),K(sa_+.2,X,IZ,MU,s=1.0,animo=1,pena=.45,ojo=1.1),K(DUR,X,IZ,HOMB,s=.97,animo=1,pena=.5,cy=.15)]
    def est(t,J):
        bpy.context.view_layer.update(); p=tel.matrix_world.translation
        for o,h,dx in ((cab,ca,-.35),(barco,ba,.45)):
            e=asoma(t,h); o.hide_render=t<h; scale(o,1.8*max(.001,e)); o.location=p+V((dx-1.5,-.3,1.7+.12*sin(3*t+dx))); o.rotation_euler.z=-.9+.4*sin(t+dx)
        mi=t>ca; sabe=t>sa_
        rey.pose(t,J,((-.3,.2),(-.3,.2)) if not sabe else ((-1.2,.4),(-1.2,.4)),boca=.9 if sabe else .2,ojos=1.5 if mi else 1,cejas=.7 if sabe else .3,cz=.35)
    return CL,est

def e8():   # Año uno: el Inca recibe a Pizarro grabando con tu celular
    global chico; machu(); chico=Chico(.9); pz_=q('Pizarro'); gr=q('grabando')
    rey=Inca((.2,.3,0),AZUL,.72,giro=-.4); mascapaicha(rey); tel,pa,tx=celular(Z,None,.6,None,PANTALLA); rec=ell(Z,(.06,.02,.06),ROJOL); recr=letra('REC',Z,.2,MARFIL)
    pz=Inca((-4.5,.0,0),ACERO,.72,piel=PIEL2,giro=.9); conquistador(pz)
    X=dict(x=1.35,y=1.3); IZ=dict(cz=-.5,mx=-.07)
    CL=[K(0,X,IZ,s=1,ceja=.1),K(pz_+.2,X,IZ,s=.97,cx=.05,o=.4),K(q('esperando'),X,IZ,s=1.03,ceja=.14,mz=.05),K(gr,X,IZ,ARR,z=.25,s=1.1,ojo=1.15,ceja=.15),K(DUR,X,IZ,HOMB,s=1.0,ceja=.14,cy=.15)]
    def est(t,J):
        u=min(1,max(0,(t-pz_+.6)/1.4)); pz.p0=V((-4.5+2.6*u,0,0)); w=0<u<1
        pz.pose(t,J,((.8*sin(12*t) if w else -.2,.1),(-.8*sin(12*t) if w else -.2,.1)),salta=.08 if w else 0,ojos=1.4 if t>gr else 1,boca=.8 if t>gr else .2,cejas=.6 if t>gr else 0)
        rey.pose(t,J,((-.3,.2),(-1.75,.15)),boca=.3,cejas=-.2,cz=.2)
        bpy.context.view_layer.update(); m=rey.mano(1); tel.location=m+V((0,-.2,.35)); tel.rotation_euler=(0,0,-.4)
        bpy.context.view_layer.update(); mw=tel.matrix_world
        rec.location=mw@V((-.15,-.12,.48)); recr.location=mw@V((.07,-.12,.48)); recr.rotation_euler=(pi/2,0,-.4); rec.hide_render=recr.hide_render=t<gr-.2 or int(t*3)%2==1
    return CL,est

def e9():   # Y todo empezo con una pregunta:
    global chico; machu(); G=mirones(); chico=Chico(.95); tel,pa,tx=telefono('1450')
    CL=[K(0,X0,TEL,s=1,cx=.05),K(q('pregunta')-.2,X0,ALTO,s=1.06,ceja=.14,ojo=1.15),(DUR-.35,dict(INI[1])),(DUR,dict(INI[1]))]
    def est(t,J):
        for k,p in enumerate(G): p.pose(t+k,J,((-.4,.1),(-.4,.1)),cz=.4*(1-2*k),ojos=1.3,cejas=.4)
    return CL,est

exec((Path(__file__).parent.parent/'inca_fin.py').read_text(encoding='utf-8'),globals())
