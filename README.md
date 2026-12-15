<p align="center">
<img src="docs/hero.svg" width="100%" alt="coolevolve. Planned: an LLM that evolves readable control code for data-centre cooling. Phase F0, in development: no engine code or results yet.">
</p>

![status: en desarrollo](https://img.shields.io/badge/status-en%20desarrollo-d9a441?style=flat-square&labelColor=0b0b0b)
![fase: F0](https://img.shields.io/badge/fase-F0-d9a441?style=flat-square&labelColor=0b0b0b)

## Qué es

CoolEvolve es un TFG (ETSII-UPM) para que un LLM escriba y evolucione controladores de refrigeración de centros de datos en Python, puntuados por un simulador (Sinergym + EnergyPlus).
El objetivo es un controlador en código legible y auditable que gaste menos energía de refrigeración que el control estándar.
Hoy, en la fase F0, el repo contiene el documento del proyecto y su web; el motor evolutivo (`engine/`) todavía no está escrito.

## Cómo se ejecuta

Lo único ejecutable por ahora es la web (Next.js, estática, en español en `/` y en inglés en `/en`):

```bash
cd web
npm ci
npm run dev      # http://localhost:3000
```

Comprobaciones, desde `web/`:

```bash
npm run lint
npm run build
```

Para regenerar el hero de este README, consulta [`.design/README.md`](.design/README.md).

### Despliegue

En Vercel: **Add New → Project**, importar `coolevolve`, **Root Directory: `web`** y **Deploy**. A partir de ahí, cada push a `main` se despliega solo. La web calcula su URL pública a partir del despliegue de Vercel; con un dominio propio, define `NEXT_PUBLIC_SITE_URL`. La web aún no está publicada.

## Arquitectura

| Pieza | Ruta | Estado |
|---|---|---|
| Documento del proyecto: problema, bucle, métricas, riesgos y fuentes | [`docs/PROJECT.md`](docs/PROJECT.md) | Escrito |
| Web del proyecto: Next.js, Tailwind, Motion y Shiki; textos en `web/content/` | [`web/`](web/) | Funciona en local |
| Motor evolutivo: LLM que propone, Sinergym + EnergyPlus que simulan, evaluador que puntúa y selección | [`engine/`](engine/) | Vacío; previsto en F1 |
| Sistema de diseño: tokens, reglas y generador del hero | [`.design/`](.design/) | Escrito |

El diseño previsto del motor (herramientas, evaluador y baselines) está en las secciones 3 y 6 de [`docs/PROJECT.md`](docs/PROJECT.md).

## Resultados

Todavía no hay. Lo dice el propio [`docs/PROJECT.md`](docs/PROJECT.md): «Todavía no hay resultados publicados: las cifras de este documento describen el problema y los objetivos, no logros conseguidos». Las visualizaciones de la web llevan la etiqueta «ilustrativo».

## Licencia

El repositorio no tiene archivo de licencia: todavía no se ha elegido una. Las fuentes de `web/assets/fonts/` tienen la suya propia (SIL OFL 1.1, en los `OFL-*.txt` de esa carpeta).

## Autor

**Carlos López Parga**, estudiante de Ingeniería en Tecnologías Industriales en la ETSII-UPM (Madrid): [GitHub](https://github.com/carloslopezparga) · [LinkedIn](https://linkedin.com/in/carloslopezparga)
