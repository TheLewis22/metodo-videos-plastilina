"""Gancho en plastilina, animado en doses (24 fps, 12 poses/s).
ESTILO=3 blender -b --factory-startup -P plastilina.py -- --escena 1
POSES="0,20,33" renderiza solo esas poses. Salida: plasti/000.jpg ... (una por pose)"""
import os, sys, wave
from pathlib import Path
import numpy as np
os.environ['ESTILO']='3'
_s=(Path(__file__).parent/'estilos.py').read_text(encoding='utf-8')
exec(_s[:_s.index('# ---------- estilos ----------')],globals())
PPS,DUR=12,5.0

# ---------- materiales con "boil": el ruido cambia un poco en cada pose ----------
for k,m in M.items():
    setm(m,Roughness=.52,Subsurface_Weight=.12,Subsurface_Scale=.06,Specular_IOR_Level=.4)
    bump(m,[('noise',3.5,1.1),('huella',9,.07),('noise',38,.12)],.12 if k in ('eye','pupil','iris') else .5,.06)
for k in ('eye','pupil','iris'): setm(M[k],Roughness=.25)
setm(M['num'],Emission_Strength=.18)
M['cuero']=mat('cuero',rgb('#17151B'),rough=.33); bump(M['cuero'],[('noise',5,1),('noise',30,.15)],.45,.05); M['cierre']=mat('cierre',rgb('#C9CED6'),metal=.8,rough=.3)
papel=mat('papel',rgb('#F0A878'),rough=.9); bump(papel,[('noise',60,1)],.12,.02)
RUIDO=[]; ONDA=[]
for m in M.values():
    for n in m.node_tree.nodes:
        if n.type=='TEX_NOISE': n.noise_dimensions='4D'; RUIDO.append(n)
        if n.type=='TEX_WAVE': ONDA.append(n)
bultos=bpy.data.textures.new('bultos','CLOUDS'); bultos.noise_scale=.45
mueve=obj(Z,name='boil')   # origen del ruido de volumen

# ---------- piezas ----------
def malla(parts,m):
    b=bmesh.new()
    for p in parts:
        rr=(p[1],)*3 if isinstance(p[1],(int,float)) else p[1]
        rot=p[2] if len(p)>2 else (0,0,0)
        bmesh.ops.create_icosphere(b,subdivisions=3,radius=1,matrix=Matrix.Translation(p[0])@Euler(rot).to_matrix().to_4x4()@Matrix.Diagonal((*rr,1)))
    d=bpy.data.meshes.new('p'); b.to_mesh(d); b.free(); d.materials.append(m); return d
def pieza(parts,m,vox,smooth,parent=None,bulto=.05):
    o=obj(Z,parent,malla(parts,m),'pieza')
    q=o.modifiers.new('R','REMESH'); q.mode='VOXEL'; q.voxel_size=vox; q.use_smooth_shade=True
    q=o.modifiers.new('S','SMOOTH'); q.factor=.5; q.iterations=smooth
    q=o.modifiers.new('B','DISPLACE'); q.texture=bultos; q.strength=bulto; q.mid_level=.5; q.texture_coords='OBJECT'; q.texture_coords_object=mueve
    return o
def cambia(o,parts):
    viejo=o.data; o.data=malla(parts,viejo.materials[0]); bpy.data.meshes.remove(viejo)

