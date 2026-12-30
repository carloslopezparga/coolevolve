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

[El motor](engine/README.es.md) &nbsp;·&nbsp; [La historia de su primera tanda](docs/CASE_STUDY.es.md) &nbsp;·&nbsp; [Documento del proyecto](docs/PROJECT.md) &nbsp;·&nbsp; [In English](README.md)

[Abre la máquina en 3D](https://motionforge-gamma.vercel.app/taller/coolevolve): gírala, párala y mira por dentro [el controlador](https://motionforge-gamma.vercel.app/taller/coolevolve#1), [el simulador](https://motionforge-gamma.vercel.app/taller/coolevolve#2), [lo que cuesta enfriar](https://motionforge-gamma.vercel.app/taller/coolevolve#3), [lo que se controla](https://motionforge-gamma.vercel.app/taller/coolevolve#4) y [la nota](https://motionforge-gamma.vercel.app/taller/coolevolve#5).

> [!NOTE]
> **En desarrollo, fase F1.** El motor funciona y ha hecho [su primera tanda](#primeros-resultados), en simulación. Es un solo edificio y una sola tanda: [esto es lo que no demuestra](engine/README.es.md#lo-que-no-demuestra). La imagen de arriba ilustra la idea.

## La idea

La refrigeración se lleva entre el 7 y el 30 % de la energía de un centro de datos según la IEA, y hasta el 55 % según el IIR ([fuentes](docs/PROJECT.md#14-fuentes)). Se suele gobernar con reglas fijas; la investigación ha probado el aprendizaje por refuerzo, que ahorra energía pero deja una red que nadie puede leer.

CoolEvolve busca una tercera vía: un LLM propone controladores en Python corriente, un simulador los puntúa y de los mejores sale la siguiente generación. Lo que queda es un programa corto que un ingeniero puede leer, auditar y poner en marcha.

1. **Proponer.** Un LLM cambia los mejores controladores.
2. **Simular.** EnergyPlus hace funcionar el centro de datos de [Sinergym](https://github.com/ugr-sail/sinergym) con cada uno.
3. **Puntuar.** La electricidad que deja de pagar todo el edificio. El calor es un límite: quien se lo salta queda fuera.
4. **Seleccionar.** Sobreviven los mejores, con algo de diversidad, y vuelta a empezar.

Comparado con lo que hay:

- **El control estándar** es la referencia en energía. Se puede leer y necesita pocas simulaciones.
- **El aprendizaje por refuerzo** ahorra mucho en simulación, pero necesita más ensayos y acaba siendo una caja negra.
- **CoolEvolve** aspira a ahorrar lo mismo o más, con código que se lee y con menos simulaciones. En su primera tanda lo ha conseguido frente a dos redes, [con estos límites](engine/README.es.md#frente-a-las-redes).

El evaluador es la pieza crítica, porque el agente se aprovechará de cualquier cosa que mida. Lleva límites duros de temperatura, de agua y de humedad, episodios de prueba ocultos, climas y cargas de los que nadie ha aprendido, y revisa cada programa antes de ejecutarlo. Falta una parte del diseño: que otra persona revise a mano al ganador.

## Primeros resultados

Claude escribió [29 controladores](engine/results/first-run/README.es.md). El mejor ahorra un **32,8 %** de la electricidad de frío en un examen de siete años enteros simulados, en cinco climas, y ninguna sala pasa de 27,02 °C. El mejor de 987 escritos al azar ahorra un 21,5 %, y tres números fijos, elegidos lo mejor posible, un 20,5 %.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="docs/readme/first-run-tall-es-dark.svg">
  <source media="(max-width: 600px)" srcset="docs/readme/first-run-tall-es-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/first-run-wide-es-dark.svg">
  <img src="docs/readme/first-run-wide-es-light.svg" width="100%" alt="Dos gráficos. A la izquierda, el mejor ahorro según los programas probados en doce semanas de Chicago: Claude llega al 35,0 % con el 27.º; el azar, al 29,8 % en la mejor de sus tres tandas de 329; tres números fijos, al 22,2 %. A la derecha, los siete años del examen: el ganador ahorra entre el 21,5 % de Tucson y el 46,2 % de Port Angeles, y en todos más que los otros dos.">
</picture>

- **Se puede leer.** [El ganador](engine/results/first-run/winner.py) tiene 18 líneas, y se puede [mirar cómo decide](https://motionforge-gamma.vercel.app/taller/coolevolve#ganador) hora a hora. Cada una de sus reglas se puede quitar para ver [cuánto vale](engine/README.es.md#la-primera-tanda). Así se supo que la mitad de sus líneas valen menos de un punto en el examen.
- **Dos redes neuronales se quedan atrás.** Con las mismas semanas para aprender, SAC se acerca en 100 episodios. En el examen se salta el límite en tres años de siete, y PPO en cinco. [La comparación](engine/README.es.md#frente-a-las-redes) dice también qué hace mejor SAC.
- **Contar solo el frío elige al que no es.** En el modelo del propio banco de pruebas, las salas más calientes gastan un 16 % menos en frío y hacen gastar tanto más a los servidores que [todo el edificio paga un 13 % más](engine/README.es.md#qué-cuenta-como-mejor).
- **El azar se aprende sus semanas de memoria.** Diez de sus doce finalistas se calentaron de más en episodios que no habían visto. Por eso hay un grupo para aprender y otro para elegir.

## Prueba el bucle

El de verdad son tres líneas, y sin clave: [el motor](engine/README.es.md). Y hay una versión de juguete en el navegador: **[evoluciona uno](https://motionforge-gamma.vercel.app/taller/coolevolve#evoluciona)**. Ahí los cambios los propone el azar en vez de un LLM y la sala es un balance de calor en vez de EnergyPlus, así que lo que ahorra no dice nada del de verdad.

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

Lo que sí enseña el juguete es por qué el evaluador es la pieza crítica:

- **Sin el límite de temperatura,** el ganador deja los servidores a 35 °C.
- **Sin días ocultos,** nadie se daría cuenta de que casi la mitad de los ganadores fallan en una ola de calor que no habían visto.

## Hoja de ruta

| Fase | Qué |
| --- | --- |
| F0 · Base técnica<br>Oct–nov 2026 | Ejecutar Sinergym: hecho. Reproducir un ejemplo de ShinkaEvolve: pendiente |
| **F1 · MVP** (ahora)<br>Dic 2026–feb 2027 | Control por defecto, PPO, SAC y el primer controlador evolucionado: hechos. La misma tanda por la API: pendiente |
| F2 · Rigor<br>Mar–jun 2027 | Varios climas y cargas |
| F3 · Paper<br>Jun–ago 2027 | Envío a un workshop |
| F4 · Piloto<br>Sep–dic 2027 | Piloto con un gemelo digital real |
| F5 · TFG<br>Ene–jun 2028 | Memoria y defensa |

## Qué hay en este repositorio

- **Documento del proyecto**, en [`docs/PROJECT.md`](docs/PROJECT.md) ([en inglés](docs/PROJECT.en.md)). Escrito. Problema, bucle, métricas, riesgos y fuentes.
- **Web del proyecto, en español y en inglés**, en [`web/`](web/). Funciona en local; todavía no está publicada.
- **Motor evolutivo**, en [`engine/`](engine/). Funciona, y se prueba en Linux, en Windows y en Mac. Con todos los programas de la primera tanda.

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

[MIT](LICENSE) © 2026 Carlos López Parga. Las fuentes de `web/assets/fonts/` conservan la suya (SIL OFL 1.1).

---

<sub>Trabajo de fin de grado de <a href="https://github.com/carloslopezparga">Carlos López Parga</a> en la ETSII-UPM, Madrid · <a href="https://www.linkedin.com/in/carloslopezparga">LinkedIn</a> · la imagen es una <a href="https://github.com/carloslopezparga/carloslopezparga/tree/main/scripts/blender">escena de Blender escrita en Python</a></sub>
