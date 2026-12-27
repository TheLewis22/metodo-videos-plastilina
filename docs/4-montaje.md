# 4. Montaje

`python montaje.py` une las imágenes, la voz, la música, los efectos y los textos en un `.mp4` de 1080x1920 a 24 fps. El de cada episodio parte de `centavo-3d/montaje.py` y cambia solo lo que necesita.

Lo que se edita en cada episodio:

| Variable | Qué controla |
|---|---|
| `GANCHO` | Texto grande del primer cuadro |
| `ROTULOS` | Textos amarillos o rojos y en qué planos salen |
| `RETRASO` | Rótulos que esperan a que se diga una palabra |
| `SUBY` | Altura del subtítulo en cada plano, para no tapar lo importante |
| `GOLPES` | Efectos: `(línea, palabra, efecto, volumen, desfase)` |

También hay que cambiar el nombre del `.mp4` de salida.

## Subtítulos

Salen solos de `tiempos.json`: mayúsculas, blanco con borde negro, pocas palabras a la vez. Se corren a la izquierda para dejar libres los botones de TikTok.

## Sonido

- La **música** la genera el propio código, así que no tiene derechos de terceros.
- El volumen de la música baja cuando habla la voz, y el total queda en -14 LUFS.
- `python revisa_audio.py` comprueba que cada efecto está en el video y cuántos decibelios queda por debajo de la voz.

## Efectos de sonido

No se incluyen aquí. Van en la carpeta `sfx/` de cada episodio, en **WAV de 24 bits y 48 kHz**, con estos nombres:

`abucheo`, `apaga`, `apaga2`, `aplauso`, `asombro`, `boing`, `brillo`, `caja`, `correr`, `crackle`, `disco`, `foto`, `glitch`, `golpe`, `metal`, `pagina`, `pop`, `risas`, `sizzle`, `tic`, `trombon`, `whoosh`

Los originales vienen de la biblioteca de efectos de vidIQ. Usa solo efectos con licencia que permita monetizar y anota de dónde salió cada uno.

## Portada

`python portada.py POSE "LÍNEA 1|LÍNEA 2"` toma una imagen de `plasti/` y le pone el título. La misma portada vertical sirve para YouTube y TikTok.

## Antes de publicar

- El primer cuadro ya muestra la acción y el texto grande.
- Ningún texto tapa la cara ni el objeto principal.
- Ningún texto revela la sorpresa antes que la voz.
- El final conecta con el inicio.
- No hay imágenes negras.
