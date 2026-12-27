# uso: bash prueba.sh polleria "1 2 3" [poses por escena]
cd "$1"; B="${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}"; rm -f plasti_prueba/*.jpg
for n in $2; do s=$SECONDS
 P=$(python -c "import json,math;d=json.load(open('tiempos.json',encoding='utf-8'));c=[0]+[round(l['ini']*12) for l in d['lineas'][1:]]+[math.ceil(d['duracion']*12)];L=c[$n]-c[$n-1];k=${3:-3};print(','.join(str(round(i*(L-1)/(k-1))) for i in range(k)))")
 PCT=30 POSES=$P "$B" -b --factory-startup -P video.py -- --escena $n > log_s$n.txt 2>&1
 echo "escena $n: $((SECONDS-s))s $(grep -c POSE log_s$n.txt) poses"; grep -E 'Error|line [0-9]+, in' log_s$n.txt | grep -v cache | tail -4; done
python - "${3:-3}" <<'PY'
import sys,glob; from PIL import Image
f=sorted(glob.glob('plasti_prueba/*.jpg')); n=int(sys.argv[1])
if f:
    a=[Image.open(x) for x in f]; w,h=240,427; s=Image.new('RGB',(w*n,h*-(-len(a)//n)))
    for k,i in enumerate(a): s.paste(i.resize((w,h)),(w*(k%n),h*(k//n)))
    s.save('hoja.png')
PY
