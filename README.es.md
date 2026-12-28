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

[Documento del proyecto](docs/PROJECT.md) &nbsp;·&nbsp; [In English](README.md)

[Abre la máquina en 3D](https://motionforge-gamma.vercel.app/taller/coolevolve): gírala, párala y mira por dentro [el controlador](https://motionforge-gamma.vercel.app/taller/coolevolve#1), [el simulador](https://motionforge-gamma.vercel.app/taller/coolevolve#2), [lo que cuesta enfriar](https://motionforge-gamma.vercel.app/taller/coolevolve#3), [lo que se controla](https://motionforge-gamma.vercel.app/taller/coolevolve#4) y [la nota](https://motionforge-gamma.vercel.app/taller/coolevolve#5).

> [!NOTE]
> **En desarrollo, fase F0.** El documento del proyecto y su web están escritos. El motor evolutivo no, así que todavía no hay resultados: todo lo que sigue describe el diseño. La imagen ilustra la idea, no es una simulación.

## La idea

La refrigeración se lleva entre el 7 y el 30 % de la energía de un centro de datos según la IEA, y hasta el 55 % según el IIR ([fuentes](docs/PROJECT.md#14-fuentes)). Se suele gobernar con reglas fijas; la investigación ha probado el aprendizaje por refuerzo, que ahorra energía pero deja una red que nadie puede leer.

CoolEvolve busca una tercera vía: un LLM propone controladores en Python corriente, un simulador los puntúa y de los mejores sale la siguiente generación. Lo que queda es un programa corto que un ingeniero puede leer, auditar y poner en marcha.

1. **Proponer.** Un LLM cambia los mejores controladores.
2. **Simular.** Sinergym y EnergyPlus hacen funcionar el centro de datos con cada uno.
3. **Puntuar.** La energía de refrigeración, más una penalización por temperatura.
4. **Seleccionar.** Sobreviven los mejores, con algo de diversidad, y vuelta a empezar.

Comparado con lo que hay:

- **El control estándar** es la referencia en energía. Se puede leer y necesita pocas simulaciones.
- **El aprendizaje por refuerzo** ahorra mucho en simulación, pero necesita miles de episodios y acaba siendo una caja negra.
- **CoolEvolve** aspira a ahorrar lo mismo o más, con código que se lee y con menos simulaciones. Eso está por medir.

El evaluador es la pieza crítica, porque el agente se aprovechará de cualquier cosa que mida. El diseño lleva límites duros de temperatura, episodios de prueba ocultos, climas y cargas que no ha visto, ejecución aislada y una revisión del ganador a mano.

## Prueba el bucle

Hay una versión de juguete en el navegador: **[evoluciona uno](https://motionforge-gamma.vercel.app/taller/coolevolve#evoluciona)**. Los cambios los propone el azar en vez de un LLM y la sala es un balance de calor en vez de EnergyPlus, así que lo que ahorra no dice nada del de verdad.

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

## Hoja de ruta

| Fase | Qué |
| --- | --- |
| **F0 · Base técnica** (ahora)<br>Oct–nov 2026 | Reproducir un ejemplo de ShinkaEvolve y ejecutar Sinergym |
| F1 · MVP<br>Dic 2026–feb 2027 | Las referencias (control por defecto, PPO, SAC) y el primer controlador evolucionado |
| F2 · Rigor<br>Mar–jun 2027 | Varios climas y cargas |
| F3 · Paper<br>Jun–ago 2027 | Envío a un workshop |
| F4 · Piloto<br>Sep–dic 2027 | Piloto con un gemelo digital real |
| F5 · TFG<br>Ene–jun 2028 | Memoria y defensa |

## Qué hay en este repositorio

- **Documento del proyecto**, en [`docs/PROJECT.md`](docs/PROJECT.md) ([en inglés](docs/PROJECT.en.md)). Escrito. Problema, bucle, métricas, riesgos y fuentes.
- **Web del proyecto, en español y en inglés**, en [`web/`](web/). Funciona en local; todavía no está publicada.
- **Motor evolutivo**, en [`engine/`](engine/). Vacío: previsto para la F1.

## Abrir la web

<img src="docs/readme/web.webp" alt="Portada de la web de CoolEvolve: el titular «AI is running hot» junto a una pared de racks coloreados de frío a calor, rotulada como ilustración y no como datos reales" width="100%">

```bash
cd web
npm ci
npm run dev
```

Se abre en `http://localhost:3000`, en español; la versión en inglés está en `/en`. `npm run lint` y `npm run build` son las comprobaciones. Sus gráficos llevan escrito que son ilustrativos.

<details>
<summary>Publicarla</summary>

En Vercel: **Add New → Project**, importa `coolevolve`, pon **Root Directory** en `web` y despliega. La web saca su dirección pública del propio despliegue; con un dominio tuyo, define `NEXT_PUBLIC_SITE_URL`.

</details>

## Licencia

Todavía no hay archivo de licencia, así que de momento todos los derechos están reservados. Las fuentes de `web/assets/fonts/` conservan la suya (SIL OFL 1.1).

---

<sub>Trabajo de fin de grado de <a href="https://github.com/carloslopezparga">Carlos López Parga</a> en la ETSII-UPM, Madrid · <a href="https://www.linkedin.com/in/carloslopezparga">LinkedIn</a> · la imagen es una <a href="https://github.com/carloslopezparga/carloslopezparga/tree/main/scripts/blender">escena de Blender escrita en Python</a></sub>
