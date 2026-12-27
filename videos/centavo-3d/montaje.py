"""frames/ + narracion.wav + tiempos.json -> mp4 final y miniatura. `python montaje.py --prueba` solo hace prueba/compuesta.jpg"""
import json, re, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 48000
CX, ANCHO = 500, 820          # deja libre el borde derecho (botones de TikTok)
Y_TIT, Y_SUB = 300, 1395      # entre el 11% superior y el 22% inferior
SALIDA = Path("../que-pasaria-si-todos-te-transfieren-un-centavo.mp4")
T = json.load(open("tiempos.json", encoding="utf-8"))
L = {l["n"]: l for l in T["lineas"]}
N = int(np.ceil(T["duracion"] * FPS))
TITULOS = {1: "¿$0.01 DE CADA\nPERSONA?", 2: "$82 MILLONES...\n¿O NO?", 3: "5 PROBLEMAS", 4: "1. NOTIFICACIONES", 5: "2. CUENTA\nCONGELADA",
           6: "3. COMISIONES", 7: "4. SIN CUENTA\nBANCARIA", 8: "5. IMPUESTOS", 9: "¿Y EN MONEDAS?", 10: "LOS MÁS RICOS",
           11: "¿TÚ QUÉ HARÍAS?", 12: "¿$0.01 DE CADA\nPERSONA?"}
def palabra(n, t): return next(p["ini"] for p in L[n]["palabras"] if re.sub(r"\W", "", p["t"].lower()) == t)

def texto(s, tam, color="white", borde=14, ancho=ANCHO, fuente="ariblk.ttf"):
    while True:
        f = ImageFont.truetype(f"C:/Windows/Fonts/{fuente}", tam)
        d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        c = d.multiline_textbbox((0, 0), s, font=f, stroke_width=borde, align="center", spacing=0)
        if c[2] - c[0] <= ancho: break
        tam -= 2
    im = Image.new("RGBA", (int(c[2] - c[0]) + 8, int(c[3] - c[1]) + 16))
    d = ImageDraw.Draw(im); p = (4 - c[0], 4 - c[1])
    d.multiline_text((p[0], p[1] + 7), s, font=f, fill=(0, 0, 0, 150), stroke_width=borde, stroke_fill=(0, 0, 0, 150), align="center", spacing=0)
    d.multiline_text(p, s, font=f, fill=color, stroke_width=borde, stroke_fill="black", align="center", spacing=0)
    return im

SUELTAS = {"de", "en", "y", "un", "una", "del", "los", "las", "la", "te", "lo", "si", "que", "el", "con", "tu", "más", "mil", "no", "ni", "son", "a", "dos", "cada"}
def subtitulos():
    out = []
    for l in T["lineas"]:
        g, ps = [], l["palabras"]
        for k, p in enumerate(ps):
            g.append(p); resto = len(ps) - k - 1; largo = sum(len(q["t"]) + 1 for q in g)
            corta = p["t"].lower() in SUELTAS
            if not resto or p["t"][-1] in ".,:?" or (resto > 1 and (len(g) >= 5 or (not corta and (len(g) >= 3 or largo > 16)))):
                out.append([g[0]["ini"], g[-1]["fin"], " ".join(q["t"] for q in g)]); g = []
    for a, b in zip(out, out[1:]): a[1] = b[0] if b[0] - a[1] < .4 else a[1]
    return out

def dos_lineas(s):
    if len(s) <= 13 or " " not in s: return s
    c = min((i for i, x in enumerate(s) if x == " "), key=lambda i: abs(i - len(s) / 2))
    return s[:c] + "\n" + s[c + 1:]

