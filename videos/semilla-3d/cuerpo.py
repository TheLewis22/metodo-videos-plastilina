"""Piezas y decorados del cuerpo por dentro, para reutilizar en la serie "¿Que pasa dentro de tu cuerpo si...?".
No se ejecuta solo: el video.py de cada episodio hace exec de este archivo despues de inca_base.py y de las utilidades de nvidia/video.py.
monta() = chico encogido sentado en la semilla; tunel() = tubo animado; a1 garganta, b1 esofago, lago()/c1/c2 estomago, tripa()/d1/d2 intestino.
a1..d2 leen con q('palabra') los tiempos del guion: en otro episodio, cambiar esas palabras."""
ROSA,ROSA2,ROSA3,NARAN,NARAN2,ACID,ACID2,SEM,SEMB,PULPA,CASC,CASC2,CORTEZA,HUECO,ARENA,CIELO_=[clay(*a) for a in (('rosa','#EE8F8C'),('rosa2','#D9686E'),('rosa3','#F7B3A6'),('naran','#EBA077'),('naran2','#CF6F52'),
    ('acid','#9BE03A'),('acid2','#6DBF2A'),('sem','#33201B'),('semb','#C98F55'),('pulpa','#F0434B'),('casc','#2F8F46'),('casc2','#1D5F31'),('corteza','#EAF3CF'),('hueco','#4A1420'),('arena','#F1D79B'),('cielo_','#8FD3F0'))]
setm(SEM,Roughness=.3); setm(ACID,Roughness=.2,Emission_Strength=.25); setm(ACID2,Roughness=.2,Emission_Strength=.15)
LUZ=mat('luz',rgb('#FFF3D0'),glow=3)

# ---------- utilidades ----------
def luces(h,brillo=1,amb=.3):   # como ciclo(), sin el fondo de papel
    cielo(h,h,(amb,)*3); area((-6,-8,10),(0,0,2),2100*brillo,(1,.88,.72),2.2); area((7,-7,4),(0,0,2.5),480*brillo,(.75,.85,1),5,False)
def tunel(m,y0,y1,rad,cen,ny=150,na=80):
    """Tubo a lo largo de Y visto por dentro. rad(y,ang,t) y cen(y,t)->(x,z) son funciones numpy; devuelve la funcion que lo actualiza."""
    Y,A=np.meshgrid(np.linspace(y0,y1,ny),np.arange(na)*2*pi/na,indexing='ij'); b=bmesh.new()
    G=[[b.verts.new((0,0,0)) for _ in range(na)] for _ in range(ny)]
    for i in range(ny-1):
        for j in range(na): b.faces.new((G[i][j],G[i][(j+1)%na],G[i+1][(j+1)%na],G[i+1][j])).smooth=True
    d=bpy.data.meshes.new('tunel'); b.to_mesh(d); b.free(); d.materials.append(m); o=obj(Z,None,d); o.visible_shadow=False
    def pon(t):
        r_=rad(Y,A,t)+.05*np.sin(5*A+1.7*Y)+.04*np.sin(3*A-2.3*Y); x,z=cen(Y,t)
        d.vertices.foreach_set('co',np.stack([x+r_*np.cos(A),Y,z+r_*np.sin(A)],-1).astype(np.float32).ravel()); d.update()
    pon(0); return pon
def semilla(p,g=None,s=1):   # punta hacia -Y, cara ancha hacia +Z
    o=obj(p,g); scale(o,s); masa([((0,.35,0),(.78,.8,.24)),((0,-.15,0),(.6,.75,.22)),((0,-.7,0),(.34,.5,.17)),((0,-1.05,0),(.16,.25,.11))],SEM,.035,4,o)
    for i in (-1,1): masa(chain((i*.12,-.85,.16),(i*.42,-.1,.23),.045,.05)+chain((i*.42,-.1,.23),(i*.46,.55,.22),.05,.04),SEMB,.022,2,o)
    return o