class Chico:
    def __init__(s,size):
        s.size=size; s.root=R_=obj(Z)
        sk,sh=M['skin'],M['shirt']
        L=[((0,.02,1.02),(.43,.31,.24))]
        for i in (-1,1): L+=chain((i*.2,0,.95),(i*.27,-.02,.55),.235,.2)+chain((i*.27,-.02,.55),(i*.29,0,.2),.2,.205)
        pieza(L,M['jeans'],.03,5,R_)
        for i in (-1,1):
            pieza(chain((i*.29,.08,.1),(i*.33,-.32,.07),.17,.185)+[((i*.29,.1,.17),.15)],M['shoe'],.025,4,R_)
            pieza([((i*.31,-.12,-.03),(.215,.4,.075))],M['sole'],.025,2,R_,.03)
        # tronco: se inclina desde la cintura
        s.tronco=T=obj((0,0,1.1),R_)
        s.base=obj((0,0,-1.1),T)
        pieza([((0,0,1.72),(.41,.29,.3)),((0,-.02,1.38),(.45,.335,.34)),((0,-.01,1.14),(.455,.335,.14))]+[((i*.3,0,1.84),.17) for i in (-1,1)],sh,.028,7,s.base)
        for i in (-1,1): pieza(chain((i*.2,-.06,2.02),(i*.05,-.3,1.9),.075,.05)+chain((i*.2,-.06,2.02),(i*.12,.17,2.04),.075,.07),M['collar'],.022,3,s.base,.02)
        for k in range(2): ell((0,-.345,1.76-.14*k),(.026,.016,.026),M['shoe'],s.base)
        pieza(chain((0,0,1.9),(0,0,2.15),.145,.14),sk,.03,3,s.base,.02)
        s.brazo=[pieza(chain((i*.4,0,1.8),(i,0,1.8),.12,.12),sk,.022,5,s.base,.035) for i in (-1,1)]
        s.manga=[pieza(chain((i*.4,0,1.8),(i*.7,0,1.8),.19,.2),M['cuero'],.026,5,s.base) for i in (-1,1)]
        CH_=[]
        for z,ax,ay in ((1.06,.47,.35),(1.2,.48,.36),(1.36,.48,.36),(1.52,.47,.34),(1.68,.45,.32),(1.82,.42,.27)):
            for k in range(25):
                a=-pi/2+.52+(2*pi-1.04)*k/24; CH_.append(((ax*cos(a),ay*sin(a),z),.1))
        pieza(CH_,M['cuero'],.028,4,s.base,.03)
        for i in (-1,1):   # solapas y cierre
            pieza(chain((i*.2,.08,2.03),(i*.3,-.3,1.84),.1,.1)+chain((i*.3,-.3,1.84),(i*.25,-.4,1.6),.1,.045),M['cuero'],.022,3,s.base,.02)
            path([(i*.2,-.435,1.02),(i*.2,-.44,1.3),(i*.22,-.43,1.55)],.018,M['cierre'],s.base)
        # cabeza (gira desde el cuello)
        s.cab=h=obj((0,-.02,2.2),s.base); hh=obj((0,0,.66),h)
        H=[((0,.04,.14),(.92,.86,.82)),((0,-.1,-.33),(.7,.64,.5)),((0,-.09,-.1),(.84,.75,.6)),((0,-.35,-.6),(.28,.22,.17))]
        for i in (-1,1): H+=[((i*.43,-.46,-.28),(.28,.24,.24)),((i*.9,.04,-.06),(.13,.1,.2)),((i*.97,0,0),(.1,.06,.14))]
        pieza(H,sk,.035,9,hh)
        ell((0,-.87,-.17),(.12,.115,.1),sk,hh)
        s.ojo,s.iris,s.parp,s.ceja=[],[],[],[]
        for i in (-1,1):
            ell((i*.97,-.06,-.04),(.055,.04,.1),M['cheek'],hh); ell((i*.5,-.655,-.3),(.14,.03,.07),M['cheek'],hh,(0,0,i*.6))
            e=obj((i*.315,-.715,.1),hh); e.rotation_euler=(.04,0,i*.3); s.ojo.append(e)
            ell(Z,(.25,.14,.33),M['eye'],e)
            ir=obj(Z,e); s.iris.append(ir)
            ell((0,-.095,0),(.165,.06,.19),M['iris'],ir); ell((0,-.128,0),(.1,.036,.115),M['pupil'],ir)
            ell((-.06,-.165,.085),(.05,.018,.06),M['eye'],ir); ell((.06,-.163,-.08),(.026,.012,.028),M['eye'],ir)
            p=obj((i*.315,-.715,.1),hh); p.rotation_euler=(.04,0,i*.3); s.parp.append(p)
            ell(Z,(.26,.15,.29),sk,p); path([(.21*cos(a),-.135+.06*cos(a)**2*.9,-.05-.09*sin(a)) for a in [pi*k/12 for k in range(13)]],.022,M['brow'],p)
            c=obj((i*.34,-.80,.57),hh); s.ceja.append(c)
            pieza([((i*(-.18+.09*k),.02*k*k*.8,.04*sin(pi*k/4)),(.08,.048,.05)) for k in range(5)],M['brow'],.018,2,c,.015)
        # bocas de repuesto, como en stop motion
        s.boca=b=obj((0,-.765,-.44),hh); b.rotation_euler.x=.25
        ell(Z,(1,.1,1),M['mouth'],b); ell((0,-.06,-.5),(.62,.05,.4),M['tongue'],b); s.dientes=ell((0,-.07,.7),(.6,.04,.2),M['eye'],b)
        s.sonrisa=path([(x/100,-.835+.35*(x/100)**2,-.42+.9*(x/100)**2) for x in range(-26,27,2)],.034,M['mouth'],hh)
        s.triste=path([(x/100,-.82+.35*(x/100)**2,-.40-1.5*(x/100)**2) for x in range(-20,21,2)],.034,M['mouth'],hh)
        R=[((0,.2,.32),(.95,.84,.72)),((0,.35,0),(.82,.66,.72))]
        for i in (-1,1): R+=chain((i*.84,-.06,.45),(i*.89,-.2,.06),.17,.055)
        for k in range(8):
            x=-.72+.2*k
            R+=chain((x-.16,-.2-.2*(1-x*x),.97-.3*x*x),(x+(.2,.06,.28,.1)[k%4],-.76+.30*x*x,(.70,.84,.74,.9)[k%4]-.26*x*x),.175,.03,10)
        for k in range(6):
            an=pi*(k+.5)/6; x=cos(an)*.62
            R+=chain((x,-.12,.80-.25*abs(x)),(x*1.2+.24,-.2+.22*(k%2),.98+.24*sin(an)-.15*abs(x)+.09*(k%2)),.25,.035,9)
        pieza(R,M['hair'],.024,2,hh,.03)
    def mano(s,i,H,codo):
        """Dos huesos: hombro -> codo -> mano H, con el codo hacia `codo`."""
        j=(i+1)//2; S=V((i*.4,0,1.8)); H=V(H); l1,l2=.55,.62
        d=H-S; D=min(d.length,l1+l2-.01); d=d.normalized(); H=S+d*D
        x=(l1*l1-l2*l2+D*D)/(2*D); p=V(codo)-d*V(codo).dot(d); E_=S+d*x+p.normalized()*sqrt(max(0,l1*l1-x*x))
        f=(H-E_).normalized(); lado=f.cross(V((0,-1,.15)))
        if lado.length<.2: lado=V((1,0,0))
        lado=lado.normalized()*(1 if f.cross(V((0,-1,0))).x*i>=0 else -1)*1
        A=chain(S,E_,.13,.115)+chain(E_,H,.115,.095)
        A+=[(tuple(H+f*.06),.125),(tuple(H+f*.11+lado*.06),.085),(tuple(H+f*.11-lado*.06),.085)]
        for u,l in ((-.15,.2),(-.04,.27),(.075,.26),(.175,.17)):
            A+=chain(H+f*.14+lado*u*.7,H+f*(.14+l)+lado*u*1.6,.06,.052,6)
        A+=chain(H+f*.03-lado*.08,H+f*.15-lado*.27,.064,.054,6)
        cambia(s.brazo[j],A)
        cambia(s.manga[j],chain((i*.3,0,1.83),S,.19,.2,4)+chain(S,E_,.2,.19)+chain(E_,E_.lerp(H,.8),.19,.18)+[(tuple(E_.lerp(H,.8)),.2)])
    def pose(s,k,a):
        """k: valores interpolados; a: apertura de boca 0..1"""
        q=k['s']; s.root.location=(k['x'],k['y'],k['z']); s.root.rotation_euler.z=k['giro']
        s.root.scale=(s.size/sqrt(q),s.size/sqrt(q),s.size*q)
        s.tronco.rotation_euler=(k['incl'],k['lado'],0); s.cab.rotation_euler=(k['cx'],k['cy'],k['cz'])
        for i in (-1,1):
            n='I' if i<0 else 'D'; s.mano(i,(k['m'+n+'x'],k['m'+n+'y'],k['m'+n+'z']),(i,.35,-.8))
        cerrado=k['ojo']<.3
        for j,i in enumerate((-1,1)):
            s.ojo[j].scale=(1,1,.0001) if cerrado else (1+.12*(k['ojo']-1),1,k['ojo'])
            s.parp[j].scale=(1,)*3 if cerrado else (.0001,)*3
            s.iris[j].location=(k['mx']-i*.03,0,k['mz']); s.iris[j].scale=(k['iris'],1,k['iris']/max(.3,k['ojo']))
            s.ceja[j].location.z=.57+k['ceja']; s.ceja[j].location.y=-.80+.45*max(0,k['ceja']); s.ceja[j].rotation_euler.y=i*k['pena']
        triste=k['animo']>.5; abre=a>.12 or k['o']>.3
        s.sonrisa.hide_render=triste or abre; s.triste.hide_render=not triste or abre
        an,al=(.14,.05+.15*a) if triste else (.19+.05*a,.07+.19*a)
        an,al=an+(.15-an)*k['o'],al+(.21-al)*k['o']
        s.boca.scale=(an,1,al) if abre else (.0001,)*3
        s.dientes.hide_render=triste or k['o']>.3

