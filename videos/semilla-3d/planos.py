"""Lista de planos: (linea del guion, palabra donde empieza o None, funcion en video.py). Un plano = un decorado o encuadre."""
import json, unicodedata
from pathlib import Path
PPS = 12
PLANOS = [(1,None,'a1'),(2,None,'b1'),(3,None,'c1'),(3,'pero','c2'),(4,None,'d1'),(4,'veinte','d2'),(5,None,'e1'),(5,'casi','e2'),(6,None,'f1'),(6,'con','f2'),
 (7,None,'g1'),(8,None,'h1'),(8,'lado','h2'),(9,None,'i1'),(9,'pero','i2')]
_T = json.loads((Path(__file__).parent/'tiempos.json').read_text(encoding='utf-8'))
_c = lambda t: ''.join(c for c in unicodedata.normalize('NFD',t.lower()) if c.isalpha())
def inicio(n, w): return next(p['ini'] for p in _T['lineas'][n-1]['palabras'] if w is None or _c(p['t'])==w)
CORTES = [0]+[round(inicio(n,w)*PPS) for n,w,_ in PLANOS[1:]]+[-(-int(_T['duracion']*1000)*PPS//1000)]
assert all(b-a>=8 for a,b in zip(CORTES,CORTES[1:])), CORTES
if __name__=='__main__':
    for (n,w,f),a,b in zip(PLANOS,CORTES,CORTES[1:]): print(f,n,w,a,b,round((b-a)/PPS,2),'s')