def monta(size,ang=.85):
    """Chico sentado en la semilla: piernas dobladas hacia la camara. Devuelve la semilla."""
    global chico; chico=Chico(size)
    for o in chico.root.children:
        if o!=chico.tronco: o.hide_render=True
    c,s=cos(ang),sin(ang); P_=lambda x,d,h:(x,-d*c-h*s,.78-d*s+h*c)      # d a lo largo de la semilla, h sobre ella
    for i in (-1,1):
        masa([((0,.02,1.0),(.42,.3,.22))]+chain((i*.2,0,.98),P_(i*.4,.45,.34),.23,.2)+chain(P_(i*.4,.45,.34),P_(i*.5,.95,.2),.2,.18),M['jeans'],.03,4,chico.root)
        masa(chain(P_(i*.5,1.0,.2),P_(i*.52,1.12,.5),.18,.17),M['shoe'],.025,3,chico.root)
    g=semilla((0,-.35*c,.72-.35*s),chico.root,1.12); g.rotation_euler.x=ang; return g
def brote(p,g=None,s=1):
    o=obj(p,g); scale(o,s); masa(chain((0,0,0),(.06,0,.35),.06,.05)+chain((.06,0,.35),(0,0,.75),.05,.045),VERDE,.02,2,o)
    for i in (-1,1): masa([((i*.27,-.03,.86),(.27,.1,.14),(0,-i*.5,0)),((i*.1,0,.78),(.12,.07,.07))],VERDE,.02,2,o)
    ell((0,0,.8),(.07,.07,.09),HOJA,o); return o
def arveja(p,s=1):
    o=obj(p); scale(o,s); c=obj(Z,o); masa([(Z,(.5,.48,.5))],HOJA,.03,3,c); O=[]
    for i in (-1,1): e=obj((i*.18,-.43,.12),o); ell(Z,(.15,.08,.19),M['eye'],e); ell((0,-.07,0),(.08,.04,.1),M['pupil'],e); O.append(e)
    b=ell((0,-.47,-.16),(.09,.04,.07),M['mouth'],o); return o,c,O,b
def gotas(n,m,r0=.13): return [(ell(Z,rnd(.6,1.3)*r0,m),rnd(0,2*pi),rnd(.5,1.3),rnd(3.5,6.5)) for _ in range(n)]
def salpica(GO,u,c,k=1):
    for o,a,v,vz in GO:
        z=vz*u-6.5*u*u; o.hide_render=u<0 or z<-.3; o.location=(c[0]+k*2.2*v*cos(a)*u,c[1]+k*1.2*v*sin(a)*u,c[2]+k*z)
def prisma(pts,th,m,g=None,p=Z):   # poligono (x,z) con grosor en Y
    b=bmesh.new(); F=[b.verts.new((x,-th,z)) for x,z in pts]; K_=[b.verts.new((x,th,z)) for x,z in pts]; n=len(pts); b.faces.new(F); b.faces.new(K_[::-1])
    for i in range(n): b.faces.new((F[(i+1)%n],F[i],K_[i],K_[(i+1)%n]))
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:]); d=bpy.data.meshes.new('pr'); b.to_mesh(d); b.free(); d.materials.append(m); o=obj(Z,None,d)
    v=o.modifiers.new('R','REMESH'); v.mode='VOXEL'; v.voxel_size=.03; v.use_smooth_shade=True; o.modifiers.new('S','SMOOTH').iterations=3; return obj(p,g,fija(o))
def tajada(p,g=None,s=1):   # punta hacia arriba, corteza abajo
    o=obj(p,g); scale(o,s); arco=lambda R_:[(0,.55)]+[(R_*sin(a),.55-R_*cos(a)) for a in np.linspace(-.62,.62,16)]
    prisma(arco(1.3),.12,CASC,o); prisma(arco(1.2),.135,CORTEZA,o); prisma(arco(1.1),.15,PULPA,o)
    for x,z in ((-.2,-.2),(.18,-.12),(0,-.38),(-.38,-.32),(.4,-.3),(.02,.08)): ell((x,-.16,z),(.045,.03,.07),SEM,o)
    return o
def sandia(p,r_=1,g=None):
    o=obj(p,g); scale(o,r_); masa([(Z,(1.15,.95,.95))],CASC,.05,3,o)
    for k in range(9): a=k*2*pi/9; path([(1.17*cos(u),.97*sin(u)*cos(a)+.03*sin(9*u),.97*sin(u)*sin(a)+.03*cos(8*u)) for u in np.linspace(.15,pi-.15,20)],.055,CASC2,o)
    return o

