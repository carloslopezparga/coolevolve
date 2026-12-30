[← El motor](../../README.es.md) &nbsp;·&nbsp; [In English](README.md)

# La primera tanda, programa a programa

Claude escribió estos 29, uno detrás de otro, con las notas de los anteriores. Pulsa un número para leer el programa. El ahorro es el de las doce semanas donde aprenden, y **fuera** quiere decir que una sala pasó demasiado tiempo por encima de 27 °C: no vale, por mucho que ahorre.

Todos salen de [los números del edificio](claude/00.py), escritos como un programa. Ahorra un 8,3&nbsp;%.

## Del 1 al 11: mucho ahorro, y todos fuera

Cuando la carga de los servidores salta, las salas se calientan al momento y el aire tarda hasta una hora en enfriarse. El 4, el 8 y el 9 van a por eso, y no basta.

| | Qué cambia | Ahorra |
| --- | --- | --- |
| [1](claude/01.py) | El aire sigue a la temperatura de fuera, entre 13 °C y lo que los ventiladores aguantan con cada carga | 29,6&nbsp;%, fuera |
| [2](claude/02.py) | Lo mismo sin los dos grados de margen, y desde 12 °C | 22,3&nbsp;%, fuera |
| [3](claude/03.py) | Con aire húmedo fuera, el economizador está cerrado: no hay nada que seguir, así que caliente | 33,3&nbsp;%, fuera |
| [4](claude/04.py) | Un poco más frío a plena carga, para no pasarse del límite cuando la carga salta | 33,7&nbsp;%, fuera |
| [5](claude/05.py) | Sigue al bulbo húmedo: con aire seco, los enfriadores evaporativos bajan de la temperatura de fuera | 29,1&nbsp;%, fuera |
| [6](claude/06.py) | Aire más caliente con poca carga | 36,1&nbsp;%, fuera |
| [7](claude/07.py) | El agua a 7 °C en vez de a 10 | 33,7&nbsp;%, fuera |
| [8](claude/08.py) | Medio grado menos en las salas con poca carga, para que un salto tenga adónde ir | 35,5&nbsp;%, fuera |
| [9](claude/09.py) | Menos margen, y aire más frío cuando una sala se acerca al límite | 26,8&nbsp;%, fuera |
| [10](claude/10.py) | Dos grados por encima del aire de fuera, y húmedo desde un punto de rocío de 12 °C | 34,5&nbsp;%, fuera |
| [11](claude/11.py) | Nunca más frío de 14,5 °C en invierno | 34,0&nbsp;%, fuera |

## Del 12 al 19: listos para lo peor, todo el tiempo

El duodécimo manda un aire que aguantaría un salto en cualquier momento. Respeta el límite, y a cambio renuncia a algo de ahorro.

| | Qué cambia | Ahorra |
| --- | --- | --- |
| [12](claude/12.py) | Listo para un salto a plena carga en cualquier momento: nunca más caliente de 18,2 °C | 29,9&nbsp;% |
| [13](claude/13.py) | Agua más fría cuando fuera hace calor | 30,6&nbsp;% |
| [14](claude/14.py) | Sigue al aire de fuera sin margen | 26,0&nbsp;% |
| [15](claude/15.py) | Y con dos grados y medio de margen | 29,4&nbsp;% |
| [16](claude/16.py) | Aire de fuera hasta que el economizador se cierra de verdad, y el agua más fría desde 16 °C fuera | 30,3&nbsp;% |
| [17](claude/17.py) | Agua a 5 °C desde 18 °C fuera | 30,7&nbsp;% |
| [18](claude/18.py) | Agua fría también en invierno | 30,2&nbsp;% |
| [19](claude/19.py) | Una pendiente más suave con la temperatura de fuera | 29,9&nbsp;% |

## Del 20 al 29: averigua cuándo va a saltar la carga

Si ayer fue como anteayer, el vigésimo sabe lo que viene, y solo se prepara cuando toca. Lo demás es afinar. Ganó el 27.

| | Qué cambia | Ahorra |
| --- | --- | --- |
| [20](claude/20.py) | Aprende el día: si ayer se repite, sabe cuándo subirá la carga y tiene el aire listo; si no, espera plena carga | 33,1&nbsp;% |
| [21](claude/21.py) | Lo mismo, con el aire más caliente que los ventiladores aguantan con cada carga | 34,4&nbsp;% |
| [22](claude/22.py) | A medio camino: no el más caliente, para que los ventiladores no vayan al máximo | 33,7&nbsp;% |
| [23](claude/23.py) | Un poco más de margen sobre el aire de fuera, y 12 °C en invierno | 34,8&nbsp;% |
| [24](claude/24.py) | Por encima de 17 °C fuera, aire caliente: los enfriadores no llegan solos | 34,4&nbsp;% |
| [25](claude/25.py) | Agua fría desde 14 °C fuera | 34,1&nbsp;% |
| [26](claude/26.py) | Dos grados por encima del aire de fuera | 34,5&nbsp;% |
| [27](claude/27.py) | **Húmedo desde un punto de rocío de 12,5 °C** | **35,0&nbsp;%** |
| [28](claude/28.py) | Más margen cuanto más suave es el tiempo | 34,7&nbsp;% |
| [29](claude/29.py) | Agua fría solo desde 20 °C fuera | 34,5&nbsp;% |

## Qué más hay aquí

- [`winner.py`](winner.py): el 27, y [`short.py`](short.py): lo que queda de él sin su memoria.
- [`claude/archive.jsonl`](claude/archive.jsonl): los 29, con todas sus notas. Y los 329 de cada tanda al azar: [primera](chance-1/archive.jsonl), [segunda](chance-2/archive.jsonl) y [tercera](chance-3/archive.jsonl).
- [`ppo`](ppo) y [`sac`](sac): las dos redes neuronales, y cómo aprendieron.
- [`numbers.json`](numbers.json): todas las cifras de [la página del motor](../../README.es.md#la-primera-tanda).
