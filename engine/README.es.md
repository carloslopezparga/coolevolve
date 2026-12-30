[← CoolEvolve](../README.es.md) &nbsp;·&nbsp; [In English](README.md)

# El motor

Los controladores son texto. EnergyPlus hace funcionar un centro de datos con cada uno, un evaluador lo puntúa y de los mejores sale el siguiente.

```bash
cd engine
pip install -e .

# lo mejor que dan tres
# números fijos
python -m coolevolve fixed

# cien al azar: sin clave
python -m coolevolve \
  evolve mine --budget 100

# en qué se va la electricidad
python -m coolevolve look \
  results/first-run/winner.py
```

Python 3.12 o posterior, en Linux, en Windows o en un Mac con Apple silicon. EnergyPlus viene con la instalación. Un año entero del centro de datos tarda unos diez segundos.

## Un controlador

Una función de Python que se ejecuta cada diez minutos de la simulación. Esta sigue al aire de fuera mientras está fresco y seco, y es [la mitad del ganador](#la-primera-tanda):

```python
def controller(obs, memory):
    out = obs["outdoor_temp"]
    dp = obs["outdoor_dewpoint"]
    air = max(out + 1.5, 12.0)
    if dp > 12.5 or air > 18.2:
        air = 18.2
    water = 5.0
    if out < 18:
        water = 10.0
    return {
        "room": 27.0,
        "water": water,
        "air": air,
    }
```

- **Mueve tres cosas,** en °C: lo que piden los termostatos de las salas (de 20 a 27), el agua que sale de la enfriadora (de 5 a 10) y el aire que va a los servidores (de 12 a 24). Ninguna se mueve más de un grado cada vez.
- **Lee lo que sabe un edificio de verdad:** el tiempo que hace fuera, la carga de los servidores, la temperatura de las dos salas, la potencia del frío, la hora y sus propios mandos. En `memory` guarda lo que quiera recordar.
- **Solo sabe hacer cuentas.** El texto puede haberlo escrito un modelo de lenguaje, así que [`controller.py`](coolevolve/controller.py) lo revisa antes de ejecutarlo. Sin `import`, sin `while` y sin recursión: siempre termina. Y 300 nodos de sintaxis como mucho, unas treinta líneas, porque uno que no lee nadie no es un resultado de este proyecto.

El centro de datos es el de dos zonas del banco de pruebas de [Sinergym](https://github.com/ugr-sail/sinergym), con sus archivos de clima. Están sus dos mandos y uno más: la temperatura del aire impulsado, que el banco de pruebas deja fija y es lo primero que se mueve en una planta de verdad. [Una prueba](tests/test_plant.py) comprueba que el edificio gasta aquí lo que dice Sinergym.

## Qué cuenta como mejor

Un agente optimiza lo que le midan, así que el cuidado está en [`evaluate.py`](coolevolve/evaluate.py).

**Paga todo el edificio.** Este es el porqué. En el modelo que trae el banco de pruebas, la potencia de los procesadores sigue la curva de ejemplo del manual de EnergyPlus, y se dobla entre 15 y 30 °C. Un año en Chicago con ella:

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="../docs/readme/trap-tall-es-dark.svg">
  <source media="(max-width: 600px)" srcset="../docs/readme/trap-tall-es-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../docs/readme/trap-wide-es-dark.svg">
  <img src="../docs/readme/trap-wide-es-light.svg" width="100%" alt="Dos barras con la electricidad de un año en Chicago. Con las salas a 23 °C, como viene, 128,7 MWh de frío y 906,6 de los servidores: 1.035,3. Con las salas a 27 °C, 108,5 y 1.062,9: 1.171,4, un 13 % más.">
</picture>

Calentar las salas ahorra un 16 % del frío, y quien mire solo eso elige el controlador que sube la factura. ASHRAE deja ese aumento de los servidores en [un 3 a un 7 %](https://www.ashrae.org/File%20Library/Technical%20Resources/Publication%20Errata%20and%20Updates/Errata_DataProcessing3rdEd.pdf) y no en un 100 %, así que aquí van con un 5 %. Y lo que un controlador les haga gastar de más se le cobra, con cualquier curva.

**El calor es un límite y no un coste.** Ninguna de las dos salas pasa de 27 °C, salvo en un paso de cada mil, y nunca de 28. No hay ahorro que lo compense.

**Lo que nadie paga también es un límite.** Los enfriadores evaporativos cambian electricidad por agua, y el aire que mandan puede ser demasiado húmedo para los servidores. Ningún controlador puede gastar más agua que el edificio por sí solo, ni darles a los servidores durante más tiempo un aire que no admiten.

**Hay tres grupos de episodios.** Doce semanas de Chicago para aprender. Otros para elegir al ganador: las mismas semanas con una carga que llega a ráfagas, y un año en Nueva York. Y un examen que solo se mira cuando todo está decidido: siete años enteros en cinco climas.

## Quién los escribe

- **El azar** cambia un programa a ciegas: un número, una regla, un trozo de otro. Sin red y sin clave. Es el rival al que un modelo de lenguaje tiene que ganar para merecer lo que cuesta.
- **Claude,** por la API de Anthropic, con la tarea, los mejores programas y [un informe](coolevolve/report.py) de en qué se va la electricidad: `pip install -e .[llm]`, la clave en `ANTHROPIC_API_KEY` y `evolve mine --with claude`. Con `--most 600000` se para antes de escribir más de esos tokens, que son casi todo lo que cuesta. [Un flujo](../.github/workflows/api-run.yml) hace tres tandas en las máquinas de GitHub.
- **Cualquier otro.** `ask` escribe lo que tiene que saber el siguiente autor y `tell` puntúa lo que devuelve, sea una persona o un agente que no vaya por una API.

Todo lo que se prueba se queda en un archivo, con quién lo escribió y su nota. Una tanda se puede parar y seguir desde ahí.

## La primera tanda

Claude escribió [29 programas](results/first-run/README.es.md), que se pueden abrir uno a uno. El azar escribió 987, en tres tandas separadas. Los cuatro mejores de cada una pasaron por el segundo grupo, y solo entonces hizo el examen el ganador, junto a lo mejor que encontró el azar y a los mejores números fijos.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="../docs/readme/first-run-tall-es-dark.svg">
  <source media="(max-width: 600px)" srcset="../docs/readme/first-run-tall-es-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../docs/readme/first-run-wide-es-dark.svg">
  <img src="../docs/readme/first-run-wide-es-light.svg" width="100%" alt="Dos gráficos. A la izquierda, el mejor ahorro según los programas probados en doce semanas de Chicago: Claude llega al 35,0 % con el 27.º; el azar, al 29,8 % en la mejor de sus tres tandas de 329; tres números fijos, al 22,2 %. A la derecha, los siete años del examen: el ganador ahorra entre el 21,5 % de Tucson y el 46,2 % de Port Angeles, y en todos más que los otros dos.">
</picture>

| | Al aprender | Examen |
| --- | --- | --- |
| Claude, 29 programas | 35,0 % | **32,8 %** |
| El azar, 987 programas | 29,8 % | 21,5 % |
| Tres números fijos, 72 pruebas | 22,2 % | 20,5 % |

El porcentaje es la parte de la electricidad de frío del propio edificio que deja de pagarse, contando todo lo que gasta, de media entre los años. En el examen ninguna sala pasó de 27,02 °C con ninguno de los tres.

Con los siete años juntos, el ganador ahorra un 30 % frente al edificio como viene. Frente a los tres números fijos, que cualquiera podría poner a mano, un 12 %. Y gasta entre un 17 y un 65 % menos de agua que el edificio.

Los límites de agua y de humedad llegaron después de esta tanda. Todos sus programas se han vuelto a puntuar con ellos. De los del azar, 26 dejan de valer, y ninguno estaba entre los mejores. El ganador es el mismo.

[El ganador](results/first-run/winner.py) es un programa de 18 líneas. Cada una de sus reglas se puede quitar, así que se sabe cuánto vale cada una:

| Sin… | Al aprender | Examen |
| --- | --- | --- |
| …seguir al aire de fuera mientras está fresco | 24,5 % | 16,8 % |
| …dejar que las salas suban a 27 °C | 28,0 % | 24,2 % |
| …recordar la carga de ayer | 30,7 % | 32,0 % |
| …dejar fuera el aire húmedo | 30,9 % | 31,7 % |
| …cambiar la temperatura del agua | 34,1 % | 32,2 % |
| Nada: el programa entero | 35,0 % | **32,8 %** |

Recordar el día de ayer se lleva la mitad de las líneas, y vale cuatro puntos donde aprendió. En el examen vale menos de uno: gana seis en Chicago y pierde dos en Granada. Sin ella queda la mitad del programa: [`short.py`](results/first-run/short.py), el del principio de esta página. Ahorra un 32,0 % en el examen. Como se recortó después de mirar el examen, tiene que confirmarlo otro.

En sus números quedaba poco por ganar. Probar 192 combinaciones por fuerza bruta lo lleva al 32,4 %, todavía por debajo del programa entero.

Lo que enseñó la tanda:

- **El azar se aprende sus semanas de memoria.** De sus doce finalistas, diez se calentaron de más en el segundo grupo: ocho en cuanto la carga llegó a ráfagas, y los otros dos en Nueva York.
- **Lo difícil es el límite.** Los once primeros programas de Claude ahorraban hasta un 36 % y todos se lo saltaban, entre uno y tres pasos de cada mil. El duodécimo está siempre listo para que la carga salte. El vigésimo aprende cuándo lo hace.

## Frente a las redes

Lo que se suele probar en investigación para esto es una red neuronal que aprende a base de intentos. [`rl.py`](coolevolve/rl.py) les da a dos de ellas, PPO y SAC, la misma planta, los mismos mandos, las mismas lecturas y las mismas semanas. Uno de sus episodios cuesta lo que probar un programa: una simulación.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="../docs/readme/networks-tall-es-dark.svg">
  <source media="(max-width: 600px)" srcset="../docs/readme/networks-tall-es-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="../docs/readme/networks-wide-es-dark.svg">
  <img src="../docs/readme/networks-wide-es-light.svg" width="100%" alt="Dos gráficos. A la izquierda, el mejor ahorro según los intentos en doce semanas de Chicago: Claude llega al 35,0 % con 29 programas; SAC, al 33,7 % con 100 episodios; PPO, al 27,6 % con 330. A la derecha, los siete años del examen: el ganador ahorra más que las dos en todos, y no se salta nunca el límite. SAC se lo salta en tres, los dos de Tucson y el de Helsinki con la carga a ráfagas, y PPO en cinco.">
</picture>

| | Al aprender | Examen |
| --- | --- | --- |
| Claude, 29 programas | 35,0 % | **32,8 %** |
| SAC, 100 episodios | 33,7 % | 24,7 %, y se salta el límite en 3 años de 7 |
| PPO, 330 episodios | 27,6 % | 24,4 %, y se salta el límite en 5 años de 7 |

- **SAC aprende deprisa.** En su episodio 40 ya había pasado al mejor de los 987 programas al azar. Con más, podría llegar más lejos.
- **No se están quietas.** En el examen mueven sus mandos entre 108 y 270&nbsp;°C al día. El programa, entre 5 y 18.
- **No se pueden leer.** SAC son 69.635 números, y PPO, 5.123.
- **La multa por el calor decide mucho.** Con 10 o 20 kWh por cada paso por encima del límite, PPO llegó a ahorrar un 34 % en las semanas que conocía, y se saltó el límite en 37 de 39 notas. Con 100, la de la tabla, ahí lo respeta.

Es un solo ajuste de cada una y una tarde de un ordenador: no es lo mejor que puede hacer una red.

## Con sensores que no son perfectos

Las mismas doce semanas, con termómetros que fallan por 0,2 °C y medidores que fallan por un 2 %, cinco veces:

| | Perfectos | No perfectos |
| --- | --- | --- |
| Claude | 35,0 % | 30,2 a 30,8&nbsp;% |
| SAC | 33,7 % | 33,3 a 34,0&nbsp;% |
| PPO | 27,6 % | se salta el límite, 4 veces de 5 |
| El azar, su mejor ahí | 29,8 % | se salta el límite, 5 veces de 5 |
| Tres números fijos | 22,2 % | 22,2 % |

Aquí SAC lo hace mejor: no pierde nada, y el programa pierde cuatro puntos. Se puede decir por qué. Con un medidor que no es perfecto ningún día es igual que el anterior, así que el programa deja de reconocerlos y espera lo peor, como estaba escrito que hiciera. No se salta nunca el límite, y en el examen sigue ahorrando un 32,3 %.

## Lo que no demuestra

- **Es un solo edificio, y simulado.** Sus salas apenas guardan calor, así que se calientan antes que las de verdad.
- **El mando del aire no está en el banco de pruebas de Sinergym,** así que estas cifras no se pueden poner al lado de las de los artículos que lo usan.
- **Los servidores no siempre reciben buen aire.** Con el ganador es demasiado húmedo o demasiado seco para su clase (la A3 de ASHRAE) entre 58 y 2.179 horas de cada año. El edificio lo deja peor en los siete, entre 269 y 3.915, y no tiene ninguna máquina que lo arregle. El evaluador solo pide que no vaya a peor.
- **Ninguna de sus ideas es nueva.** Seguir al aire de fuera, las salas calientes y un agua que cambia con el tiempo son cosas que ya se hacen en el oficio, y un ingeniero podría escribir `short.py` a mano. Lo que enseña la tanda es que el bucle llega solo, y que le pone una cifra a cada regla.
- **Es una sola tanda.** Todavía no se sabe cuánto hay de suerte.
- **Claude escribió desde Claude Code** (Opus 5.6, con `ask` y `tell`), y antes de empezar había visto lo que dan los números fijos. El camino por la API solo está probado con respuestas inventadas.

Lo que viene: la misma tanda otra vez por la API, varias veces.

## En cada archivo

- [`plant.py`](coolevolve/plant.py): el centro de datos en EnergyPlus, sus mandos y su carga.
- [`controller.py`](coolevolve/controller.py): lo que puede hacer un programa y cómo se revisa.
- [`evaluate.py`](coolevolve/evaluate.py): la nota y los tres grupos.
- [`propose.py`](coolevolve/propose.py) y [`evolve.py`](coolevolve/evolve.py): quién escribe el siguiente, y el bucle con su archivo.
- [`rl.py`](coolevolve/rl.py): las redes. Con `pip install -e .[rl]` se entrena una. Las dos de esta página están [con la tanda](results/first-run), y funcionan sin PyTorch.
- [`first_run.py`](scripts/first_run.py): de los [archivos](results/first-run) de la tanda a las cifras de esta página. [`diary.py`](scripts/diary.py) la recorre programa a programa. [`charts.py`](scripts/charts.py) las dibuja y [una prueba](tests/test_results.py) comprueba que son las que están escritas aquí.
