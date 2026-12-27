"""Escenas 2-11 en plastilina (12 poses/s). Reutiliza el personaje de plastilina.py.
blender -b --factory-startup -P plasti_escenas.py -- --escena 4
POSES="0,10" = solo esas poses de la escena. Salida: plasti/NNN.jpg con numeracion global."""
from pathlib import Path
_p=(Path(__file__).parent/'plastilina.py').read_text(encoding='utf-8')
exec(_p[:_p.index('# ---------- actuacion ----------')],globals())
CUT=[0]+[round(l['ini']*PPS) for l in lines[1:]]+[ceil(data['duracion']*PPS)]
C0,C1=CUT[N-1],CUT[N]; DUR=(C1-C0)/PPS; L=lines[N-1]
def q(w,fin=False): return next(p['fin' if fin else 'ini'] for p in L['palabras'] if clean(p['t'])==clean(w))-C0/PPS

# ---------- mas plastilina ----------
def clay(n,h,f=.5):
    m=M[n]=mat(n,rgb(h)); setm(m,Roughness=.55,Subsurface_Weight=.1,Subsurface_Scale=.06,Specular_IOR_Level=.4)
    bump(m,[('noise',3.5,1.1),('huella',9,.07),('noise',38,.12)],f,.06)
    for x in m.node_tree.nodes:
        if x.type=='TEX_NOISE': x.noise_dimensions='4D'; RUIDO.append(x)
        if x.type=='TEX_WAVE': ONDA.append(x)
    return m
ROJO,AZUL,VERDE,MORA,CELE,ACERO,NEGRO,MARFIL,HIELO,TRAJE=[clay(*a) for a in (('rojo','#E2403A'),('azul','#3E7BD6'),('verde','#5DB85A'),('mora','#8C5BD0'),
    ('cele','#46BFCB'),('acero','#93A5B8'),('negro','#2B2A3A'),('marfil','#F7F1E2'),('hielo','#BDEBFA'),('traje','#34405F'))]
COL=[M['shirt'],CELE,ROJO,AZUL,VERDE,MORA]
def fija(o):
    """Congela los modificadores: malla normal, barata y reutilizable."""
    bpy.context.view_layer.update(); d=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o,do_unlink=True); return d
def caja(p,s,m,g=None,red=.1,vox=None):
    b=bmesh.new(); bmesh.ops.create_cube(b,size=2); bmesh.ops.scale(b,vec=s,verts=b.verts)
    bmesh.ops.bevel(b,geom=b.edges[:],offset=min(red,min(s)*.8),segments=4,profile=.5,affect='EDGES')
    d=bpy.data.meshes.new('caja'); b.to_mesh(d); b.free(); d.materials.append(m); o=obj(Z,None,d)
    v=o.modifiers.new('R','REMESH'); v.mode='VOXEL'; v.voxel_size=vox or max(.02,min(.06,min(s)*.35)); v.use_smooth_shade=True
    v=o.modifiers.new('S','SMOOTH'); v.iterations=3
    v=o.modifiers.new('B','DISPLACE'); v.texture=bultos; v.strength=.05; v.mid_level=.5; v.texture_coords='LOCAL'
    return obj(p,g,fija(o),'caja')
def masa(parts,m,vox=.03,sm=4,g=None,p=Z):
    return obj(p,g,fija(pieza(parts,m,vox,sm)),'masa')
def tubo(a,b,r0,m,g=None): return masa(chain(a,b,r0,r0,max(4,int((V(b)-V(a)).length/r0*1.3))),m,max(.02,r0*.3),3,g)
def letra(t,p,w,m,g=None,tinta=None):
    o=label(t,p,w,m,g,follow=False); o.data.extrude=.07; o.data.bevel_depth=.018; o.data.bevel_resolution=3
    if tinta:
        s=obj((0,0,-.06),o,o.data.copy()); s.data.materials[0]=tinta; s.data.offset=.04
    return o
def ciclo(h,piso=None,brillo=1):
    b=bmesh.new(); pts=[(y,-.09) for y in (-16,-6,4)]+[(4+6*sin(a*pi/16),5.91-6*cos(a*pi/16)) for a in range(1,9)]+[(10,24)]
    vs=[[b.verts.new((x,y,z)) for y,z in pts] for x in (-22,22)]
    for a in range(len(pts)-1): b.faces.new((vs[0][a],vs[1][a],vs[1][a+1],vs[0][a+1])).smooth=True
    d=bpy.data.meshes.new('ciclo'); b.to_mesh(d); b.free(); P(papel)['Base Color'].default_value=(*rgb(h),1); d.materials.append(papel); obj(Z,None,d)
    cielo(h,h,tuple(.30*brillo for _ in range(3)))
    area((-6,-8,10),(0,0,2),2100*brillo,(1,.88,.72),2.2); area((7,-7,4),(0,0,2.5),480*brillo,(.75,.85,1),5,False); area((3,3.5,9),(0,0,4),500*brillo,(1,.85,.7),2)
def polvo(n=14): return [(ell(Z,.2,M['cloud']),k*2*pi/n+rnd(-.1,.1),rnd(.7,1.2)) for k in range(n)]
def puf(PV,u,c,r0=.5,k=1,frente=False):
    """Nubecitas que salen de c; u = segundos desde el golpe."""
    for o,a,v in PV:
        o.hide_render=not 0<=u<.5; e=u/.5; d=r0+1.1*k*v*ease(e)
        o.location=(c[0]+d*cos(a),c[1]+(0 if frente else d*sin(a)),c[2]+(d*sin(a) if frente else .1+.4*v*sin(pi*min(1,max(0,e))))); scale(o,max(.001,(.12+.24*v)*k*(1-e)))
def cae(t,h,alto=7):
    """Altura y aplastado de algo que cae y golpea en t=h, con un rebote."""
    u=t-h
    if u<-.25: return 30,1
    if u<-.02: return alto*(-u/.25)**1.3,1.18
    return (.12 if .16<u<.27 else 0),(.78 if u<.09 else 1.07 if u<.2 else 1)
def aplasta(o,e,k=1): o.scale=(k/sqrt(e),k/sqrt(e),k*e)
def asoma(t,h):
    u=(t-h)/.25; return 0 if u<=0 else .6 if u<.35 else 1.2 if u<.7 else .94 if u<1 else 1
def suelo_monedas(n,libre,y=(-9,-1.2)):
    while n>0:
        x,yy=rnd(-3.6,3.6),rnd(*y); n-=1
        if not libre(x,yy): moneda((x,yy,.05),rnd(.18,.28),(rnd(-.12,.12),rnd(-.12,.12),rnd(0,6)))

