<a href="https://motionforge-gamma.vercel.app/taller/coolevolve">
<picture>
  <source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="docs/readme/banner-dark.webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/banner-light.webp">
  <source type="image/avif" media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.avif">
  <source type="image/avif" srcset="docs/readme/banner-light.avif">
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/banner-dark.webp">
  <img src="docs/readme/banner-light.webp" width="100%" alt="Una sala de servidores en miniatura: el aire frío, en cian, entra por el suelo a los racks y sale caliente, en naranja, hacia los ventiladores; delante, una página de código del controlador.">
</picture>
</a>

# CoolEvolve

**Un agente de IA que escribe, prueba y evoluciona código de control que se puede leer. Primera misión: enfriar centros de datos.**

[Documento del proyecto](docs/PROJECT.md) &nbsp;·&nbsp; [English version](README.md)

[Abre la máquina en 3D](https://motionforge-gamma.vercel.app/taller/coolevolve): gírala, párala y mira por dentro [el controlador](https://motionforge-gamma.vercel.app/taller/coolevolve#1), [el simulador](https://motionforge-gamma.vercel.app/taller/coolevolve#2), [lo que cuesta enfriar](https://motionforge-gamma.vercel.app/taller/coolevolve#3), [lo que se controla](https://motionforge-gamma.vercel.app/taller/coolevolve#4) y [la nota](https://motionforge-gamma.vercel.app/taller/coolevolve#5).

> [!NOTE]
> **En desarrollo, fase F0.** El motor evolutivo todavía no está escrito, así que no hay resultados. La imagen ilustra la idea, no es una simulación.

## Qué es

CoolEvolve es un TFG (ETSII-UPM) para que un LLM escriba y evolucione controladores de refrigeración de centros de datos en Python, puntuados por un simulador (Sinergym + EnergyPlus).
El objetivo es un controlador en código legible y auditable que gaste menos energía de refrigeración que el control estándar.
Hoy, en la fase F0, el repo contiene el documento del proyecto y su web; el motor evolutivo (`engine/`) todavía no está escrito.

## Prueba el bucle

Hay una versión de juguete en el navegador: **[evoluciona uno](https://motionforge-gamma.vercel.app/taller/coolevolve#evoluciona)**. Los cambios los propone el azar en vez de un LLM y la sala es un balance de calor en vez de EnergyPlus, así que lo que ahorra no dice nada del proyecto.

<p>
<a href="https://motionforge-gamma.vercel.app/taller/coolevolve#evoluciona">
<picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 600px)" srcset="docs/readme/evolve-tall-es.webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/evolve-wide-es.webp">
  <source type="image/avif" media="(max-width: 600px)" srcset="docs/readme/evolve-tall-es.avif">
  <source type="image/avif" srcset="docs/readme/evolve-wide-es.avif">
  <source media="(max-width: 600px)" srcset="docs/readme/evolve-tall-es.webp">
  <img src="docs/readme/evolve-wide-es.webp" width="100%" alt="Una evolución del juguete: 40 generaciones de puntos, uno por programa. El mejor gasta menos cada vez, los naranjas que se calientan de más se tiran y al lado el código del ganador crece hasta tres reglas que se leen.">
</picture>
</a>
</p>

Lo que sí enseña es por qué el evaluador es la pieza crítica:

- **Sin el límite de temperatura,** el ganador deja los servidores a 35 °C.
- **Sin días ocultos,** nadie se daría cuenta de que casi la mitad de los ganadores fallan en una ola de calor que no habían visto.

## Cómo se ejecuta

<img src="docs/readme/web.webp" alt="Portada de la web de CoolEvolve: el titular «AI is running hot» junto a una pared de racks coloreados de frío a calor, rotulada como ilustración y no como datos reales" width="100%">

Lo único ejecutable por ahora es la web (Next.js, estática, en español en `/` y en inglés en `/en`):

```bash
cd web
npm ci
npm run dev
```

Se abre en `http://localhost:3000`.

Comprobaciones, desde `web/`:

```bash
npm run lint
npm run build
```

### Despliegue

En Vercel: **Add New → Project**, importar `coolevolve`, **Root Directory: `web`** y **Deploy**. A partir de ahí, cada push a `main` se despliega solo. La web calcula su URL pública a partir del despliegue de Vercel; con un dominio propio, define `NEXT_PUBLIC_SITE_URL`. La web aún no está publicada.

## Arquitectura

- **Documento del proyecto**, en [`docs/PROJECT.md`](docs/PROJECT.md). Escrito. Problema, bucle, métricas, riesgos y fuentes.
- **Web del proyecto**, en [`web/`](web/). Funciona en local. Next.js, Tailwind, Motion y Shiki; textos en `web/content/`.
- **Motor evolutivo**, en [`engine/`](engine/). Vacío; previsto en F1. LLM que propone, Sinergym + EnergyPlus que simulan, evaluador que puntúa y selección.
- **Sistema de diseño**, en [`.design/`](.design/). Escrito. Tokens, reglas y generador del hero.

El diseño previsto del motor (herramientas, evaluador y baselines) está en las secciones 3 y 6 de [`docs/PROJECT.md`](docs/PROJECT.md).

## Resultados

Todavía no hay. Lo dice el propio [`docs/PROJECT.md`](docs/PROJECT.md): «Todavía no hay resultados publicados: las cifras de este documento describen el problema y los objetivos, no logros conseguidos». Las visualizaciones de la web llevan la etiqueta «ilustrativo».

## Licencia

El repositorio no tiene archivo de licencia: todavía no se ha elegido una. Las fuentes de `web/assets/fonts/` tienen la suya propia (SIL OFL 1.1, en los `OFL-*.txt` de esa carpeta).

## Autor

**Carlos López Parga**, estudiante de Ingeniería en Tecnologías Industriales en la ETSII-UPM (Madrid): [GitHub](https://github.com/carloslopezparga) · [LinkedIn](https://linkedin.com/in/carloslopezparga)
