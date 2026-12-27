"""Muestra del gancho en varios estilos: ESTILO=1 blender -b --factory-startup -P estilos.py -- --escena 1
Reutiliza utilidades (moneda, texto, continentes) de escenas.py."""
import os, time
from pathlib import Path
from mathutils import Matrix, Euler
src=(Path(__file__).parent/'escenas.py').read_text(encoding='utf-8-sig')
g0=src.index('# Longitud, latitud.'); g1=src.index('def pile(')
callbacks=[]
exec(src[:src.index('\nlights()\n')]+'\n'+src[g0:g1],globals())
E=int(os.environ['ESTILO'])
random.seed(7)
TOON=E in (5,6)

# ---------- materiales ----------
def P(m): return m.node_tree.nodes['Principled BSDF'].inputs
def setm(m,c=None,**k):
    if c:
        P(m)['Base Color'].default_value=(*c,1); P(m)['Emission Color'].default_value=(*c,1)
    for a,v in k.items(): P(m)[a.replace('_',' ')].default_value=v
def rgb(h):
    h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
PAL={'skin':'#F2B48A','cheek':'#EE8A78','hair':'#5A2F1A','shirt':'#FF7A1A','collar':'#E8620C','jeans':'#2F5FB3','shoe':'#F7F3EA','sole':'#E9E2D2',
     'eye':'#FFFFFF','iris':'#7A4320','pupil':'#140B0A','mouth':'#5B1218','tongue':'#EE6B72','brow':'#472313','gold':'#FFB81F','core':'#B97708',
     'num':'#FFD028','ink':'#3A1C05','sea':'#2C86E0','land':'#62BE4B','cloud':'#FFFFFF','hill':'#58B86A','hill2':'#3F9E7A','wood':'#8A5A36'}
if E==2: PAL.update(skin='#F6C7A6',hair='#8A5B45',shirt='#FFA36C',collar='#F58C55',jeans='#86A8E0',sea='#8CCBEF',land='#A9DDA0',gold='#FFD066',core='#E0A040',
     num='#FFE08C',ink='#7A5A78',hill='#B5E0B4',hill2='#94CFC0',iris='#8A5B45',mouth='#8E4A55',tongue='#F59AA0',cheek='#F5A99A',brow='#70463A',cloud='#FFF8F2')
if E==3: PAL.update(skin='#EFAE85',gold='#F5B324',num='#F7C22E',sea='#3B86C9',land='#6DB552',hill='#7DBB57',hill2='#5FA08A',cloud='#F6F1E6',eye='#FBF8F0')
if E==5: PAL.update(skin='#FFDCC2',cheek='#FFA893',hair='#6B3A22',shirt='#FF8A34',collar='#F07420',jeans='#44659F',iris='#A35A22',gold='#FFC93C',num='#FFD84A',brow='#4A2516',ink='#3B2035')
if E==6: PAL.update(skin='#FFC08F',hair='#70351A',shirt='#FF6A00',jeans='#1F5BD8',gold='#FFC400',num='#FFD900',ink='#14060A',sea='#1390FF',land='#3DDC4B',hill='#35C46A',hill2='#12A5A0')
M={k:mat(k,rgb(v)) for k,v in PAL.items()}
oro=M['gold']; coinmesh.materials.clear(); coinmesh.materials.append(oro)

# ---------- geometria ----------
def chain(a,b,r1,r2,n=8):
    a,b=V(a),V(b); return [(tuple(a.lerp(b,i/n)),r1+(r2-r1)*i/n) for i in range(n+1)]
def blob(parts,m,vox=.035,smooth=6,parent=None,name='Blob',deci=.06):
    """Une elipsoides en una sola piel suave (voxel remesh)."""
    b=bmesh.new()
    for p in parts:
        pos,rr=p[0],p[1]; rot=p[2] if len(p)>2 else (0,0,0)
        rr=(rr,)*3 if isinstance(rr,(int,float)) else rr
        mx=Matrix.Translation(pos)@Euler(rot).to_matrix().to_4x4()@Matrix.Diagonal((*rr,1))
        bmesh.ops.create_icosphere(b,subdivisions=3,radius=1,matrix=mx)
    d=bpy.data.meshes.new(name); b.to_mesh(d); b.free(); d.materials.append(m)
    o=obj(Z,parent,d,name)
    q=o.modifiers.new('R','REMESH'); q.mode='VOXEL'; q.voxel_size=vox; q.use_smooth_shade=E!=2
    q=o.modifiers.new('S','SMOOTH'); q.factor=.5; q.iterations=smooth
    if E==2:
        q=o.modifiers.new('D','DECIMATE'); q.ratio=deci
    if E==3:
        t=bpy.data.textures.get('bultos') or bpy.data.textures.new('bultos','CLOUDS'); t.noise_scale=.45
        q=o.modifiers.new('B','DISPLACE'); q.texture=t; q.strength=.07; q.mid_level=.5; q.texture_coords='GLOBAL'
    return o
