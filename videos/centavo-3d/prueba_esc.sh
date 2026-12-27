# uso: prueba_esc.sh "2 3" [cuantas]  -> plasti_prueba/ y hoja.png (una fila por escena)
rm -f plasti_prueba/*.jpg
python - "$2" > poses.txt <<'PY'
import json,sys,math
d=json.load(open('tiempos.json',encoding='utf-8')); c=[0]+[round(l['ini']*12) for l in d['lineas'][1:]]+[math.ceil(d['duracion']*12)]; n=int(sys.argv[1] or 8)
for e in range(1,13): L=c[e]-c[e-1]; print(','.join(str(round(k*(L-1)/(n-1))) for k in range(n)))
PY
for n in $1; do s=$SECONDS; PCT=34 POSES=$(sed -n "${n}p" poses.txt) "${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}" -b --factory-startup -P plasti_escenas.py -- --escena $n > log_s$n.txt 2>&1
echo "escena $n: $((SECONDS-s))s $(grep -c POSE log_s$n.txt) poses"; grep -E '^\w*Error|line [0-9]+, in' log_s$n.txt | grep -v cache | tail -3; done
python - "$2" <<'PY'
import sys,glob; from PIL import Image
f=sorted(glob.glob('plasti_prueba/*.jpg')); n=int(sys.argv[1] or 8)
if f:
    a=[Image.open(x) for x in f]; w,h=a[0].size; w,h=w*300//w,h*300//w; s=Image.new('RGB',(w*n,h*-(-len(a)//n)))
    for k,i in enumerate(a): s.paste(i.resize((w,h)),(w*(k%n),h*(k//n)))
    s.save('hoja.png')
PY
