"""python hoja.py DESDE HASTA PASO -> hoja_r.jpg (revisar imagenes ya dibujadas)"""
import sys
from pathlib import Path
from PIL import Image,ImageDraw
a,b,p=map(int,sys.argv[1:]); L=[i for i in range(a,b,p) if Path(f'plasti/{i:03}.jpg').exists()]
h=Image.new('RGB',(12*165,-(-len(L)//12)*293))
for k,i in enumerate(L):
    im=Image.open(f'plasti/{i:03}.jpg').resize((165,293)); ImageDraw.Draw(im).text((4,4),str(i),fill='white',stroke_width=2,stroke_fill='black',font_size=20); h.paste(im,(k%12*165,k//12*293))
h.save('hoja_r.jpg',quality=88)
