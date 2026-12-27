# usage: python3 tts.py lines.json outdir voice  -> outdir/line_NN.mp3 + outdir/words.json
import asyncio, json, os, sys, edge_tts
lines = json.load(open(sys.argv[1])); out = sys.argv[2]; voice = sys.argv[3]; RATE = sys.argv[4] if len(sys.argv) > 4 else '+0%'
P = os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy')
os.makedirs(out, exist_ok=True)
async def one(i, text):
    c = edge_tts.Communicate(text, voice, proxy=P, boundary='WordBoundary', rate=RATE)
    words = []; audio = bytearray()
    async for ch in c.stream():
        if ch['type'] == 'audio': audio += ch['data']
        elif ch['type'] == 'WordBoundary': words.append({'w': ch['text'], 't': ch['offset'] / 1e7, 'end': (ch['offset'] + ch['duration']) / 1e7})
    open(f'{out}/line_{i:02d}.mp3', 'wb').write(audio)
    return words
async def main():
    res = []
    for i, t in enumerate(lines): res.append(await one(i, t))
    json.dump(res, open(f'{out}/words.json', 'w'), ensure_ascii=False)
asyncio.run(main())
print('ok', len(lines))
