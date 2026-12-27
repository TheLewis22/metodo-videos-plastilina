"""plasti/*.jpg (12 poses/s) + voz + musica + efectos + subtitulos -> mp4 final a 24 fps. Reutiliza centavo-3d/montaje.py.
Uso (desde moneda-3d/):  python montaje.py   |   python montaje.py --prueba 1.0,12.5,...  -> hoja_montaje.jpg"""
import os, sys
from pathlib import Path
os.chdir(Path(__file__).parent); sys.path.insert(0, ".")
from planos import PLANOS, CORTES
P0 = {f: a for (_, _, f), a in zip(PLANOS, CORTES)}; P1 = {f: b for (_, _, f), b in zip(PLANOS, CORTES[1:])}
AMAR, ROJO, VERD = "#FFD21F", "#FF3B30", "#7CF03A"
GANCHO = "¿POR DÓNDE\nSALE?"
ROTULOS = [("a1", "a1", GANCHO, AMAR), ("c2", "c2", "ÁCIDO", VERD), ("e1", "e2", "DÍAS DESPUÉS", AMAR), ("f1", "f1", "¿CUÁL ES?", AMAR), ("g2", "g2", "2 HORAS", ROJO), ("h2", "h2", "DOBLE BORDE", AMAR), ("i2", "i2", "¿SEGURO?", AMAR)]
RETRASO = {"c2": "ácido", "f1": "igual", "g2": "dos", "h2": "doble"}   # estos rotulos salen con su palabra, no al empezar el plano
# (linea, palabra, efecto, volumen, desfase en s)
GOLPES = [(1, "Te", "asombro", .3, 0), (1, "moneda", "whoosh", .5, 0), (1, "Por", "whoosh", .4, 0), (2, "grande", "golpe", .22, .28), (2, "atora", "boing", .35, 0), (2, "aquí", "boing", .3, .3)] + [(2, "pasa", "tic", .22, .2 * k) for k in range(5)] + [(2, "médico", "metal", .35, .3), (2, "sacarla", "pop", .4, 0),
          (3, "baja", "golpe", .22, .29), (3, "ácido", "sizzle", .4, 0), (3, "ataca", "pop", .3, 0), (3, "casi", "brillo", .35, .2), (4, "Luego", "correr", .35, 0), (4, "metros", "whoosh", .4, 0),
          (5, "días", "pop", .4, .23), (5, "clin", "metal", .5, 0), (5, "clin", "brillo", .45, .05), (5, "Sale", "aplauso", .2, .1), (6, "Pero", "pop", .5, 0), (6, "igual", "disco", .35, 0), (6, "moneda", "pop", .4, 0),
          (7, "pila", "golpe", .4, .23), (7, "Atorada", "crackle", .4, 0), (7, "puede", "sizzle", .35, 0), (7, "dos", "golpe", .3, 0), (8, "En", "foto", .4, 0), (8, "buscan", "whoosh", .4, 0), (8, "detalle", "whoosh", .4, 0), (8, "doble", "brillo", .4, 0),
          (9, "Así", "pop", .4, 0), (9, "Seguro", "disco", .35, 0), (9, "era", "whoosh", .6, 0)]
src = Path("../centavo-3d/montaje.py").read_text(encoding="utf-8-sig")
def cambia(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a); src = src.replace(a, b)
def tramo(ini, fin, nuevo):
    global src
    a = src.index(ini); b = src.index(fin, a); src = src[:a] + nuevo + src[b:]
cambia("SR = 1080, 1920, 30, 48000", "SR = 1080, 1920, 24, 48000")
cambia('Path("../que-pasaria-si-todos-te-transfieren-un-centavo.mp4")', 'Path("../que-pasa-si-te-tragas-una-moneda.mp4")')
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
cambia("pegar(fr, im, Y_SUB,", 'pegar(fr, im, 500 if P0["e1"] <= i//2 < P1["e1"] else 1570 if P0["f1"] <= i//2 < P1["f1"] else Y_SUB,')   # arriba: abajo taparia la moneda en el piso
exec(compile(src, "montaje_moneda", "exec"))
if "--prueba" in sys.argv:
    musica(); ts = [float(x) for x in sys.argv[sys.argv.index("--prueba") + 1].split(",")]; cols = 6
    h = Image.new("RGB", (324 * cols, 576 * -(-len(ts) // cols)))
    for k, t in enumerate(ts):
        i = min(N - 1, int(t * FPS))
        if Path(f"plasti/{i//2:03}.jpg").exists(): h.paste(componer(i).resize((324, 576)), (324 * (k % cols), 576 * (k // cols)))
    h.save("hoja_montaje.jpg", quality=88); print("ok", N, "fotogramas")
else:
    main(); print("ok", SALIDA.resolve(), round(SALIDA.stat().st_size / 1e6, 1), "MB")