CAMS={}
def cam(H=8.6,cz=3.1,cx=0,alto=1.2,fstop=1.1,f=65): CAMS.update(H=H,cz=cz,cx=cx,alto=alto,fstop=fstop,f=f)
MIE=dict(animo=1,pena=.45,ojo=1.2,ceja=.16,iris=.75); TRI=dict(animo=1,pena=.5); GRI=dict(MIE,o=1)
AGA=dict(mIx=-.5,mIy=-.75,mIz=1.25,mDx=.5,mDy=-.75,mDz=1.25)     # agarrado a la semilla
CUE=dict(mIx=-.2,mIy=-.62,mIz=1.95,mDx=.2,mDy=-.62,mDz=1.95)     # manos a la garganta

# ---------- 0: garganta ----------
def a1():
    B_=os.environ.get('VISTA','A')=='B'; luces('#7A2430',.75,.22)
    if B_: rad=lambda y,a,t:2.5-.05*np.maximum(y,0)+.2*np.sin(2*pi*(y-4*t)/1.35)
    else: rad=lambda y,a,t:np.where(y<9,2.5+.17*np.maximum(y,0),4.03-.4*(y-9))+.2*np.sin(2*pi*(y+4*t)/1.35)
    pon=tunel(ROSA,-7,12.2,rad,lambda y,t:(.12*np.sin(.5*y+2*t),3.0+(-.02 if B_ else 0.042)*np.maximum(y,0)**2))
    if B_: ell((0,13,-.4),(3,.3,3),HUECO); punto((0,-3.5,5),260,(1,.8,.7))
    else:
        zb=3.0+.042*12.2**2; ell((0,14.5,zb),(4.5,.2,4.5),mat('cieloboca',rgb('#4FB4EE'),glow=.8)); punto((0,9,zb-1.2),900,(1,.9,.7),radio=.5); punto((0,-3.8,3.6),170,(1,.85,.75))
        for i,zz in ((1,1.75),(-1,-1.45)):      # dientes, vistos desde adentro
            for k in range(6): x=-1.45+.58*k; caja((x,12.0,zb+zz-i*.38*(x/1.6)**2),(.28,.25,.55),MARFIL,None,.16,.05)
        masa([((x*.45,11.6,zb-1.75+.12*(1-abs(x)/2)),(.45,.8,.3)) for x in (-2,-1,0,1,2)],M['tongue'],.06,3)
        uv=masa(chain((0,0,0),(0,0,-.7),.16,.13)+[((0,0,-.85),.22)],ROSA2,.03,3,None,(0,9.2,zb+1.75))
    sem=monta(.8); sem.scale=(1.6,1.45,1.45); br=brote((.62,.1,.15),sem,1.1); br.rotation_euler=(-.75,.3,0); h=q('crecer')-.1
    X=dict(y=0,z=.6,giro=pi if B_ else 0); CL=[K(0,X,GRI,ARR,s=1.06,lado=.1)]
    for k in range(1,5): CL.append(K(h*k/5,X,GRI,ARR if k%2 else HOMB,z=.6+.18*(-1)**k,s=1.07 if k%2 else .94,lado=.13*(-1)**k,cy=.1*(-1)**k))
    CL+=[K(h+.05,X,MIE,CACH,s=.9,x=-.15,cz=.4,mx=.08,mz=-.05,o=.3),K(h+.35,X,GRI,CACH,s=1.08,x=-.2,cz=.4,mx=.08,mz=-.04,z=.75),K(h+.8,X,GRI,CACH,s=.95,x=-.15,cz=.35,mx=.08,mz=-.04,cy=.08),K(DUR,X,GRI,ARR,s=1.04)]
    cam(7.6,3.1,0,.4 if B_ else -.3,None,26)
    def est(t,J):
        pon(t); tam(br,1.1*asoma(t,h)); oculta(br,t<h); golpe(t,h,.05)
        if not B_: uv.rotation_euler.y=.3*sin(9*t)
    return CL,est
