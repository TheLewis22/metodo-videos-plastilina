#!/bin/bash
# Pone en cada carpeta el motor de dibujo y las voces. Uso (desde videos-2d/): bash herramientas/preparar.sh humo rayo
# El motor es claude-animation-studio, de Afaq Rashid (licencia MIT): https://github.com/i-afaqrashid/claude-animation-studio
set -e
M=.motor
[ -d "$M" ] || git clone --depth 1 https://github.com/i-afaqrashid/claude-animation-studio "$M"
E=$(dirname "$(find "$M" -path '*animation-studio/engine/render.js' | head -1)")
for P in "$@"; do
  rm -rf "$P/engine"; cp -r "$E" "$P/engine"; cp "$E/../template/index.html" "$E/../template/package.json" "$P/"
  # el largo de cada frase esta medido en score.js con este ritmo de voz
  if grep -q words_tight "$P/song.js"; then R=+15%; else R=+8%; fi
  [ -f "$P/assets/vo/words.json" ] || python herramientas/tts.py "$P/lines.json" "$P/assets/vo" es-ES-AlvaroNeural "${RITMO:-$R}"
  if grep -q words_tight "$P/song.js"; then python herramientas/tighten.py "$P/assets/vo"; fi
  echo "$P preparado"
done
