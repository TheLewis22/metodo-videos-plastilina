"""Portada vertical 1080x1920 (la misma para YouTube Shorts y TikTok) desde una pose ya renderizada.
Uso (desde inca/):  python portada.py polleria 105 "¿UNA POLLERÍA|EN EL IMPERIO|INCA?" """
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
video, pose, texto = sys.argv[1], int(sys.argv[2]), sys.argv[3].split("|")
base = Path(__file__).parent; out = base.parent
img = ImageEnhance.Color(Image.open(base / video / "plasti" / f"{pose:03}.jpg").convert("RGB")).enhance(1.15)

def rotula(im, lineas, tam, ytop):
    d = ImageDraw.Draw(im); f = ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf", tam); y = ytop
    for i, s in enumerate(lineas):
        w = d.textlength(s, font=f)
        while w > im.width * .94: tam -= 4; f = ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf", tam); w = d.textlength(s, font=f)
        d.text(((im.width - w) / 2, y), s, font=f, fill="#FFD21F" if i == len(lineas) - 1 else "white", stroke_width=tam // 7, stroke_fill="black")
        y += tam * 1.12

v = img.copy(); rotula(v, texto, 120, 150); v.save(out / f"portada-{video}.jpg", quality=92)
print("ok", out / f"portada-{video}.jpg")