# ---------- actuacion ----------
cw={clean(w['t']):w['ini'] for w in lines[0]['palabras']}
fin_dolares=next(w['fin'] for w in lines[0]['palabras'] if clean(w['t'])=='dolares')
G=cw['nunca']+.12           # golpe de la vitrina
BONK=1.0                    # moneda que rebota en la cabeza
BASE=dict(x=-.25,y=-1.9,z=0,giro=0,s=1,incl=0,lado=0,cx=-.06,cy=0,cz=0,mIx=-1.15,mIy=-.45,mIz=2.35,mDx=1.15,mDy=-.45,mDz=2.35,
          ojo=1.05,mx=0,mz=.03,iris=1,ceja=.06,pena=.12,animo=0,o=0)
ABAJO=dict(mIx=-.95,mIz=1.75,mDx=.95,mDz=1.75)
ARRIBA=dict(mIx=-1.0,mIz=2.72,mDx=1.0,mDz=2.72)
VIDRIO=dict(x=-1.72,y=-1.75,z=0,giro=1.02,mIx=-.28,mIy=-1.08,mIz=2.0,mDx=.36,mDy=-1.08,mDz=2.08)
CLAVES=[(0,dict(BASE,**ARRIBA,s=1.05,z=.12,o=1,ojo=1.15,ceja=.12,mz=.07)),          # arranca ya en accion
 (.17,dict(BASE,**ABAJO,s=.88)),(.33,dict(BASE,**ARRIBA,s=1.1,z=.5,lado=.07,cy=.08)),(.5,dict(BASE,**ARRIBA,s=.9,lado=.04)),
 (.67,dict(BASE,**ABAJO,s=.95,lado=-.05)),(.83,dict(BASE,**ARRIBA,s=1.06,z=.28,lado=-.07,cy=-.08,mz=.08)),
 (BONK-.02,dict(BASE,s=1.0,mz=.09,cx=-.12)),(BONK+.08,dict(BASE,**ABAJO,s=.82,cx=.16,ojo=.1,ceja=-.04)),                 # !bonk!
 (BONK+.25,dict(BASE,**ABAJO,s=1.07,cx=-.05,cy=.16,ojo=1.15,mz=.08,ceja=.12)),(BONK+.42,dict(BASE,**ARRIBA,s=.97,cy=-.05)),
 (1.67,dict(BASE,**ABAJO,s=.9,lado=.05)),(1.83,dict(BASE,**ARRIBA,s=1.09,z=.42,lado=-.06,cy=-.07)),(2.0,dict(BASE,**ARRIBA,s=.91)),
 (2.25,dict(BASE,s=1.0,cz=.12,mx=.04)),
 (G-.42,dict(BASE,**ABAJO,s=.97,cx=-.2,mz=.11,ojo=1.1,ceja=.1,pena=.3,o=.6)),                                            # ve algo arriba
 (G-.14,dict(BASE,**ABAJO,s=.84,cx=-.26,mz=.12,ojo=1.2,iris=.8,ceja=.15,pena=.38,o=1,animo=1)),                         # anticipacion
 (G+.02,dict(BASE,x=-.6,s=1.16,z=.42,mIx=-1.1,mIz=2.6,mDx=1.1,mDz=2.6,ojo=1.3,iris=.62,ceja=.2,pena=.2,o=1,animo=1,mx=.05)),   # salto del susto
 (G+.2,dict(BASE,**ABAJO,x=-1.4,z=.45,s=1.06,giro=.25,ojo=1.25,iris=.65,ceja=.18,pena=.3,o=1,animo=1,mx=.07)),
 (G+.34,dict(BASE,**ABAJO,x=-1.72,y=-1.75,s=.82,giro=.45,ojo=1.1,iris=.8,pena=.4,animo=1,mx=.07)),
 (G+.5,dict(BASE,x=-1.72,y=-1.75,s=1.02,giro=.8,mIx=-.4,mIy=-.7,mIz=2.2,mDx=.5,mDy=-.7,mDz=2.2,pena=.4,animo=1,mx=.06)),
 (G+.64,dict(BASE,**VIDRIO,s=.96,incl=.1,pena=.42,animo=1,mx=.05)),                                                    # manos al vidrio
 (G+.8,dict(BASE,**VIDRIO,s=1.02,incl=.04,pena=.44,animo=1,mx=.05,cx=-.1)),(G+.95,dict(BASE,**VIDRIO,s=.96,incl=.11,pena=.45,animo=1,mx=.05)),
 (G+1.14,dict(BASE,**VIDRIO,s=.98,incl=.05,cz=-.5,ojo=.1,pena=.5,ceja=.02,animo=1)),                                     # parpadea y nos mira
 (G+1.3,dict(BASE,**VIDRIO,s=1.0,incl=.03,cz=-1.0,cx=.02,ojo=1.05,pena=.55,ceja=.06,animo=1,mx=-.02,mz=0)),
 (G+1.6,dict(BASE,**VIDRIO,s=.95,incl=.05,cz=-1.0,cx=.1,cy=.1,ojo=.95,pena=.58,ceja=.05,animo=1,mz=.02)),(DUR+.1,dict(BASE,**VIDRIO,s=.93,incl=.06,cz=-1.0,cx=.14,cy=.13,ojo=.9,pena=.6,ceja=.04,animo=1,mz=.03))]