# ---------- actuacion: pose a pose, con anticipacion y rebote ----------
REP=dict(mIx=-.82,mIy=-.3,mIz=1.05,mDx=.82,mDy=-.3,mDz=1.05)
ARR=dict(mIx=-1.0,mIy=-.45,mIz=2.72,mDx=1.0,mDy=-.45,mDz=2.72)
CACH=dict(mIx=-.98,mIy=-.62,mIz=2.32,mDx=.98,mDy=-.62,mDz=2.32)
HOMB=dict(mIx=-1.3,mIy=-.5,mIz=1.75,mDx=1.3,mDy=-.5,mDz=1.75)
BASE=dict(x=0,y=0,z=0,giro=0,s=1,incl=0,lado=0,cx=-.06,cy=0,cz=0,ojo=1.02,mx=0,mz=.02,iris=1,ceja=.04,pena=.1,animo=0,o=0,ola=0,**REP)
def K(t,*ds,**k):
    d=dict(BASE)
    for x in ds: d.update(x)
    d.update(k); return t,d
def backio(u,c=1.5):
    c*=1.525
    return ((2*u)**2*((c+1)*2*u-c))/2 if u<.5 else ((2*u-2)**2*((c+1)*(2*u-2)+c)+2)/2
def actua(t,CL):
    for (a,p),(b,w) in zip(CL,CL[1:]):
        if t<b:
            tr=min(b-a,.42); u=max(0,(t-b+tr)/tr); e=backio(u); k={n:p[n]+(w[n]-p[n])*e for n in p}; k['s']*=1-.07*sin(2*pi*u); break
    else: k=dict(CL[-1][1])
    k['s']+=.014*sin(2*pi*1.05*t); k['cy']+=.03*sin(2.6*t); k['mIz']+=.05*sin(3.1*t); k['mDz']+=.05*sin(3.1*t+1)
    if k['ola']>.05: k['mDx']+=k['ola']*.26*sin(11*t)
    if abs((t+.6)%2.3-1.2)<.045: k['ojo']=.1
    k['ojo']=max(.1,k['ojo']); k['s']=max(.6,k['s']); k['iris']=max(.5,k['iris']); return k
w=wave.open(str(base/'narracion.wav')); SRW=w.getframerate(); voz=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); w.close()
def boca(t):
    t+=C0/PPS
    if t>L['fin']: return 0
    x=voz[max(0,int((t-.02)*SRW)):int((t+.07)*SRW)]; return float(np.clip((np.sqrt((x**2).mean())-500)/4500,0,1)) if len(x) else 0

SAC=[0]      # fuerza de la sacudida de camara en esta pose
def golpe(t,h,f=.14):
    if t>=h: SAC[0]=max(SAC[0],f*exp(-9*(t-h)))
TIERRA=[]
def mundo(p,rad):
    g=globo(p,rad); TIERRA.append(g); return g

# ---------- escenas: construyen y devuelven (claves, estado(t,J)) ----------
def e2():   # todo el mundo lanza su centavo
    global chico; ciclo('#63C3BC'); nubes(8.5)
    R_=1.95; g=mundo((0,0,1.55),R_); chico=Chico(.53)
    cuerpo={c:fija(pieza([((0,0,.3),(.36,.32,.42)),((0,0,.62),(.3,.27,.3))],c,.05,2)) for c in COL}
    cara=fija(pieza([((0,0,1.16),.4)],M['skin'],.05,1)); pelo=fija(pieza([((0,.06,1.32),(.42,.4,.32))],M['hair'],.05,1)); ojo_=M['pupil']
    GENTE=[]
    for j in range(54):
        z=1-2*(j+.5)/54; a=j*2.39996; v=V((sqrt(1-z*z)*cos(a),sqrt(1-z*z)*sin(a),z))
        if z>.86: continue
        h=obj(v*1.02,g); h.rotation_euler=v.to_track_quat('Z','Y').to_euler(); h.scale=(.125,)*3
        for d in (cuerpo[COL[j%6]],cara,pelo): obj(Z,h,d)
        br=obj((0,0,.6),h); tubo((.28,0,0),(.62,0,.55),.12,M['skin'],br)
        GENTE.append((h,v,j,moneda(Z,.13,Z)))
    tc=q('manda'); mill=q('millonario'); LL=[(moneda(Z,rnd(.15,.24),Z),rnd(-3.3,3.3),rnd(-1.5,2.5),rnd(0,9),rnd(5,7),rnd(0,6)) for _ in range(46)]
    CL=[K(0,ARR,z=3.6,s=1.0),K(.5,z=3.45,ola=1,mDx=.95,mDz=2.6),K(q('ocho'),HOMB,z=3.45,cy=.1),K(q('personas'),z=3.45,cz=-.35,mx=-.05,mz=-.05,cx=.1),
        K(q('Si'),z=3.45,cz=.35,mx=.05,mz=-.05,cx=.1),K(tc-.1,HOMB,z=3.45,s=.88,mz=-.05),K(tc+.25,ARR,z=3.75,s=1.1,ojo=1.15,ceja=.12,mz=.07),K(tc+.6,ARR,z=3.45,s=.94),
        K(tc+.95,ARR,z=3.75,s=1.08,mz=.07,cy=.1),K(mill-.12,z=3.45,s=.93,mDx=.55,mDy=-.8,mDz=2.0),
        K(mill+.2,z=3.45,s=1.04,mDx=.55,mDy=-.85,mDz=2.15,cy=.2,ceja=.14,ojo=1.12,cx=-.1),K(DUR,z=3.45,mDx=.55,mDy=-.85,mDz=2.15,cy=.24,ceja=.15,ojo=1.1)]
    def est(t,J):
        g.rotation_euler=(.2,0,1.25+.22*t); mw=g.rotation_euler.to_matrix()
        for h,v,j,c in GENTE:
            h.location=v*(1.02+.05*abs(sin(5*t+j*1.7))); u=(t-tc-.012*j)/.75; c.hide_render=not 0<=u<=1
            p0=V((0,0,1.55))+mw@(v*R_*1.2); c.location=p0.lerp(V((0,.6,5.9)),u)+V((sin(j)*1.2,-1.2,1.2))*sin(pi*min(1,max(0,u))); c.rotation_euler=(t*9+j,j,0)
        for c,x,y,z,v,r0 in LL:
            zz=6.5+z-v*(t-tc-.5); c.hide_render=t<tc+.5 or zz<-.2; c.location=(x,y,zz); c.rotation_euler=(r0+5*t,r0,0)
    return CL,est

