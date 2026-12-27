# 3. Animación

## Planos

`planos.py` lista los planos como `(línea, palabra, función)`:

```python
PLANOS = [(1, None, 'a1'), (2, None, 'b1'), (2, 'uno', 'b2')]
```

`a1` empieza con la línea 1, `b1` con la línea 2 y `b2` cuando la voz dice "uno" en la línea 2. Las palabras van sin tildes ni mayúsculas. Cada plano dura al menos 8 poses.

## Escenas

En `video.py` hay una función por plano. Cada una arma el decorado, coloca la cámara y devuelve dos cosas:

- `CL`: las poses clave del personaje, con `K(tiempo, gesto, ...)`.
- `est(t, J)`: lo que se mueve en cada pose (objetos, luces, líquidos).

`q('palabra')` da el momento en que se dice esa palabra dentro del plano, para que la acción caiga justo ahí.

## El aspecto de plastilina

- **12 poses por segundo**, cada una repetida dos veces en un video a 24. Eso da el efecto de stop motion.
- Los bultos y las huellas cambian un poco en cada pose.
- El personaje se estira y se aplasta al saltar o asustarse.
- Las bocas cambian según el volumen de la voz.

El personaje fijo es el chico de pelo castaño y polo naranja (clase `Chico`, en `plastilina.py`).

## De dónde sale cada pieza

Los archivos se cargan unos a otros, por eso las carpetas deben seguir juntas:

```
escenas.py > estilos.py > plastilina.py      (dentro de cada episodio)
        > centavo-3d/plasti_escenas.py       materiales, cajas, letras, fondo
        > inca/inca_base.py                  personas y decorados
        > nvidia/video.py                    más materiales y utilidades
        > semilla-3d/cuerpo.py               el cuerpo por dentro
        > video.py del episodio              las escenas
```

`espina-3d` y `astilla-3d` también toman piezas de `moneda-3d`.

## Render

```bash
python render.py --prueba 0.2,0.8         # prueba de todos los planos al 40 %
python render.py --prueba 0.2,0.8 a1 c2   # solo esos planos
python render.py                          # completo
```

- Se puede cortar y volver a lanzar: sigue donde quedó.
- Si Blender se cierra solo, `render.py` lo relanza. Se rinde tras tres intentos sin avanzar.
- Las imágenes negras o cortadas se apartan en `plasti_rotas/` y se repiten. Suelen aparecer cuando otro programa ocupa la gráfica.
- Para rehacer un plano, borra sus imágenes de `plasti/` y lanza `render.py` otra vez.
- `python hoja.py 0 390 8` junta una de cada 8 imágenes en `hoja_r.jpg` para revisarlas de un vistazo.

La computadora debe quedar encendida y sin suspenderse. Antes del render completo conviene probar dos arranques distintos y quedarse con el que se entienda más rápido.
