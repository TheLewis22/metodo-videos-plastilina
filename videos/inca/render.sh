# uso: bash render.sh polleria "1 2 ..."  -> plasti/NNN.jpg
cd "$1"; B="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
for n in $2; do s=$SECONDS; "$B" -b --factory-startup -P video.py -- --escena $n > log_f$n.txt 2>&1; echo "$1 escena $n: $((SECONDS-s))s $(grep -c POSE log_f$n.txt) poses $(grep -c Error log_f$n.txt) err"; done
