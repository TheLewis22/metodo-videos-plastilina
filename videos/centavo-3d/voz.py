"""Narracion: una linea por archivo, pausas > 0.28 s recortadas -> narracion.wav + tiempos.json"""
import asyncio, json, re, subprocess, wave
import edge_tts, numpy as np

SR = 48000
GAP, TAIL, BETWEEN, HEAD, END = 0.28, 0.10, 0.30, 0.03, 0.04
LINEAS = """Recibirías ochenta y dos millones de dólares en segundos. Pero nunca los podrías tocar.
Somos más de ocho mil millones de personas. Si cada una te manda un centavo, ¿te haces millonario?
En teoría, sí. Pero pasarían cinco cosas.
Primero: tu celular colapsaría. Son ocho mil millones de notificaciones. Leyendo una por segundo, tardarías más de doscientos cincuenta años.
Segundo: tu banco te congelaría la cuenta. Tantos depósitos de golpe parecen lavado de dinero.
Tercero: las comisiones. En muchos bancos, transferir cuesta más que un centavo, así que casi nadie lo haría.
Cuarto: más de mil millones de adultos ni siquiera tienen cuenta bancaria. Nunca te llegaría todo.
Quinto: los impuestos. En muchos países un regalo así paga impuestos, y perderías una buena parte.
Y si te lo mandaran en monedas, serían más de veinte mil toneladas. Pesan más que dos torres Eiffel, y necesitarías unos ochocientos camiones para llevarlas.
Lo más curioso: aun con ochenta y dos millones, los más ricos del mundo tendrían miles de veces más que tú.
¿Tú qué harías con ochenta y dos millones? Escríbelo en los comentarios.
Y recuerda: si cada persona del mundo te manda un centavo...""".splitlines()
norm = lambda s: re.sub(r"\W", "", s.lower())

async def tts(i, texto):
    com = edge_tts.Communicate(texto, "es-ES-AlvaroNeural", rate="+15%", boundary="WordBoundary")
    audio, marcas = b"", []
    async for c in com.stream():
        if c["type"] == "audio": audio += c["data"]
        elif c["type"] == "WordBoundary":
            marcas.append([c["text"], c["offset"] / 1e7, (c["offset"] + c["duration"]) / 1e7])
    open(f"voz/{i:02}.mp3", "wb").write(audio)
    return marcas

def recortar(i, texto, marcas):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f"voz/{i:02}.mp3", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(np.float32)
    # la palabra con puntuacion sale del guion; las marcas no la traen
    tokens = texto.split()
    assert [norm(t) for t in tokens] == [norm(m[0]) for m in marcas], (tokens, marcas)
    # las marcas de edge-tts incluyen silencio: se mide el silencio real del audio
    h = SR // 100
    rms = np.sqrt((x[:len(x) // h * h].reshape(-1, h) ** 2).mean(1)) / 32768
    voz = np.flatnonzero(rms > 10 ** (-38 / 20)) 
    cortes = np.flatnonzero(np.diff(voz) > 1)
    silencios = [((voz[c] + 1) / 100, voz[c + 1] / 100) for c in cortes]
    tramos, ini = [], voz[0] / 100 - 0.02
    for a, b in silencios:
        if b - a > GAP: tramos.append((ini, a + GAP / 2)); ini = b - GAP / 2
    tramos.append((ini, min(len(x) / SR, (voz[-1] + 1) / 100 + TAIL)))
    trozos = []
    for a, b in tramos:
        seg = x[max(0, int(a * SR)):int(b * SR)].copy()
        f = int(.008 * SR)
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        trozos.append(seg)
    def mapa(t):
        pos = 0
        for a, b in tramos:
            if t <= b: return pos + max(0, t - a)
            pos += b - a
        return pos
    palabras = []
    for tok, (_, a, b) in zip(tokens, marcas):
        for s0, s1 in silencios:
            if s1 - s0 < 0.08: continue
            if s0 <= a < s1: a = s1
            if s0 < b <= s1 + 0.02: b = s0
        a, b = mapa(a), mapa(b)
        palabras.append({"t": tok, "ini": a, "fin": max(b, a + .05)})
    return np.concatenate(trozos), palabras

async def main():
    sil = lambda s: np.zeros(int(s * SR), np.float32)
    pistas, lineas, t = [sil(HEAD)], [], HEAD
    for i, texto in enumerate(LINEAS, 1):
        seg, pal = recortar(i, texto, await tts(i, texto))
        for p in pal: p["ini"] = round(p["ini"] + t, 3); p["fin"] = round(p["fin"] + t, 3)
        d = len(seg) / SR
        lineas.append({"n": i, "texto": texto, "ini": round(t, 3), "fin": round(t + d, 3), "palabras": pal})
        pistas.append(seg); t += d
        s = END if i == len(LINEAS) else BETWEEN
        pistas.append(sil(s)); t += s
    with wave.open("narracion.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(np.concatenate(pistas).astype(np.int16).tobytes())
    json.dump({"duracion": round(t, 3), "lineas": lineas}, open("tiempos.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("duracion", round(t, 2)); [print(l["n"], l["ini"], l["fin"]) for l in lineas]

asyncio.run(main())
