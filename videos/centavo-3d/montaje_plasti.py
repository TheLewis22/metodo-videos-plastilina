"""plasti/*.jpg (12 poses/s) + voz + musica + efectos -> video final en plastilina a 24 fps.
Reutiliza montaje.py; `--prueba` solo valida el audio y compone lo que haya en plasti/."""
import sys
from pathlib import Path
src = Path("montaje.py").read_text(encoding="utf-8-sig")
def cambia(a, b):
    global src
    assert src.count(a) == 1, (src.count(a), a); src = src.replace(a, b)
cambia("SR = 1080, 1920, 30, 48000", "SR = 1080, 1920, 24, 48000")
cambia("centavo.mp4", "centavo-plastilina.mp4")
cambia("Y_SUB = 300, 1395", "Y_SUB = 300, 1465")
cambia('N = int(np.ceil(T["duracion"] * FPS))', 'N = 2 * int(np.ceil(T["duracion"] * 12))')
cambia('round(L[n]["ini"] * FPS) for n in L}', '2 * round(L[n]["ini"] * 12) for n in L}')
cambia('frames/{i:05}.jpg").convert', 'plasti/{i//2:03}.jpg").convert'); cambia('frames/{i:05}.jpg").exists', 'plasti/{i//2:03}.jpg").exists')
cambia("Y_TIT - 32 * (n == 2)", "Y_TIT - 30 * (n in (1, 2, 12))")
cambia('(L[3]["fin"] - t0) / 5\n', '(L[3]["fin"] - t0) / 5.6\n')
cambia('    for k in range(6): campana(L[4]["ini"] + .3 + k * .28, 1300 if k % 2 else 1560, .06)\n    golpe(palabra(5, "congelaría") + .1); golpe(palabra(6, "cuesta"), .4)\n', '''
    def tono(t, f0, f1, d, v):   # silbido que sube o baja
        tt = np.arange(int(d * SR)) / SR; suma(np.sin(2 * np.pi * (f0 * tt + (f1 - f0) * tt ** 2 / (2 * d))) * np.sin(np.pi * np.minimum(1, tt / d)) ** .5 * np.exp(-tt * 2 / d), t, v)
    def soplo(t, d=.35, v=.25):
        tt = np.arange(int(d * SR)) / SR; suma(np.convolve(rng.normal(size=len(tt)), np.ones(20) / 20, "same") * np.exp(-tt * 12) * np.minimum(1, tt / .01), t, v * 2)
    P_ = palabra
    tono(1.0, 420, 800, .28, .22); campana(1.0, 2400, .1)                                          # moneda en la cabeza
    for d in (.64, .95): tono(t + d, 900, 1500, .12, .05)                                           # manos en el vidrio
    for k in range(9): campana(P_(2, "manda") + k * .1, 1800 + 170 * (k % 4), .05)
    for k in range(64): campana(L[4]["ini"] + (.25 + .32 * k if k < 4 else 1.2 + .085 * (k - 4)), 1300 if k % 2 else 1560, .07 if k < 4 else .03)
    soplo(P_(4, "doscientos")); tono(P_(4, "doscientos"), 500, 1000, .3, .07)                       # barba
    for k in range(6): campana(P_(5, "congelaría") + k * .04, 2600 + 260 * k, .06)                  # hielo
    golpe(P_(5, "la")); soplo(P_(5, "la"), v=.15)
    for k in range(9): campana(P_(5, "tantos") + .35 + k * .1, 1700 + 190 * (k % 4), .045)
    for k in range(10): tono(P_(5, "lavado") + k * .085, 500 + 60 * (k % 4), 900 + 90 * (k % 3), .07, .05)   # burbujas
    h = P_(6, "comisiones") + .12; golpe(h, .6); tono(h + .03, 500, 1900, .5, .07); h = P_(6, "centavo") + .25; tono(h - .3, 1700, 700, .3, .05); campana(h, 2100, .12); campana(h + .36, 2300, .07)
    tono(P_(7, "ni"), 520, 90, 1.0, .12)                                                            # se apagan las luces
    h = P_(8, "perderías") + .02; golpe(h, .6); soplo(h + .3, .5, .2); tono(P_(8, "regalo"), 700, 1100, .15, .08)
    for k in range(13): campana(P_(9, "monedas") + .1 + k * .12, 1700 + 160 * (k % 5), .045)
    for k in range(9): campana(P_(9, "pesan") + k * .12, 1700 + 160 * (k % 5), .045)
    for d in (0, .2): tono(P_(9, "camiones") + d, 392, 392, .15, .05)
    for k in range(9): campana(P_(10, "ochenta") - .1 + .1 * k, 1200 + 70 * k, .07)
    for k in range(26): campana(P_(10, "miles") - .1 + .052 * k, 900 + 60 * k, .05)
    tono(P_(11, "escríbelo") + .12, 500, 1100, .14, .12)
''')
cambia('if __name__ == "__main__": main()', '')
exec(compile(src, "montaje_plasti", "exec"))
if "--prueba" in sys.argv:
    musica(); assert INI[12] / 2 == 688, INI
    hay = [i for i in range(0, N, 2) if Path(f"plasti/{i//2:03}.jpg").exists()]
    sel = [hay[round(k * (len(hay) - 1) / 9)] for k in range(10)]; h = Image.new("RGB", (3000, 1066))
    for k, i in enumerate(sel): h.paste(componer(i).resize((600, 1066)).crop((0, 0, 600, 1066)).resize((300, 533)), (300 * k, 0))
    h.crop((0, 0, 3000, 533)).save("hoja2.png"); print("ok", N, len(hay), "poses listas")
else: main()