for a,b in zip(CLAVES,CLAVES[1:]): assert a[0]<b[0],(a[0],b[0])
# escena 12 (t<0): mismo decorado; acaba exactamente en la pose 0 de la escena 1
QUIETO=dict(mIx=-.82,mIy=-.3,mIz=1.05,mDx=.82,mDy=-.3,mDz=1.05)
SENALA=dict(mIx=-.82,mIy=-.3,mIz=1.05,mDx=.7,mDy=-.75,mDz=2.5)
_a,_f=lines[11]['palabras'],ceil(data['duracion']*PPS)-1
def q12(w): return next(p['ini'] for p in _a if clean(p['t'])==w)-_f/PPS
ANTES=[(-3.2,dict(BASE,**QUIETO,s=.95)),(q12('recuerda')+.12,dict(BASE,**SENALA,s=1.06,ceja=.13,cy=.08)),(q12('recuerda')+.45,dict(BASE,**SENALA,s=.98,ceja=.1,cy=.1)),
 (q12('si')+.05,dict(BASE,**QUIETO,s=.95,cx=.04)),(q12('persona')+.1,dict(BASE,s=1.03,cz=-.35,mx=-.05)),(q12('mundo')+.1,dict(BASE,s=1.0,cz=.35,mx=.05)),
 (q12('manda')+.1,dict(BASE,**QUIETO,s=1.0,mz=.09,cx=-.16,o=.3)),(-.2,dict(BASE,**ABAJO,s=.84,mz=.1,cx=-.2,o=.6)),CLAVES[0]]
