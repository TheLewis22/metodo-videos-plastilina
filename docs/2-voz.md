# 2. Voz

`python voz.py` lee `guion.txt` y crea:

- `voz/01.mp3`, `voz/02.mp3`...: una grabación por línea. La carpeta `voz` debe existir.
- `narracion.wav`: todo unido.
- `tiempos.json`: en qué segundo empieza y termina cada palabra.

Ajustes actuales, al inicio de `voz.py`:

| Ajuste | Valor |
|---|---|
| Voz | `es-ES-AlvaroNeural` (edge-tts, gratis) |
| Velocidad | +15 % |
| Pausa máxima dentro de una frase | 0,28 s |
| Pausa entre frases | 0,30 s |

`tiempos.json` manda sobre todo lo demás: los planos, los gestos, los subtítulos y los efectos se colocan buscando una **palabra**, no un segundo. Si cambias una frase y vuelves a generar la voz, casi todo se recoloca solo. Solo hay que revisar las palabras que ya no existan en el guion.
