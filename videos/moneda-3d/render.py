"""python render.py            -> render completo (reanudable)
python render.py --prueba 0.2,0.8 [a1 c2 ...]  -> poses de prueba al 40 % y hoja_prueba.jpg
Para rehacer un plano: borra sus plasti/NNN.jpg y vuelve a lanzar."""
import os, subprocess, sys
from PIL import Image
from pathlib import Path
from planos import PLANOS, CORTES
B=os.environ.get("BLENDER",r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"); base=Path(__file__).parent; a=sys.argv[1:]; prueba='--prueba' in a
fr=a[a.index('--prueba')+1] if prueba else None; pide=[x for x in a if x in {f for _,_,f in PLANOS}]
def sana(i):   # sin memoria de video EEVEE guarda la imagen en negro, y si el proceso muere al guardar queda cortada: esas se apartan y se repiten
    f=base/f'plasti/{i:03}.jpg'
    if not f.exists(): return False
    try:
        with Image.open(f) as im:
            if max(im.convert('L').resize((27,48)).getdata())>40: return True
    except OSError: pass
    (base/'plasti_rotas').mkdir(exist_ok=True); f.replace(base/f'plasti_rotas/{i:03}.jpg'); return False
(base/'logs').mkdir(exist_ok=True); malos=[]; celdas=[]
for (n,_,f),c0,c1 in zip(PLANOS,CORTES,CORTES[1:]):
    if pide and f not in pide: continue
    if prueba: celdas+=[(f,c0+int(float(x)*(c1-c0-1))) for x in fr.split(',')]
    elif all(sana(i) for i in range(c0,c1)): continue
    env=dict(os.environ,PLANO=f,**({'POSES':fr,'PCT':'40'} if prueba else {}))
    faltan=lambda: 0 if prueba else sum(not sana(i) for i in range(c0,c1))
    nada=0
    while True:   # Blender 5.3 a veces se cierra a mitad de plano (fallo de EEVEE): se relanza mientras avance
        antes=faltan()
        with open(base/f'logs/{f}.txt','w',encoding='utf-8') as lg: subprocess.run([B,'-b','--factory-startup','-P',str(base/'video.py'),'--','--escena',str(n)],env=env,stdout=lg,stderr=subprocess.STDOUT)
        queda=faltan(); nada=nada+1 if queda>=antes else 0
        if prueba or not queda or nada==3: break   # tres intentos seguidos sin avanzar: fallo de verdad
        print(f,'relanzado, faltan',queda,flush=True)
    t=(base/f'logs/{f}.txt').read_text(encoding='utf-8',errors='replace'); ok='POSE' in t and 'Traceback' not in t and not faltan()
    if not ok: malos.append(f)
    print(f,'ok' if ok else 'FALLO: '+' | '.join(t.strip().splitlines()[-6:]),flush=True)
if prueba:
    from PIL import Image, ImageDraw
    W,H=324,576; cols=7; h=Image.new('RGB',(W*cols,H*-(-len(celdas)//cols)))
    for k,(f,i) in enumerate(celdas):
        p=base/f'plasti_prueba/{i:03}.jpg'
        if p.exists() and f not in malos: im=Image.open(p).resize((W,H)); ImageDraw.Draw(im).text((6,6),f,fill='white',stroke_width=2,stroke_fill='black',font_size=28); h.paste(im,(W*(k%cols),H*(k//cols)))
    h.save(base/'hoja_prueba.jpg',quality=88)
print('fallos:',malos or 'ninguno'); sys.exit(bool(malos))