def ell(p,s,m,g=None,rot=None):
    o=ball(p,s,m,g)
    if rot: o.rotation_euler=rot
    return o

def kid(pos,size):
    root=scale(obj(pos),size)
    sk,hr,sh,je=M['skin'],M['hair'],M['shirt'],M['jeans']
    anime=E==5
    L=[((0,.02,1.02),(.43,.31,.24))]
    for i in (-1,1): L+=chain((i*.2,0,.95),(i*.27,-.02,.55),.235,.2)+chain((i*.27,-.02,.55),(i*.29,0,.2),.2,.195)
    blob(L,je,.03,5,root,deci=.05)
    for i in (-1,1):
        path([(i*.29+.2*cos(a*pi/12),.2*sin(a*pi/12),.18) for a in range(25)],.035,je,root)
        blob(chain((i*.29,.08,.1),(i*.33,-.32,.07),.17,.185)+[((i*.29,.1,.17),.15)],M['shoe'],.025,4,root,deci=.12)
        blob([((i*.31,-.12,-.03),(.215,.4,.075))],M['sole'],.025,2,root,deci=.2)
        for k in range(3): path([(i*.31-.085,-.18-.07*k,.235-.018*k),(i*.31,-.18-.07*k,.262-.018*k),(i*.31+.085,-.18-.07*k,.235-.018*k)],.016,sh,root)
        # brazo y mano abierta
        S_,E_,H_=(i*.4,0,1.8),(i*.9,-.1,1.62),(i*1.2,-.42,2.12)
        A=chain(S_,E_,.13,.115)+chain(E_,H_,.115,.09)+[((i*1.235,-.46,2.2),(.15,.1,.15))]
        for dx,dz in ((-.15,.2),(-.035,.27),(.085,.25),(.18,.16)):
            A+=chain((i*1.235+i*dx*.75,-.46,2.26),(i*1.235+i*dx*1.75,-.5,2.26+dz),.058,.05,6)
        A+=chain((i*1.13,-.47,2.16),(i*.98,-.53,2.27),.062,.052,6)
        blob(A,sk,.022,5,root,deci=.05)
    # polo
    T=[((0,0,1.72),(.41,.29,.3)),((0,-.02,1.38),(.45,.335,.34)),((0,-.01,1.14),(.455,.335,.14))]
    for i in (-1,1): T+=chain((i*.34,0,1.82),(i*.68,-.05,1.71),.19,.2)
    blob(T,sh,.028,7,root,deci=.04)
    for i in (-1,1):
        c=V((i*.685,-.055,1.705)); ax=V((i*.5,-.1,-.18)).normalized(); u=ax.orthogonal().normalized(); w=ax.cross(u)
        path([tuple(c+.205*(u*cos(a*pi/12)+w*sin(a*pi/12))) for a in range(25)],.028,M['collar'],root)
        blob(chain((i*.2,-.06,2.02),(i*.05,-.3,1.9),.075,.05)+chain((i*.2,-.06,2.02),(i*.12,.17,2.04),.075,.07),M['collar'],.022,3,root,deci=.15)
    for k in range(2): ell((0,-.335,1.76-.14*k),(.024,.014,.024),M['shoe'],root)
    blob(chain((0,0,1.9),(0,0,2.15),.145,.14),sk,.03,3,root,deci=.1)
    # cabeza
    h=obj((0,-.02,2.86),root); h.rotation_euler=(-.42 if E==7 else -.1,.05,0)
    jaw=(.64,.6,.48) if anime else (.7,.64,.5)
    H=[((0,.04,.14),(.92,.86,.82)),((0,-.1,-.33),jaw),((0,-.09,-.1),(.84,.75,.6))]
    if anime: H+=chain((0,-.28,-.55),(0,-.36,-.68),.27,.17)
    else: H+=[((i*.43,-.46,-.28),(.28,.24,.24)) for i in (-1,1)]+[((0,-.35,-.6),(.28,.22,.17))]
    for i in (-1,1): H+=[((i*.9,.04,-.06),(.13,.1,.2)),((i*.97,0,0),(.1,.06,.14))]
    blob(H,sk,.035,9,h,deci=.022)
    ell((0,-.87,-.17),(.05,.05,.04) if anime else (.12,.115,.1),sk,h)
    for i in (-1,1):
        if not anime: ell((i*.97,-.06,-.04),(.055,.04,.1),M['cheek'],h)
        ell((i*.5,-.63 if anime else -.655,-.3),(.14,.03,.07),M['cheek'],h,(0,0,i*.6))
        e=obj((i*(.35 if anime else .315),-.70 if anime else -.715,-.02 if anime else .1),h); e.rotation_euler=(.04,0,i*.3)
        ry,rx=(.34,.235) if anime else (.33,.25)
        ell(Z,(rx,.14,ry),M['eye'],e)
        dx,dz=-i*.035,.03
        a,bz=(.185,.285) if anime else (.165,.19)
        ell((dx,-.095,dz),(a,.06,bz),M['iris'],e)
        ell((dx,-.128,dz+(.03 if anime else 0)),(a*.6,.036,bz*.6),M['pupil'],e)
        ell((dx-.06,-.165,dz+.085),(.05,.018,.06),M['eye'],e); ell((dx+.06,-.163,dz-.08),(.026,.012,.028),M['eye'],e)
        if anime: path([(1.03*rx*cos(t),-.05-.06*sin(t),1.02*ry*sin(t)) for t in [pi*(.1+.8*k/16) for k in range(17)]],.034 if anime else .022,M['brow'],e)
        B=[((i*(.16+.1*k),-.815+.02*k*k,(.44 if anime else .57)+.055*sin(pi*(k+.6)/4.4)),(.085,.045,.05-.005*k)) for k in range(5)]
        blob(B,M['brow'],.018,2,h,deci=.2)
    mz,my,ms=(-.45,-.735,(.13,.08,.15)) if anime else (-.44,-.775,(.2,.1,.2))
    ell((0,my+.02,mz),ms,M['mouth'],h,(.25,0,0))
    ell((0,my-.045,mz-ms[2]*.5),(ms[0]*.62,.045,ms[2]*.38),M['tongue'],h,(.25,0,0))
    if not anime: ell((0,my-.058,mz+ms[2]*.72),(ms[0]*.62,.035,.04),M['eye'],h,(.25,0,0))
    # pelo
    puntas=anime or E==6
    R=[((0,.2,.32),(.95,.84,.72)),((0,.35,0),(.82,.66,.72))]
    for i in (-1,1):
        R+=chain((i*.84,-.06,.45),(i*.89,-.2,.06),.17,.055)
        if puntas:
            for q in range(3): R+=chain((i*.78,.1+.2*q,.2-.1*q),(i*1.07,.05+.25*q,-.12-.12*q),.17,.03,8)
    for k in range(8):
        x=-.72+.2*k
        R+=chain((x-.16,-.2-.2*(1-x*x),.97-.3*x*x),(x+(.2,.06,.28,.1)[k%4],-.76-(.1 if anime else 0)+.30*x*x,(.70,.84,.74,.9)[k%4]-.26*x*x-(.24+.1*(k%2) if anime else 0)),.175,.03,10)
    n=10 if puntas else 6
    for k in range(n):
        an=pi*(k+.5)/n; x=cos(an)*.62; l=.4 if puntas else .24
        R+=chain((x,-.12,.80-.25*abs(x)),(x*1.2+.24,-.2+.22*(k%2),.98+l*sin(an)-.15*abs(x)+.09*(k%2)),.25,.035,9)
    blob(R,hr,.024,2,h,deci=.04)
    return root

