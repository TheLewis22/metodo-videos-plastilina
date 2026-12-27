import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D=Path("../estilos-muestra"); W,H=1080,1920
E=[(1,"1","pixar","3D tipo Pixar"),(2,"2","low-poly","Low poly"),(3,"3","plastilina","Plastilina"),(4,"4","2d-plano","2D plano"),(5,"5_final","anime","Anime"),(6,"6","cel-shading","Cel shading"),(7,"7","isometrico","Isométrico")]
F=lambda t: ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf",t)
def maqueta(im):   # tilt-shift: nitido en el chico, borroso arriba y abajo; vineta suave
    y=np.arange(H)/H; k=np.clip((np.abs(y-.56)-.15)/.2,0,1); k[y<.36]*=.0   # cartel y nube nitidos
    m=Image.fromarray(np.repeat((k*255).astype(np.uint8)[:,None],W,1)); im=Image.composite(im.filter(ImageFilter.GaussianBlur(7)),im,m)
    yy,xx=np.mgrid[0:H,0:W]; v=1-.16*np.clip(np.hypot((xx-W/2)/W,(yy-H*.5)/H)*1.5-.25,0,1)
    return Image.fromarray((np.asarray(im)*v[...,None]).astype(np.uint8))
fin=[]
for n,f,s,t in E:
    im=Image.open(f"muestras/{f}.png").convert("RGB"); assert im.size==(W,H)
    if n==7: im=maqueta(im)
    d=ImageDraw.Draw(im,"RGBA"); tx=f"{n}  {t}"; w=d.textlength(tx,font=F(34))
    d.rounded_rectangle((32,H-100,32+w+48,H-36),32,fill=(15,12,30,215)); d.text((56,H-68),tx,font=F(34),fill="white",anchor="lm")
    im.save(D/f"{n}-{s}.jpg",quality=94); fin.append((n,t,im))
w,h,g=540,960,24; C=Image.new("RGB",(4*w+5*g,2*h+3*g),(20,18,34))
for i,(n,t,im) in enumerate(fin):
    fila=i//4; x=(g if fila==0 else g+(w+g)//2)+(i%4)*(w+g); y=g+fila*(h+g)
    C.paste(im.resize((w,h),Image.LANCZOS),(x,y)); d=ImageDraw.Draw(C)
    d.ellipse((x+14,y+h-164,x+104,y+h-74),fill="#FF6B1A",outline="white",width=6); d.text((x+59,y+h-119),str(n),font=F(52),fill="white",anchor="mm")
C.save(D/"todos-los-estilos.jpg",quality=92)
