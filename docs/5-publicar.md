# 5. Publicación

Se programa en YouTube y TikTok a la vez con [Zernio](https://zernio.com), desde su conector (MCP). Los identificadores de las cuentas no se guardan en este repositorio.

## Pasos

1. Subir el video y la portada: `create_media_upload`, luego enviar el archivo con `PUT` a la dirección que devuelve y cerrar con `complete_media_upload`.
2. Crear una sola publicación para las dos plataformas con `create_post`, con fecha, hora y zona horaria (`America/Lima`).
3. Comprobar con `get_post` que quedó programada, con su portada y su texto.

## Opciones que importan

| Plataforma | Opciones |
|---|---|
| YouTube | `title`, `visibility: public`, `madeForKids: false`, `thumbnailUrl`, `tags` |
| TikTok | `privacyLevel: PUBLIC_TO_EVERYONE`, `allowComment`, `allowDuet`, `allowStitch`, `contentPreviewConfirmed`, `expressConsentGiven`, `thumbnailUrl` |

- No enviar `profileId` junto con `platforms`: la publicación se queda en borrador.
- En TikTok, la portada va en `thumbnailUrl` y no se puede cambiar después de publicar.
- Para un texto distinto en TikTok se usa `customContent`.

## Horas (Perú)

| Lun | Mar | Mié | Jue | Vie | Sáb | Dom |
|---|---|---|---|---|---|---|
| 6 PM | 7 PM | 6 PM | 5 PM | 2 PM | 11 AM | 7 PM |

Son un punto de partida; conviene ajustarlas con los datos de audiencia de YouTube Studio.

## Medir cómo va un video

También con Zernio, desde `call_operation` con la operación `getInsightsMetrics`:

```json
{"accountId": "<cuenta>", "platformPostId": "<id del video>", "groupBy": "retention"}
```

- La retención dice en qué segundo se va la gente. YouTube tarda 2 o 3 días en darla.
- Si la respuesta trae `syncPending: true`, los ceros no son reales: hay que esperar y volver a pedirla.
- Para comparar videos, mirar las vistas de cada uno a las mismas horas de publicado (por ejemplo, 24 y 48 h).
