"${BLENDER:-C:/Program Files/Blender Foundation/Blender 5.3/blender.exe}" -b --factory-startup -P plasti_miniatura.py -- --escena 1 > log_mini.txt 2>&1
python - <<'PY'
import montaje as m
from PIL import Image
im=Image.open("prueba/mini_plasti.png").convert("RGB").resize((1280,720),Image.LANCZOS)
for s,t,c,y in (("¿$0.01",170,"#FFD21F",240),("DE TODOS?",150,"white",430)):
    x=m.texto(s,t,c,16,ancho=670); im.paste(x,(30,y-x.height//2),x)
im.save("../que-pasaria-si-todos-te-transfieren-un-centavo-plastilina-miniatura.jpg",quality=93)
PY
