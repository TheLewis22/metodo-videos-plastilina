"""plasti/*.jpg (12 poses/s) + voz + musica + efectos + subtitulos -> mp4 final a 24 fps. Reutiliza centavo-3d/montaje.py.
Uso (desde nvidia/):  python montaje.py   |   python montaje.py --prueba 1.0,12.5,...  -> hoja_montaje.jpg"""
import os, sys
from pathlib import Path
os.chdir(Path(__file__).parent); sys.path.insert(0, ".")
from planos import PLANOS, CORTES
P0 = {f: a for (_, _, f), a in zip(PLANOS, CORTES)}; P1 = {f: b for (_, _, f), b in zip(PLANOS, CORTES[1:])}
AMAR, ROJO = "#FFD21F", "#FF3B30"
GANCHO = "¿CEO DE NVIDIA...\nEN UN DENNY'S?"
ROTULOS = [("a1", "a2", GANCHO, AMAR), ("c1", "c2", "-1 % =\n-34 000 000 000 $", ROJO), ("d3", "d3", "RETRASO", ROJO), ("j1", "j1", "1993", AMAR), ("k3", "k3", "11 DÍAS", AMAR), ("l1", "l1", GANCHO, AMAR)]
# (linea, palabra, efecto, volumen, desfase en s)
GOLPES = [(1, "vacía", "disco", .4, 0), (2, "rastras", "correr", .45, 0), (2, "rojo", "trombon", .4, 0), (3, "treinta", "sizzle", .4, 0), (3, "menos", "caja", .3, 0),
          (3, "tres", "golpe", .7, 0), (3, "tres", "asombro", .3, .1), (4, "Vuelas", "whoosh", .7, .1), (4, "retraso", "metal", .5, 0), (5, "funcionan", "brillo", .35, 0),
          (5, "acaban", "apaga", .5, 0), (5, "frena", "glitch", .5, 0), (6, "Subes", "aplauso", .8, .1), (6, "hunde", "golpe", .6, 0),
          (7, "Afuera", "abucheo", .8, 0), (7, "moto", "caja", .45, 0), (8, "Y", "foto", .6, 0), (8, "Denny's", "boing", .35, 0), (9, "A", "tic", .8, 0), (10, "nació", "brillo", .5, 0),
          (10, "lavaba", "pop", .5, 0), (11, "desapareció", "pop", .8, 0), (11, "Once", "pagina", 1.0, 0), (11, "también", "brillo", .5, 0)]
src = Path("../centavo-3d/montaje.py").read_text(encoding="utf-8-sig")
def cambia(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a); src = src.replace(a, b)
def tramo(ini, fin, nuevo):
    global src
    a = src.index(ini); b = src.index(fin, a); src = src[:a] + nuevo + src[b:]
cambia("SR = 1080, 1920, 30, 48000", "SR = 1080, 1920, 24, 48000")
cambia('Path("../que-pasaria-si-todos-te-transfieren-un-centavo.mp4")', 'Path("../que-pasaria-si-fueras-el-ceo-de-nvidia.mp4")')
cambia("def pegar(fr, im, y, edad):", "def pegar(fr, im, y, edad, x=CX):"); cambia("(CX - im.width // 2, y -", "(x - im.width // 2, y -")   # k3: a la izquierda, para no tapar NOVIEMBRE
cambia("Y_SUB = 300, 1395", "Y_SUB = 300, 1465")
cambia('N = int(np.ceil(T["duracion"] * FPS))', "N = 2 * CORTES[-1]")
cambia('frames/{i:05}.jpg").exists', 'plasti/{i//2:03}.jpg").exists')
cambia('SUELTAS = {"de",', 'SUELTAS = {"de", "por", "al", "mal", "algún", "esa",')
tramo("TITULOS = {", "\ndef palabra", "")
cambia('== t)', '== re.sub(r"\\W", "", t.lower()))')
tramo("TITS = {", "\ndef componer", "TITS = [(2 * P0[a], 2 * P1[b], texto(s, 130 if len(s) < 9 else 92, c, 15), s == GANCHO) for a, b, s, c in ROTULOS]\n")
tramo("def componer", "    for a, b, im in SUBS:", '''def sepia(fr):
    a = np.asarray(fr, np.float32); g = a @ np.array([.299, .587, .114], np.float32)
    s = g[..., None] * np.array([1.08, .9, .66], np.float32)
    return Image.fromarray(np.clip(a * .25 + s * .75, 0, 255).astype(np.uint8))

def componer(i):
    fr = Image.open(f"plasti/{i//2:03}.jpg").convert("RGB"); t = i / FPS
    if P0["j1"] <= i // 2 < P1["j2"]: fr = sepia(fr)
    for a, b, im, fijo in TITS:
        if a <= i < b: pegar(fr, im, *((1190, 9 if fijo else (i - a) / FPS, 330) if a == 2 * P0["k3"] else (Y_TIT - 36, 9 if fijo else (i - a) / FPS)))   # el gancho sin pop: el bucle no debe notarse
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
exec(compile(src, "montaje_nvidia", "exec"))
if "--prueba" in sys.argv:
    musica(); ts = [float(x) for x in sys.argv[sys.argv.index("--prueba") + 1].split(",")]; cols = 6
    h = Image.new("RGB", (324 * cols, 576 * -(-len(ts) // cols)))
    for k, t in enumerate(ts):
        i = min(N - 1, int(t * FPS))
        if Path(f"plasti/{i//2:03}.jpg").exists(): h.paste(componer(i).resize((324, 576)), (324 * (k % cols), 576 * (k // cols)))
    h.save("hoja_montaje.jpg", quality=88); print("ok", N, "fotogramas")
else:
    main(); print("ok", SALIDA.resolve(), round(SALIDA.stat().st_size / 1e6, 1), "MB")
