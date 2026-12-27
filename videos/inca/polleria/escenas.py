# -*- coding: utf-8 -*-
"""Blender 5.3 -P escenas.py -- --escena 1 --prueba"""
import argparse, json, random, sys, unicodedata
from pathlib import Path
from math import sin, cos, pi, sqrt, ceil, exp, radians
import bpy, bmesh
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

base = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument('--escena', type=int, choices=range(1,13), required=True)
parser.add_argument('--prueba', action='store_true')
parser.add_argument('--pct', type=float, default=.6)
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
if not 0 <= args.pct <= 1:
    parser.error('pct fuera de rango')
data = json.loads((base/'tiempos.json').read_text(encoding='utf-8-sig'))
lines = data['lineas']
N = args.escena
S = N if N != 12 else 1
total = ceil(data['duracion']*30)
cuts = [0]+[round(l['ini']*30) for l in lines[1:]]+[total]
start,end = cuts[N-1:N+1]
duration = (end-start)/30
random.seed(431+S)
rnd = random.uniform

def clean(t):
    return ''.join(c for c in unicodedata.normalize('NFD',t.lower()) if c.isalpha())

words = lines[S-1]['palabras']
def cue(name, key='ini'):
    return next(w[key] for w in words if clean(w['t'])==clean(name))-cuts[S-1]/30

def ease(x):
    x = min(1,max(0,x))
    return x*x*(3-2*x)

def pop(x):
    return ease(x)+.22*sin(pi*min(1,max(0,x-0.55)))

def scale(o,k):
    o.scale = (max(.0001,k),)*3
    return o

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
r = sc.render
r.engine = 'BLENDER_EEVEE'
r.resolution_x,r.resolution_y,r.resolution_percentage,r.fps = 1080,1920,100,30
r.use_motion_blur = False
sc.eevee.taa_render_samples = 16
sc.eevee.use_raytracing = False
sc.eevee.shadow_resolution_scale=.5
sc.eevee.use_shadow_jitter_viewport = True
sc.view_settings.view_transform = 'Standard'
r.image_settings.file_format = 'PNG' if args.prueba else 'JPEG'
r.image_settings.quality = 95
r.image_settings.color_mode = 'RGB'
font = bpy.data.fonts.load('C:/Windows/Fonts/ariblk.ttf')
V = Vector
Z = (0,0,0)
callbacks, labels, checks = [], [], []
meshes = {}