for a,b in zip(ANTES,ANTES[1:]): assert a[0]<b[0],(a[0],b[0])
CLAVES=ANTES[:-1]+CLAVES
def actua(t):
    for (a,p),(b,q) in zip(CLAVES,CLAVES[1:]):
        if t<=b:
            tr=min(b-a,.4) if t<0 else b-a; u=ease((t-b+tr)/tr); return {k:p[k]+(q[k]-p[k])*u for k in p}
    return CLAVES[-1][1]

w=wave.open(str(base/'narracion.wav')); SRW=w.getframerate(); voz=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float); w.close()
def boca(t):
    if t<0:
        t+=_f/PPS
        if t>lines[11]['fin']-.05: return 0
    elif t>lines[0]['fin']: return 0
    x=voz[max(0,int((t-.02)*SRW)):int((t+.07)*SRW)]; return float(np.clip((np.sqrt((x**2).mean())-500)/4500,0,1)) if len(x) else 0

# ---------- escenario ----------
chico=Chico(1.05)
CX,CY,RV=.95,.35,1.95       # centro y radio de la vitrina
heap=obj(Z); antes=set(bpy.data.objects); monton((CX,CY,0),1.72,2.25,230,.3)
MONT=[o for o in bpy.data.objects if o not in antes]
for o in MONT: o.parent=heap
for _ in range(85):
    x,y=rnd(-3.6,3.6),rnd(-9.5,-1.2)
    if abs(x+.25)<.75 and abs(y+1.9)<.8 or (x<-.6 and y>-2.6): continue
    moneda((x,y,.05),rnd(.2,.3),(rnd(-.12,.12),rnd(-.12,.12),rnd(0,6)))