def lowcoin():
    b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=9,radius1=1,radius2=1,depth=.26)
    for s in (-1,1): bmesh.ops.create_cone(b,cap_ends=True,segments=9,radius1=.68,radius2=.68,depth=.06,matrix=Matrix.Translation((0,0,.15*s)))
    d=bpy.data.meshes.new('lc'); b.to_mesh(d); b.free(); d.materials.append(oro); return d
COIN=lowcoin() if E==2 else None if TOON else coinmesh
def tooncoin():
    tinta=mat('contorno_m',rgb('#4A2436') if E==5 else (.004,.002,.006)); plano(tinta); tinta.use_backface_culling=True; tinta.use_backface_culling_shadow=True
    osc=mat('relieve',rgb('#E08A00') if E==6 else rgb('#E39A2C')); plano(osc); M['relieve']=osc
    b=bmesh.new(); kw=dict(cap_ends=True,segments=40)
    bmesh.ops.create_cone(b,radius1=1,radius2=1,depth=.24,**kw)
    n0=len(b.faces); g=.085 if E==6 else .05
    bmesh.ops.create_cone(b,radius1=1+g,radius2=1+g,depth=.24+2*g,**kw); b.faces.ensure_lookup_table()
    casco=[f for f in b.faces if max(v.co.length for v in f.verts)>1.02]; resto=[f for f in b.faces if f not in casco]
    bmesh.ops.recalc_face_normals(b,faces=resto); bmesh.ops.recalc_face_normals(b,faces=casco); bmesh.ops.reverse_faces(b,faces=casco)
    for f in casco: f.material_index=1
    d=bpy.data.meshes.new('tc'); b.to_mesh(d); b.free()
    for m in (oro,tinta,osc): d.materials.append(m)
    ps=[obj(Z,None,d)]
    for s in (-1,1):
        ps.append(ring((0,0,.125*s),.8,.028,osc,None,False)); c=label('¢',(0,0,.125*s),.72,osc,follow=False); c.data.extrude=.01; c.rotation_euler.x=0 if s==1 else pi; ps.append(c)
    bpy.ops.object.select_all(action='DESELECT')
    for o in ps: o.select_set(True)
    bpy.context.view_layer.objects.active=ps[0]
    bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=False,rotation=True,scale=True); bpy.ops.object.join()
    d=ps[0].data; d.use_fake_user=True; bpy.data.objects.remove(ps[0],do_unlink=True); return d

