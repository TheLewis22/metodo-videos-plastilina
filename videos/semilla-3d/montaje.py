"""plasti/*.jpg (12 poses/s) + voz + musica + efectos + subtitulos -> mp4 final a 24 fps. Reutiliza centavo-3d/montaje.py.
Uso (desde semilla-3d/):  python montaje.py   |   python montaje.py --prueba 1.0,12.5,...  -> hoja_montaje.jpg"""
import os, sys
from pathlib import Path
from PIL import ImageFilter
os.chdir(Path(__file__).parent); sys.path.insert(0, ".")
from planos import PLANOS, CORTES
P0 = {f: a for (_, _, f), a in zip(PLANOS, CORTES)}; P1 = {f: b for (_, _, f), b in zip(PLANOS, CORTES[1:])}
AMAR, ROJO, VERD = "#FFD21F", "#FF3B30", "#7CF03A"
GANCHO = "¿TE CRECE\nUNA PLANTA?"
ROTULOS = [("a1", "a1", GANCHO, AMAR), ("c1", "c2", "ÁCIDO", VERD), ("d2", "d2", "20 a 30 HORAS", AMAR), ("e2", "e2", "CASI...", AMAR), ("f1", "f1", "2010", AMAR), ("g1", "g1", "¡UNA PLANTA!", VERD)]
RETRASO = {"c1": "ácido", "g1": "planta"}   # estos rotulos salen con su palabra, no al empezar el plano
# (linea, palabra, efecto, volumen, desfase en s)
GOLPES = [(1, "Te", "asombro", .3, 0), (1, "crecer", "pop", .8, -.1), (2, "aprieta", "boing", .4, 0), (2, "empuja", "whoosh", .7, 0), (3, "en", "golpe", .6, .15), (3, "ácido", "sizzle", .45, 0),
          (3, "cáscara", "metal", .4, .12), (3, "aguanta", "brillo", .35, 0), (4, "Recorre", "whoosh", .7, .1), (4, "larguísimo", "whoosh", .5, 0)] + [(4, "veinte", "tic", .1 if k in (4, 5) else .6, .2 * k) for k in range(8)] + [
          (5, "Entonces", "pop", 1.0, .1), (5, "es", "golpe", .4, .33), (5, "Casi", "disco", .4, 0)] + [(6, "En", "tic", .35, .45 * k) for k in range(5)] + [(6, "colapsado", "apaga2", .3, 0), (6, "médicos", "pop", .5, 0), (6, "cáncer", "golpe", .25, 0),
          (7, "Metieron", "foto", .5, 0), (7, "planta", "brillo", .6, 0), (7, "planta", "asombro", .25, .1), (8, "Era", "boing", .3, .3), (8, "por", "whoosh", .7, -.2), (8, "brotó", "pop", .9, -.1), (8, "brotó", "brillo", .4, 0),
          (9, "En", "crackle", .5, .5), (9, "seguro", "disco", .4, -.3), (9, "ahí", "whoosh", .8, 0)]
src = Path("../centavo-3d/montaje.py").read_text(encoding="utf-8-sig")
def cambia(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a); src = src.replace(a, b)
def tramo(ini, fin, nuevo):
    global src
    a = src.index(ini); b = src.index(fin, a); src = src[:a] + nuevo + src[b:]
