# .design

Tokens y reglas del sistema en [`DESIGN.md`](DESIGN.md). Aquí, cómo regenerar los assets.

## Assets

| Asset | Se genera con | Fuente de verdad |
|---|---|---|
| `docs/hero.svg` (1200×400) | `build-hero.mjs` | Constantes `T` (tokens) y `COPY` (texto) del script |

No hay imágenes binarias: el hero es un SVG de texto. El titular va como contornos de Syne 800, porque GitHub sirve los SVG del README como `<img>` y ahí no se cargan fuentes web. El resto es texto vivo con fuentes de reserva.

## Regenerar

Requiere Node 20 o posterior (probado con Node 22 y npm 10).

```bash
cd .design
npm ci
npm run hero        # escribe ../docs/hero.svg
npm run hero:check  # sale con error si ../docs/hero.svg no coincide con el script
```

La salida es determinista: el mismo script y las mismas dependencias dan el mismo archivo, byte a byte.

## Cambiar el texto

Edita `COPY` en `build-hero.mjs` y regenera. El texto tiene que seguir siendo verdad. Hoy el motor (`engine/`) no existe, por eso el subtítulo dice «Planned:» y la nota dice «no engine code or results yet». Cuando haya código o resultados en el repo, actualízalos.

## Dependencias

Solo para generar; no se usan en la web:

- `opentype.js`: lee la fuente y saca los contornos del titular.
- `@fontsource/syne`: Syne 800 en WOFF. Licencia SIL OFL 1.1, que permite incrustar sus contornos en documentos.
