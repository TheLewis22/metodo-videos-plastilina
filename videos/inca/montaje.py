"""plasti/*.jpg (12 poses/s) + voz + musica + efectos + subtitulos -> mp4 final a 24 fps.
Uso (desde inca/):  python montaje.py polleria     |  python montaje.py celular --prueba"""
import os, sys
from pathlib import Path
VIDEO = sys.argv[1]; os.chdir(Path(__file__).parent / VIDEO); sys.path.insert(0, ".")
CONF = {
 "polleria": dict(salida="y-si-abrieras-una-polleria-en-el-imperio-inca",
   titulos={1: "¿Y SI ABRIERAS UNA\nPOLLERÍA INCA?", 2: "DÍA 1", 3: "DÍA 3", 4: "SEMANA 1", 5: "MES 1", 6: "MES 3", 7: "MES 6", 8: "AÑO 1", 9: "¿Y SI ABRIERAS UNA\nPOLLERÍA INCA?"},
   golpes=[(2, "gallina", "disco", .5), (2, "cuy", "sizzle", .4), (3, "brasa", "crackle", .55), (3, "agua", "boing", .35),
           (4, "tres", "pop", .7), (4, "curaca", "asombro", .3), (5, "nadie", "disco", .6), (5, "lana", "caja", .4),
           (6, "crudo", "boing", .45), (6, "crudo", "risas", .4), (7, "delivery", "whoosh", .7), (7, "relevos", "correr", .5),
           (8, "nombra", "aplauso", .5), (8, "nombra", "brillo", .5), (9, "Vino", "golpe", .7)]),
 "celular": dict(salida="y-si-llevaras-un-celular-a-machu-picchu",
   titulos={1: "¿UN CELULAR EN\nMACHU PICCHU?", 2: "DÍA 1", 3: "NOCHE 1", 4: "DÍA 2", 5: "SEMANA 1", 6: "MES 1", 7: "MES 6", 8: "AÑO 1", 9: "¿UN CELULAR EN\nMACHU PICCHU?"},
   golpes=[(2, "señal", "disco", .5), (2, "gps", "pop", .6), (3, "linterna", "brillo", .55), (3, "arrodillan", "asombro", .4),
           (4, "cargador", "pop", .6), (4, "horas", "brillo", .4), (5, "segundos", "caja", .4), (6, "almas", "golpe", .5),
           (6, "selfie", "foto", .8), (6, "ríe", "risas", .45), (7, "barcos", "asombro", .35), (7, "sabe", "golpe", .6),
           (8, "grabando", "foto", .6), (8, "grabando", "golpe", .5)]),
}[VIDEO]
src = Path("../../centavo-3d/montaje.py").read_text(encoding="utf-8-sig")
def cambia(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a); src = src.replace(a, b)
cambia("SR = 1080, 1920, 30, 48000", "SR = 1080, 1920, 24, 48000")
cambia('Path("../que-pasaria-si-todos-te-transfieren-un-centavo.mp4")', f'Path("../../{CONF["salida"]}-con-efectos.mp4")')
cambia("Y_SUB = 300, 1395", "Y_SUB = 300, 1465")
cambia('N = int(np.ceil(T["duracion"] * FPS))', 'N = 2 * int(np.ceil(T["duracion"] * 12))')
cambia('round(L[n]["ini"] * FPS) for n in L}', '2 * round(L[n]["ini"] * 12) for n in L}')
cambia('frames/{i:05}.jpg").convert', 'plasti/{i//2:03}.jpg").convert'); cambia('frames/{i:05}.jpg").exists', 'plasti/{i//2:03}.jpg").exists')
a = src.index("TITULOS = {"); b = src.index("\n", src.index('11: "¿TÚ QUÉ HARÍAS?"'))
src = src[:a] + f"TITULOS = {CONF['titulos']!r}" + src[b:]
cambia("Y_TIT - 32 * (n == 2), 9 if n in (1, 12)", "Y_TIT - 30 * (TITULOS[n].count(chr(10)) > 0), 9 if n in (1, max(L))")
cambia('def palabra(n, t): return next(p["ini"] for p in L[n]["palabras"] if re.sub(r"\\W", "", p["t"].lower()) == t)',
       'def palabra(n, t): return next(p["ini"] for p in L[n]["palabras"] if re.sub(r"\\W", "", p["t"].lower()) == re.sub(r"\\W", "", t.lower()))')
a = src.index("    for k in range(14): campana(.02"); b = src.index("    for k in INI:\n        if k > 1:")
src = src[:a] + """    for ln in L:   # no usar n: es la longitud de la pista
        if 1 < ln < max(L): campana(L[ln]["ini"] + .02, 1568, .09); campana(L[ln]["ini"] + .1, 2093, .07)   # ding de cada salto de tiempo
    def sfx(nombre, t, v):  # efecto real de inca/sfx (wav 24 bit, 48 kHz)
        with wave.open(f"../sfx/{nombre}.wav") as w:
            ch, b = w.getnchannels(), np.frombuffer(w.readframes(w.getnframes()), np.uint8).reshape(-1, 3)
        a = (b[:, 0].astype(np.int32) | b[:, 1].astype(np.int32) << 8 | b[:, 2].astype(np.int8).astype(np.int32) << 16) / 2 ** 23
        suma(a.reshape(-1, ch).mean(1), t, v)
    for ln, w, f, v in GOLPES: sfx(f, palabra(ln, w), v)
""" + src[b:]
cambia("            suma(ruido * np.sin(np.pi * tt / .3) ** 2, INI[k] / FPS - .18, .07)", "            sfx('whoosh', INI[k] / FPS - .2, .45)")
cambia('if __name__ == "__main__": main()', "")
GOLPES = CONF["golpes"]
exec(compile(src, "montaje_inca", "exec"))
if "--prueba" in sys.argv:
    musica(); print("ok", N, "fotogramas;", len([i for i in range(0, N, 2) if Path(f"plasti/{i//2:03}.jpg").exists()]), "poses listas")
    componer(min(N - 1, 2 * 30)).save("prueba_compuesta.jpg")
else:
    main()
    p = Path(SALIDA); print("ok", p, round(p.stat().st_size / 1e6, 1), "MB")