cambia("SR = 1080, 1920, 30, 48000", "SR = 1080, 1920, 24, 48000")
cambia('Path("../que-pasaria-si-todos-te-transfieren-un-centavo.mp4")', 'Path("../que-pasa-si-te-tragas-una-semilla-de-sandia.mp4")')
cambia("Y_SUB = 300, 1395", "Y_SUB = 300, 1465")
cambia('N = int(np.ceil(T["duracion"] * FPS))', "N = 2 * CORTES[-1]")
cambia('frames/{i:05}.jpg").exists', 'plasti/{i//2:03}.jpg").exists')
cambia('SUELTAS = {"de",', 'SUELTAS = {"de", "por", "al", "mal", "algún", "esa", "por", "cómo", "su", "pero", "mil", "se",')
tramo("TITULOS = {", "\ndef palabra", "")
cambia('== t)', '== re.sub(r"\\W", "", t.lower()))')
tramo("TITS = {", "\ndef componer", "TITS = [(round(24 * palabra([l for l, _, f in PLANOS if f == a][0], RETRASO[a])) if a in RETRASO else 2 * P0[a], 2 * P1[b], texto(s, 130 if len(s) < 9 else 92, c, 15), s == GANCHO) for a, b, s, c in ROTULOS]\n")
tramo("def componer", "    for a, b, im in SUBS:", '''def componer(i):
    fr = Image.open(f"plasti/{i//2:03}.jpg").convert("RGB"); t = i / FPS
    if P0["g1"] <= i//2 < 270:   # antes de revelar la planta (pose 270), la arveja verde pasa a color de pared
        z = (540, 1150, 760, 1390); a = np.asarray(fr.crop(z)).astype(float); lum = a.mean(2, keepdims=True) / 69
        m = np.asarray(Image.fromarray(((a[..., 1] > a[..., 0]) & (a[..., 2] < a[..., 1] * .7)).astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(7)))[..., None] > 0
        fr.paste(Image.fromarray(np.where(m, np.clip(lum * (99, 56, 52), 0, 255), a).astype(np.uint8)), z[:2])
    for a, b, im, fijo in TITS:
        if a <= i < b: pegar(fr, im, Y_TIT - 36, 9 if fijo else (i - a) / FPS)   # el gancho sin pop: ya esta en el cuadro 1
''')
tramo("    for k in range(14): campana(.02", "    x = np.clip(x, -1, 1)", '''    def sfx(nombre, t, v):  # efecto con licencia (sfx/LICENCIAS.md), wav 24 bit 48 kHz
        with wave.open(f"sfx/{nombre}.wav") as w:
            assert (w.getsampwidth(), w.getframerate()) == (3, SR), nombre
            ch, b = w.getnchannels(), np.frombuffer(w.readframes(w.getnframes()), np.uint8).reshape(-1, 3)
        a = (b[:, 0].astype(np.int32) | b[:, 1].astype(np.int32) << 8 | b[:, 2].astype(np.int8).astype(np.int32) << 16) / 2 ** 23
        a = a.reshape(-1, ch).mean(1)[:int(2.5 * SR)]; f = min(len(a), int(.3 * SR)); a = a.copy(); a[-f:] *= np.linspace(1, 0, f)
        suma(a, t, v)
    for ln, w, f, v, d in GOLPES: sfx(f, palabra(ln, w) + d, v)   # no usar n: es la longitud de la pista
    for c in CORTES[1:-1]: sfx("whoosh", c / 12 - .2, .28)
''')
cambia('if __name__ == "__main__": main()', "")
cambia("pegar(fr, im, Y_SUB,", 'pegar(fr, im, 430 if P0["h1"] <= i//2 < P1["h2"] else Y_SUB,')   # arriba: abajo taparia la arveja
exec(compile(src, "montaje_semilla", "exec"))
if "--prueba" in sys.argv:
    musica(); ts = [float(x) for x in sys.argv[sys.argv.index("--prueba") + 1].split(",")]; cols = 6
    h = Image.new("RGB", (324 * cols, 576 * -(-len(ts) // cols)))
    for k, t in enumerate(ts):
        i = min(N - 1, int(t * FPS))
        if Path(f"plasti/{i//2:03}.jpg").exists(): h.paste(componer(i).resize((324, 576)), (324 * (k % cols), 576 * (k // cols)))
    h.save("hoja_montaje.jpg", quality=88); print("ok", N, "fotogramas")
else:
    main(); print("ok", SALIDA.resolve(), round(SALIDA.stat().st_size / 1e6, 1), "MB")
