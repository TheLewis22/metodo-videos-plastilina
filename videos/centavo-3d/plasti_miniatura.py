"""Miniatura 1280x720 en plastilina: mismo decorado de la escena 1, encuadre horizontal."""
from pathlib import Path
_t=(Path(__file__).parent/'plastilina.py').read_text(encoding='utf-8')
exec(_t[:_t.index("if 'POSES' in os.environ")],globals())
estado(4); k=dict(BASE,**ARRIBA); k.update(x=1.75,y=-2.6,s=1.05,o=1,ojo=1.2,iris=.8,ceja=.15,mz=.04); chico.pose(k,1)
cont.hide_render=sombra.hide_render=golosa.hide_render=True; heap.location=(1.6,1.5,-.42); heap.scale=(1.25,)*3; tierra.location.x=1.9
for o,x,y,*_ in LLUVIA:
    if abs(o.location.x-1.75)<1.5 and y<.6: o.hide_render=True
r.resolution_x,r.resolution_y=1280,720; r.resolution_percentage=150
cm.location=(0,-19,4.4); cm.rotation_euler=(V((0,0,2.35))-cm.location).to_track_quat('-Z','Y').to_euler(); cm.data.lens=62; cm.data.dof.focus_distance=16.3
r.image_settings.file_format='PNG'; r.filepath=str(base/'prueba'/'mini_plasti.png'); bpy.ops.render.render(write_still=True)