# ---------- 1: esofago ----------
def b1():
    ciclo('#A83B48',brillo=.9); cam(8.4,3.4,0,.3,1.4); pared(2.6,ROSA2,5,6)
    me=fija(pieza([(Z,(1.35,1.1,.5)),((.2,.1,.1),(1.2,1.0,.45))],ROSA,.06,3)); mr=fija(pieza([((x*.7,0,.05*(x%2)),(.6,.35,.22)) for x in range(-5,6)],ROSA3,.07,3))
    P1=[(obj(Z,None,me),i,k) for i in (-1,1) for k in range(15)]; AR=[(obj(Z,None,mr),k) for k in range(8)]; monta(.82); ap,em=q('aprieta'),q('empuja')
    X=dict(y=.1,z=1.5); CL=[K(0,X,GRI,HOMB,z=2.0),K(ap-.3,X,MIE,HOMB,s=.97),K(ap,X,GRI,AGA,s=1.2,z=1.6),K(ap+.25,X,MIE,AGA,s=1.24,ojo=1.3),K(em-.05,X,MIE,AGA,s=1.1,z=1.9,ojo=.4),K(em+.15,X,GRI,ARR,s=1.16,z=1.0),K(em+.5,X,GRI,ARR,s=.95,z=1.5),K(em+.9,X,GRI,HOMB,s=1.07,z=1.2,lado=.1),K(DUR,X,GRI,ARR,z=.4,s=1.12)]
    def est(t,J):
        av=2.6*t+(5*(t-em) if t>em else 0); zw=5.2 if t<ap-.3 else 5.2-1.9*ease((t-ap+.3)/.4) if t<em else 3.3+.5*ease((t-em)/.3)
        for o,i,k in P1:
            z=(.85*k+av)%12.75-1.5; w=1.45*exp(-((z-zw)/1.0)**2)+.45*exp(-((z-zw-4.2)/.9)**2)+.4*exp(-((z-zw+4.4)/.9)**2)
            o.location=(i*(3.25-w),.2,z+J(.02))
        for o,k in AR: o.location=(0,2.3,(1.6*k+av*.8)%12.8-1.5)
        golpe(t,ap,.04); golpe(t,em,.1)
    return CL,est
# ---------- 2: estomago ----------
def lago():
    luces('#8E3A2E',.95,.3); pon=tunel(NARAN2,-8,16,lambda y,a,t:4.3-.09*np.maximum(y,0)+.28*np.sin(3*a+.9*y+.6*t)+.16*np.sin(2*pi*y/2.6),lambda y,t:(0*y,3.6+0*y),110)
    ell((0,17,3.5),(4,.3,4),HUECO); punto((0,-1,1.3),180,(.7,1,.3),radio=.6); punto((0,6,6),420,(1,.75,.5),radio=.6)
    OL=[(masa([((x*.75,0,.13*(x%2)),(.6,.6,.36)) for x in range(-7,8)],ACID if k%2 else ACID2,.08,3,None,(0,-3.6+k*1.15,.55)),k) for k in range(13)]
    BU=[(ell(Z,1,ACID),rnd(-2.3,2.3),rnd(-2.6,5),rnd(0,1),rnd(.1,.3)) for _ in range(34)]
    def est(t):
        pon(t)
        for o,k in OL: o.location.x=.4*sin(2.4*t+k*1.7); o.location.z=.55+.11*sin(4*t+k)
        for o,x,y,f,s in BU:
            if abs(x)<1.1 and y<.5: x=1.1+abs(x) if x>0 else x-1.1
            u=(t*1.1+f)%1; o.location=(x,y,.85+.75*u*u); tam(o,s*min(1,3*u)*(1.35 if u>.88 else 1)); o.hide_render=u>.95
    return est
def c1():
    fondo=lago(); cam(8.8,3.35,0,.9,None,34); monta(.82,.3); h=.36; GO=gotas(30,ACID)
    X=dict(y=-.3,z=.55); CL=[K(0,X,GRI,ARR,z=2.6,s=1.12),K(h,X,GRI,ARR,z=.35,s=.8),K(h+.25,X,MIE,HOMB,z=1.0,s=1.1),K(q('lago')+.25,X,MIE,HOMB,s=.96,cz=.35,mx=.07),K(q('acido'),X,MIE,CACH,s=1.05,cz=-.35,mx=-.07,o=.6,lado=.06),K(DUR,X,TRI,AGA,s=.97,mz=-.06,cx=.12)]
    def est(t,J):
        fondo(t); salpica(GO,t-h,(0,-.6,.8),1.1); golpe(t,h,.14)
    return CL,est