def moneda(p,a,rot):
    global COIN
    if COIN is None: COIN=tooncoin()
    o=scale(obj(p,None,COIN,'centavo'),a); o.rotation_euler=rot
    if E==3: o.scale=(a*rnd(.94,1.06),a*rnd(.94,1.06),a*rnd(1.5,2))
    return o
def monton(c,w,h,n,a=.36):
    ell((c[0],c[1],c[2]-.12),(w*.93,w*.62*.93,h),M['core'])
    for k in range(n):
        u=sqrt((k+.5)/n)*.985; an=k*2.39996
        x,y=u*cos(an),u*sin(an); z=sqrt(1-u*u)
        nrm=V((x/w,y/(w*.62),z/h)).normalized()
        q=(nrm*.75+V((rnd(-.4,.4),rnd(-.4,.4),.45))).normalized().to_track_quat('Z','Y').to_euler()
        moneda((c[0]+w*x,c[1]+w*.62*y,c[2]+h*z+rnd(-.05,.07)),a*rnd(.85,1.12),q)
def lluvia(n,xr=3.6,z0=-1,z1=8.2,y=(-3,4)):
    k=0
    while k<n:
        p=V((rnd(-xr,xr),rnd(*y),rnd(z0,z1)))
        if p.y<1.2 and abs(p.x)<1.75 and -1<p.z<5.4: continue
        if p.y<.5 and 5.3<p.z<7.3: continue
        moneda(p,rnd(.2,.34),(rnd(0,6),rnd(0,6),rnd(0,6))); k+=1

def globo(p,radio):
    if E in (2,3):
        from math import asin,atan2,degrees
        def dentro(lo,la,pol):
            c=False
            for (x1,y1),(x2,y2) in zip(pol,pol[1:]+pol[:1]):
                if (y1>la)!=(y2>la) and lo<(x2-x1)*(la-y1)/(y2-y1)+x1: c=not c
            return c
        g=obj(p)
        b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=4 if E==2 else 6,radius=1)
        tierra=[]
        for f in b.faces:
            c=f.calc_center_median().normalized()
            if any(dentro(degrees(atan2(c.x,-c.y)),degrees(asin(max(-1,min(1,c.z)))),l) for l in lands): tierra.append(f)
        for f in tierra: f.material_index=1
        ex=bmesh.ops.extrude_face_region(b,geom=tierra)
        for v in [v for v in ex['geom'] if isinstance(v,bmesh.types.BMVert)]: v.co*=1.045
        for f in b.faces: f.smooth=E!=2
        d=bpy.data.meshes.new('globo'); b.to_mesh(d); b.free(); d.materials.append(M['sea']); d.materials.append(M['land'])
        o=obj(Z,g,d); scale(g,radio)
        if E==3: o.modifiers.new('S','SMOOTH').iterations=4
    else:
        global blue,green
        blue,green=M['sea'],M['land']; g=globe(p,radio)
    g.rotation_euler=(.25,0,1.25); return g

def nube(p,s):
    L=[((j*.62,0,.16*(2-abs(j))),(.62,.5,.62-.13*abs(j))) for j in range(-2,3)]+[((0,0,-.05),(1.6,.5,.28))]
    o=blob(L,M['cloud'],.07,5,None,'nube',deci=.06); o.location=p; o.scale=(s,)*3; return o

def contador(p,w,ext=.09):
    c=label('$82.000.000',p,w,M['num'],follow=False); c.data.extrude=ext; c.data.bevel_depth=.02; c.data.bevel_resolution=3
    s=obj((0,0,-.1),c,c.data.copy()); s.data.materials[0]=M['ink']; s.data.offset=.05; s.data.extrude=ext*.6
    return c

def sol(rot,e,c,ang=.1):
    d=bpy.data.lights.new('sol','SUN'); d.energy,d.color,d.angle=e,c,ang; o=obj((0,0,9),None,d); o.rotation_euler=rot; return o