SUELO=[(o,o.rotation_euler.copy(),o.scale.copy()) for o in bpy.data.objects if o.name.startswith('centavo')]
tierra=globo((-.2,6.8,4.6),3.3)
antes=set(bpy.data.objects); nubes(8); NUBES=[(o,o.location.copy()) for o in bpy.data.objects if o not in antes]
# lluvia: el padre estira todas las monedas en vertical sin deformar las posiciones
estira=obj(Z); LLUVIA=[]
while len(LLUVIA)<96:
    x,y=rnd(-3.9,3.9),rnd(-2.6,3.0)
    if abs(x)<3.1 and y<.4: continue
    o=moneda(Z,rnd(.19,.31),Z); o.parent=estira; LLUVIA.append((o,x,y,rnd(0,12),rnd(5.5,8.5),V((rnd(0,6),rnd(0,6),rnd(0,6))),rnd(2,6)))
golosa=moneda(Z,.3,Z)        # la del rebote
cont=contador((0,-.9,5.38),5.0); sombra=cont.children[0]; UNI=cont.scale.x

vid=bpy.data.materials.new('vidrio'); vid.use_nodes=True; vid.surface_render_method='BLENDED'; vid.use_backface_culling=False
n,LK=vid.node_tree.nodes,vid.node_tree.links; pr=n['Principled BSDF'].inputs
pr['Base Color'].default_value=(.75,.93,1,1); pr['Roughness'].default_value=.06; pr['Emission Color'].default_value=(.7,.92,1,1); pr['Emission Strength'].default_value=.25
lw=n.new('ShaderNodeLayerWeight'); ra=n.new('ShaderNodeValToRGB'); ra.color_ramp.elements[0].color=(.05,)*4; ra.color_ramp.elements[0].position=.35; ra.color_ramp.elements[1].color=(.75,)*4
LK.new(lw.outputs['Facing'],ra.inputs[0]); LK.new(ra.outputs[0],pr['Alpha'])
jar=obj((CX,CY,0)); b=bmesh.new(); alto=3.0
perfil=[(RV,0),(RV,alto*.5),(RV,alto)]+[(RV*cos(a*pi/24),alto+RV*.62*sin(a*pi/24)) for a in range(1,12)]+[(.02,alto+RV*.62)]
anillos=[[b.verts.new((rr*cos(j*pi/36),rr*sin(j*pi/36),z)) for j in range(72)] for rr,z in perfil]
for p,q in zip(anillos,anillos[1:]):
    for j in range(72): b.faces.new((p[j],p[(j+1)%72],q[(j+1)%72],q[j])).smooth=True
