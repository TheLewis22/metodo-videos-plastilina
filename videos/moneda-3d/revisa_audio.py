"""Comprueba en el mp4 final que cada efecto esta en la mezcla y que ninguno tapa la voz.  python revisa_audio.py  (despues de montaje.py)"""
import re, subprocess, sys
from pathlib import Path
import numpy as np
SR = 48000; s = Path("montaje.py").read_text(encoding="utf-8"); s = s[:s.index('if "--prueba"')]
ns = {"__file__": str(Path("montaje.py").resolve()), "__name__": "m"}; exec(s, ns)
leer = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).astype(float)
golpes = ns["GOLPES"]; ns["musica"](); con = leer("musica.wav"); fin = leer(ns["SALIDA"]); voz = leer("narracion.wav")
n = min(map(len, (con, fin, voz))); con, fin, voz = con[:n], fin[:n], voz[:n]; rms = lambda x: np.sqrt((x ** 2).mean() + 1e-12); malos = 0
for g in golpes:
    ln, w, f, v, d = g; ns["GOLPES"][:] = [x for x in golpes if x is not g] if False else golpes
    t = ns["palabra"](ln, w) + d; solo = leer(f"sfx/{f}.wav"); k = min(len(solo), int(.35 * SR)); a = int(t * SR) % n; b = min(n, a + k); e = solo[:b - a]
    # parte del efecto que no explica la voz: correlacion con el video final tras quitar la voz por minimos cuadrados, en paso alto
    hp = lambda x: np.diff(x, prepend=x[0]); M = np.stack([hp(voz[a:b]), hp(e)], 1);
    mejor = max((np.linalg.lstsq(np.stack([hp(voz[a:b]), hp(np.roll(e, r))], 1), hp(fin[a:b]), rcond=None)[0][1] * rms(hp(e)) / rms(hp(fin[a:b])) for r in range(-96, 97, 4)), key=abs)
    db = 20 * np.log10(rms(voz[a:b]) / rms(.55 * v * e)); ok = abs(mejor) > .05; malos += not ok
    print(f"{t:6.2f}s {f:9} presente={mejor:+.2f} {'ok' if ok else 'DUDOSO'}  voz sobre efecto={db:+.0f} dB")
print("dudosos:", malos, "de", len(golpes))