def area(p,t,e,c,s,shadow=True):
    d=bpy.data.lights.new('a','AREA'); d.energy,d.color,d.shape,d.size=e,c,'DISK',s; d.use_shadow=shadow
    o=obj(p,None,d); o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); return o
def cielo(abajo,arriba,amb,z0=-.12,z1=.22):
    """La camara ve el degradado; la luz ambiente es `amb`."""
    w=sc.world=bpy.data.worlds.new('C'); w.use_nodes=True; n,L=w.node_tree.nodes,w.node_tree.links
    sep=n.new('ShaderNodeSeparateXYZ'); L.new(n.new('ShaderNodeTexCoord').outputs['Generated'],sep.inputs[0])
    mr=n.new('ShaderNodeMapRange'); mr.inputs[1].default_value,mr.inputs[2].default_value=z0,z1; L.new(sep.outputs[2],mr.inputs[0])
    ra=n.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].color=(*rgb(abajo),1); ra.color_ramp.elements[1].color=(*rgb(arriba),1); L.new(mr.outputs[0],ra.inputs[0])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; cs=[i for i in mx.inputs if i.type=='RGBA']; cs[0].default_value=(*amb,1)
    L.new(n.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mx.inputs[0]); L.new(ra.outputs[0],cs[1])
    L.new(next(o for o in mx.outputs if o.type=='RGBA'),n['Background'].inputs[0])

def bump(m,conf,fuerza=.3,dist=.05):
    """conf: lista de (tipo, escala, peso)"""
    n,L=m.node_tree.nodes,m.node_tree.links; tc=n.new('ShaderNodeTexCoord'); suma=None
    for tipo,esc,peso in conf:
        if tipo=='noise':
            t=n.new('ShaderNodeTexNoise'); t.inputs['Detail'].default_value=3; out=t.outputs[0]
        else:
            t=n.new('ShaderNodeTexWave')
            if tipo=='huella': t.wave_type='RINGS'; t.rings_direction='SPHERICAL'; t.inputs['Distortion'].default_value=6
            else: t.bands_direction=tipo; t.inputs['Distortion'].default_value=3
            out=t.outputs[1]
        t.inputs['Scale'].default_value=esc
        L.new(tc.outputs['Object'],t.inputs['Vector'])
        mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=peso; mu.inputs[2].default_value=0; L.new(out,mu.inputs[0])
        if suma: L.new(suma,mu.inputs[2])
        suma=mu.outputs[0]
    b=n.new('ShaderNodeBump'); b.inputs['Strength'].default_value=fuerza; b.inputs['Distance'].default_value=dist
    L.new(suma,b.inputs['Height']); L.new(b.outputs[0],P(m)['Normal'])

def toon(m,tonos,brillo=None):
    """tonos: [(posicion, multiplicador rgb)] de sombra a luz"""
    c=tuple(P(m)['Base Color'].default_value)[:3]; n,L=m.node_tree.nodes,m.node_tree.links
    d=n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(1,1,1,1); s=n.new('ShaderNodeShaderToRGB'); L.new(d.outputs[0],s.inputs[0])
    ra=n.new('ShaderNodeValToRGB'); ra.color_ramp.interpolation='CONSTANT'; el=ra.color_ramp.elements
    tinte=lambda t:(*[min(1,a*b) for a,b in zip(c,t)],1)
    el[0].position,el[0].color=0,tinte(tonos[0][1]); el[1].position,el[1].color=tonos[1][0],tinte(tonos[1][1])
    for p,t in tonos[2:]: el.new(p).color=tinte(t)
    L.new(s.outputs[0],ra.inputs[0]); col=ra.outputs[0]
    if brillo:
        g=n.new('ShaderNodeBsdfAnisotropic'); g.inputs['Roughness'].default_value=brillo[0]
        s2=n.new('ShaderNodeShaderToRGB'); L.new(g.outputs[0],s2.inputs[0])
        gt=n.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=brillo[1]; L.new(s2.outputs[0],gt.inputs[0])
        mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; cs=[i for i in mx.inputs if i.type=='RGBA']
        L.new(gt.outputs[0],mx.inputs[0]); L.new(col,cs[0]); cs[1].default_value=(*[min(1,a*2.6+.02) for a in c],1) if m==M['hair'] else (1,.84,.3,1); col=next(o for o in mx.outputs if o.type=='RGBA')
    e=n.new('ShaderNodeEmission'); L.new(col,e.inputs[0]); L.new(e.outputs[0],n['Material Output'].inputs[0])
def plano(m):
    n,L=m.node_tree.nodes,m.node_tree.links
    e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=tuple(P(m)['Base Color'].default_value); L.new(e.outputs[0],n['Material Output'].inputs[0])
