#!/bin/bash
# Dibuja varios videos seguidos. Uso (desde videos-2d/): bash herramientas/queue.sh humo rayo arenas
for P in "$@"; do
  (cd "$P" && mkdir -p out && node song.js > out/render.log 2>&1 && node engine/render.js video >> out/render.log 2>&1 \
    && node engine/render.js mux >> out/render.log 2>&1 && node engine/render.js verify >> out/render.log 2>&1) \
    && echo "$P listo" || echo "$P FALLO: mira $P/out/render.log"
done