def pegar(fr, im, y, edad):
    e = .75 + .33 * min(edad / .08, 1) if edad < .08 else max(1, 1.08 - (edad - .08) * 1.0)   # pop
    if e != 1: im = im.resize((int(im.width * e), int(im.height * e)), Image.BICUBIC)
    fr.paste(im, (CX - im.width // 2, y - im.height // 2), im)

SUBS = [(a, b, texto(dos_lineas(s.upper()), 88)) for a, b, s in subtitulos()]
TITS = {n: texto(s, 92, "#FFD21F", 15) for n, s in TITULOS.items()}
INI = {n: 0 if n == 1 else round(L[n]["ini"] * FPS) for n in L}

def componer(i):
    fr = Image.open(f"frames/{i:05}.jpg").convert("RGB"); t = i / FPS
    n = max(k for k in INI if INI[k] <= i)
    pegar(fr, TITS[n], Y_TIT - 32 * (n == 2), 9 if n in (1, 12) else (i - INI[n]) / FPS)   # 1 y 12 sin pop: el bucle no debe notarse
    for a, b, im in SUBS:
        if a <= t + .5 / FPS < b: pegar(fr, im, Y_SUB, max(0, t - a)); break
    return fr

def musica():
    """Base suave periodica (encaja en el bucle) + efectos."""
    n = round(N / FPS * SR); x = np.zeros(n); rng = np.random.default_rng(1)
    def suma(s, t, v):  # envuelve al inicio para que el bucle no corte colas
        np.add.at(x, (int(t * SR) + np.arange(len(s))) % n, s * v)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    acordes = [(48, 55, 64, 71), (45, 52, 60, 67), (41, 53, 60, 69), (43, 50, 59, 65)]
    compases = 4 * round(N / FPS / 2.4 / 4); c = N / FPS / compases
    for k in range(compases):
        ac = acordes[k % 4]; tt = np.arange(int(c * 1.3 * SR)) / SR
        env = np.minimum(tt / .3, 1) * np.clip((c * 1.3 - tt) / (c * .3), 0, 1)
        suma(sum(np.sin(2 * np.pi * hz(m) * tt) for m in ac) * env, k * c, .022)
        for j in range(8):
            tt = np.arange(int(.5 * SR)) / SR; f = hz(ac[(0, 2, 1, 3, 2, 3, 1, 2)[j]] + 12)
            suma((np.sin(2 * np.pi * f * tt) + .3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 9) * np.minimum(tt / .004, 1), (k + j / 8) * c, .05)
    def golpe(t, v=.5):
        tt = np.arange(int(.6 * SR)) / SR
        suma(np.sin(2 * np.pi * (45 * tt + 8 * (1 - np.exp(-tt * 14)))) * np.exp(-tt * 8) + .35 * rng.normal(size=len(tt)) * np.exp(-tt * 45), t, v)
    def campana(t, f, v=.15):
        tt = np.arange(int(.5 * SR)) / SR
        suma((np.sin(2 * np.pi * f * tt) + .5 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt * 11), t, v)
    for k in range(14): campana(.02 + k * .13, 1900 + 150 * (k % 5), .05)           # monedas del gancho
    t = palabra(1, "nunca") + .12; golpe(t, .6); [campana(t, f, .09) for f in (2300, 3100, 4170)]  # vitrina
    t0 = palabra(3, "cinco"); paso = (L[3]["fin"] - t0) / 5
    for k in range(5): campana(t0 + k * paso, 700 * 1.12 ** k, .14)
    for k in range(6): campana(L[4]["ini"] + .3 + k * .28, 1300 if k % 2 else 1560, .06)
    golpe(palabra(5, "congelaría") + .1); golpe(palabra(6, "cuesta"), .4)
    for k in INI:
        if k > 1:
            tt = np.arange(int(.3 * SR)) / SR; ruido = np.convolve(rng.normal(size=len(tt)), np.ones(12) / 12, "same")
            suma(ruido * np.sin(np.pi * tt / .3) ** 2, INI[k] / FPS - .18, .07)
    x = np.clip(x, -1, 1) * 32767
    with wave.open("musica.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(x.astype(np.int16).tobytes())

def main():
    faltan = [i for i in range(N) if not Path(f"frames/{i:05}.jpg").exists()]
    assert not faltan, f"faltan {len(faltan)} fotogramas, el primero {faltan[0]}"
    musica(); dur = N / FPS
    mezcla = (f"[1:a]apad,atrim=0:{dur}[v];[v]asplit[v1][v2];[2:a]volume=0.55[m];[m][v1]sidechaincompress=threshold=0.05:ratio=3:release=250[md];"
              f"[v2][md]amix=inputs=2:normalize=0,acompressor=threshold=0.2:ratio=3:attack=5:release=120:makeup=1.5")
    def cmd_audio(extra): return ["ffmpeg", "-y", "-hide_banner", "-f", "lavfi", "-i", "anullsrc", "-i", "narracion.wav", "-i", "musica.wav", "-filter_complex", mezcla + extra]
    r = subprocess.run(cmd_audio(",loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[a]") + ["-map", "[a]", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = f",loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']},aresample={SR}[a]"
    subprocess.run(cmd_audio(ln) + ["-map", "[a]", "-ac", "2", "mezcla.wav"], check=True, capture_output=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", "mezcla.wav",
                          "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(dur), "-movflags", "+faststart", str(SALIDA)], stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(componer(i).tobytes())
    p.stdin.close(); assert p.wait() == 0

if __name__ == "__main__": main()