def contornos(gros,color):
    """Casco invertido: duplica la malla hacia fuera con caras al reves."""
    k=mat('contorno',color); plano(k); k.use_backface_culling=True; k.use_backface_culling_shadow=True
    bpy.context.view_layer.update()
    sin_=[M[x] for x in ('iris','pupil','tongue','cheek','cloud','hill','hill2','core','ink','num','brow')]
    for o in list(bpy.data.objects):
        if o.type!='MESH' or o.name.startswith('centavo') or (o.name.startswith('ball') and o.data.materials and o.data.materials[0]==M['skin']) or not o.users_collection or not o.data.materials or o.data.materials[0] in sin_: continue
        ms=o.data.materials
        if ms[-1]!=k: ms.append(k)
        esc=sum(abs(x) for x in o.matrix_world.to_scale())/3
        q=o.modifiers.new('C','SOLIDIFY'); q.thickness=gros/max(esc,.02); q.offset=1; q.use_flip_normals=True; q.use_rim=False; q.material_offset=len(ms)-1

def camara(H=11,cz=2.4,f=65,alto=.6,fstop=None):
    c=sc.camera=obj(Z,None,bpy.data.cameras.new('c')); c.data.lens=f; d=H*f/36
    c.location=(0,-d,cz+alto); c.rotation_euler=(V((0,0,cz))-c.location).to_track_quat('-Z','Y').to_euler()
    if fstop: c.data.dof.use_dof=True; c.data.dof.aperture_fstop=fstop; c.data.dof.focus_distance=d-1.2

ev=sc.eevee; ev.taa_render_samples=32
def calidad():
    ev.use_raytracing=True; ev.use_fast_gi=True; ev.taa_render_samples=64
def escena_base(fondo=True):
    kid((0,-.2,.02),1.3)
    monton((0,.1,-2.6),3.9,2.62,360)
    if fondo: globo((.1,5.2,3.5),3.5)
    lluvia(85)
    contador((0,-.6,6.35),5.2)
def colinas(y=9):
    for x,yy,z,s,m in ((-5,y,-4.2,(5,3,4.6),'hill'),(4.8,y+1,-4.4,(5.5,3,5),'hill2'),(0,y+3,-4.5,(7,3,5.1),'hill')):
        if E==2: blob([((x,yy,z),s)],M[m],.5,1,deci=.35)
        else: ell((x,yy,z),s,M[m])
def nubes(y=None):
    for p,s in (((-3.6,8,6.6),1.2),((3.9,9,8.2),1.3),((-3.9,9,10),1.25),((4.4,8,4.4),1),((.8,10,11.3),1.2),((-4.9,9,3),1.1)):
        nube((p[0],y or p[1],p[2]),s)

# ---------- estilos ----------
if E==1:
    setm(M['skin'],Subsurface_Weight=.35,Subsurface_Scale=.12,Roughness=.42,Coat_Weight=.08); P(M['skin'])['Subsurface Radius'].default_value=(1,.35,.2)
    setm(M['cheek'],Subsurface_Weight=.4,Subsurface_Scale=.1,Roughness=.5)
    setm(M['hair'],Roughness=.5); bump(M['hair'],[('X',3,1),('X',8,.4)],.22,.04)
    setm(M['shirt'],Roughness=.8,Sheen_Weight=.35); bump(M['shirt'],[('noise',2.6,1),('noise',90,.05)],.55,.12)
    setm(M['jeans'],Roughness=.8,Sheen_Weight=.2); bump(M['jeans'],[('noise',4,1),('noise',120,.07)],.5,.09)
    setm(M['eye'],Roughness=.08,Coat_Weight=1,Emission_Strength=.12); setm(M['iris'],Roughness=.15,Coat_Weight=1,Emission_Strength=.25); setm(M['pupil'],Roughness=.05,Coat_Weight=1)
    setm(oro,rgb('#FFB01A'),Metallic=.7,Roughness=.25,Emission_Strength=.1); setm(M['num'],Metallic=.35,Roughness=.25,Emission_Strength=.4)
    setm(M['cloud'],Roughness=1,Emission_Strength=.22); setm(M['sea'],Roughness=.18,Coat_Weight=.5); setm(M['land'],Roughness=.85); bump(M['land'],[('noise',9,1)],.5,.06)
    for q in ('hill','hill2'): setm(M[q],Roughness=.95); bump(M[q],[('noise',14,1)],.6,.1)
    escena_base(); colinas(); nubes()
    cielo('#FFD9A8','#3F9BEA',(.42,.50,.66))
    area((-5,-8,9),(0,0,3),1150,(1,.80,.58),4); area((6,-7,3),(0,0,2.5),330,(.6,.78,1),7,False); area((4,4.2,8),(0,0,3.6),1500,(1,.72,.42),2.5); sol((.75,-.5,0),1.5,(1,.86,.68),.2)
    camara(fstop=.35); calidad()
    
