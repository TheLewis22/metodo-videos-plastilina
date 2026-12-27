"""Escribe film.js de un video nuevo: plantilla (cocodrilo/film.js) + las escenas de parts/.
Uso (desde videos-2d/):  python herramientas/build_film.py arenas herramientas/parts/arenas.js "TÍTULO" "PREGUNTA\\nFINAL" 5
El último número es la palabra de la línea final en la que aparece la pregunta."""
import sys
from pathlib import Path
AQUI = Path(__file__).parent
proj, part, title, cta, ctaw = sys.argv[1:6]
s=open(AQUI.parent/'cocodrilo'/'film.js', encoding='utf-8').read()
a=s.index('  // ---------------- the set: a riverbank ----------------')
b=s.index('  // ---------------- the cut list ----------------')
P=str(AQUI/'parts')+'/'
mid=open(part, encoding='utf-8').read()
steps=open(P+'common_steps.js', encoding='utf-8').read()
ctas=open(P+'common_cta.js', encoding='utf-8').read().replace("'¿TÚ HABRÍAS\\nHECHO ZIGZAG?'", "'"+cta+"'").replace("wordT('cta', 5)", f"wordT('cta', {ctaw})")
hs=open(P+'common_hs.js', encoding='utf-8').read()
mid=mid.replace('/*HS*/',hs).replace('/*STEPS*/',steps).replace('/*CTA*/',ctas)
s=s[:a]+mid+s[b:]
a=s.rindex('  function sceneHookLoop')
b=s.index('  Studio.film({')
loop=mid.split('/*LOOP*/')[1] if '/*LOOP*/' in mid else ''
s=s[:a]+s[b:]
s=s.replace("¿Qué harías si te persigue un cocodrilo?",title)
open(proj+'/film.js','w', encoding='utf-8').write(s)
