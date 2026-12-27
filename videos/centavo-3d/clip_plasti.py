"""plasti/*.jpg (12 poses/s) + voz + musica + textos -> clip de 5 s a 24 fps"""
import json, re, subprocess
import numpy as np
from PIL import Image
import montaje as m
F,DUR=24,5.0; t0=m.palabra(1,"nunca")+.12; fin=m.L[1]["fin"]
subs=[(a,b if b<fin-.05 else fin+.15,im) for a,b,im in m.SUBS if a<fin]
m.musica()
# efectos del clip: rebote de la moneda en la cabeza y chirrido de manos en el vidrio
SR=48000; x=np.zeros(int(DUR*SR))
def s(y,t,v): i=int(t*SR); x[i:i+len(y)]+=y[:len(x)-i]*v
tt=np.arange(int(.28*SR))/SR
s(np.sin(2*np.pi*(420*tt+900*tt**2))*np.exp(-tt*16),1.0,.5); s(np.sin(2*np.pi*2400*tt)*np.exp(-tt*20),1.0,.22)
for d in (.64,.95): s(np.sin(2*np.pi*(900*tt+1600*tt**2))*np.exp(-tt*22),t0+d,.13)
import wave
with wave.open("fx.wav","wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes())
af=(f"[1:a]atrim=0:{fin+.1},afade=t=out:st={fin}:d=0.1,apad,atrim=0:{DUR}[v];[2:a]atrim=0:{DUR},volume=0.55,afade=t=out:st={DUR-.4}:d=0.4[mu];[3:a]apad,atrim=0:{DUR}[fx];"
    "[v][mu][fx]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]")
out="../estilos-muestra/prueba-plastilina-5s.mp4"
p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s","1080x1920","-r",str(F),"-i","-","-i","narracion.wav","-i","musica.wav","-i","fx.wav","-filter_complex",af,
  "-map","0:v","-map","[a]","-c:v","libx264","-crf","17","-preset","slow","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-ac","2","-t",str(DUR),"-movflags","+faststart",out],stdin=subprocess.PIPE)
for i in range(int(DUR*F)):
    fr=Image.open(f"plasti/{i//2:03}.jpg").convert("RGB"); t=i/F
    m.pegar(fr,m.TITS[1],m.Y_TIT-30,9)
    for a,b,im in subs:
        if a<=t+.5/F<b: m.pegar(fr,im,m.Y_SUB+120,max(0,t-a)); break
    p.stdin.write(fr.tobytes())
p.stdin.close(); assert p.wait()==0; print("ok",out)