elif E==2:
    for m in M.values(): setm(m,Roughness=.95,Specular_IOR_Level=.1)
    setm(M['cloud'],Emission_Strength=.2); setm(M['num'],Emission_Strength=.15)
    escena_base(); colinas(); nubes()
    for x,y,z,s in ((-3.3,7.5,.4,1),(-2.4,8,.1,.8),(3.4,7.8,.6,1.1),(2.6,8.2,.3,.8)):
        for k in range(3):
            b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=6,radius1=.75-.17*k,radius2=.02,depth=1)
            d=bpy.data.meshes.new('pino'); b.to_mesh(d); b.free(); d.materials.append(M['hill2']); scale(obj((x,y,z+.55*k*s),None,d),s)
    cielo('#FFE3DC','#AFC9F5',(.52,.50,.64))
    sol((.85,-.55,0),2.5,(1,.9,.8),.05); area((6,-7,4),(0,0,3),160,(.8,.75,1),7,False)
    camara(); ev.use_fast_gi=True; ev.use_raytracing=True
elif E==3:
    for m in M.values():
        setm(m,Roughness=.52,Subsurface_Weight=.12,Subsurface_Scale=.06,Specular_IOR_Level=.4); bump(m,[('noise',3.5,1.1),('huella',9,.07),('noise',38,.12)],.5 if m not in (M['eye'],M['pupil'],M['iris']) else .12,.06)
    for k in ('eye','pupil','iris'): setm(M[k],Roughness=.25)
    papel=mat('papel',rgb('#F0A878'),rough=.9); bump(papel,[('noise',60,1)],.12,.02)
    escena_base(); nubes(7)
    b=bmesh.new(); pts=[(y,-3.2) for y in (-14,-4,3)]+[(3+6*sin(a*pi/16),2.8-6*cos(a*pi/16)) for a in range(1,9)]+[(9,22)]
    vs=[[b.verts.new((x,y,z)) for y,z in pts] for x in (-20,20)]
    for a in range(len(pts)-1): b.faces.new((vs[0][a],vs[1][a],vs[1][a+1],vs[0][a+1])).smooth=True
    d=bpy.data.meshes.new('ciclo'); b.to_mesh(d); b.free(); d.materials.append(papel); obj(Z,None,d)
    cielo('#F0A878','#F0A878',(.30,.28,.30))
    area((-6,-7,10),(0,0,2.5),2100,(1,.88,.72),2.2); area((7,-6,4),(0,0,2.5),420,(.75,.85,1),5,False); area((3,3.5,9),(0,0,4),500,(1,.85,.7),2)
    camara(fstop=.5); calidad()
elif TOON:
    an=E==5
    escena_base(fondo=not an)
    if not an: colinas(); nubes()
    so,me=((.62,.55,.78),(.82,.76,.9)) if an else ((.42,.36,.62),(.72,.66,.82))
    tres=[(0,so),(.16,me),(.42,(1,1,1))]; dos=[(0,(.80,.68,.76)),(.22,(1,1,1))]
    for k,m in M.items():
        if k in ('eye','iris','pupil','mouth','tongue','cheek','brow','num','ink'): plano(m)
        elif k=='relieve': continue
        elif k=='gold': toon(m,[(0,(.62,.38,.3)),(.14,(.95,.72,.55)),(.45,(1,1,1))],(.28,.75))
        elif k=='hair': toon(m,tres,(.3,.62))
        elif k=='cloud': toon(m,[(0,(.60,.78,.95)),(.2,(.85,.93,1)),(.4,(1,1,1))])
        else: toon(m,dos if an else tres)
    contornos(.024 if an else .05,rgb('#4A2436') if an else (.004,.002,.006))
    cielo('#BDEBFF','#1E8BFF',(.02,.02,.03))
    sol((.8,-.6,0),3.1,(1,1,1),.01)
    if an: r.film_transparent=True; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'
    camara()