def e3():   # en teoria si... pero pasarian cinco cosas
    global chico; ciclo('#B69BE2'); nubes(8.5); chico=Chico(.86); monton((0,0,-.35),3.1,1.35,230,.32)
    suelo_monedas(60,lambda x,y:abs(x)<2.6 and y>-2.4,(-8,-1.5)); z0=.98
    c5=q('cinco'); paso=(q('cosas',True)-c5)/5.6; T5=[c5+paso*k for k in range(5)]; FI=[]
    for k in range(5):
        x=(k-2)*1.04; g=obj((x-.05,-1.1,5.3-.1*(k-2)**2)); caja(Z,(.44,.14,.52),COL[k],g,.14); letra(str(k+1),(0,-.17,0),.34 if k==0 else .5,MARFIL,g); FI.append((g,g.location.copy()))
    pero=q('Pero'); LL=[(moneda(Z,rnd(.16,.26),Z),rnd(-3.3,3.3),rnd(-.5,2.5),rnd(0,9),rnd(5,7),rnd(0,6)) for _ in range(40)]
    CL=[K(0,ARR,z=z0+.3,s=1.06),K(.25,HOMB,z=z0,s=.86),K(.5,ARR,z=z0+.55,s=1.12,cy=.1),K(.78,HOMB,z=z0,s=.86),K(1.02,ARR,z=z0+.5,s=1.1,cy=-.1),K(1.28,ARR,z=z0,s=.93),
        K(pero-.05,z=z0,s=.96,cx=.05),K(pero+.22,CACH,z=z0,s=1.05,animo=1,pena=.4,ceja=.12,ojo=1.15),K(c5-.08,CACH,z=z0,s=.92,animo=1,pena=.42,cz=.4,mx=-.06,mz=.09,cx=-.2),
        K(DUR-.05,CACH,z=z0,s=1.0,animo=1,o=.6,pena=.45,cz=-.4,mx=.06,mz=.09,cx=-.2,ojo=1.15)]
    def est(t,J):
        for (g,p),h in zip(FI,T5): e=asoma(t,h); g.scale=(max(.001,e*(2-e) if e>1 else e),)*3 if e<1 else (e,e,2-e); g.location=p+V((0,0,J(.02))); g.rotation_euler.y=J(.03)
        for c,x,y,z,v,r0 in LL:
            zz=(z-v*t)%9-.5 if t<pero else z%9*(1-ease((t-pero)/.3))-.3; c.location=(x,y,zz); c.hide_render=t>pero+.3; c.rotation_euler=(r0+5*t,r0,0)
    return CL,est

def e4():   # el celular colapsa; leer todo lleva 250 anos
    global chico; ciclo('#86B4EA'); nubes(8.5); chico=Chico(.93); col=q('colapsaria'); son=q('Son'); ley=q('Leyendo'); tar=q('tardarias'); an=q('doscientos')
    g=obj((-1.45,.1,2.72)); caja(Z,(1.42,.2,2.62),NEGRO,g,.28,.06); caja((0,-.17,0),(1.24,.07,2.36),AZUL,g,.16,.05); masa([((x/10,0,0),.07) for x in range(-3,4)],NEGRO,.025,2,g,(0,-.25,2.1))
    plan={c:fija(caja(Z,(1.2,.1,.27),c,None,.12)) for c in (ROJO,M['shirt'],VERDE,MORA,CELE)}; TJ=[]
    for k in range(60):
        o=obj(Z,g,plan[(ROJO,M['shirt'],VERDE,MORA,CELE)[k%5]]); ell((-.93,-.12,0),(.12,.06,.12),M['num'],o); letra('+$0.01',(.17,-.13,0),1.6,MARFIL,o); TJ.append(o)
    def salida(k):   # cada vez mas rapido
        return .25+.32*k if k<4 else 1.2+.085*(k-4)
    hh=chico.boca.parent; B=[((i*.78,.1,.42),(.12,.14,.2)) for i in (-1,1)]
    for i in (-1,1): B+=chain((i*.8,.1,.4),(i*.5,-.06,.0),.14,.22)+chain((i*.5,-.06,0),(0,-.1,-.2),.22,.3)+chain((i*.04,-.22,.43),(i*.36,-.1,.30),.09,.06)
    B+=chain((0,-.1,-.2),(0,-.15,-1.15),.36,.1)+chain((-.22,-.08,-.15),(-.2,-.1,-.8),.24,.08)+chain((.22,-.08,-.15),(.2,-.1,-.85),.24,.08)
    barba=pieza(B,MARFIL,.03,3,hh,.06); barba.location=(0,-.58,-.60); barba.hide_render=True
    pelo=next(o for o in hh.children if o.type=='MESH' and o.data.materials and o.data.materials[0]==M['hair'] and o.name.startswith('pieza')); PV=polvo(16)
    X=dict(x=1.72,y=-.7); VE=dict(cz=-.55,mx=-.07)
    CL=[K(0,X,s=1,cx=-.05),K(q('tu'),X,VE,HOMB,s=.97,mz=.02),K(col-.1,X,VE,s=.86,o=.5),K(col+.18,X,CACH,VE,s=1.14,z=.35,o=1,ojo=1.25,iris=.7,ceja=.18,animo=1),K(col+.45,X,CACH,VE,s=.9,o=1,animo=1,ojo=1.15,pena=.4),
        K(son,X,CACH,VE,s=1,o=.5,animo=1,pena=.4,mz=.06),K(q('millones'),X,CACH,s=.95,cy=.18,animo=1,pena=.45),K(q('notificaciones'),X,CACH,VE,s=1.05,cy=-.15,animo=1,pena=.45,o=.6,ojo=1.15),
        K(ley-.05,X,s=.95,cx=.05),K(ley+.35,X,VE,s=1,cx=.0,mz=.09,mIx=-.95,mIy=-.8,mIz=2.1),K(q('una')+.1,X,VE,mIx=-.95,mIy=-.8,mIz=1.95,mz=.04),K(q('por')+.15,X,VE,mIx=-.95,mIy=-.8,mIz=1.8,mz=-.02),
        K(q('segundo')+.2,X,VE,mIx=-.95,mIy=-.8,mIz=1.65,mz=-.08,ojo=.7),K(tar+.1,X,s=.93,cx=.18,cy=.15,ojo=.45,animo=1,pena=.3,mz=-.07),K(an-.05,X,s=.84,cx=.12,ojo=.5,animo=1,o=.5),
        K(an+.2,X,s=1.06,cx=-.02,ojo=1.15,ceja=.15,mz=-.1,animo=1,pena=.4,HOMB_=0),K(q('cincuenta')+.15,X,s=.98,cx=.12,mz=-.11,ojo=1.05,mIx=-.35,mIy=-1.0,mIz=1.5,animo=1,pena=.45),
        K(q('anos')+.1,X,HOMB,s=.96,cx=.0,cy=.12,animo=1,pena=.55,ojo=.95),K(DUR,X,HOMB,s=.94,cx=.05,cy=.16,animo=1,pena=.6,ojo=.9)]
    for _,k in CL: k.pop('HOMB_',0)
    def est(t,J):
        vib=1 if t<col else 2.6; g.rotation_euler.y=J(.018)*vib+.03*sin(t); g.location.x=-1.45+J(.025)*vib; aplasta(g,1+J(.012)*vib)
        n=sum(1 for k in range(60) if t>=salida(k))
        for k,o in enumerate(TJ):
            e=t-salida(k); r_=n-1-k; o.hide_render=e<0 or r_>7
            if o.hide_render: [setattr(c,'hide_render',True) for c in o.children]; continue
            [setattr(c,'hide_render',False) for c in o.children]
            sub=1-min(1,(t-salida(n-1))/.08) if n else 0
            o.location=(.14*sin(k*2.1)+J(.015),-.34-.035*(7-r_),-1.95+.58*(r_-sub)); o.rotation_euler.y=.05*sin(k*3.3)+J(.012); s=asoma(t,salida(k)) if r_==0 else 1; o.scale=(s or .001,1,s or .001)
        viejo=t>=an+.06; barba.hide_render=not viejo; pelo.data.materials[0]=MARFIL if viejo else M['hair']
        u=ease((t-an)/.75); barba.scale=(.55+.45*u,1,.3+.7*u+.05*sin(5*t)*u); puf(PV,t-an,(1.72,-1.9,2.9),.7,1.1,True); golpe(t,col,.1)
    return CL,est

