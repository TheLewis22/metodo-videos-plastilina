#!/bin/bash
# uso: prueba_todas.sh "1 2 3" [pct]
B="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
for n in $1; do s=$SECONDS; "$B" -b --factory-startup -P escenas.py -- --escena $n --prueba ${2:+--pct $2} > log_$n.txt 2>&1; echo "escena $n: $((SECONDS-s))s $(grep -cE 'AVISO' log_$n.txt) avisos $(grep -E 'Error|Traceback' log_$n.txt | grep -v cache | head -2)"; done
