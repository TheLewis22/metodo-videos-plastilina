"""Portada vertical 1080x1920.  Uso (desde semilla-3d/): python portada.py POSE "LINEA 1|LINEA 2" """
import sys
from pathlib import Path
raiz = Path(__file__).resolve().parents[1]; src = (raiz / "inca/portada.py").read_text(encoding="utf-8")
for a, b in (("out = base.parent", "out = base"), ("texto, 120, 150)", "texto, 120, 95)")): assert src.count(a) == 1; src = src.replace(a, b)
src = src.replace("portada-{video}.jpg", "portada-semilla.jpg")
sys.argv.insert(1, "semilla-3d")
exec(compile(src, "portada", "exec"), {"__file__": str(raiz / "portada.py")})