def e5():   # la boveda se congela
    global chico; ciclo('#7DBFE3'); nubes(8.5); chico=Chico(.93); co=q('congelaria'); tan=q('Tantos'); lav=q('lavado')
    g=obj((-1.05,.6,2.3)); caja((0,.35,0),(2.02,.5,2.22),TRAJE,g,.3,.08)
    def cil(r0,h,m,p,par):
        b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=64,radius1=r0,radius2=r0,depth=h,matrix=Matrix.Rotation(pi/2,4,'X')); d=bpy.data.meshes.new('cil'); b.to_mesh(d); b.free(); d.materials.append(m); o=obj(Z,None,d)
        v=o.modifiers.new('R','REMESH'); v.mode='VOXEL'; v.voxel_size=.05; v.use_smooth_shade=True; v=o.modifiers.new('S','SMOOTH'); v.iterations=5; v=o.modifiers.new('B','DISPLACE'); v.texture=bultos; v.strength=.06; v.mid_level=.5
        return obj(p,par,fija(o))
    puerta=obj((0,-.25,0),g); cil(1.72,.36,ACERO,Z,puerta); cil(1.2,.3,CELE,(0,-.16,0),puerta)
    for k in range(10): ell((1.46*cos(k*pi/5),-.2,1.46*sin(k*pi/5)),.11,TRAJE,puerta)
    tim=obj((0,-.4,0),puerta)
    for k in range(3): tubo((-.92*cos(k*pi/3),0,-.92*sin(k*pi/3)),(.92*cos(k*pi/3),0,.92*sin(k*pi/3)),.075,TRAJE,tim)
    for k in range(6): ell((.95*cos(k*pi/3),0,.95*sin(k*pi/3)),.15,ROJO,tim)
    ell(Z,(.3,.16,.3),M['gold'],tim)
    PI=[]
    for k in range(13):
        x=-1.9+k*.317; l=rnd(.5,1.15); o=masa(chain((0,0,.05),(0,-.04,-l),.2,.02,9),HIELO,.03,2,g,(x,-.28-.06*(k%2),2.2)); PI.append((o,k))
    capa=masa([((-1.9+.36*k,0,.06*(k%2)),(.32,.6,.2)) for k in range(11)],HIELO,.05,4,g,(0,.1,2.22))
    cinta=obj((0,-1.0,-.35),g); caja(Z,(1.98,.12,.42),ROJO,cinta,.12); letra('CONGELADA',(0,-.15,0),3.4,MARFIL,cinta); PV=polvo(16)
    BU=[(ell(Z,1,HIELO),rnd(-3.2,3.2),rnd(-2.6,-.8),rnd(0,1.2),rnd(1.8,3),rnd(.09,.24)) for _ in range(34)]; MO=[(moneda(Z,rnd(.17,.25),Z),rnd(-2.6,2.4),rnd(-1.6,-.6),rnd(0,.95),rnd(0,6)) for _ in range(26)]
    X=dict(x=1.85,y=-.8); VE=dict(cz=-.5,mx=-.06); FR=dict(mIx=-.42,mIy=-.75,mIz=1.55,mDx=.42,mDy=-.75,mDz=1.75)
    CL=[K(0,X,s=1),K(.3,X,VE,s=1,mIx=-1.1,mIy=-.5,mIz=2.1),K(q('banco')+.1,X,VE,s=1.03,mIx=-1.1,mIy=-.5,mIz=2.2),K(co-.12,X,VE,s=.9,o=.4,ojo=1.1),K(co+.16,X,ARR,VE,z=.4,s=1.15,o=1,ojo=1.25,iris=.65,ceja=.18,animo=1),
        K(co+.42,X,FR,VE,s=.88,animo=1,pena=.4),K(tan,X,FR,s=.94,animo=1,pena=.5,cx=.05),K(q('golpe'),X,HOMB,s=1,animo=1,pena=.4,mz=.09,cx=-.15,ojo=1.1),K(lav,X,FR,s=.95,cz=.3,mx=.07,animo=1,pena=.4),
        K(lav+.45,X,HOMB,s=1.02,cz=-.3,mx=-.07,mz=.05,animo=1,pena=.5,ojo=1.12),K(DUR,X,HOMB,s=.95,cy=.14,animo=1,pena=.58,ojo=.92)]
    def est(t,J):
        hz=max(0,t-co); tim.rotation_euler.y=1.9*ease(t/(co-.1))+(J(.02) if hz>0 else 0)
        for o,k in PI: s=asoma(t,co+.015*k); o.scale=(max(.001,s),max(.001,s),max(.001,s*1.1))
        capa.scale=(1,1,max(.001,asoma(t,co-.05))); capa.hide_render=t<co
        for o,k in PI: o.hide_render=t<co+.015*k+.01
        h=q('la'); z,e=cae(t,h,6); cinta.location.z=-.35+z; aplasta(cinta,e); golpe(t,h); golpe(t,co,.07)
        puf(PV,t-h,(-1.05,-1.2,1.95),1.2,1,True)
        if hz>0 and t<tan+.2: chico.tiembla=J(.035)
        else: chico.tiembla=0
        for c,x,y,f,r0 in MO: zz=6.8-9*(t-tan-f); c.hide_render=t<tan+f; c.location=(x,y,max(.06+.1*f,zz)); c.rotation_euler=(r0+6*t,r0,0) if zz>.15 else (J(.03),0,r0)
        for o,x,y,f,v,s in BU: zz=-.3+v*(t-lav-f*.6); o.hide_render=zz<0 or zz>6; o.location=(x+.15*sin(4*t+f*9),y,zz); scale(o,s*(1+J(.06)))
    return CL,est

