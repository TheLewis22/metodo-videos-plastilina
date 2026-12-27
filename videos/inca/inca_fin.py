# Cierre comun: arma la escena N, anima y renderiza poses (12/s) en plasti/NNN.jpg
AGARRA=[]   # (objeto, mano 0/1, desfase): objetos que siguen la mano del chico
CL,est=globals()[f'e{N}']()
CL.sort(key=lambda c:c[0]); CL=[c for k,c in enumerate(CL) if k==len(CL)-1 or CL[k+1][0]-c[0]>.1]
bpy.context.view_layer.update()
NUBES=[(o,o.location.copy()) for o in bpy.data.objects if o.name.startswith('nube')]
camara(H=9.6,cz=3.5,alto=1.6,fstop=.8); cm=sc.camera; CAM=cm.location.copy(); ROT=cm.rotation_euler.copy()
calidad(); ev.taa_render_samples=48
ULT=len(lines)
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
            bpy.context.view_layer.update(); n='ID'
            for o,m,off in AGARRA: o.location=chico.base.matrix_world@V((k['m'+n[m]+'x'],k['m'+n[m]+'y']-.15,k['m'+n[m]+'z']+.1))+V(off)
    u=ease(t/DUR); s=SAC[0]
    if N==1: x,y=.3*sin(t*.5+1),1.1*u            # bucle: la escena final acaba donde empieza la 1
    elif N==ULT: x,y=.3*sin((t-DUR)*.5+1),1.1*(1-u)
    else: x,y=.3*sin(t*.5+N),(1.1*u if N%2 else 1.1*(1-u))
    cm.location=CAM+V((x+J(1)*s,y,J(1)*s)); cm.rotation_euler=ROT

out=base/'plasti'; out.mkdir(exist_ok=True); r.image_settings.file_format='JPEG'; r.image_settings.quality=95
lista=[int(x) for x in os.environ['POSES'].split(',')] if 'POSES' in os.environ else range(C1-C0)
if 'PCT' in os.environ: r.resolution_percentage=int(os.environ['PCT']); out=base/'plasti_prueba'; out.mkdir(exist_ok=True)
for i in lista:
    if i>=C1-C0: continue
    t0=time.time(); estado(i); r.filepath=str(out/f'{C0+i:03}.jpg'); bpy.ops.render.render(write_still=True); print(f'POSE {C0+i}: {time.time()-t0:.1f} s',flush=True)
