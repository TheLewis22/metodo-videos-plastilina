POSES=$1 "${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}" -b --factory-startup -P plastilina.py -- --escena 1 > log_p.txt 2>&1; grep -E 'POSE|Error|line [0-9]+' log_p.txt | grep -v cache | tail -12
python - "$1" <<'PY'
import sys; from PIL import Image
L=[int(x) for x in sys.argv[1].split(',')]; n=len(L); c=min(n,6); f=-(-n//c); h=Image.new("RGB",(405*c,720*f))
for k,i in enumerate(L): h.paste(Image.open(f"plasti/{i:03}.jpg").resize((405,720)),(405*(k%c),720*(k//c)))
h.save("hoja.png")
PY