def e6():   # la comision catapulta al centavo
    global chico; ciclo('#F0A763'); nubes(8.5); chico=Chico(.97); H_=q('comisiones')+.12; cen=q('centavo')
    eje=masa(chain((-.5,0,.12),(0,0,.86),.2,.14)+chain((.5,0,.12),(0,0,.86),.2,.14)+chain((-.5,0,.12),(.5,0,.12),.2,.2),MORA,.04,4,None,(0,-1.5,0))
    tabla=obj((0,-1.5,1.06)); caja(Z,(2.55,.42,.1),CELE,tabla,.09)
    peso=obj((1.72,0,.1),tabla); masa([((0,0,.62),(.92,.5,.5)),((0,0,.36),(.98,.54,.36)),((-.5,0,.5),(.46,.5,.48)),((.5,0,.5),(.46,.5,.48))],ROJO,.05,4,peso)
    path([(.3*cos(a*pi/12),0,1.08+.3*sin(a*pi/12)) for a in range(13)],.09,NEGRO,peso); letra('COMISIÓN',(0,-.53,.52),1.5,MARFIL,peso)
    cent=obj(Z); mm=moneda(Z,.5,Z); mm.parent=cent; mm.location=Z; mm.scale=(.5,.5,.75); PV=polvo(14)
    ID=[(moneda(Z,.2,Z),rnd(0,1)) for _ in range(0)]
    X=dict(x=-.1,y=.5); IZ=dict(cz=-.35,mx=-.07)
    t2=cen+.25; am=.30
    CL=[K(0,X,s=1),K(.4,X,IZ,HOMB,s=1.02,cx=.08,mz=-.06),K(H_-.2,X,s=.92,cz=.3,mx=.07,mz=.1,cx=-.2,o=.5),K(H_+.14,X,ARR,z=.35,s=1.14,o=1,ojo=1.25,iris=.65,ceja=.18,mz=.1,cx=-.2,cz=-.2,animo=1),
        K(H_+.5,X,ARR,s=.92,o=1,ojo=1.15,mz=.11,cx=-.25,cz=-.15,animo=1),K(q('bancos'),X,HOMB,s=1,cz=.4,mx=.07,mz=-.05,animo=1,pena=.35),K(q('cuesta'),X,HOMB,s=.97,cz=.45,mx=.08,mz=-.06,pena=.4,animo=1,ceja=.1),
        K(q('mas')+.1,X,mDx=.75,mDy=-.95,mDz=1.7,cz=.3,mx=.06,pena=.3,animo=1),K(t2-.1,X,IZ,s=.95,mz=.09,cx=-.1,o=.5),K(t2+.2,X,IZ,CACH,s=1.06,mz=-.05,cx=.1,ojo=1.15,animo=1,pena=.45,o=.4),
        K(q('casi'),X,s=.96,animo=1,pena=.3),K(q('nadie')+.1,X,s=1,cy=.0,cz=-.4,animo=1,pena=.4),K(q('lo')+.12,X,HOMB,s=1,cz=.4,animo=1,pena=.4),K(q('haria')+.15,X,HOMB,s=1.05,cy=.2,ceja=.14,animo=1,pena=.5),K(DUR,X,HOMB,s=.96,cy=.22,ceja=.1,animo=1,pena=.5)]
    def est(t,J):
        u=t-H_; an=-am*.9 if u<0 else am*(1 if u>.17 else .55 if u<.06 else 1.12); an+=-.05*sin(2*pi*min(1,max(0,(t-t2)/.3))) ; tabla.rotation_euler.y=an+J(.006)
        z,e=cae(t,H_,7); peso.location.z=.1+z; aplasta(peso,e); golpe(t,H_,.16); puf(PV,t-H_,(1.7,-1.6,.25),.9,1)
        px,pz=-2.0*cos(an),1.06+2.0*sin(an)+.17
        if u<0: cent.location=(px,-1.5,pz); cent.rotation_euler=(0,an,0)
        elif t<t2: f=u/.5; cent.location=(-1.9+.35*f,-1.5,pz+7.5*f) if f<1.2 else (-2,-1.5,pz+max(0,9*(t2-t)/.3)); cent.rotation_euler=(9*u,.4,0)
        else: w_=t-t2; cent.location=(px,-1.5,pz+abs(.8*sin(pi*min(1,w_/.36)) if w_<.36 else .28*sin(pi*min(1,(w_-.36)/.22)))); cent.rotation_euler=(0,an+.5*exp(-6*w_)*sin(18*w_),0)
        est_=1.3 if .0<=u<.4 or t2-.3<t<t2 else .75 if 0<=t-t2<.09 else 1; aplasta(cent,est_)
    return CL,est

def e7():   # mil millones sin banco: se apagan las luces
    global chico; setm(M['sea'],rgb('#2C3F86')); setm(M['land'],rgb('#3F6E77')); ciclo('#34346F',brillo=.52); chico=Chico(.93)
    area((3.2,-7,6),(1.5,-.5,2),260,(1,.82,.6),1.5)
    cen=V((-1.05,.5,2.75)); g=mundo(cen,1.75); ap=q('ni'); ll=q('llegaria')
    masa(chain((-.75,0,.14),(.75,0,.14),.3,.3)+chain((0,0,.1),(0,0,.95),.2,.16),M['wood'],.05,4,None,(cen.x,cen.y,0)); path([(cen.x+2.0*cos(a),cen.y,cen.z+2.0*sin(a)) for a in [pi*(1.5-k/24) for k in range(25)]],.085,M['wood'])
    from mathutils.geometry import tessellate_polygon
    luz=mat('luz',(1,.66,.16),glow=1.5); LU=[]
    for j,la in enumerate(lands):
        pts=[V((*v,0)) for v in la]; tr=tessellate_polygon([pts])
        for a,b,c in tr:
            for _ in range(7 if j<5 else 2):
                u1,u2=sorted((random.random(),random.random())); p=pts[a]*u1+pts[b]*(u2-u1)+pts[c]*(1-u2); lo,lt=radians(p.x),radians(p.y)
                o=ell(V((cos(lt)*sin(lo),-cos(lt)*cos(lo),sin(lt)))*1.05,rnd(.013,.024),luz,g); LU.append((o,ap+rnd(0,1.1) if random.random()<.9 else 99))
    EST=[ell((rnd(-7,7),9.2,rnd(1.5,15)),rnd(.02,.06),luz) for _ in range(70)]; MO=[(moneda(Z,.22,Z),k) for k in range(8)]
    X=dict(x=1.8,y=-.8); VE=dict(cz=-.55,mx=-.07)
    CL=[K(0,X,s=1),K(.45,X,VE,s=1.02,mIx=-1.1,mIy=-.5,mIz=2.1,mz=.03),K(q('mil'),X,VE,HOMB,s=1,ojo=1.12),K(q('adultos'),X,s=.97,cx=.04),K(ap-.1,X,VE,s=.95,o=.4),K(ap+.35,X,VE,CACH,s=1.05,o=1,ojo=1.2,iris=.75,ceja=.16,animo=1,pena=.4),
        K(q('cuenta'),X,VE,CACH,s=.95,animo=1,pena=.5),K(q('Nunca'),X,s=.97,animo=1,pena=.5,cy=.12,cx=.05),K(ll,X,HOMB,VE,s=1,animo=1,pena=.5),K(q('todo')+.1,X,s=.93,cx=.22,cy=.12,animo=1,pena=.6,ojo=.75,mz=-.07),K(DUR,X,s=.92,cx=.24,cy=.14,animo=1,pena=.6,ojo=.7,mz=-.07)]
    def est(t,J):
        g.rotation_euler=(.2,0,1.05+.2*t); n=0
        for o,h in LU: o.hide_render=t>=h
        for o in EST: scale(o,(.04+J(.02)))
        for c,k in MO:   # centavos que rebotan en el mundo apagado
            u=((t-ap-.25*k)/1.5); c.hide_render=not 0<=u<1; a=-2.4+.55*(k%5); p=V((cen.x+a*.9,-1.4,cen.z+.9+.2*(k%3)))
            c.location=V((a*1.5,-3,7.5)).lerp(p,u/.45) if u<.45 else p+V((a*.25*(u-.45),-.6*(u-.45),2.2*(u-.45)-12*(u-.45)**2)); c.rotation_euler=(8*t+k,k,0); c.scale=(.26,.26,.2) if abs(u-.45)<.04 else (.22,.22,.34)
    return CL,est