d=bpy.data.meshes.new('campana'); b.to_mesh(d); b.free(); d.materials.append(vid); cam_=obj(Z,jar,d,'campana'); cam_.visible_shadow=False
blanco=mat('brillo',(1,1,1),glow=.9)
ring((0,0,.03),RV,.06,blanco,jar,False); ell((0,0,alto+RV*.62+.17),.2,blanco,jar)
POLVO=[(ell(Z,.2,M['cloud']),j*2*pi/18+rnd(-.1,.1),rnd(.7,1.2)) for j in range(18)]

b=bmesh.new(); pts=[(y,-.09) for y in (-16,-6,4)]+[(4+6*sin(a*pi/16),5.91-6*cos(a*pi/16)) for a in range(1,9)]+[(10,24)]
vs=[[b.verts.new((x,y,z)) for y,z in pts] for x in (-22,22)]
for a in range(len(pts)-1): b.faces.new((vs[0][a],vs[1][a],vs[1][a+1],vs[0][a+1])).smooth=True
d=bpy.data.meshes.new('ciclo'); b.to_mesh(d); b.free(); d.materials.append(papel); obj(Z,None,d)
cielo('#F0A878','#F0A878',(.30,.28,.30))
area((-6,-8,10),(0,0,2),2100,(1,.88,.72),2.2); area((7,-7,4),(0,0,2.5),480,(.75,.85,1),5,False); area((3,3.5,9),(0,0,4),500,(1,.85,.7),2)
camara(H=12.5,cz=2.3,alto=2.6,fstop=.7); cm=sc.camera; CAM=cm.location.copy(); ROT=cm.rotation_euler.copy()
calidad(); ev.taa_render_samples=48

