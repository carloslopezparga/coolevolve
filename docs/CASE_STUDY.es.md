[← README](../README.es.md) &nbsp;·&nbsp; [In English](CASE_STUDY.md)

# El controlador que subía la factura

Un agente que escribe controladores mejora en lo que le midan. Así que, antes de soltar uno en la refrigeración de un centro de datos, la pregunta era qué medir. La primera respuesta habría elegido un controlador que gasta un 16 % menos en frío y hace que todo el edificio pague un 13 % más.

Esta es la versión corta de [la página del motor](../engine/README.es.md). Todo es simulado, y en un solo edificio.

## 1. La factura que nadie miraba

El plan era puntuar la electricidad del frío. La forma más fácil de bajarla es conocida: dejar que las salas pasen de 23 a 27 °C.

En el modelo del banco de pruebas funciona. Pero en el modelo también están los servidores y, cuanto más caliente el aire, más gastan sus procesadores: el doble a 30 °C que a 15 °C.

<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="readme/trap-tall-es-dark.svg">
  <source media="(max-width: 600px)" srcset="readme/trap-tall-es-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="readme/trap-wide-es-dark.svg">
  <img src="readme/trap-wide-es-light.svg" width="100%" alt="Dos barras con la electricidad de un año en Chicago. Con las salas a 23 °C, 128,7 MWh de frío y 906,6 de los servidores: 1.035,3. Con las salas a 27 °C, 108,5 y 1.062,9: 1.171,4, un 13 % más.">
</picture>

De ahí salieron dos cosas:

- **Paga todo el edificio.** Lo que un controlador les haga gastar a los servidores se le cobra.
- **Los servidores tenían que ser realistas.** Esa curva es la de ejemplo del manual de EnergyPlus. ASHRAE lo deja entre un 3 y un 7 % en el mismo tramo, así que aquí es un 5 %. Con él, las salas más calientes sí ahorran.

## 2. El ensayo que el azar no pasó

El rival más barato de un modelo de lenguaje es el azar: cambiar un programa a ciegas y quedarse con él si es mejor. En doce semanas de Chicago, 987 programas al azar llegaron a ahorrar un 29,8 %. Tenía muy buena pinta.

Entonces llegó un segundo grupo de episodios: las mismas semanas con una carga que viene a ráfagas, en vez del mismo día una y otra vez, y un año en Nueva York. De los doce mejores, diez se calentaron de más: ocho con las ráfagas y los otros dos en Nueva York. Se habían aprendido sus semanas de memoria.

El mejor que lo pasó ahorra un 21,5 % en el examen. Tres números fijos, un 20,5 %.

## 3. Lo difícil es el límite

Los siguientes los escribió Claude: [29](../engine/results/first-run/README.es.md), cada uno con un informe de en qué se va la electricidad.

- **Los once primeros se saltaron el límite.** Ahorraban hasta un 36 % y dejaban una sala por encima de 27 °C entre uno y tres pasos de cada mil. Cuando la carga salta, las salas lo notan al momento y el aire tarda hasta una hora en enfriarse.
- **El duodécimo renunció a algo.** Manda un aire que siempre está listo para lo peor, y no se salta nunca el límite: 29,9 %.
- **El vigésimo averiguó cuándo hace falta.** Apunta la carga. Si ayer fue como anteayer, sabe cuándo llega el salto y para entonces tiene el aire frío. Si no, espera lo peor: 33,1 %.

## 4. Un ganador que se puede desmontar

[El ganador](../engine/results/first-run/winner.py) ahorra de media un 32,8 % en siete años enteros y cinco climas, y ninguna sala pasa de 27,02 °C. Esto es todo, con los comentarios acortados y traducidos:

```python
DAY = 144

def controller(obs, memory):
    seen = memory.setdefault("load", [])
    seen.append(obs["it_load"])
    # espera lo peor
    coming = 1.0
    if len(seen) > 2 * DAY and max(
            abs(a - b) for a, b in zip(
                seen[-DAY:],
                seen[-2 * DAY:-DAY])) < 0.02:
        # el día se repite: mira el de ayer
        coming = max(seen[-DAY - 1:-DAY + 3])
    warmest = 27.0 - 8.8 * coming
    # fresco y seco: basta el aire de fuera
    air = max(obs["outdoor_temp"] + 1.5, 12.0)
    if obs["outdoor_dewpoint"] > 12.5:
        air = warmest
    water = 10.0 if \
        obs["outdoor_temp"] < 18.0 else 5.0
    return {"room": 27.0, "water": water,
            "air": min(air, warmest)}
```

Como es un programa, cada regla se puede quitar para ver [cuánto vale](../engine/README.es.md#la-primera-tanda). En el examen, seguir al aire de fuera vale dieciséis puntos. Acordarse de ayer se lleva la mitad de las líneas, valía cuatro puntos donde aprendió y en el examen vale menos de uno: gana seis en Chicago y pierde dos en Granada. Con una red, nadie se habría enterado.

Ninguna de sus ideas es nueva, y un ingeniero del oficio podría haber escrito a mano su versión corta. Lo que pone el bucle es llegar solo, y una cifra para cada regla.

Puedes [mirar cómo decide](https://motionforge-gamma.vercel.app/taller/coolevolve#ganador), línea a línea y hora a hora.

## 5. Contra las redes

Lo que se suele probar en investigación para esto es una red neuronal que aprende a base de intentos. Dos de ellas tuvieron [las mismas semanas](../engine/README.es.md#frente-a-las-redes) que Claude. SAC se acercó, con un 33,7 % en 100 episodios; PPO llegó al 27,6 % en 330.

En el examen las dos se saltan el límite: SAC en tres de los siete años, y PPO en cinco. Y no se están quietas. Mueven sus mandos entre 108 y 270 °C al día, y el programa entre 5 y 18.

SAC hace una cosa mejor. Con sensores que fallan un poco ahorra lo mismo en las semanas que conoce, y el programa pierde cuatro puntos: ningún día es ya igual que el anterior, así que vuelve a esperar lo peor. Está escrito para eso, y no se salta nunca el límite.

## 6. Lo que seguía sin mirarse

Con todo decidido, una comprobación más: el aire que toman los servidores. El límite estaba en las salas, como en el banco de pruebas. EnergyPlus sabe además qué humedad admiten los servidores, y el ganador se sale de ahí entre 58 y 2.179 horas al año. El edificio como viene se sale más en los siete, entre 269 y 3.915. No es excusa: nadie lo estaba midiendo.

Tampoco miraba nadie el agua, que los enfriadores evaporativos pueden gastar en vez de electricidad. Esa salió bien, entre un 17 y un 65 % menos que el edificio, pero por suerte y no por diseño.

Ahora las dos son límites del evaluador: un controlador no puede dejarlas peor que el edificio por sí solo. Todos los programas de la tanda se han vuelto a puntuar, y el ganador es el mismo.

## Lo que hace falta para fiarse de un número

1. **Cobrarlo todo.** Un ahorro que aparece en la factura de otro no es un ahorro.
2. **Límites, no multas.** Con una multa siempre hay un precio al que compensa saltarse la regla.
3. **Tres grupos de episodios:** para aprender, para elegir y un examen que se mira una vez.
4. **Un rival que no cueste nada.** El azar, y tres números puestos a mano.
5. **Un resultado que se pueda leer.** Así se sabe lo que hace, y lo que no.
6. **Preguntar qué no se está midiendo,** también cuando todo ha ido bien.
