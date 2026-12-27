"""plasti/*.jpg (12 poses/s) + voz + musica + efectos + subtitulos -> mp4 final a 24 fps. Reutiliza centavo-3d/montaje.py.
Uso (desde agua-3d/):  python montaje.py   |   python montaje.py --prueba 1.0,12.5,...  -> hoja_montaje.jpg"""
import os, sys
from pathlib import Path
os.chdir(Path(__file__).parent); sys.path.insert(0, ".")
from planos import PLANOS, CORTES
P0 = {f: a for (_, _, f), a in zip(PLANOS, CORTES)}; P1 = {f: b for (_, _, f), b in zip(PLANOS, CORTES[1:])}
AMAR, ROJO, VERD = "#FFD21F", "#FF3B30", "#7CF03A"
GANCHO = "¿DÓNDE\nCAYÓ?"
ROTULOS = [("a1", "a1", GANCHO, AMAR), ("g1", "g2", "5 DE 10", AMAR)]
RETRASO = {"g1": "cinco"}   # estos rotulos salen con su palabra, no al empezar el plano
SUBY = {"a1": 1500, "b1": 205, "b2": 205, "c1": 290, "c2": 290, "d1": 205, "d2": 560, "e1": 230, "e2": 215, "e3": 300, "f1": 420, "g1": 1620, "g2": 1480, "h1": 230, "i1": 250, "i2": 230}   # altura del subtitulo por plano, para no tapar al chico
# (linea, palabra, efecto, volumen, desfase en s)
GOLPES = [(1, "El", "whoosh", 0.6, 0), (1, "otro", "boing", 0.3, 0), (1, "Dónde", "asombro", 0.25, 0), (2, "dos", "pop", 0.45, 0), (2, "uno", "pop", 0.45, 0), (2, "otro", "pop", 0.45, 0), (3, "cierra", "golpe", 0.45, 0),
          (3, "reíste", "risas", 0.5, 0), (3, "tarde", "golpe", 0.45, 0), (4, "toca", "pop", 0.4, 0), (4, "estalla", "tic", 0.45, 0), (4, "alarma", "tic", 0.45, 0), (5, "volcán", "whoosh", 0.55, 0), (5, "corazón", "golpe", 0.35, 0),
          (5, "acelera", "golpe", 0.35, 0), (5, "expulsa", "whoosh", 0.5, 0), (6, "ríes", "risas", 0.22, 0), (6, "espera", "disco", 0.3, 0), (7, "cinco", "pop", 0.5, 0), (7, "entró", "pop", 0.35, 0), (7, "dormían", "apaga2", 0.25, 0),
          (8, "gotitas", "pop", 0.4, 0), (8, "más", "brillo", 0.3, 0), (9, "noche", "apaga2", 0.5, 0), (9, "pasarte", "asombro", 0.4, 0), (9, "sed", "pop", 0.4, 0), (9, "no", "whoosh", 0.55, 0)]
src = Path("../centavo-3d/montaje.py").read_text(encoding="utf-8-sig")
def cambia(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a); src = src.replace(a, b)
def tramo(ini, fin, nuevo):
    global src
    a = src.index(ini); b = src.index(fin, a); src = src[:a] + nuevo + src[b:]
cambia("SR = 1080, 1920, 30, 48000", "SR = 1080, 1920, 24, 48000")
cambia('Path("../que-pasaria-si-todos-te-transfieren-un-centavo.mp4")', 'Path("../que-pasa-si-el-agua-se-va-por-otro-lado.mp4")')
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
cambia("for a, b, s in subtitulos()]", "for a, b, s in subtitulos() if s.upper() != GANCHO.replace(chr(10), ' ')]")
exec(compile(src, "montaje_agua", "exec"))
if "--prueba" in sys.argv:
    musica(); ts = [float(x) for x in sys.argv[sys.argv.index("--prueba") + 1].split(",")]; cols = 6
    h = Image.new("RGB", (324 * cols, 576 * -(-len(ts) // cols)))
    for k, t in enumerate(ts):
        i = min(N - 1, int(t * FPS))
        if Path(f"plasti/{i//2:03}.jpg").exists(): h.paste(componer(i).resize((324, 576)), (324 * (k % cols), 576 * (k // cols)))
    h.save("hoja_montaje.jpg", quality=88); print("ok", N, "fotogramas")
else:
    main(); print("ok", SALIDA.resolve(), round(SALIDA.stat().st_size / 1e6, 1), "MB")