def c2():
    fondo=lago(); cam(6.6,2.75,0,1.7,None,40); sem=monta(.95,.55); BR=[ell(Z,.05,LC) for _ in range(8)]; ca,ag=q('cascara'),q('aguanta')
    TOC=dict(mIx=-.5,mIy=-1.0,mIz=.75,mDx=1.0,mDy=-.45,mDz=1.75)
    X=dict(y=-.4,z=.75); CL=[K(0,X,TRI,AGA,mz=-.08,cx=.15),K(ca-.1,X,HOMB,s=1.04,mz=-.07,cx=.14,ceja=.14),K(ca+.12,X,TOC,s=.96,mz=-.09,cx=.2),K(ca+.24,X,TOC,mIz=1.05,s=1.02,mz=-.09,cx=.18),K(ca+.36,X,TOC,s=.96,mz=-.09,cx=.2),K(ag+.1,X,ARR,s=1.1,z=.95,ceja=.16,ojo=1.12),K(DUR,X,ARR,s=.98,ceja=.12)]
    def est(t,J):
        fondo(t); bpy.context.view_layer.update(); c=sem.matrix_world@V((0,-.2,.35)); u=t-ca-.12
        for k,o in enumerate(BR): a=k*pi/4; o.hide_render=not 0<u<.6; o.location=c+V(((.5+1.3*u)*cos(a),-.3,(.35+1.1*u)*sin(a))); tam(o,.09*(1-u/.6) if u<.6 else .001)
    return CL,est
# ---------- 3: intestino ----------
def tripa():
    luces('#8A3B2B',.8,.25); cx_=lambda y,t:1.5*np.sin(.33*y+2.6*t)
    pon=tunel(NARAN,-6,26,lambda y,a,t:2.45+.32*np.abs(np.sin(pi*(y+4.2*t)/1.7))**.6-.02*np.maximum(y,0),lambda y,t:((cx_(y,t)-cx_(0,t))*np.minimum(1,np.maximum(y,0)/3)*1.25,3.0+.9*np.sin(.27*y+1.7*t)*np.minimum(1,np.maximum(y,0)/4)),190)
    punto((0,-3.6,3.8),190,(1,.85,.7)); [punto((0,y,3.2),e,(1,.6,.4),radio=.6) for y,e in ((5,260),(11,380))]; ell((0,27,3),(5,.3,5),HUECO); return pon
def trineo(X,t0,t1,n): return [K(t0+(t1-t0)*j/n,X,GRI if j%3 else MIE,(ARR,HOMB,CACH)[j%3],lado=.28*(-1)**j,cy=-.15*(-1)**j,x=.3*(-1)**j,s=1.06 if j%2 else .95) for j in range(n+1)]
def d1():
    pon=tripa(); cam(7.6,3.1,0,.2,None,28); monta(.84,.6)
    return trineo(dict(z=1.15),0,DUR,5),lambda t,J: pon(t)
def d2():
    pon=tripa(); cam(7.6,3.1,0,.2,None,28); monta(.76,.6); g=obj((-.95,-.8,4.35)); af=q('afuera'); masa([(Z,(.95,.17,.95))],ROJO,.04,2,g); masa([((0,-.12,0),(.8,.12,.8))],MARFIL,.035,2,g)
    for k in range(12): a=k*pi/6; ell((.63*sin(a),-.25,.63*cos(a)),(.05,.03,.05) if k%3 else (.08,.03,.08),NEGRO,g)
    for i in (-1,1): ell((i*.6,0,.9),(.27,.16,.24),M['gold'],g)
    MN=[]
    for l_,r_ in ((.55,.045),(.36,.06)): m=obj((0,-.27,0),g); masa(chain(Z,(0,0,l_),r_,r_*.8),NEGRO,.018,2,m); MN.append(m)
    ell((0,-.3,0),(.08,.05,.08),ROJO,g); l=punto((0,-3.4,3.4),0,(1,.97,.85),radio=.8); CL=trineo(dict(y=-.2,z=.85),0,DUR-.4,6)+[K(DUR,ARR,GRI,y=-.6,z=1.1,s=1.1)]
    for t_,d_ in CL: d_['x']+=.12
    def est(t,J):
        pon(t+5); MN[0].rotation_euler.y=14*t; MN[1].rotation_euler.y=14*t/12+1; tam(g,.76*asoma(t,-.3)*(1+.04*sin(18*t))); g.rotation_euler.y=.08*sin(20*t); l.energy=450*max(0,(t-af)/(DUR-af))**2
    return CL,est
