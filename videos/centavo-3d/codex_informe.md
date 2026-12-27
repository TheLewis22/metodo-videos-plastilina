Creé [escenas.py](escenas.py) con las 12 escenas, animaciones sincronizadas, render reanudable y bucle continuo.

**Pruebas realizadas con Blender 5.3.1**

- Construcción correcta de las 12 escenas.
- Comprobación de encuadres mediante `world_to_camera_view`.
- Verificación del bucle con coincidencia de los 610 objetos.
- Render completo de la [prueba de la escena 1](prueba/01.png).

**Limitación importante:** el render de prueba tardó aproximadamente 125 segundos, muy por encima del objetivo de 4 segundos. No rendericé las otras 11 escenas completas.

No instalé nada ni modifiqué `voz.py`, `narracion.wav` o `tiempos.json`.