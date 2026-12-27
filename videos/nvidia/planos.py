"""Lista de planos: (linea del guion, palabra donde empieza o None, funcion en video.py). Un plano = un decorado o encuadre."""
import json, re, unicodedata
from pathlib import Path
PPS = 12
PLANOS = [(1,None,'a1'),(1,'mirando','a2'),(2,None,'b1'),(2,'la','b2'),(3,None,'c1'),(3,'treinta','c2'),(3,'hoy','c3'),(4,None,'d1'),(4,'tus','d2'),(4,'y','d3'),
 (5,None,'e1'),(5,'funcionan','e2'),(5,'si','e3'),(5,'todo','e4'),(6,None,'f1'),(6,'una','f2'),(7,None,'g1'),(7,'tus','g2'),(8,None,'h1'),(9,None,'i1'),(9,'vuelves','i2'),
 (10,None,'j1'),(10,'el','j2'),(11,None,'k1'),(11,'cuando','k2'),(11,'once','k3'),(11,'y','k4'),(12,None,'l1')]
_T = json.loads((Path(__file__).parent/'tiempos.json').read_text(encoding='utf-8'))
_c = lambda t: ''.join(c for c in unicodedata.normalize('NFD',t.lower()) if c.isalpha())
def inicio(n, w): return next(p['ini'] for p in _T['lineas'][n-1]['palabras'] if w is None or _c(p['t'])==w)
CORTES = [0]+[round(inicio(n,w)*PPS) for n,w,_ in PLANOS[1:]]+[-(-int(_T['duracion']*1000)*PPS//1000)]
assert all(b-a>=10 for a,b in zip(CORTES,CORTES[1:])), CORTES
if __name__=='__main__':
    for (n,w,f),a,b in zip(PLANOS,CORTES,CORTES[1:]): print(f,n,w,a,b,round((b-a)/PPS,2),'s')