elif E==7:
    for m in M.values(): setm(m,Roughness=.55)
    setm(oro,Metallic=.6,Roughness=.28,Emission_Strength=.12); setm(M['num'],Emission_Strength=.6); setm(M['cloud'],Emission_Strength=.25,Roughness=.9)
    for k,h in dict(tierra='#B77B4B',cesped='#7CCB5A',calle='#59627A',acera='#D9D4C8',muro='#FFD9A0',muro2='#F08A7A',techo='#C8463E',vidrio='#8FDCF5',panel='#26335C',linea='#FFF3C4').items(): M[k]=mat(k,rgb(h),rough=.7)
    def caja(p,s,m,g=None):   # bisel constante en unidades reales
        b=bmesh.new(); bmesh.ops.create_cube(b,size=2)
        for v in b.verts: v.co=V((v.co.x*s[0],v.co.y*s[1],v.co.z*s[2]))
        bmesh.ops.bevel(b,geom=list(b.edges),offset=min(.07,min(s)*.6),segments=3,profile=.5,affect='EDGES')
        d=bpy.data.meshes.new('caja'); b.to_mesh(d); b.free(); d.materials.append(M[m]); return obj(p,g,d)
    caja((0,0,-.7),(2.85,2.85,.55),'tierra'); caja((0,0,-.08),(2.87,2.87,.1),'cesped')
    caja((0,-2.15,.03),(2.85,.62,.04),'calle'); caja((0,-1.42,.05),(2.85,.13,.07),'acera')
    for k in range(5): caja((-2.3+1.15*k,-2.15,.08),(.28,.045,.012),'linea')
    caja((-.75,1.65,.1),(1.75,1.1,.12),'acera'); caja((-.75,1.75,1.75),(1.5,.85,1.6),'muro'); caja((-.75,1.6,3.5),(1.7,1.08,.2),'techo'); caja((-.75,1.75,3.8),(1.2,.7,.14),'muro')
    for x in (-1.95,-1.2,-.3,.45): disc((x,.68,1.75),.13,1.6,M['cloud'])
    caja((-.75,.88,1),(.34,.05,.8),'panel'); label('BANCO',(-.75,.5,3.5),1.7,M['cloud'],follow=False)
    for x in (-1.6,.1): caja((x,.89,1.9),(.24,.04,.5),'vidrio')
    for y in (1.3,2.1):
        for z in (1.3,2.5): caja((.76,y,z),(.04,.22,.32),'vidrio')
    for x,y,s_ in ((2.2,.5,.95),(2.15,2.1,1.15),(-2.45,-.75,.75)):
        disc((x,y,.45*s_),.12*s_,.45*s_,M['wood']); blob([((x,y,1.25*s_),.55*s_),((x+.2*s_,y-.1,1.65*s_),.42*s_),((x-.22*s_,y+.1,1.55*s_),.4*s_)],M['hill'],.07,4)
    for x,y in ((1.75,-1.05),(-2.5,.4),(2.5,-.5)): blob([((x,y,.12),(.26,.24,.2)),((x+.2,y+.05,.1),(.18,.18,.15))],M['hill2'],.05,3)
    v=scale(obj((1.75,-2.15,.07)),.8); caja((-.25,0,.75),(.8,.5,.5),'shirt',v); caja((.8,0,.58),(.38,.48,.36),'cloud',v); caja((.98,0,.72),(.22,.5,.17),'vidrio',v)
    for x in (-.65,.75):
        for y in (-.5,.5): disc((x,y,.22),.22,.08,M['pupil'],v,True)
    monton((.15,-.45,.02),1.55,.85,170,.2)
    kid((.15,-.6,.84),.86).rotation_euler.z=.72
    nube((0,0,7.05),1.15).rotation_euler.z=pi/4
    k=0
    while k<95:
        x,y,z=rnd(-1.7,1.9),rnd(-1.7,1.3),rnd(1.2,6.7)
        if abs((x-.15)-(y+.6)-0)<9 and abs((x-.15)+(y+.6))<1.5 and z<5 and (x-.15)-(y+.6)>-.8: continue
        moneda((x,y,z),rnd(.13,.21),(rnd(0,6),rnd(0,6),rnd(0,6))); k+=1
    c=obj((0,0,8.75)); c.rotation_euler.z=pi/4
    caja(Z,(3,.14,.6),'panel',c); caja((0,.05,0),(3.12,.1,.72),'gold',c)
    label('$82.000.000',(0,-.2,0),5.5,M['num'],c,follow=False)
    cielo('#FFC9B0','#FFC9B0',(.50,.52,.62))
    sol((.75,.25,-.3),3,(1,.88,.72),.08); area((-9,-3,7),(0,0,2),500,(.7,.8,1),7,False)
    cm=sc.camera=obj(Z,None,bpy.data.cameras.new('iso')); cm.data.type='ORTHO'; cm.data.ortho_scale=15.6
    q=V((1,-1,.82)).normalized(); cm.location=V((0,0,3.75))+q*30; cm.rotation_euler=(-q).to_track_quat('-Z','Y').to_euler()
    calidad()

if E==2:
    for d in bpy.data.meshes:
        for f in d.polygons: f.use_smooth=False
r.image_settings.file_format='PNG'
r.filepath=str(base/'muestras'/f'{E}.png')
bpy.ops.render.render(write_still=True)
t0=time.time(); r.filepath=str(base/'muestras'/'tiempo.png')
for _ in range(3): bpy.ops.render.render(write_still=True)
print(f'TIEMPO {E}: {(time.time()-t0)/3:.2f} s por imagen')