# ---------- estado por pose ----------
def estado(i):
    t=i/PPS; j=random.Random(i*977+5); J=lambda a:j.uniform(-a,a)
    for q in RUIDO: q.inputs['W'].default_value=J(.05)
    for q in ONDA: q.inputs['Phase Offset'].default_value=J(.35)
    mueve.location=(J(.025),J(.025),J(.025))
    k=actua(t); k['cx']+=J(.012); k['cy']+=J(.012); chico.pose(k,boca(t))
    for o,rot,esc in SUELO:
        o.rotation_euler=(rot.x+J(.02),rot.y+J(.02),rot.z+J(.015))
    heap.location.z=-.42-1.2*(1-ease(t/2.4))                 # el monton crece
    tierra.rotation_euler=(.25+J(.004),0,1.25+.16*t); tierra.scale=(3.3*(1+J(.004)),)*3
    for o,p in NUBES: o.location=p+V((.18*sin(t*.9+p.x),0,J(.015)))
    hielo=max(0,t-G); tq=min(t,G); ez=1.2 if t<G else (.82 if hielo<.09 else 1.08 if hielo<.17 else 1)   # estira al caer, aplasta al congelar
    estira.scale=(1/sqrt(ez),1/sqrt(ez),ez)
    for o,x,y,z,v,r0,g in LLUVIA:
        zz=(z-v*tq)%12-1.2; o.location=(x*sqrt(ez),y*sqrt(ez),(zz+J(.012))/ez); o.rotation_euler=(r0.x+g*tq+J(.03),r0.y+g*.6*tq+J(.03),r0.z)
    # moneda que rebota en la cabeza
    u=t-BONK; tope=4.5
    golosa.location=(-.2,-2,tope+7*max(0,-u)) if u<0 else (-.2+2.3*u,-2.3-1.4*u,tope+4.6*u-9.5*u*u)
    golosa.rotation_euler=(1.2+9*u,0,.4); golosa.hide_render=u>1.1 or t<0
    golosa.scale=(.36,.36,.3) if abs(u)<.05 else (.3,.3,.5)
    f=max(0,min(1,t/fin_dolares)); val=82e6*(1-(1-f)**3)
    cont.data.body='$0.01' if i<=0 else '$'+format(round(val),',').replace(',','.'); sombra.data.body=cont.data.body
    pulso=1.5 if i<=0 else 1+(.05 if f<1 and i%2 else 0)+(.16*max(0,1-abs(t-fin_dolares-.06)/.14))
    cont.scale=(UNI*pulso*(1+J(.006)),UNI*pulso*(1+J(.01)),UNI*pulso); cont.rotation_euler=(ROT.x,J(.008),0)
    # vitrina: asoma, cae, aplasta, rebota
    if t<G-.3: jar.location.z=14; e=1
    elif t<G-.1: jar.location.z=7.4+J(.06); e=1
    elif t<G-.005: jar.location.z=3.4; e=1.18
    else: jar.location.z=.22 if .13<hielo<.22 else 0; e=.86 if hielo<.09 else 1.05 if hielo<.2 else 1
    jar.scale=(1/sqrt(e),1/sqrt(e),e)
    for o,a,v in POLVO:
        p=hielo/.5; o.hide_render=not 0<hielo<.5
        dist=RV+.15+1.2*v*ease(p); o.location=(CX+dist*cos(a),CY+dist*sin(a),.12+.5*v*sin(pi*min(1,p))); scale(o,max(.001,(.1+.26*v)*(1-p)))
    sac=.16*exp(-9*hielo) if t>=G else 0
    cm.location=CAM+V((.35*sin(t*.5)-.1+J(1)*sac,.9*ease(t/DUR),J(1)*sac)); cm.rotation_euler=ROT
    cont.location.x=cm.location.x-CAM.x   # el contador sigue a la camara: siempre centrado

if 'POSES' in os.environ: lista=[int(x) for x in os.environ['POSES'].split(',')]
elif N==12: lista=range(round(lines[11]['ini']*PPS)-_f,1)
else: lista=range(round(lines[1]['ini']*PPS))
out=base/('plasti_prueba' if 'PCT' in os.environ else 'plasti'); out.mkdir(exist_ok=True); r.resolution_percentage=int(os.environ.get('PCT',100))
r.image_settings.file_format='JPEG'; r.image_settings.quality=95
for i in lista:
    t0=time.time(); estado(i); r.filepath=str(out/f'{i+(_f if N==12 else 0):03}.jpg'); bpy.ops.render.render(write_still=True); print(f'POSE {i}: {time.time()-t0:.1f} s',flush=True)
