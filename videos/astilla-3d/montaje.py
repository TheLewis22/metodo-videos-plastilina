"""plasti/*.jpg (12 poses/s) + voz + musica + efectos + subtitulos -> mp4 final a 24 fps. Reutiliza centavo-3d/montaje.py.
Uso (desde astilla-3d/):  python montaje.py   |   python montaje.py --prueba 1.0,12.5,...  -> hoja_montaje.jpg"""
import os, sys
from pathlib import Path
os.chdir(Path(__file__).parent); sys.path.insert(0, ".")
from planos import PLANOS, CORTES
P0 = {f: a for (_, _, f), a in zip(PLANOS, CORTES)}; P1 = {f: b for (_, _, f), b in zip(PLANOS, CORTES[1:])}
AMAR, ROJO, VERD = "#FFD21F", "#FF3B30", "#7CF03A"
GANCHO = "¿Y SI NO\nLA SACAS?"
ROTULOS = [("a1", "a1", GANCHO, AMAR), ("e2", "e2", "ENCERRADA", ROJO)]
RETRASO = {}   # estos rotulos salen con su palabra, no al empezar el plano
SUBY = {"a1": 560, "b1": 200, "b2": 300, "c1": 215, "c2": 215, "d1": 230, "e1": 240, "e2": 455, "f1": 200, "f2": 215, "g1": 410, "h1": 430, "i1": 330, "i2": 330}   # altura del subtitulo por plano, para no tapar al chico
# (linea, palabra, efecto, volumen, desfase en s)
GOLPES = [(1, "Tienes", "whoosh", 0.5, 0), (1, "Tienes", "golpe", 0.5, 0.28), (1, "Qué", "asombro", 0.25, 0), (2, "Suena", "tic", 0.25, 0), (2, "alarma", "tic", 0.4, 0), (2, "corren", "correr", 0.4, 0), (3, "pueden", "boing", 0.3, 0),
          (3, "grande", "golpe", 0.4, 0), (3, "hinchan", "boing", 0.35, 0), (3, "empujarla", "whoosh", 0.4, 0), (4, "sale", "pop", 0.65, 0), (4, "sola", "brillo", 0.35, 0), (5, "no", "disco", 0.3, 0), (5, "encierran", "golpe", 0.45, 0),
          (5, "muro", "golpe", 0.45, 0), (5, "células", "golpe", 0.32, 0), (6, "años", "pagina", 0.45, 0), (6, "mujer", "pop", 0.35, 0), (6, "diez", "golpe", 0.4, 0), (7, "dos", "tic", 0.35, 0), (7, "tomografía", "foto", 0.4, 0),
          (7, "resonancia", "foto", 0.4, 0), (7, "habían", "disco", 0.3, 0), (8, "creía", "disco", 0.25, 0), (8, "todas", "metal", 0.4, 0), (9, "mírate", "brillo", 0.3, 0), (9, "Seguro", "disco", 0.3, 0), (9, "quedó", "whoosh", 0.5, 0)]
src = Path("../centavo-3d/montaje.py").read_text(encoding="utf-8-sig")
def cambia(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a); src = src.replace(a, b)
def tramo(ini, fin, nuevo):
    global src
    a = src.index(ini); b = src.index(fin, a); src = src[:a] + nuevo + src[b:]
cambia("SR = 1080, 1920, 30, 48000", "SR = 1080, 1920, 24, 48000")
cambia('Path("../que-pasaria-si-todos-te-transfieren-un-centavo.mp4")', 'Path("../que-pasa-si-no-te-sacas-una-astilla.mp4")')
cambia("Y_SUB = 300, 1395", "Y_SUB = 300, 1465")
cambia('N = int(np.ceil(T["duracion"] * FPS))', "N = 2 * CORTES[-1]")
cambia('frames/{i:05}.jpg").exists', 'plasti/{i//2:03}.jpg").exists')
cambia('SUELTAS = {"de",', 'SUELTAS = {"de", "por", "al", "mal", "algún", "esa", "por", "cómo", "su", "pero", "mil", "se",')
tramo("TITULOS = {", "\ndef palabra", "")
cambia('== t)', '== re.sub(r"\\W", "", t.lower()))')
tramo("TITS = {", "\ndef componer", "TITS = [(round(24 * palabra([l for l, _, f in PLANOS if f == a][0], RETRASO[a])) if a in RETRASO else 2 * P0[a], 2 * P1[b], texto(s, 130 if len(s) < 9 else 92, c, 15), s == GANCHO) for a, b, s, c in ROTULOS]\n")
tramo("def componer", "    for a, b, im in SUBS:", '''def componer(i):
    fr = Image.open(f"plasti/{i//2:03}.jpg").convert("RGB"); t = i / FPS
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
cambia("pegar(fr, im, Y_SUB,", "pegar(fr, im, SUBY.get(next(f for f in P0 if P0[f] <= i//2 < P1[f]), Y_SUB),")
exec(compile(src, "montaje_astilla", "exec"))
if "--prueba" in sys.argv:
    musica(); ts = [float(x) for x in sys.argv[sys.argv.index("--prueba") + 1].split(",")]; cols = 6
    h = Image.new("RGB", (324 * cols, 576 * -(-len(ts) // cols)))
    for k, t in enumerate(ts):
        i = min(N - 1, int(t * FPS))
        if Path(f"plasti/{i//2:03}.jpg").exists(): h.paste(componer(i).resize((324, 576)), (324 * (k % cols), 576 * (k // cols)))
    h.save("hoja_montaje.jpg", quality=88); print("ok", N, "fotogramas")
else:
    main(); print("ok", SALIDA.resolve(), round(SALIDA.stat().st_size / 1e6, 1), "MB")
