import sys; from PIL import Image
fs=sys.argv[1:]; h=Image.new("RGB",(500*len(fs),889))
for i,f in enumerate(fs): h.paste(Image.open(f"muestras/{f}.png").convert("RGB").resize((500,889),Image.LANCZOS),(500*i,0))
h.save("hoja.png")
