# 6. Método 2D (dibujado por código)

Fue el primer método de la serie "¿Qué harías si...?". No usa Blender: cada fotograma y cada sonido se calculan en JavaScript, y un video de 60 a 75 s se dibuja sin tarjeta gráfica.

El motor es [claude-animation-studio](https://github.com/i-afaqrashid/claude-animation-studio), de Afaq Rashid (licencia MIT). No está copiado aquí: `preparar.sh` lo descarga.

## Qué hace falta

Node.js, Python con `pip install -r requirements.txt`, FFmpeg, Git y un navegador Chrome o Chromium (lo usa el motor para dibujar). Los `.sh` se ejecutan en Git Bash o Linux.

## Archivos de cada video

| Archivo | Qué tiene |
|---|---|
| `lines.json` | El guion, una frase por elemento |
| `score.js` | Los tiempos: cuánto dura cada frase y cuándo pasa cada cosa |
| `film.js` | Los dibujos y las escenas |
| `song.js` | Música, voz y un sonido por cada momento de `score.js` |

## Hacer un video

```bash
cd videos-2d
bash herramientas/preparar.sh humo    # descarga el motor y genera la voz
cd humo
node song.js                          # out/music.wav
node engine/render.js stills 1 20     # imágenes sueltas para revisar
cd ..
bash herramientas/queue.sh humo       # video completo; acepta varios seguidos
```

Para uno nuevo, copia una carpeta y cambia sus cuatro archivos. La duración de cada frase (`LINE_DUR` en `score.js`) se mide con la voz ya generada: si cambias el guion o el ritmo, hay que actualizarla.

## Herramientas

| Archivo | Para qué |
|---|---|
| `tts.py` | Voz con edge-tts y tiempo de cada palabra |
| `tighten.py` | Recorta las pausas de más de 0.28 s |
| `build_film.py` | Crea `film.js` a partir de una plantilla y de las escenas de `parts/` |
| `make_thumb.sh` | Portada con los mismos dibujos del video |
| `queue.sh` | Dibuja varios videos seguidos |

`auto-agua` quedó a medio animar.