def e8():   # los impuestos se llevan una buena parte
    global chico; ciclo('#E594B4'); nubes(8.5); chico=Chico(.97); per=q('perderias'); re_=q('regalo')
    caja((0,.1,.36),(3.2,1.7,.36),M['wood'],None,.16,.08); z0=.72
    ch=obj((-.2,-.5,z0)); pre=set(bpy.data.objects); monton((0,0,0),.75,.62,50,.26)
    for o in [o for o in bpy.data.objects if o not in pre]: o.parent=ch
    gr=obj((1.15,-.4,z0)); pre=set(bpy.data.objects); monton((0,0,0),1.35,2.15,170,.29)
    for o in [o for o in bpy.data.objects if o not in pre]: o.parent=gr
    mo=obj((1.1,-1.35,z0+1.55)); masa([((0,0,.06),(.2,.16,.2))],ROJO,.03,3,mo)
    for i in (-1,1): masa(chain((i*.1,0,.08),(i*.62,0,.34),.13,.24)+chain((i*.62,0,.34),(i*.55,0,-.05),.24,.13)+chain((i*.1,0,0),(i*.4,-.05,-.75),.1,.13),ROJO,.03,4,mo)
    mano=obj((7,0,5)); A=[((0,0,0),(.82,.62,.42)),((.35,0,.12),(.6,.55,.42))]
    for k in range(4): y=-.5+.33*k; A+=chain((-.55,y,0),(-1.05,y*1.1,-.18),.19,.175)+chain((-1.05,y*1.1,-.18),(-1.12,y*1.15,-.72),.175,.14)
    A+=chain((.1,-.55,-.05),(-.35,-.95,-.5),.2,.16); masa(A,M['skin'],.04,5,mano)
    masa(chain((.95,0,.28),(1.3,0,.42),.5,.5),MARFIL,.05,3,mano); masa(chain((1.45,0,.48),(5.5,0,2.2),.58,.75,22),TRAJE,.08,4,mano); PV=polvo(14)
    X=dict(x=-1.6,y=-.3,z=z0); AB=dict(mIx=.2,mIy=-1.05,mIz=1.7,mDx=.95,mDy=-.65,mDz=1.5)
    CL=[K(0,X,s=1),K(.35,X,AB,giro=.5,s=1.02,mx=.06),K(q('impuestos')-.1,X,s=.94,cx=-.1,mz=.08,cz=.3,mx=.06,o=.4),K(q('impuestos')+.2,X,CACH,s=1.06,cz=.3,mx=.06,mz=.08,ojo=1.18,ceja=.15,animo=1,pena=.4,o=.6),
        K(q('muchos'),X,s=.97,animo=1,pena=.3),K(re_,X,ARR,s=1.05,z=z0+.25,cz=.3,mx=.06,ceja=.12),K(q('paga'),X,HOMB,s=.95,cx=.04,animo=1,pena=.35),K(per-.2,X,AB,giro=.6,s=.92,mz=.1,cx=-.2,o=1,ojo=1.2,animo=1,iris=.7),
        K(per+.2,X,AB,giro=.65,s=1.06,o=1,ojo=1.22,iris=.7,animo=1,pena=.4,mz=.04),K(per+.55,X,AB,giro=.65,x=-1.2,s=1.08,incl=.22,mIz=1.95,mDz=1.8,o=1,animo=1,pena=.5),K(per+.95,X,giro=.5,s=.88,animo=1,pena=.5,mx=.05),
        K(DUR-.05,X,HOMB,giro=.1,s=.95,cy=.15,cx=.06,animo=1,pena=.62,ojo=.9)]
    def est(t,J):
        a=per+.02; v=t-a; fuera=0 if v<.3 else 9*((v-.3)/.6)**1.7; antes=.25*sin(pi*min(1,max(0,(v-.12)/.18)))
        gr.location.x=1.15-antes+fuera; aplasta(gr,.82 if 0<=v<.1 else 1.04 if 0<=v<.2 else 1); gr.rotation_euler.y=-.08 if .3<v else 0; aplasta(ch,1.08 if 0<=v<.1 else 1)
        mano.location=(1.45-antes+fuera+(0 if v>-.25 else 2.2*min(1,(-v-.25)/.35)+(6 if v<-.6 else 0)),-.5,z0+2.25+(0 if v>=0 else min(1,-v/.2)*1.5)-(.12 if 0<=v<.1 else 0)); mano.rotation_euler=(J(.015),-.12 if v<0 else .05,0)
        mo.location=(1.1-antes+fuera,-1.35,z0+1.55+J(.01)); e=asoma(t,re_); mo.scale=(max(.001,e),)*3; golpe(t,a,.16); puf(PV,v,(1.2,-1.2,z0),.9,1)
    return CL,est

