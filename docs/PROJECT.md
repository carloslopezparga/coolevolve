# CoolEvolve

**Un agente de IA que descubre algoritmos de control industrial. Primera misión: enfriar la infraestructura de la IA.**

[English version](PROJECT.en.md) &nbsp;·&nbsp; [← README](../README.es.md)

> **Estado:** en desarrollo (fase F1, diciembre de 2026). Proyecto de TFG del Grado en Ingeniería en Tecnologías Industriales (ETSII-UPM) con vocación de startup. El motor funciona y ha hecho [su primera tanda](../engine/README.es.md#la-primera-tanda), en simulación. Sus cifras van señaladas en este documento; las demás describen el problema y los objetivos.

---

## 1. La idea en una frase

CoolEvolve es un agente que **escribe, prueba y evoluciona controladores en código**, puntuados por un simulador, hasta superar al estándar industrial.

- **Primera aplicación:** la refrigeración de centros de datos.
- **Después:** cualquier sistema industrial que tenga simulador.

---

## 2. El problema: la IA tiene un problema de energía

| Dato | Cifra |
| --- | --- |
| Consumo eléctrico de los centros de datos en 2024 | ~415 TWh, cerca del 1,5 % de la electricidad mundial<br><sub>IEA, *Energy and AI* (2025)</sub> |
| Previsión para 2030 | ~945 TWh, algo más que todo Japón hoy<br><sub>IEA, *Energy and AI* (2025)</sub> |
| Centros de datos optimizados para IA | Su consumo se multiplicará por más de 4 de aquí a 2030<br><sub>IEA, *Energy and AI* (2025)</sub> |
| Peso de la refrigeración | 30–55 % de la energía de un centro de datos (IIR); 7–30 % según la IEA, en función de la eficiencia<br><sub>IIR · IEA</sub> |
| Precedente | Google recortó un 40 % la energía de refrigeración de sus centros de datos con IA<br><sub>Technology Magazine (2025)</sub> |
| Siguiente mercado | La climatización (HVAC) supone más de la mitad de la demanda energética de los edificios en países desarrollados<br><sub>arXiv 2601.23225</sub> |

**Mensaje clave:** cada punto de ahorro en refrigeración es dinero recurrente para el operador y menos emisiones.

---

## 3. Cómo funciona: un bucle evolutivo

1. **Propone.** Un LLM escribe una variante del controlador en Python, mutando los mejores programas anteriores.
2. **Simula.** EnergyPlus simula la operación del centro de datos de Sinergym con ese controlador.
3. **Puntúa.** Un evaluador mide la electricidad que deja de pagar todo el edificio. La temperatura es un límite: quien se lo salta queda fuera.
4. **Selecciona.** Todos los programas se quedan en un archivo, y los mejores alimentan la siguiente generación.

**Resultado:** tras muchas generaciones, un controlador final en **código legible, auditable y desplegable** en el sistema de gestión del edificio.

### Pseudocódigo del bucle

```python
poblacion = [controlador_base]

for generacion in range(N):
    # los mejores, más diversidad
    padres = seleccionar(poblacion, k=4)
    hijo = llm.mutar(padres, contexto=informe_errores)
    resultado = simulador.ejecutar(hijo, episodio="doce_semanas")
    # lo que gasten de más los servidores se le cobra
    puntuacion = electricidad_que_ahorra_el_edificio(resultado)
    if cumple_restricciones(resultado):
        poblacion.añadir(hijo, puntuacion)

mejor = elegir_en_episodios_de_los_que_nadie_aprendio(top(poblacion))
examen(mejor)
```

### Del primer programa al ganador de la primera tanda

Todos parten de tres números fijos, los del edificio:

```python
def controller(obs, memory):
    room = 23.0
    water = 7.0
    air = 18.0
    return {"room": room, "water": water, "air": air}
```

Este es el ganador del 29 de diciembre de 2026, el 27.º que escribió Claude. En el motor, el código y sus comentarios van en inglés:

```python
DAY = 144


def controller(obs, memory):
    """Warm air whenever the load allows it. The load that counts is the one that is about to come."""
    seen = memory.setdefault("load", [])
    seen.append(obs["it_load"])
    # If the last day went like the one before, the next half hour will be like yesterday's. If not, expect the worst.
    coming = 1.0
    if len(seen) > 2 * DAY and max(abs(a - b) for a, b in zip(seen[-DAY:], seen[-2 * DAY:-DAY])) < 0.02:
        coming = max(seen[-DAY - 1:-DAY + 3])
    warmest = 27.0 - 8.8 * coming
    # Outdoor air does the work alone while it is cool and dry: then, as cold as it comes.
    air = max(obs["outdoor_temp"] + 1.5, 12.0)
    if obs["outdoor_dewpoint"] > 12.5:
        air = warmest
    water = 10.0 if obs["outdoor_temp"] < 18.0 else 5.0
    return {"room": 27.0, "water": water, "air": min(air, warmest)}
```

Ahorra de media un 32,8 % de la electricidad de frío, en siete años simulados. [Lo que vale cada regla y lo que la tanda no demuestra](../engine/README.es.md#la-primera-tanda).

En el navegador se puede [evolucionar un controlador de juguete](https://motionforge-gamma.vercel.app/taller/coolevolve#evoluciona). Allí los cambios los propone el azar en vez de un LLM, y la sala es un balance de calor en vez de EnergyPlus.

---

## 4. El diferencial: código legible, no caja negra

| Criterio | Cómo queda cada uno |
| --- | --- |
| Ahorro energético | *Control estándar:* referencia<br>*RL:* alto en simulación<br>**CoolEvolve:** igual o mejor que RL (el objetivo). Primera tanda: 32,8 % en simulación |
| Interpretabilidad | *Control estándar:* total<br>*RL:* caja negra<br>**CoolEvolve:** código legible |
| Ensayos necesarios | *Control estándar:* pocos<br>*RL:* más. En la primera tanda, 100 episodios de SAC y 330 de PPO<br>**CoolEvolve:** menos (el objetivo). Primera tanda: 29 programas |
| Despliegue en sistemas existentes | *Control estándar:* directo<br>*RL:* difícil<br>**CoolEvolve:** directo, porque es código |
| Confianza del operador | *Control estándar:* alta<br>*RL:* baja<br>**CoolEvolve:** alta, porque se puede auditar |

**Objetivo del TFG:** igualar o superar al RL en ahorro, con menos simulaciones y un resultado que un ingeniero pueda leer.

---

## 5. Por qué ahora

- **AlphaEvolve abrió el camino.** El agente de código evolutivo de DeepMind descubrió algoritmos nuevos en matemáticas y mejoró la infraestructura de Google.
- **El open source ya compite.** CodeEvolve iguala o supera a AlphaEvolve en 5 de 9 problemas de su benchmark. ShinkaEvolve fue aceptado en ICLR 2026.
- **Salta a la ingeniería.** Ya se aplica al diseño físico de chips (GoalEvolve) y a la arquitectura de computadores (prefetchers de datos).
- **El hueco:** control industrial y energía, casi sin explorar.

---

## 6. Arquitectura técnica

| Pieza | Herramienta |
|---|---|
| Motor evolutivo | Propio, en [`engine/`](../engine/). ShinkaEvolve, OpenEvolve o CodeEvolve (open source), para comparar |
| Simulador | EnergyPlus 25.2, con el centro de datos de dos zonas y los climas de Sinergym |
| Evaluador | Propio: la electricidad de todo el edificio, con límites duros de temperatura, de agua y de humedad |
| Baselines | El control por defecto, los mejores números fijos y el azar. PPO y SAC (Stable-Baselines3) |
| LLMs | Claude, por su API o desde Claude Code; Gemini o un modelo abierto como opción |
| Seguimiento | Git y GitHub: todos los programas de una tanda se quedan en un archivo, con su nota |

### Principios del evaluador (la pieza crítica)

El agente optimiza lo que mide el evaluador, así que tiene que ser imposible de trampear:

- Restricciones duras de temperatura: si se violan, el controlador queda descartado.
- Lo que nadie paga también es un límite: ni el agua ni la humedad del aire de los servidores pueden ir a peor que en el edificio por sí solo.
- Episodios de test ocultos que el agente nunca ve durante la evolución.
- Validación en climas y cargas no vistos.
- El texto se revisa antes de ejecutarlo, y su complejidad tiene un límite.
- Revisión a mano del controlador ganador, por otra persona. Está pendiente para el primero.

La primera tanda ya enseñó por qué. En el modelo del banco de pruebas, los servidores gastan el doble a 30 °C que a 15 °C, así que un controlador que solo caliente las salas gasta un 16 % menos en frío y hace que todo el edificio pague un 13 % más. Un evaluador que mirara solo el frío lo habría dado por el mejor.

---

## 7. Métricas de éxito

| Métrica | Qué mide |
| --- | --- |
| Ahorro de energía de refrigeración | Frente al control por defecto de Sinergym<br>*Objetivo:* [por definir]<br>*Primera tanda:* 32,8 % de media |
| Violaciones térmicas | Tiempo con temperatura fuera de rango<br>*Objetivo:* no peor que el baseline<br>*Primera tanda:* ninguna en las salas, 27,02 °C como mucho. La humedad todavía no se vigila |
| Eficiencia muestral | Ensayos necesarios frente a PPO y SAC<br>*Objetivo:* menos<br>*Primera tanda:* 29 programas. SAC tuvo 100 y PPO 330, y ninguna llegó tan lejos |
| Generalización | Rendimiento en climas y cargas no vistos<br>*Objetivo:* sin caída grave<br>*Primera tanda:* 35,0 % donde aprendió, y del 21,5 al 46,2 % en el examen |
| Interpretabilidad | Tamaño y claridad del controlador final<br>*Objetivo:* legible por un ingeniero sin ayuda<br>*Primera tanda:* 18 líneas |

---

## 8. Hoja de ruta

| Fase | Qué |
| --- | --- |
| **F0 · Base técnica**<br>Oct–nov 2026 | Python a fondo y ejecutar Sinergym. Queda pendiente reproducir un ejemplo de ShinkaEvolve |
| **F1 · MVP** *(ahora)*<br>Dic 2026–feb 2027 | Baselines (por defecto y PPO/SAC), primer controlador evolucionado y repo público. Queda pendiente repetir la tanda por la API |
| **F2 · Rigor**<br>Mar–jun 2027 | Tutor y cotutor, varios climas y cargas, competición actúaupm y post técnico |
| **F3 · Paper**<br>Jun–ago 2027 | Envío a un workshop de NeurIPS o ICLR y primeras charlas con operadores |
| **F4 · Piloto**<br>Sep–dic 2027 | Piloto con un gemelo digital real |
| **F5 · TFG y lanzamiento**<br>Ene–jun 2028 | Memoria, defensa y solicitud a Y Combinator |

---

## 9. Visión: CoolEvolve Sites (fase 2, concepto)

**De enfriar centros de datos a crearlos.** La IA necesita capacidad de cómputo más rápido de lo que se construyen centros de datos nuevos. Mientras, hay muchos edificios existentes infrautilizados.

**La idea:**

- Empresas, inmobiliarias o particulares dan de alta su inmueble.
- La plataforma combina IA y cálculo estructural para analizar si puede alojar computación:
  - capacidad de carga de los forjados para racks;
  - potencia eléctrica disponible;
  - opciones de refrigeración;
  - vibraciones.
- Con eso genera el plan de retrofit.
- El propietario gana dinero cediendo espacio y energía.
- Una vez en marcha, CoolEvolve controla la refrigeración.

**Estado:** idea, posterior al TFG.

---

## 10. Un motor, muchos mercados

Cambias el evaluador, cambias de industria:

- **Planificación de fábrica:** heurísticas para secuenciar pedidos y máquinas.
- **Control de procesos:** lazos de control y consignas en plantas químicas o de alimentación.
- **Baterías y red:** cuándo cargar, descargar y vender energía.
- **Edificios:** hospitales y oficinas, con benchmarks como BOPTEST o Sinergym.
- **Robótica:** políticas de movimiento evaluadas en MuJoCo.
- **Trading:** estrategias con el backtest como evaluador.

---

## 11. Modelo de negocio

1. **El cliente aporta** el gemelo digital (modelo EnergyPlus) de su centro de datos y datos de operación.
2. **CoolEvolve entrega** un controlador en código, validado en simulación, con un informe de ahorro esperado.
3. **Cobro:** un porcentaje del ahorro verificado o una licencia anual.

**Clientes iniciales:** operadores de colocation, ingenierías de mantenimiento y fabricantes de sistemas de gestión de edificios.

**Expansión:** centros de datos → hospitales y oficinas → control de procesos → planificación de fábrica.

---

## 12. Riesgos y cómo se gestionan

| Riesgo | Mitigación |
|---|---|
| Salto de la simulación a la realidad | El TFG vive en simulación; el piloto real es fase de startup. Validación en varios climas y cargas |
| Trampas al evaluador | Restricciones duras, episodios de test ocultos y revisión manual del código ganador |
| Coste de API | Modelos baratos para mutar y caros solo para refinar; episodios cortos para filtrar |
| Simulación lenta | Paralelizar y empezar con episodios de semanas, no de años completos |
| Que alguien lo publique antes | Velocidad, repo público pronto y diferenciación en rigor experimental y despliegue |

---

## 13. Sobre el autor

**Carlos López Parga**, estudiante de Ingeniería en Tecnologías Industriales en la ETSII-UPM (Madrid). Construye CoolEvolve como TFG con vocación de startup.

- GitHub: [github.com/carloslopezparga](https://github.com/carloslopezparga)
- LinkedIn: [linkedin.com/in/carloslopezparga](https://linkedin.com/in/carloslopezparga)

---

## 14. Fuentes

- IEA, *Energy and AI* (2025): consumo de los centros de datos en 2024 y previsión para 2030.
- IIR (Instituto Internacional de Refrigeración): peso de la refrigeración en el consumo de un centro de datos.
- Technology Magazine (septiembre de 2025): recorte del 40 % en refrigeración de Google con IA.
- Sinergym (Jiménez-Raboso et al., 2021): simulador y entorno de centro de datos sobre EnergyPlus.
- *Agile RL through Separable Neural Architecture* (arXiv 2601.23225): coste de los episodios de entrenamiento, rango de la IEA y peso del HVAC.
- AlphaEvolve (DeepMind, 2025) · CodeEvolve (arXiv 2510.14150) · ShinkaEvolve (ICLR 2026).
- GoalEvolve (arXiv 2608.16733) · ArchAgent v2 (arXiv 2608.09874).
