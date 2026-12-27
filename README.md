# Método para hacer Shorts en plastilina 3D

Así se hace un video corto vertical (1080x1920, 30 a 60 s) para YouTube Shorts y TikTok: guion, voz, animación en Blender, montaje y publicación. Todo se programa en Python; no se anima a mano.

![Fotogramas del video del agua](docs/img/ejemplo-agua.jpg)

## El proceso

| Paso | Qué se hace | Archivo | Resultado | Guía |
|---|---|---|---|---|
| 1 | Escribir el guion, una frase por línea | `guion.txt` | | [Guion](docs/1-guion.md) |
| 2 | Generar la voz | `voz.py` | `narracion.wav`, `tiempos.json` | [Voz](docs/2-voz.md) |
| 3 | Decidir los planos | `planos.py` | lista de cortes | [Animación](docs/3-animacion.md) |
| 4 | Animar y dibujar cada plano | `video.py`, `render.py` | `plasti/*.jpg` | [Animación](docs/3-animacion.md) |
| 5 | Unir imagen, voz, música, efectos y textos | `montaje.py` | el `.mp4` | [Montaje](docs/4-montaje.md) |
| 6 | Revisar el audio y hacer la portada | `revisa_audio.py`, `portada.py` | `portada-*.jpg` | [Montaje](docs/4-montaje.md) |
| 7 | Publicar o programar | Zernio | | [Publicación](docs/5-publicar.md) |

## Qué hace falta

- Windows con [Blender 5.3](https://www.blender.org/download/). Si está en otra ruta, ponla en la variable de entorno `BLENDER`.
- Python 3.12 o más nuevo y `pip install -r requirements.txt`.
- [FFmpeg](https://ffmpeg.org/) disponible en la terminal.
- La letra Arial Black (`C:/Windows/Fonts/ariblk.ttf`), que ya viene con Windows.
- Internet para generar la voz.

Con gráfica integrada, dibujar un video tarda entre 1 y 3 horas.

## Hacer un video nuevo

1. Copia `videos/agua-3d` con otro nombre **dentro de `videos/`**. Las carpetas comparten piezas entre sí, así que no se pueden mover sueltas.
2. Cambia `guion.txt`, y luego:

```bash
cd videos/mi-video-3d
mkdir voz
python voz.py                        # voz y tiempos de cada palabra
python planos.py                     # muestra los cortes de planos.py
python render.py --prueba 0.2,0.8    # dos imágenes por plano: mira hoja_prueba.jpg
python render.py                     # render completo; si se corta, vuelve a lanzarlo y continúa
python montaje.py --prueba 1,10,20   # prueba de textos: mira hoja_montaje.jpg
python montaje.py                    # video final, en la carpeta videos/
python revisa_audio.py               # comprueba que se oyen los efectos y no tapan la voz
python portada.py 5 "LÍNEA 1|LÍNEA 2"   # portada a partir de la imagen 5
```

3. Antes del render hay que escribir los planos en `video.py` y cambiar en `montaje.py` y `portada.py` los textos, los efectos y el nombre del archivo de salida.

Los efectos de sonido no están en el repositorio. Hay que ponerlos en `sfx/`; la lista está en la [guía de montaje](docs/4-montaje.md#efectos-de-sonido).

## Carpetas

| Carpeta | Para qué sirve |
|---|---|
| `videos/agua-3d` | El episodio más reciente. **Es la plantilla para empezar uno nuevo.** |
| `videos/semilla-3d`, `moneda-3d`, `espina-3d`, `gases-3d`, `astilla-3d` | Los otros episodios de "¿Qué pasa dentro de tu cuerpo si...?" |
| `videos/semilla-3d/cuerpo.py` | Garganta, esófago, estómago e intestino reutilizables |
| `videos/nvidia` | Episodio "CEO por un día"; de aquí salen materiales y personas genéricas |
| `videos/inca` | Serie "¿Y si... en el Imperio Inca?" (pollería y celular). Uso: `bash render.sh polleria "1 2 3"` y `python montaje.py polleria` |
| `videos/centavo-3d` | Episodio "todos te transfieren un centavo" y las primeras pruebas de estilo. `encargo.md` es el pedido con el que Codex escribió la primera versión |
| `videos-2d/` | El método anterior, dibujado por código en 2D: 9 videos de "¿Qué harías si...?". [Guía](docs/6-metodo-2d.md) |
| `guiones/` | Guiones con escenas y fuentes |
| `docs/` | Las guías de cada paso |

