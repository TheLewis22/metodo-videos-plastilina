# tighten.py vo_dir : cuts every pause between words longer than MAXG down to MAXG; writes line_NN.wav + words_tight.json
import json, subprocess, sys, wave, numpy as np
d = sys.argv[1]; MAXG = 0.28; SR = 24000; TAIL = 0.10
W = json.load(open(f'{d}/words.json')); out = []; durs = []
for i, ws in enumerate(W):
    raw = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', f'{d}/line_{i:02d}.mp3', '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
    start = max(0, ws[0]['t'] - 0.03)
    segs = []; cur = start; shift = start; nw = []
    for j, w in enumerate(ws):
        if j > 0:
            gap = w['t'] - ws[j - 1]['end']
            if gap > MAXG:
                cut0 = ws[j - 1]['end'] + MAXG / 2; cut1 = w['t'] - MAXG / 2
                segs.append((cur, cut0)); shift += cut1 - cut0; cur = cut1
        nw.append({'w': w['w'], 't': round(w['t'] - shift, 3), 'end': round(w['end'] - shift, 3)})
    end = ws[-1]['end'] + TAIL; segs.append((cur, end))
    parts = []
    for s0, s1 in segs:
        p = a[int(s0 * SR):int(s1 * SR)].copy(); f = min(len(p), int(0.008 * SR))
        if f: p[:f] *= np.linspace(0, 1, f); p[-f:] *= np.linspace(1, 0, f)
        parts.append(p)
    y = np.concatenate(parts).clip(-32768, 32767).astype(np.int16)
    with wave.open(f'{d}/line_{i:02d}.wav', 'wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes(y.tobytes())
    out.append(nw); durs.append(round(len(y) / SR, 3))
json.dump(out, open(f'{d}/words_tight.json', 'w'), ensure_ascii=False)
print(durs, sum(durs))