def e9():   # mas que dos torres Eiffel, en 800 camiones
    global chico; ciclo('#93CBEE'); nubes(8.8); chico=Chico(.62); pes=q('Pesan'); cam_t=q('necesitarias'); ton=q('toneladas')
    masa([((x*1.5,y,-.22),(1.5,1.5,.28)) for x in range(-4,5) for y in (0,1.6,3)],VERDE,.12,5); caja((0,-2.65,-.02),(9,.95,.07),ACERO,None,.06,.12)
    for k in range(9): caja((-4.4+k*1.1,-2.65,.06),(.28,.07,.02),MARFIL,None,.02)
    F=clay('fierro','#8A6A55'); T_=[]
    for i in (-1,1):
        for k in (-1,1):
            an=[(i*(.06+.86*max(0,1-h/4.6)**2.6),k*(.06+.86*max(0,1-h/4.6)**2.6),h) for h in [j*.23 for j in range(21)]]
            for a,b in zip(an,an[1:]): T_+=chain(a,b,.12-.011*a[2],.12-.011*b[2],2)
        T_+=[((.62*cos(a*pi/16),i*.62,.28+.62*sin(a*pi/16)),.06) for a in range(17)]+[((i*.62,.62*cos(a*pi/16),.28+.62*sin(a*pi/16)),.06) for a in range(17)]
        for h,n in ((1.6,3),(2.3,2)):
            rr=.06+.86*max(0,1-h/4.6)**2.6; T_+=chain((-rr,i*rr,h),(rr,i*rr,h+.35),.045,.045)+chain((i*rr,-rr,h),(i*rr,rr,h+.35),.045,.045)
    T_+=chain((0,0,4.5),(0,0,5.0),.06,.03); eif=fija(pieza(T_,F,.034,2))
    TO=[]
    for x in (-2.35,-.62):
        g=obj((x,1.3,0)); obj(Z,g,eif)
        for h,s in ((1.0,.66),(2.25,.36),(4.2,.15)): caja((0,0,h),(s,s,.07),F,g,.05)
        TO.append(g)
    mn=obj((1.6,.9,0)); pre=set(bpy.data.objects); monton((0,0,0),1.55,5.2,300,.3)
    for o in [o for o in bpy.data.objects if o not in pre]: o.parent=mn
    for k in range(7): masa([((0,0,.62),(.34,.3,.34)),((.16,0,.78),(.26,.24,.26)),((-.18,0,.76),(.25,.24,.24))]+chain((0,0,0),(0,0,.4),.09,.08),VERDE,.05,3,None,(-3.6+k*1.25,4.2,0)).scale=(1.5,)*3
    LLU=[(moneda(Z,rnd(.15,.22),Z),rnd(-1.1,1.1),rnd(-.6,.6),rnd(0,1),rnd(0,6)) for _ in range(24)]
    cab={c:fija(caja(Z,(.3,.3,.34),c,None,.12)) for c in COL}; rem=fija(caja(Z,(.62,.34,.2),NEGRO,None,.08)); rue=fija(pieza([((0,0,0),(.17,.09,.17))],NEGRO,.03,1)); CAM_=[]
    for k in range(7):
        g=obj((20,-2.6,.05)); obj((.72,0,.52),g,cab[COL[k%6]]); obj((-.25,0,.46),g,rem); ell((.86,-.2,.62),(.14,.14,.13),HIELO,g); ell((1.0,-.14,.38),.05,M['num'],g)
        for x in (-.6,.68): obj((x,-.32,.17),g,rue); ell((x,-.4,.17),(.06,.03,.06),ACERO,g)
        for m_ in range(16): o=moneda(Z,.2,Z); o.parent=g; o.location=(-.68+.21*(m_%5),-.12+.2*(m_%2),.72+.1*(m_//5)); o.scale=(.2,.2,.28); o.rotation_euler=(rnd(-.4,.4),rnd(-.4,.4),0)
        g.scale=(1.1,)*3; CAM_.append(g)
    X=dict(x=-1.5,y=-.75); DE=dict(cz=.45,mx=.07)
    CL=[K(0,X,s=1),K(.4,X,HOMB,s=1.03,ola=0),K(q('monedas'),X,DE,s=.96,mz=.09,cx=-.2,o=.5),K(q('veinte'),X,DE,HOMB,s=1,mz=.1,cx=-.2,ojo=1.12),K(ton+.1,X,DE,ARR,z=.3,s=1.1,o=1,ojo=1.2,iris=.75,mz=.1,cx=-.2,ceja=.16),K(ton+.45,X,DE,ARR,s=.93,o=.6,mz=.1,cx=-.2),
        K(pes+.05,X,HOMB,s=1),K(q('dos')+.1,X,mDx=.6,mDy=-.85,mDz=2.3,s=1.02,ceja=.12),K(q('Eiffel')+.15,X,mIx=-.6,mIy=.1,mIz=2.8,s=1.04,cz=-.35,mx=-.05,mz=.09,cx=-.15),K(cam_t,X,s=.95,cx=.08,mz=-.05),
        K(q('ochocientos'),X,ARR,s=1.08,z=.25,ojo=1.15,o=.8,mz=-.05,cx=.1),K(q('camiones'),X,HOMB,s=.95,cz=.4,mx=.07,mz=-.06,cx=.1),K(q('para')+.1,X,s=1,ola=1,mDx=.95,mDz=2.55,mDy=-.4,cz=.2),K(DUR,X,s=1,ola=1,mDx=.95,mDz=2.55,mDy=-.4,cz=-.1)]
    def est(t,J):
        m0=q('monedas'); f=.12+.45*ease((t-m0)/(ton+.4-m0))+.43*ease((t-pes)/(q('Eiffel')+.3-pes)); mn.scale=(.62+.38*min(1,f*1.3),.62+.38*min(1,f*1.3),f*(1+J(.006)))
        cr=(m0<t<ton+.4) or (pes<t<q('Eiffel')+.3)
        for c,x,y,p,r0 in LLU: zz=8.2-((t*1.15+p)%1)*9; c.hide_render=not cr or zz<5.2*f; c.location=(1.6+x*.7,.4+y,zz); c.rotation_euler=(r0+6*t,r0,0)
        for k,g in enumerate(TO): s=1-.05*max(0,1-abs(t-q('Eiffel')-.1-.1*k)/.12); aplasta(g,s)
        for k,g in enumerate(CAM_): g.location=(-4.8+2.75*(t-cam_t+.25)-2.35*k,-2.6,.05+.05*abs(sin(13*t+k))+J(.01)); g.rotation_euler.y=J(.02)
    return CL,est

def e10():   # los mas ricos: una torre que no cabe en pantalla
    global chico; ciclo('#A193E6'); nubes(8.8); chico=Chico(.97); mi=q('miles')
    masa([((x*.9,-.1,-.12),(.9,1.5,.28)) for x in range(-3,4)],CELE,.07,5); za=.14
    def torre(x,y,a,n,ti):
        L_=[]; h=.23*a*1.65
        for k in range(n): o=moneda(Z,a,Z); o.scale=(a*rnd(.97,1.03),a*rnd(.97,1.03),a*1.65); o.rotation_euler=(0,0,rnd(0,6)); L_.append((o,V((x+rnd(-.06,.06),y+rnd(-.05,.05),za+h*(k+.5))),ti(k)))
        return L_
    och=q('ochenta'); A=torre(.12,-.35,.62,9,lambda k:och-.1+.1*k); B=torre(1.95,.45,1.0,26,lambda k:mi-.1+.052*k if k>2 else q('ricos')+.1*k); PV=polvo(14)
    X=dict(x=-1.75,y=-.5,z=.1); DE=dict(cz=.42,mx=.06)
    CL=[K(0,X,s=1),K(.35,X,s=1.02,mDx=.5,mDy=-.85,mDz=2.25,ceja=.12,cy=.12),K(q('aun'),X,HOMB,s=.96),K(och+.15,X,DE,s=1.04,mDx=1.1,mDy=-.5,mDz=1.9,mz=-.02),K(q('millones')+.15,X,s=1.08,cx=-.18,ceja=.1,mIx=-.62,mIy=-.35,mIz=1.25,mDx=.62,mDy=-.35,mDz=1.25,ojo=.85),
        K(q('ricos'),X,DE,s=1,mz=.03,mIx=-.62,mIz=1.25,mDx=.62,mDz=1.25),K(mi-.1,X,DE,s=.88,o=.5,mz=.08),K(mi+.2,X,DE,ARR,z=.5,s=1.15,o=1,ojo=1.25,iris=.65,ceja=.18,mz=.11,cx=-.25,animo=1),K(q('veces')+.1,X,DE,HOMB,s=.92,o=1,ojo=1.2,iris=.7,mz=.12,cx=-.38,animo=1,incl=-.12),
        K(q('que')+.1,X,DE,HOMB,s=1,o=.8,ojo=1.15,mz=.11,cx=-.34,animo=1),K(q('tu')+.1,X,s=.9,cx=.14,cy=.14,animo=1,pena=.6,ojo=.95),K(DUR,X,s=.88,cx=.18,cy=.16,animo=1,pena=.62,ojo=.9)]
    def est(t,J):
        for o,p,h in A+B: u=t-h; o.hide_render=u<-.2; o.location=p+V((J(.012),J(.012),9*max(0,-u)/.25+(.1 if .06<u<.14 else 0)))
        if t>mi: SAC[0]=max(SAC[0],.05 if t<mi+1.3 else 0)
        puf(PV,t-mi,(1.95,-.4,.2),1,1)
    return CL,est

def e11():   # primer plano: y tu?
    global chico; ciclo('#F5BE5E'); chico=Chico(1.26); tu=q('tu'); es=q('Escribelo')
    g=obj((1.5,-1.0,5.35)); masa([((x*.3,0,0),(.42,.2,.46)) for x in range(-2,3)]+chain((-.45,0,-.3),(-.85,-.02,-.85),.2,.04),MARFIL,.035,5,g); PU=[ell(((k-1)*.42,-.22,0),.13,ROJO,g) for k in range(3)]
    LL=[(moneda(Z,rnd(.25,.6),Z),rnd(-5,5),rnd(2.5,6),rnd(0,11),rnd(0,6)) for _ in range(46)]; X=dict(x=-.55,y=-.4)
    AP=dict(mDx=.62,mDy=-1.02,mDz=1.95)
    CL=[K(0,X,AP,s=1.08,ojo=1.15,ceja=.14,cx=-.02),K(.3,X,AP,s=.95,ojo=1.05,ceja=.1),K(q('harias')+.05,X,HOMB,s=1.04,cy=.18,ceja=.15,ojo=1.12),K(q('ochenta'),X,ARR,s=1.06,cy=-.08,ojo=1.12,ceja=.12),K(q('millones')+.1,X,HOMB,s=.95,cy=.14,ceja=.12),
        K(es-.1,X,s=.94,cx=.06),K(es+.22,X,s=1.05,mIx=-.6,mIz=1.2,mDx=.95,mDy=-.6,mDz=2.5,cz=.25,mx=.05,mz=.07),K(q('comentarios')+.1,X,s=.97,mDx=.75,mDy=-1.0,mDz=1.2,cx=.12,mz=-.06),K(DUR,X,s=1.03,mDx=.75,mDy=-1.0,mDz=1.05,cx=.06,ceja=.12)]
    def est(t,J):
        e=.8*asoma(t,es+.12); g.scale=(max(.001,e),)*3; g.rotation_euler.y=J(.03)
        for k,o in enumerate(PU): o.location.z=.16*max(0,sin(7*t-k*.9))
        for c,x,y,z,r0 in LL: c.location=(x,y,(z-1.5*t)%11-1.5); c.rotation_euler=(r0+1.8*t,r0,0)
    return CL,est

CL,est=globals()[f'e{N}']()
CL.sort(key=lambda c:c[0]); CL=[c for k,c in enumerate(CL) if k==len(CL)-1 or CL[k+1][0]-c[0]>.1]   # si dos poses chocan, gana la ultima
if N in (4,5,6,7,8,9,10,11): suelo_monedas(50,lambda x,y:False,(-9.5,-4.2 if N==9 else -3.0))
bpy.context.view_layer.update()
SUELO=[(o,o.rotation_euler.copy()) for o in bpy.data.objects if o.name.startswith('centavo')]
NUBES=[(o,o.location.copy()) for o in bpy.data.objects if o.name.startswith('nube')]
camara(H=12.5,cz=2.3,alto=2.6,fstop=.7 if N!=11 else .5); cm=sc.camera; CAM=cm.location.copy(); ROT=cm.rotation_euler.copy()
calidad(); ev.taa_render_samples=48
def estado(i):
    t=i/PPS; j=random.Random((C0+i)*977+5); J=lambda a:j.uniform(-a,a); SAC[0]=0
    for x in RUIDO: x.inputs['W'].default_value=J(.05)
    for x in ONDA: x.inputs['Phase Offset'].default_value=J(.35)
    mueve.location=(J(.025),J(.025),J(.025))
    for o,rot in SUELO: o.rotation_euler=(rot.x+J(.02),rot.y+J(.02),rot.z+J(.015))
    for o,p in NUBES: o.location=p+V((.18*sin(t*.9+p.x),0,J(.015)))
    est(t,J); k=actua(t,CL); b=boca(t); k['cx']+=.07*b+J(.012); k['cy']+=J(.012); k['x']+=getattr(chico,'tiembla',0); chico.pose(k,b)
    for g in TIERRA: g.rotation_euler.x+=J(.004)
    u=ease(t/DUR); s=SAC[0]; cm.location=CAM+V((.3*sin(t*.5+N)+J(1)*s,(1.1*u if N%2 else 1.1*(1-u)),J(1)*s)); cm.rotation_euler=ROT

out=base/'plasti'; out.mkdir(exist_ok=True); r.image_settings.file_format='JPEG'; r.image_settings.quality=95
lista=[int(x) for x in os.environ['POSES'].split(',')] if 'POSES' in os.environ else range(C1-C0)
if 'PCT' in os.environ: r.resolution_percentage=int(os.environ['PCT']); out=base/'plasti_prueba'; out.mkdir(exist_ok=True)
for i in lista:
    if i>=C1-C0: continue
    t0=time.time(); estado(i); r.filepath=str(out/f'{C0+i:03}.jpg'); bpy.ops.render.render(write_still=True); print(f'POSE {C0+i}: {time.time()-t0:.1f} s',flush=True)