def mat(name,c,metal=0,rough=.38,glow=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF').inputs
    for key,v in [('Base Color',(*c,1)),('Metallic',metal),('Roughness',rough),
                  ('Emission Color',(*c,1)),('Emission Strength',glow)]:
        p[key].default_value = v
    return m

gold = mat('Oro',(1,.56,.045),.6,.27,.16)
number = mat('Número',(1,.66,.02),0,.3,.5)
cloud = mat('Nube',(.93,.9,.9),0,.9,.02)
farcloud = mat('Nube lejana',(1,.97,.96),0,.9,.36)
white = mat('Marfil',(1,.96,.86),glow=.14)
ink = mat('Tinta',(.009,.005,.018))
hair = mat('Chocolate',(.094,.024,.009))
skin = mat('Miel',(.86,.365,.155))
skin.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.055
pink = mat('Coral',(1,.14,.11))
orange = mat('Mandarina',(1,.16,.007))
red = mat('Rojo',(.84,.013,.033))
blue = mat('Denim',(.012,.106,.55))
navy = mat('Índigo',(.014,.032,.105))
aqua = mat('Laguna',(.005,.54,.72))
green = mat('Lima',(.19,.69,.039))
steel = mat('Acero',(.32,.53,.75),.69)
ice = mat('Hielo',(.19,.81,1),.2,.16,.33)
sun = mat('Destello',(1,.53,.06),glow=4)
palette = [orange,aqua,red,blue,green]

def obj(pos,parent=None,d=None,name='Grupo'):
    o = bpy.data.objects.new(name,d)
    sc.collection.objects.link(o)
    o.parent,o.location = parent,pos
    return o

def shape(kind,p,s,m,parent=None):
    key = kind,m
    if key not in meshes:
        b = bmesh.new()
        if kind=='ball':
            bmesh.ops.create_uvsphere(b,u_segments=48,v_segments=32,radius=1)
        elif kind=='box':
            bmesh.ops.create_cube(b,size=2)
        else:
            bmesh.ops.create_cone(b,cap_ends=True,segments=48,radius1=1,
                                  radius2=.015 if kind=='cone' else 1,depth=2)
        if kind!='ball':
            b.normal_update()
            sharp=[e for e in b.edges if e.calc_face_angle(0)>.5]
            bmesh.ops.bevel(b,geom=sharp,offset=.12,segments=3,profile=.5,affect='EDGES')
            b.normal_update()
        for f in b.faces:
            f.smooth = kind=='ball' or (kind!='box' and abs(f.normal.z)<.99)
        d = bpy.data.meshes.new(kind)
        b.to_mesh(d)
        b.free()
        d.materials.append(m)
        meshes[key]=d
    o = obj(p,parent,meshes[key],kind)
    o.scale = (s,)*3 if isinstance(s,(int,float)) else s
    return o

def ball(p,s,m,g=None): return shape('ball',p,s,m,g)
def box(p,s,m,g=None): return shape('box',p,s,m,g)
def disc(p,a,h,m,g=None,front=False):
    o = shape('disc',p,(a,a,h),m,g)
    if front: o.rotation_euler.x=pi/2
    return o

def link(a,b,w,m,g=None):
    v = V(b)-V(a)
    o = disc((V(a)+V(b))/2,w,v.length/2+.02,m,g)
    o.rotation_euler = v.to_track_quat('Z','Y').to_euler()
    return o

def path(points,w,m,g=None):
    d = bpy.data.curves.new('Trazo','CURVE')
    d.dimensions='3D'
    d.bevel_depth,d.bevel_resolution,d.use_fill_caps=w,1,True
    sp = d.splines.new('POLY')
    sp.points.add(len(points)-1)
    for a,p in zip(sp.points,points): a.co=(*p,1)
    d.materials.append(m)
    return obj(Z,g,d)

def ring(p,a,w,m,g=None,front=True):
    return path([(p[0]+a*cos(i*pi/32),p[1]+(0 if front else a*sin(i*pi/32)),
                  p[2]+(a*sin(i*pi/32) if front else 0)) for i in range(65)],w,m,g)

def label(t,p,width,m,g=None,follow=True):
    d = bpy.data.curves.new(t,'FONT')
    d.font,d.body,d.align_x,d.align_y=font,t,'CENTER','CENTER'
    d.extrude,d.bevel_depth=.045,.012
    d.resolution_u,d.bevel_resolution=5,1
    d.materials.append(m)
    o=obj(p,g,d,t)
    o.rotation_euler.x=pi/2
    bpy.context.view_layer.update()
    scale(o,width/max(.001,o.dimensions.x))
    if follow:
        labels.append(o)
        checks.append((o,None))
    return o

# Unir una sola vez el cuerpo, ambos cantos y los dos relieves.
parts=[disc(Z,1,.115,gold)]
for sign in (-1,1):
    parts.append(ring((0,0,.115*sign),.86,.052,gold,front=False))
    c=label('¢',(0,0,.115*sign),.87,gold,follow=False)
    c.rotation_euler.x=0 if sign==1 else pi
    parts.append(c)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active=parts[0]
bpy.ops.object.convert(target='MESH')
bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
bpy.ops.object.join()
coinmesh=parts[0].data
coinmesh.name='Centavo'
coinmesh.use_fake_user=True
bpy.data.objects.remove(parts[0],do_unlink=True)
meshes.pop(('disc',gold))  # esa malla ahora es la moneda

def coin(p,a,g=None,tilt=0):
    o=scale(obj(p,g,coinmesh,'¢'),a)
    o.rotation_euler.x=tilt
    return o

def lights():
    sky=[(.02,.43,1),(.06,.75,.81),(.51,.15,.96),(.09,.35,.98),
         (.03,.47,.83),(.96,.32,.06),(.008,.013,.092),(.65,.13,.48),
         (.13,.58,1),(.22,.19,.88),(1,.28,.04)][S-1]
    w=sc.world=bpy.data.worlds.new('Cielo')
    w.use_nodes=True
    n,L=w.node_tree.nodes,w.node_tree.links
    sep=n.new('ShaderNodeSeparateXYZ')
    L.new(n.new('ShaderNodeTexCoord').outputs['Normal'],sep.inputs[0])
    rem=n.new('ShaderNodeMapRange')
    rem.inputs[1].default_value=-.22
    rem.inputs[2].default_value=.34
    L.new(sep.outputs[2],rem.inputs[0])
    ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=(*sky,1)
    ramp.color_ramp.elements[1].color=(*((.16,.05,.37) if S==7 else [.42+.58*c for c in sky]),1)
    L.new(rem.outputs[0],ramp.inputs[0])
    # la camara ve el cielo de color; la luz ambiente es neutra para no tenir la piel
    mix=n.new('ShaderNodeMix')
    mix.data_type='RGBA'
    amb=next(i for i in mix.inputs if i.type=='RGBA')
    amb.default_value=(.10,.12,.22,1) if S==7 else (*[.5+.12*c for c in sky],1)
    L.new(n.new('ShaderNodeLightPath').outputs['Is Camera Ray'],mix.inputs[0])
    L.new(ramp.outputs[0],[i for i in mix.inputs if i.type=='RGBA'][1])
    L.new(next(o for o in mix.outputs if o.type=='RGBA'),n.get('Background').inputs[0])
    for p,color,power,size in [((-5,-7,10),(1,.76,.52),1400,6),
            ((6,-5,6),(.48,.74,1),950,6),((2,4,10),(1,.62,.28),2200,4)]:
        d=bpy.data.lights.new('Estudio','AREA')
        d.energy,d.color,d.shape,d.size=power*.5,color,'DISK',size
        d.use_shadow=p[0]<0
        d.use_shadow_jitter=True
        o=obj(p,None,d)
        o.rotation_euler=(V((0,0,3))-V(p)).to_track_quat('-Z','Y').to_euler()

def clouds():
    for i in range(15):
        x,y,z=rnd(-10,10),rnd(8,13),rnd(1,15)
        g=obj((x,y,z))
        for j in range(-2,3):
            ball((j*.68,0,.2*(2-abs(j))),(.94,.73,.82-.18*abs(j)),farcloud,g)
        callbacks.append(lambda t,g=g,x=x:setattr(g.location,'x',x+.61*sin(.48*t+x)))
    for i in range(12):
        ball((rnd(-10,10),8+i%3,rnd(-6,-3)),(6,4,rnd(3,5)),green if S==9 else aqua)
    for i in range(9):
        ball((rnd(-8,8),rnd(-6,1),rnd(-6,-4)),(4,4,2.8),cloud)
    # suelo de nube para que nada flote
    floor={4:.75,5:1.05,6:-.1,8:.5}.get(S)
    if floor is not None:
        for i in range(11): ball((i*1.1-5.5,.3+.5*(i%2),floor-1.05),(1.25,1.7,1.05+.12*(i%3)),cloud)

def puff(p,k=1):
    for j in (-1,0,1): ball((p[0]+j*.62*k,p[1]+.1*abs(j),p[2]-.4*k),(.66*k,.6*k,(.46-.1*abs(j))*k),cloud)


lights()
if S not in (7,11): clouds()
cam=sc.camera=obj(Z,None,bpy.data.cameras.new('Retrato'))
cam.data.lens=65
cam.data.dof.use_dof=True
cam.data.dof.aperture_fstop=1.5 if S!=11 else .5
width=10
center=4
def camera(t):
    u=0 if S==1 else ease(t/duration)
    rise=0
    if S==10:
        # Compensar la inclinación con un retroceso para conservar la base.
        rise=1.9*sin(pi*ease((t-cue('miles'))/(duration-cue('miles'))))**2
    shake=0
    if S==1:
        a=t-cue('nunca')-.24
        if a>0: shake=.105*sin(69*a)*exp(-10*a)
    target=V((.05*width+shake,0,center-.125*width+rise+shake))
    dist=width*65/36*1920/1080*(1+.043*cos(t*.84) if S==1 else 1.05-.085*u)
    dist *= 1 + .396*rise
    cam.location=target+V((1.55*sin(t*.67),-dist,3+.6*cos(t)-1.8*rise))
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.dof.focus_distance=(target-cam.location).length-1
    bpy.context.view_layer.update()
    for o in labels:
        o.rotation_euler=(o.parent.matrix_world.to_quaternion().inverted() @
            cam.matrix_world.to_quaternion()).to_euler() if o.parent else cam.rotation_euler
    bpy.context.view_layer.update()
    for o,pts in checks:
        if o.hide_render: continue
        for p in (pts or o.bound_box):
            x,y,_=world_to_camera_view(sc,cam,o.matrix_world@V(p))
            if not (.06<=x<=.84 and .34<=y<=.80):
                print('AVISO zona',sc.frame_current,o.name,round(x,3),round(1-y,3))
                break

def mark(o,w,h):
    checks.append((o,[(i*w,0,j*h) for i in (-1,1) for j in (-1,1)]))
    return o


def boy(pos,size,pose):
    root=scale(obj(pos),size)
    body=obj((0,0,1.15),root)
    ball((0,0,.5),(.63,.43,.76),orange,body)
    ball((0,0,-.06),(.54,.39,.33),blue,body)
    disc((0,0,1.09),.35,.095,white,body)
    head=mark(obj((0,0,2.05),body),1.06,1.05)
    ball(Z,(1.06,.93,1),skin,head)
    ball((0,-.945,-.115),(.137,.127,.115),skin,head)
    eyes,brows,arms=[],[],[]
    for i in (-1,1):
        x=.36*i
        ball((i*1.03,0,-.07),(.217,.17,.267),skin,head)
        ball((i*1.1,-.13,-.07),(.103,.054,.138),pink,head)
        cheek=ball((i*.62,-.708,-.206),(.178,.048,.083),pink,head)
        cheek.rotation_euler.z=i*.63
        e=obj((x,-.829,.098),head)
        e.rotation_euler.z=.29*i
        eyes.append(e)
        ball(Z,(.296,.149,.354),white,e)
        ball((-.061*i,-.123,0),(.174,.067,.227),hair,e)
        ball((-.064*i,-.17,0),(.116,.041,.162),ink,e)
        ball((-.064*i-.041,-.21,.078),.047,white,e)
        brow=ball((x,-.713,.53),(.235,.064,.067),hair,head)
        brow.rotation_euler.z=.25*i
        brows.append(brow)
        ball((i*.84,-.195,.52),(.213,.32,.38),hair,head)
        link((x,0,.22),(i*.29,0,1.14),.238,blue,root)
        ball((x,-.113,.19),(.309,.468,.217),white,root)
        ball((x,-.136,.09),(.32,.48,.092),white,root)
        box((x,-.37,.33),(.19,.048,.039),orange,root)
        shoulder=obj((i*.49,0,.85),body)
        ball(Z,.22,orange,shoulder)
        disc((0,0,-.15),.231,.186,orange,shoulder)
        ball((0,0,-.408),(.16,.16,.301),skin,shoulder)
        elbow=obj((0,0,-.62),shoulder)
        ball(Z,.157,skin,elbow)
        link(Z,(0,0,-.57),.145,skin,elbow)
        palm=obj((0,0,-.635),elbow)
        ball(Z,(.202,.158,.234),skin,palm)
        ball((-.17*i,-.04,.003),(.095,.114,.155),skin,palm)
        for j in (-1,0,1):
            ball((j*.115,0,-.149),(.083,.127,.32 if pose=='talk' and i==1 and j==0 else .144),skin,palm)
        arms.append((shoulder,elbow))
    for j in range(7):
        x=(j-3)*.254
        tuft=ball((x,-.39+.33*x*x,.916-.44*x*x+.064*cos(j*2)),
                  (.337,.454,.243+.077*sin(j)),hair,head)
        tuft.rotation_euler.y=-.54+.12*j
    for j in range(3):
        ball((-.41+j*.295,-.665,.796+.06*j),(.399,.185,.156),hair,head).rotation_euler.y=-.44
    mouth=obj((0,-.867,-.385),head)
    mouth.rotation_euler.x=.39
    ball(Z,(.31,.065,.185),ink,mouth)
    ball((0,-.056,.083),(.246,.026,.058),white,mouth)
    ball((0,-.053,-.098),(.166,.026,.056),pink,mouth)
    sad=path([(x/100,-.90+.003*abs(x),-.319-.00022*x*x) for x in range(-25,26,2)],.036,hair,head)
    surprise=ball((0,-.859,-.396),(.133,.073,.179),ink,head)
    def act(t):
        freeze= ease((t-cue('nunca'))/.28) if pose=='rain' else 0
        worry=pose=='party' and t>=cue('Pero')
        mood='sad' if freeze or worry or pose in ('tax','bank','night') else (
            'o' if pose in ('rain','phone','fee') else 'happy')
        body.rotation_euler.y=.035*sin(3*t)
        body.location.z=1.15+.032*sin(4*t)+(.21*abs(sin(7*t)) if pose=='party' and not worry else 0)
        head.rotation_euler=(.058*sin(4*t)+(-.14 if pose=='rain' else .01),
                             .051*sin(2*t),.087*sin(2*t)+(.24 if pose in ('night','bank','tax') else -.19 if pose=='phone' else 0))
        for e in eyes: e.scale.z=1-.97*exp(-((t%2.31-1.35)/.063)**2)
        for i,(a,b) in enumerate(arms):
            sign=2*i-1
            brows[i].rotation_euler.y=sign*(.31 if mood=='sad' else .1)
            if pose=='rich' and i==1:
                brows[i].location.z=.53+.095*ease((t-cue('millonario'))/.18)
                brows[i].location.y=-.71+.08*ease((t-cue('millonario'))/.18)
            lift,bend,forward=.33,.18,.29
            if pose=='rain': lift,bend,forward=1.4-1.24*freeze,.61-.6*freeze,.41-2.13*freeze
            if pose=='party' and not worry: lift,bend=2.21,.47
            if pose=='phone': lift,bend,forward=1.95,1.4,.04
            if pose in ('wave','rich','proud') and i: lift,bend=1.74,1.22+.47*sin(8*t)
            if pose=='talk' and i: lift,bend,forward=.5,-.12,-1.28+.1*sin(5*t)
            a.rotation_euler=(forward,-sign*(lift+.082*sin(5*t+sign)),0)
            b.rotation_euler.y=-sign*bend
        sad.hide_render=mood!='sad'
        surprise.hide_render=mood!='o'
        scale(mouth,1 if mood=='happy' else .0001)
        if pose=='talk':
            now=t+start/30
            mouth.scale.z=.23+max([sin(pi*(now-w['ini'])/(w['fin']-w['ini'])) for w in words
                                   if w['ini']<now<w['fin']] or [0])
    callbacks.append(act)
    return root

# Longitud, latitud. Subdivisión esférica de cada triángulo.
lands=[
[(-166,66),(-156,71),(-128,70),(-110,68),(-95,71),(-82,68),(-94,60),(-92,57),(-82,55),(-79,52),(-77,62),(-65,59),(-56,53),(-66,49),(-61,46),(-70,43),(-74,40),(-76,35),(-81,31),(-80,25),(-83,30),(-90,30),(-97,27),(-97,21),(-94,18),(-90,21),(-87,21),(-88,16),(-83,14),(-82,9),(-78,8),(-84,9),(-92,14),(-105,20),(-110,27),(-114,31),(-110,23),(-116,32),(-122,37),(-124,46),(-132,55),(-146,60),(-162,56),(-157,60)],
[(-78,8),(-72,12),(-62,10),(-51,4),(-48,-1),(-35,-6),(-39,-14),(-41,-22),(-48,-27),(-54,-34),(-58,-38),(-65,-42),(-68,-50),(-69,-55),(-74,-50),(-73,-38),(-70,-19),(-76,-14),(-81,-5),(-78,2)],
[(-17,15),(-16,23),(-9,32),(-5,36),(10,37),(11,33),(20,31),(32,31),(37,21),(43,12),(51,12),(46,3),(40,-5),(40,-15),(35,-21),(32,-28),(26,-34),(18,-35),(14,-25),(12,-16),(13,-6),(9,2),(8,5),(-4,5),(-9,5),(-13,9)],
[(-9,37),(-9,43),(-2,44),(-4,48),(3,51),(8,54),(9,57),(13,54),(20,55),(24,59),(30,60),(22,61),(22,65),(17,61),(12,56),(6,58),(6,62),(14,68),(26,71),(41,67),(44,68),(60,69),(73,72),(90,75),(105,77),(120,73),(142,72),(160,70),(179,68),(178,63),(164,60),(162,54),(156,52),(156,60),(143,59),(136,54),(140,48),(130,42),(129,36),(126,35),(124,40),(118,39),(122,31),(117,23),(109,21),(109,12),(105,9),(100,13),(103,2),(98,9),(97,17),(91,22),(86,20),(80,14),(78,8),(74,15),(72,21),(67,25),(57,26),(50,30),(57,24),(59,22),(52,16),(44,13),(39,21),(34,28),(36,36),(28,37),(27,41),(40,41),(38,46),(31,46),(28,42),(23,40),(22,37),(19,42),(13,45),(18,40),(15,38),(9,44),(3,42),(-1,37)],
[(114,-22),(122,-18),(130,-12),(136,-12),(140,-17),(142,-11),(146,-19),(153,-27),(150,-37),(146,-39),(138,-35),(131,-31),(118,-34),(115,-34)],
[(-55,60),(-52,68),(-58,75),(-70,78),(-40,83),(-20,80),(-22,71),(-40,65)],[(44,-16),(50,-14),(47,-25),(44,-24)],
[(-5,50),(1,51),(-2,56),(-5,58),(-4,54)],[(131,32),(140,36),(142,44),(137,36)],[(96,5),(104,-5),(101,0)],[(109,1),(117,6),(116,-4),(110,-2)]]
def globe(p,radius,mode='day'):
    from mathutils.geometry import tessellate_polygon
    g=scale(obj(p),radius)
    night=mode=='night'
    ball(Z,1,navy if night else blue,g)
    verts,faces=[],[]
    def geo(q):
        a,b=map(radians,q[:2])
        return V((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))
    def patch(a,b,c,k):
        if k:
            d,e,f=(a+b)/2,(b+c)/2,(a+c)/2
            for tri in [(a,d,f),(d,b,e),(f,e,c),(d,e,f)]: patch(*tri,k-1)
        else:
            n=len(verts)
            verts.extend(geo(v)*1.026 for v in (a,b,c))
            faces.append((n,n+1,n+2))
    for j,land in enumerate(lands):
        pts=[V((*v,0)) for v in land]
        for tri in tessellate_polygon([pts]):
            a,b,c=[pts[i] for i in tri]
            patch(a,b,c,4)
            if night:
                for _ in range(9):
                    v=geo(a.lerp(b,rnd(0,1)).lerp(c,rnd(0,.7)))
                    lamp=ball(v*1.04,rnd(.009,.019),sun,g)
                    if (j in (1,2) or j==3 and v.z<.62) and random.random()<.92:
                        off=cue('ni')+rnd(0,.65)
                        callbacks.append(lambda t,o=lamp,h=off:setattr(o,'hide_render',t>=h))
    d=bpy.data.meshes.new('Continentes')
    d.from_pydata(verts,[],faces)
    d.materials.append(green if not night else mat('Tierra',(.013,.106,.116)))
    obj(Z,g,d)
    callbacks.append(lambda t:setattr(g.rotation_euler,'z',.56+.23*t if S==1 else .34-.18*t))
    return g

def pile(p,w,h,count,g=None):
    for _ in range(count):
        a=rnd(0,2*pi)
        z=random.random()**2
        x=w*(1-z)**.72*rnd(.52,1)
        o=coin((p[0]+x*cos(a),p[1]+.59*x*sin(a),p[2]+h*z),rnd(.27,.48),g,rnd(-.47,.47))
        o.rotation_euler.z=a

def glass():
    m=mat('Cristal',(.48,.91,1),.18,.1,.45)
    m.surface_render_method='BLENDED'
    n=m.node_tree.nodes
    f=n.new('ShaderNodeLayerWeight')
    ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=(.043,)*4
    ramp.color_ramp.elements[1].color=(.61,)*4
    m.node_tree.links.new(f.outputs['Facing'],ramp.inputs[0])
    m.node_tree.links.new(ramp.outputs[0],n.get('Principled BSDF').inputs['Alpha'])
    g=obj(Z)
    disc((0,0,2.93),3.32,3.5,m,g).visible_shadow=False
    for z in (-.54,6.4): ring((0,0,z),3.3,.062,ice,g,False)
    for x in (-3.06,2.84,3.04):
        link((x,-sqrt(11-x*x),1),(x,-sqrt(11-x*x),5.69),.042,white,g)
    return g

def hook():
    mark(globe((0,3.5,4.47),3.22),1,1)
    kid=boy((0,-4,.25),1.07,'rain')
    pile((0,0,-1),3,2.6,150)
    jar=glass()
    stop=cue('nunca')+.24
    rain=[]
    for j in range(224):
        x,y=rnd(-6,6),rnd(-3,3)
        if abs(x)<1.52: y=rnd(.4,3)
        rain.append((coin((x,y,0),rnd(.14,.36)),rnd(0,20),rnd(5,10)))
    dust=[ball(Z,.1,white) for _ in range(32)]
    counter=label('$82.000.000',(0,-4.3,6.48),5.48,number)
    shade=obj((0,0,-.12),counter,counter.data.copy())
    shade.data.materials[0]=ink
    shade.data.offset=.045
    unit=counter.scale.x
    finish=cue('dólares','fin')
    def state(t):
        q=min(t,stop)
        for o,z,v in rain:
            o.location.z=(z-v*q)%20-4
            o.rotation_euler=(z+q*3,v+q*2,z)
        jar.location.z=19*(1-ease((t-stop+.24)/.24))
        jar.hide_render=t<stop-.24
        kid.location.y=-4-.66*ease((t-stop+.24)/.27)
        f=ease((t-stop)/.54)
        for j,o in enumerate(dust):
            a=j*pi/16
            o.location=((3+2*f)*cos(a),(3+2*f)*sin(a),-.35+.6*sin(pi*f))
            scale(o,.36*sin(pi*f))
        amount=round(82000000*(1-(1-max(0,min(1,t/finish)))**3))
        counter.data.body='$0.01' if t<=0 else ('$'+format(amount,',').replace(',','.'))
        shade.data.body=counter.data.body
        scale(counter,unit*(1.6 if t<=0 else 1))
    callbacks.append(state)

def people():
    earth=globe((0,0,2.68),3.05)
    checks.append((earth,[(0,0,1),(0,0,-.75)]))
    kid=boy((0,-2,4.47),.74,'rich')
    for j in range(52):
        z=1-2*(j+.5)/52
        a=j*2.4
        v=V((sqrt(1-z*z)*cos(a),sqrt(1-z*z)*sin(a),z))
        person=scale(obj(v*1.024,earth),.105)
        person.rotation_euler=v.to_track_quat('Z','Y').to_euler()
        ball((0,0,.47),(.31,.29,.59),palette[j%5],person)
        ball((0,0,1.26),.402,skin,person)
        arm=obj((.23,0,.67),person)
        ball((0,0,.33),(.107,.107,.41),skin,arm)
        cash=coin(Z,.213)
        def throw(t,o=cash,h=arm,v=v,j=j):
            h.rotation_euler.y=.64+.57*sin(t*8+j)
            u=(t-cue('centavo')-.009*j)/.83
            o.hide_render=not 0<=u<=1
            p=earth.location+earth.rotation_euler.to_matrix()@(v*3.56)
            o.location=p.lerp(V((0,-1.6,5.75)),u)+V((sin(j)*2,-2,3))*sin(pi*u)
            o.rotation_euler.x=t*7+j
        callbacks.append(throw)

def cards():
    pile((0,0,-2),5,3.32,332)
    boy((0,-.6,1.17),.95,'party')
    for j in range(5):
        x=(j-2)*1.35
        g=mark(obj((x,-1.2,6.91-.107*x*x)),.65,.75)
        box(Z,(.646,.136,.765),palette[j],g)
        label(str(j+1),(0,-.19,0),.62 if j else .46,white,g)
        callbacks.append(lambda t,g=g,j=j:scale(g,pop((t-cue('cinco')-.112*j)/.25)))

def phone():
    boy((1.94,-.82,1.12),1,'phone')
    g=mark(obj((-1.66,0,3.94)),1.73,3.31)
    box(Z,(1.75,.29,3.34),ink,g)
    box((0,-.29,0),(1.59,.058,3.12),blue,g)
    ball((0,-.36,2.83),(.49,.04,.118),ink,g)
    callbacks.append(lambda t:setattr(g.rotation_euler,'y',.037*sin(54*t)))
    for j in range(9):
        card=obj(Z,g)
        box(Z,(1.49,.12,.383),palette[j%5],card)
        ball((-1.19,-.137,0),.144,red,card)
        label('+$0.01',(.16,-.166,0),2.04,white,card)
        def push(t,o=card,j=j):
            u=(t*4.4-j)%9
            o.location=(.18*sin(j+u),-.44-.252*u,-2.38+.605*u)
            scale(o,ease(u*2)*ease(9-u))
        callbacks.append(push)

def bank():
    boy((2.4,-1,1),.89,'bank')
    g=mark(obj((-1.17,0,4.02)),2.54,2.54)
    box((0,.39,0),(2.79,.61,2.98),navy,g)
    disc(Z,2.57,.45,steel,g,True)
    ring((0,-.48,0),2.26,.138,ice,g)
    ring((0,-.76,0),1.45,.105,navy,g)
    for j in range(16):
        a=j*pi/8
        ball((2*cos(a),-.48,2*sin(a)),.107,navy,g)
        if j%2==0: link((0,-.76,0),(1.46*cos(a),-.76,1.46*sin(a)),.082,navy,g)
        spike=shape('cone',(-2.55+j*.34,-.59,2.57),(.19,.21,rnd(.36,.92)),ice,g)
        spike.rotation_euler.x=pi
    ring((0,-1,.36),.57,.16,gold,g)
    box((0,-1.14,-.26),(.82,.26,.655),gold,g)
    ball((0,-1.41,-.19),(.169,.05,.238),ink,g)
    ribbon=obj((0,-1.63,0),g)
    box(Z,(2.48,.103,.48),red,ribbon)
    txt=label('CONGELADA',(0,-.164,0),4.31,white,ribbon)
    def slam(t):
        x=(t-cue('congelaría'))/.32
        ribbon.location.z=4.36*(1-ease(x))-1.13+.29*abs(sin(6*x))*ease(2-x) if x>0 else 13
        txt.hide_render=x<=0
    callbacks.append(slam)

def fees():
    boy((-.13,1.1,3.7),.826,'fee')
    puff((-.13,1.1,3.72),1.1)
    disc((0,0,.11),1.16,.18,navy)
    disc((0,0,1.84),.153,1.73,gold)
    arm=obj((0,-.5,3.36))
    box(Z,(2.23,.146,.107),steel,arm)
    ball((0,-.17,0),.26,gold,arm)
    for i in (-1,1):
        pan=obj(Z)
        disc(Z,1.46,.105,steel,pan)
        a=1.37 if i==1 else .604
        money=mark(obj(Z,pan),a,a)
        disc(Z,a,.191,red if i==1 else gold,money,True)
        ring((0,-.206,0),a*.92,.04,white,money)
        label('COMISIÓN' if i==1 else '1¢',(0,-.252,0),a*1.7,white if i==1 else ink,money)
        def tilt(t,i=i,p=pan,m=money,a=a):
            u=(t-cue('comisiones'))/.37
            angle=.54*pop((u-1)*1.6)
            arm.rotation_euler.y=angle
            p.location=(i*2.18*cos(angle),-.5,3.35-i*2.18*sin(angle))
            m.location.z=a+.109+(1-ease(u))*1.46*(i==1)
        callbacks.append(tilt)

def night():
    mark(globe((-.89,0,4.32),2.81,'night'),1,1)
    boy((2.39,-1,1.41),.93,'night')
    puff((2.39,-1,1.43))
    for j in range(94):
        ball((rnd(-9,9),rnd(6,11),rnd(-6,14)),rnd(.012,.056),white)
    for j in range(11):
        o=coin(Z,.195)
        def fail(t,o=o,j=j):
            u=(t*.72+j/11)%1
            o.location=(-2+3.5*u,-3.23,3.82+1.43*sin(pi*u)-7*u*u)
            o.rotation_euler.x=8*t+j
            o.hide_render=u<.04 or u>.98
        callbacks.append(fail)

def tax():
    boy((-2.1,-.2,1.16),1.1,'tax')
    box((0,0,.84),(5,2.6,.32),hair)
    pile((-.3,-.3,1.22),1.6,1.5,110)
    grab=obj(Z)
    mark(obj((0,0,2.5)),2.9,1.38)
    pile((1.17,-.49,1.23),1.89,2.71,194,grab)
    hand=obj((1.53,0,4.14))
    link((1,0,.51),(7,0,1.55),.822,navy,hand)
    link((.73,0,.45),(1.21,0,.54),.765,white,hand)
    ball(Z,(1.27,1,.67),skin,hand)
    for j in range(4):
        ball((-.96+.54*j,-.84,-.54),(.31,.39,.91),skin,hand).rotation_euler.y=.19
    ball((-1.21,.19,-.55),(.41,.45,.84),skin,hand)
    def take(t):
        u=t-cue('perderías')
        grab.location.x=7*ease((u-.35)/.89)
        hand.location=(1.53+grab.location.x+6*(1-ease((u+.71)/.85)),0,4.14-.71*ease(u/.31))
    callbacks.append(take)

def eiffel(x,y):
    g=obj((x,y,.54))
    checks.append((g,[(0,0,6.45),(-1,0,0),(1,0,0)]))
    for i in (-1,1):
        for k in (-1,1):
            prev=None
            for j in range(13):
                h=j*.466
                a=.077+.959*(1-j/13)**3
                p=(i*a,k*a,h)
                if prev:
                    link(prev,p,.075,navy,g)
                    link(prev,(-p[0],p[1],h),.035,navy,g)
                prev=p
            path([(cos(j*pi/24),k*.82,.83*sin(j*pi/24)) for j in range(25)],.084,navy,g)
    for a,h in ((.76,1.36),(.43,2.61),(.24,5.54)):
        box((0,0,h),(a,a,.096),steel,g)
    link((0,0,5.48),(0,0,6.38),.053,navy,g)
    ball((0,0,6.39),.092,sun,g)

def paris():
    for x in (-2.75,-.45): eiffel(x,1.4)
    pile((1.96,.52,.02),2.12,6.93,273)
    boy((-1.6,-2,1.5),.62,'wave')
    disc((-1.6,-2,.75),.75,.75,orange)
    box((0,0,-.11),(14,5,.19),green)
    box((0,-4,-.017),(14,1.88,.115),steel)
    for j in range(23):
        x=j*.77-8
        h=rnd(1,3)
        box((x,6,h/2),(.41,.62,h/2),white)
        shape('cone',(x,6,h+.29),(.71,.74,.59),blue)
        link((x,4,0),(x,4,1.3),.096,hair)
        ball((x,4,1.42),.67,green)
    for j in range(6):
        g=scale(obj(Z),.78)
        box((0,0,.51),(1.54,.56,.23),navy,g)
        box((1,0,1),(.543,.53,.647),palette[j%5],g)
        box((1,-.54,1.24),(.39,.046,.254),ice,g)
        box((-.57,0,.87),(1.02,.57,.34),palette[(j+1)%5],g)
        for x in (-1,.97):
            disc((x,-.557,.41),.373,.162,ink,g,True)
            disc((x,-.737,.41),.178,.045,steel,g,True)
        for k in range(16):
            coin((-1.31+.46*(k%4),0,1.23+.103*(k//4)),.29,g,.116)
        callbacks.append(lambda t,g=g,j=j:setattr(g,'location',((t*1.75+j*3.1)%18.6-9.3,-4,.09)))

def story():
    global width,center
    if S==2: people()
    elif S==3: cards()
    elif S==4: phone()
    elif S==5: bank()
    elif S==6: fees()
    elif S==7: night()
    elif S==8: tax()
    elif S==9: paris()
    elif S==10:
        boy((-2.41,-.43,.52),1.11,'proud')
        for x,a,n in [(-.11,.955,21),(2.43,1.32,128)]:
            for j in range(n):
                coin((x+.046*sin(j),0,.54+j*a*.236),a)
        mark(obj((-.11,0,2.8)),.96,2.4)
        disc((0,0,.22),5,.21,aqua)
    elif S==11:
        width,center=5.14,3.23
        boy((0,0,0),1,'talk')
        puff((0,0,.05),1.5)
        for j in range(68):
            x,y,z=rnd(-6,6),rnd(4,16),rnd(-4,11)
            o=coin((x,y,z),rnd(.17,.64),tilt=rnd(.6,1.71))
            ball((x,y+.21,z),rnd(.052,.225),sun)
            def float_coin(t,o=o,z=z):
                o.location.z=z+.37*sin(t*2+z)
                o.rotation_euler.y=t+z
            callbacks.append(float_coin)

if S==1: hook()
else: story()

def render(frame):
    sc.frame_set(frame)
    t=(frame-(total if N==12 else start))/30
    for fn in callbacks: fn(t)
    camera(t)
    r.filepath=str(output)
    bpy.ops.render.render(write_still=True)

folder=base/('prueba' if args.prueba else 'frames')
folder.mkdir(exist_ok=True)
if args.prueba:
    output=folder/f'{N:02}.png'
    render(min(end-1,start+round((end-start)*args.pct)))
else:
    for frame in range(start,end):
        output=folder/f'{frame:05}.jpg'
        if not output.exists(): render(frame)

