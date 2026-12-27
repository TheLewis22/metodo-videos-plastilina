#!/bin/bash
# Portada con el mismo dibujo del video. Uso: make_thumb.sh carpeta nombre dibujo.js -> miniaturas/nombre.jpg
# dibujo.js es el cuerpo de una funcion thumb(ctx, t): el fondo, el personaje y bigText(ctx, ['LINEA 1', 'LINEA 2'], y, tamano, color)
set -e
N=$2; B=$(realpath "$3"); O=$(realpath -m miniaturas); T=$(mktemp -d); P=$1; mkdir -p "$O"
mkdir -p $T/out && cd $P && cp -r engine index.html package.json score.js song.js film.js $T/ && cp out/voice.json $T/out/ && cd $T && python3 - "$B" <<'PY'
import sys
s=open('film.js').read(); body=open(sys.argv[1]).read()
thumb='''  function bigText(ctx, lines, y, size, color, stroke = '#111') {
    lines.forEach((ln, i) => G.text(ctx, ln, W / 2, y + i * size * 1.02, { size, fam: 'Inter', weight: 900, color, stroke, strokeW: size * 0.17, align: 'center', boil: 0 }));
  }
  function thumb(ctx, t) {
'''+body+'''
  }

  Studio.film({'''
s=s.replace("  Studio.film({",thumb,1).replace("    draw,\n","    draw: thumb,\n",1)
open('film.js','w').write(s)
PY
node engine/render.js stills 1 2>&1 | grep -q still && ffmpeg -v error -y -i out/stills/t_001.00.png -q:v 2 "$O/$N.jpg" && echo "listo $O/$N.jpg"
