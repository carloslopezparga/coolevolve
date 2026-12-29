import type { Content } from "./types";

/**
 * Todo el texto de la web en español.
 * Fuente única: docs/PROJECT.md. No añadir cifras ni resultados que no estén allí.
 */
export const es: Content = {
  locale: "es",
  meta: {
    title: "CoolEvolve — IA que descubre cómo enfriar la IA",
    description:
      "CoolEvolve es un agente que escribe, prueba y evoluciona controladores en código, puntuados por un simulador. Primera misión: la refrigeración de centros de datos. Proyecto en desarrollo (fase F1).",
    ogAlt: "CoolEvolve: la IA se está calentando. Un muro de racks pasa de caliente a frío.",
    ogKicker: "IA que descubre cómo enfriar la IA",
    ogFoot: "en desarrollo · F1 · visualización ilustrativa",
  },
  sections: {
    idea: { id: "idea", tag: "idea" },
    problem: { id: "problema", tag: "problema" },
    loop: { id: "bucle", tag: "bucle" },
    code: { id: "codigo", tag: "código" },
    edge: { id: "diferencial", tag: "diferencial" },
    why: { id: "ahora", tag: "por qué ahora" },
    stack: { id: "arquitectura", tag: "arquitectura" },
    metrics: { id: "metricas", tag: "métricas" },
    roadmap: { id: "ruta", tag: "hoja de ruta" },
    vision: { id: "vision", tag: "visión" },
    markets: { id: "mercados", tag: "mercados" },
    business: { id: "negocio", tag: "negocio" },
    risks: { id: "riesgos", tag: "riesgos" },
    author: { id: "autor", tag: "autor" },
    sources: { id: "fuentes", tag: "fuentes" },
  },
  ui: {
    skip: "Saltar al contenido",
    navLabel: "Secciones",
    navItems: ["problem", "loop", "edge", "stack", "roadmap", "vision", "author"],
    navLabels: {
      problem: "Problema",
      loop: "Bucle",
      edge: "Diferencial",
      stack: "Arquitectura",
      roadmap: "Hoja de ruta",
      vision: "Visión",
      author: "Autor",
    },
    menu: "Índice",
    close: "Cerrar",
    github: "GitHub",
    langSwitch: "Idioma",
    hudTemp: "T_página",
    source: "fuente",
    pending: "pendiente",
    generation: "gen",
  },
  hero: {
    status: "en desarrollo · F1",
    headline: ["La IA", "se está", "calentando."],
    sub: "CoolEvolve es un agente que escribe, prueba y evoluciona controladores en código, puntuados por un simulador, hasta superar al estándar industrial.",
    points: [
      { label: "Primera aplicación", text: "la refrigeración de centros de datos." },
      { label: "Después", text: "cualquier sistema industrial que tenga simulador." },
    ],
    ctaHow: "Ver cómo funciona",
    ctaGithub: "GitHub",
    wallLabel: "Visualización ilustrativa · no son datos reales",
    wallCota: "muro de racks · 12 × 8",
    wallAgent: "barrido del agente",
    note: "TFG en la ETSII-UPM con vocación de startup. Diciembre de 2026: primera tanda del motor, en simulación.",
    scrollHint: "Baja: la página se enfría mientras lees",
  },
  problem: {
    title: "La IA tiene un problema de energía",
    chart: {
      caption: "Consumo eléctrico de los centros de datos",
      unit: "TWh",
      startLabel: "2024",
      startNote: "cerca del 1,5 % de la electricidad mundial",
      endLabel: "2030 · previsión",
      endNote: "algo más que todo Japón hoy",
      japan: "Japón hoy",
      japanNote:
        "La marca de Japón es orientativa: la IEA sitúa los 945 TWh «algo más» por encima de su consumo actual.",
      scaleNote: "Solo dos datos: 2024 y la previsión para 2030. La barra no representa años intermedios.",
      source: "IEA, Energy and AI (2025)",
    },
    ai: {
      value: "> ×4",
      text: "Los centros de datos optimizados para IA multiplicarán su consumo por más de 4 de aquí a 2030.",
      source: "IEA, Energy and AI (2025)",
    },
    cooling: {
      title: "Peso de la refrigeración en la energía de un centro de datos",
      ranges: [
        { who: "IIR", from: 30, to: 55 },
        { who: "IEA", from: 7, to: 30, note: "en función de la eficiencia" },
      ],
      axis: "% de la energía del centro de datos",
      source: "IIR · IEA",
    },
    google: {
      kicker: "Precedente",
      value: "−40 %",
      text: "Google recortó un 40 % la energía de refrigeración de sus centros de datos con IA.",
      before: "antes",
      after: "con IA",
      source: "Technology Magazine (2025)",
    },
    hvac: {
      kicker: "Siguiente mercado",
      value: "> 50 %",
      text: "La climatización (HVAC) supone más de la mitad de la demanda energética de los edificios en países desarrollados.",
      source: "arXiv 2601.23225",
    },
    message:
      "Cada punto de ahorro en refrigeración es dinero recurrente para el operador y menos emisiones.",
  },
  loop: {
    title: "Cómo funciona: un bucle evolutivo",
    lead: "Cuatro pasos que se repiten. Cada vuelta es una generación.",
    steps: [
      {
        name: "Propone",
        text: "Un LLM escribe una variante del controlador en Python, mutando los mejores programas anteriores.",
      },
      {
        name: "Simula",
        text: "EnergyPlus simula la operación del centro de datos de Sinergym con ese controlador.",
      },
      {
        name: "Puntúa",
        text: "Un evaluador mide la electricidad que deja de pagar todo el edificio. La temperatura es un límite: quien se lo salta queda fuera.",
      },
      {
        name: "Selecciona",
        text: "Todos los programas se quedan en un archivo, y los mejores alimentan la siguiente generación.",
      },
    ],
    resultLabel: "resultado",
    result:
      "Tras muchas generaciones, un controlador final en código legible, auditable y desplegable en el sistema de gestión del edificio.",
    ringNote: "Esquema ilustrativo del bucle",
    lapNote: "cada vuelta = una generación",
    pseudoTitle: "Pseudocódigo del bucle",
    pseudo: `poblacion = [controlador_base]

for generacion in range(N):
    padres = seleccionar(poblacion, k=4)              # los mejores + diversidad
    hijo = llm.mutar(padres, contexto=informe_errores)
    resultado = simulador.ejecutar(hijo, episodio="doce_semanas")
    puntuacion = electricidad_que_ahorra_el_edificio(resultado)
    if cumple_restricciones(resultado):
        poblacion.añadir(hijo, puntuacion)

mejor = elegir_en_episodios_de_los_que_nadie_aprendio(top(poblacion))
examen(mejor)`,
  },
  code: {
    title: "El código evoluciona",
    label: "Tres programas de la primera tanda, sin sus comentarios",
    intro:
      "Así cambió el controlador en la primera tanda, el 29 de diciembre de 2026. El ahorro es el de doce semanas simuladas de Chicago.",
    file: "controller.py",
    stages: [
      {
        tag: "el primero · 8,3 %",
        title: "Tres números fijos",
        text: "El punto de partida: lo mismo todo el año, pase lo que pase fuera.",
      },
      {
        tag: "el 17.º · 30,7 %",
        title: "Sigue al aire de fuera",
        text: "Mientras fuera está fresco y seco, pide el aire que hay. Y nunca más de 18,2 °C, por si la carga salta de golpe.",
      },
      {
        tag: "el 27.º · 35,0 %",
        title: "Se aprende el día",
        text: "Si ayer fue como anteayer, sabe cuándo va a subir la carga y sube el aire hasta entonces. Si no, espera lo peor.",
      },
    ],
    lines: [
      { text: "DAY = 144", from: 2 },
      { text: "", from: 2 },
      { text: "def controller(obs, memory):", from: 0 },
      { text: "    room = 23.0", from: 0, until: 1 },
      { text: "    water = 7.0", from: 0, until: 1 },
      { text: "    air = 18.0", from: 0, until: 1 },
      { text: '    t, dew = obs["outdoor_temp"], obs["outdoor_dewpoint"]', from: 1, until: 2 },
      { text: "    air = max(t + 1.0, 12.5)", from: 1, until: 2 },
      { text: "    if dew > 13.0 or air > 18.2:", from: 1, until: 2 },
      { text: "        air = 18.2", from: 1, until: 2 },
      { text: '    seen = memory.setdefault("load", [])', from: 2 },
      { text: '    seen.append(obs["it_load"])', from: 2 },
      { text: "    coming = 1.0", from: 2 },
      { text: "    if len(seen) > 2 * DAY and max(abs(a - b) for a, b in", from: 2 },
      { text: "            zip(seen[-DAY:], seen[-2 * DAY:-DAY])) < 0.02:", from: 2 },
      { text: "        coming = max(seen[-DAY - 1:-DAY + 3])", from: 2 },
      { text: "    warmest = 27.0 - 8.8 * coming", from: 2 },
      { text: '    air = max(obs["outdoor_temp"] + 1.5, 12.0)', from: 2 },
      { text: '    if obs["outdoor_dewpoint"] > 12.5:', from: 2 },
      { text: "        air = warmest", from: 2 },
      { text: "    water = 10.0 if t < 18.0 else 5.0", from: 1, until: 2 },
      { text: "    room = 27.0", from: 1, until: 2 },
      { text: '    water = 10.0 if obs["outdoor_temp"] < 18.0 else 5.0', from: 2 },
      { text: '    return {"room": room, "water": water, "air": air}', from: 0, until: 2 },
      { text: '    return {"room": 27.0, "water": water, "air": min(air, warmest)}', from: 2 },
    ],
    legendAdd: "línea añadida",
    legendDel: "línea eliminada",
  },
  edge: {
    title: "El diferencial: código legible, no caja negra",
    lead: "La columna de CoolEvolve recoge objetivos del proyecto. Lo medido hasta ahora está en las métricas.",
    columns: ["Criterio", "Control estándar", "RL (PPO / SAC)", "CoolEvolve"],
    rows: [
      ["Ahorro energético", "Referencia", "Alto en simulación", "Objetivo: igual o mejor que RL"],
      ["Interpretabilidad", "Total", "Caja negra", "Código legible"],
      [
        "Ensayos necesarios",
        "Pocos",
        "Más. En la primera tanda, 100 episodios de SAC y 330 de PPO",
        "Menos. En la primera tanda, 29 programas",
      ],
      ["Despliegue en sistemas existentes", "Directo", "Difícil", "Directo: es código"],
      ["Confianza del operador", "Alta", "Baja", "Alta: auditable"],
    ],
    goal: "Objetivo del TFG: igualar o superar al RL en ahorro, con menos simulaciones y un resultado que un ingeniero pueda leer.",
    note: "objetivo",
  },
  why: {
    title: "Por qué ahora",
    lead: "Los agentes de código evolutivo ya funcionan. Falta llevarlos al control industrial.",
    items: [
      {
        name: "AlphaEvolve",
        claim: "Abrió el camino",
        text: "El agente de código evolutivo de DeepMind descubrió algoritmos nuevos en matemáticas y mejoró la infraestructura de Google.",
        source: "AlphaEvolve (DeepMind, 2025)",
      },
      {
        name: "CodeEvolve",
        claim: "El open source ya compite",
        text: "Iguala o supera a AlphaEvolve en 5 de 9 problemas de su benchmark.",
        source: "arXiv 2510.14150",
      },
      {
        name: "ShinkaEvolve",
        claim: "Aceptado en ICLR 2026",
        text: "Otro motor evolutivo de código abierto, aceptado en ICLR 2026.",
        source: "ShinkaEvolve (ICLR 2026)",
      },
      {
        name: "GoalEvolve / ArchAgent",
        claim: "Salta a la ingeniería",
        text: "Ya se aplica al diseño físico de chips (GoalEvolve) y a la arquitectura de computadores (prefetchers de datos).",
        source: "arXiv 2608.16733 · arXiv 2608.09874",
      },
    ],
    gap: {
      name: "El hueco",
      text: "Control industrial y energía, casi sin explorar.",
      slot: "aquí va CoolEvolve",
    },
  },
  stack: {
    title: "Arquitectura técnica",
    lead: "Piezas de código abierto alrededor de un evaluador propio.",
    hint: "Pasa el ratón o enfoca una pieza para ver su detalle.",
    nodes: {
      engine: {
        name: "Motor evolutivo",
        tool: "Propio. ShinkaEvolve, OpenEvolve o CodeEvolve (open source), para comparar",
        role: "Guarda la población de programas y elige a los padres de cada generación.",
      },
      llm: {
        name: "LLMs",
        tool: "Claude, por su API o desde Claude Code; Gemini o un modelo abierto como opción",
        role: "Escriben cada variante del controlador a partir de los mejores programas.",
      },
      sim: {
        name: "Simulador",
        tool: "EnergyPlus 25.2, con el centro de datos de dos zonas y los climas de Sinergym",
        role: "Simula la operación del centro de datos con cada controlador.",
      },
      evaluator: {
        name: "Evaluador",
        tool: "Propio: la electricidad de todo el edificio, con límites duros de temperatura, de agua y de humedad",
        role: "Puntúa cada controlador. Es la pieza crítica.",
      },
      baselines: {
        name: "Baselines",
        tool: "El control por defecto, los mejores números fijos y el azar. PPO y SAC (Stable-Baselines3)",
        role: "La referencia contra la que se mide el resultado.",
      },
      tracking: {
        name: "Seguimiento",
        tool: "Git y GitHub",
        role: "Todos los programas de una tanda se quedan en un archivo, con su nota.",
      },
    },
    edges: {
      llmEngine: "variante",
      engineLlm: "padres + informe de errores",
      engineSim: "controlador",
      simEval: "episodio simulado",
      evalEngine: "puntuación",
      baseEval: "referencia",
      engineTrack: "registro",
    },
    principles: {
      title: "Principios del evaluador (la pieza crítica)",
      intro:
        "El agente optimiza lo que mide el evaluador, así que tiene que ser imposible de trampear:",
      items: [
        "Restricciones duras de temperatura: si se violan, el controlador queda descartado.",
        "Ni el agua ni la humedad pueden ir a peor que en el edificio por sí solo.",
        "Episodios de test ocultos que el agente nunca ve durante la evolución.",
        "Validación en climas y cargas no vistos.",
        "El texto se revisa antes de ejecutarlo, y su complejidad tiene un límite.",
      ],
      checked: "hecho",
      todo: { item: "Revisión a mano del controlador ganador, por otra persona.", label: "pendiente" },
    },
  },
  metrics: {
    title: "Métricas de éxito",
    banner: "En simulación: un edificio, siete años y cinco climas.",
    reading: "sin lectura",
    measured: "primera tanda",
    columns: { measures: "Qué mide", target: "Objetivo", status: "Estado" },
    items: [
      {
        name: "Ahorro de energía de refrigeración",
        measures: "Frente al control por defecto de Sinergym",
        target: "por definir",
        ref: "control por defecto",
        kind: "open",
        read: { value: "32,8 %", at: 0.328 },
      },
      {
        name: "Violaciones térmicas",
        measures: "Tiempo con temperatura fuera de rango",
        target: "No peor que el baseline",
        ref: "baseline",
        kind: "below",
        read: { value: "0 %", at: 0 },
      },
      {
        name: "Eficiencia muestral",
        measures: "Simulaciones necesarias frente a PPO y SAC",
        target: "Menos",
        ref: "SAC, 100; PPO, 330",
        kind: "below",
        read: { value: "29", at: 0.17 },
      },
      {
        name: "Generalización",
        measures: "Rendimiento en climas y cargas no vistos",
        target: "Sin caída grave",
        ref: "35,0 % donde aprendió",
        kind: "near",
        read: { value: "32,8 %", at: 0.73 },
      },
      {
        name: "Interpretabilidad",
        measures: "Tamaño y claridad del controlador final",
        target: "Legible por un ingeniero sin ayuda",
        ref: "revisión humana",
        kind: "check",
      },
    ],
  },
  roadmap: {
    title: "Hoja de ruta",
    here: "estamos aquí",
    planned: "previsto",
    past: "queda un pendiente",
    now: "F1",
    phases: [
      {
        id: "F0",
        name: "Base técnica",
        dates: "Oct–nov 2026",
        what: "Python a fondo y ejecutar Sinergym. Queda pendiente reproducir un ejemplo de ShinkaEvolve.",
      },
      {
        id: "F1",
        name: "MVP",
        dates: "Dic 2026–feb 2027",
        what: "Baselines (por defecto y PPO/SAC), primer controlador evolucionado y repo público. Queda pendiente repetir la tanda por la API.",
      },
      {
        id: "F2",
        name: "Rigor",
        dates: "Mar–jun 2027",
        what: "Tutor y cotutor, varios climas y cargas, competición actúaupm y post técnico.",
      },
      {
        id: "F3",
        name: "Paper",
        dates: "Jun–ago 2027",
        what: "Envío a un workshop de NeurIPS o ICLR y primeras charlas con operadores.",
      },
      {
        id: "F4",
        name: "Piloto",
        dates: "Sep–dic 2027",
        what: "Piloto con un gemelo digital real.",
      },
      {
        id: "F5",
        name: "TFG y lanzamiento",
        dates: "Ene–jun 2028",
        what: "Memoria, defensa y solicitud a Y Combinator.",
      },
    ],
  },
  vision: {
    title: "Visión: CoolEvolve Sites",
    tag: "concepto · fase 2",
    lead: "De enfriar centros de datos a crearlos.",
    text: "La IA necesita capacidad de cómputo más rápido de lo que se construyen centros de datos nuevos. Mientras, hay muchos edificios existentes infrautilizados.",
    steps: [
      {
        name: "Alta",
        text: "Empresas, inmobiliarias o particulares dan de alta su inmueble.",
      },
      {
        name: "Estructura",
        text: "La plataforma combina IA y cálculo estructural: capacidad de carga de los forjados para racks y vibraciones.",
      },
      {
        name: "Electricidad",
        text: "Potencia eléctrica disponible en el edificio.",
      },
      {
        name: "Retrofit",
        text: "Con ese análisis genera el plan de retrofit. El propietario gana dinero cediendo espacio y energía.",
      },
      {
        name: "Refrigeración",
        text: "Analiza las opciones de refrigeración y, una vez en marcha, CoolEvolve la controla.",
      },
    ],
    status: "Estado: idea, posterior al TFG.",
    figure: "Edificio isométrico ilustrativo: no representa un inmueble real",
    labels: {
      slab: "carga en forjados",
      power: "cuadros eléctricos",
      racks: "racks por planta",
      cooling: "refrigeración",
      vibration: "vibraciones",
    },
  },
  markets: {
    title: "Un motor, muchos mercados",
    phrase: "Cambias el evaluador, cambias de industria.",
    pick: "Elige un mercado",
    engine: "motor evolutivo",
    evaluatorSlot: "evaluador",
    output: "sale",
    codeNote: "Línea de ejemplo ilustrativa",
    items: [
      {
        id: "dc",
        name: "Centros de datos",
        text: "La primera aplicación: la refrigeración de centros de datos.",
        evaluator: "Sinergym + EnergyPlus",
        out: "controlador de refrigeración",
        code: "score = energia_refrigeracion(sim) + penalizacion_termica(sim)",
      },
      {
        id: "factory",
        name: "Fábrica",
        text: "Planificación de fábrica: heurísticas para secuenciar pedidos y máquinas.",
        evaluator: "simulación del taller",
        out: "heurística de secuenciación",
        code: "score = retrasos(plan) + tiempo_total(plan)",
      },
      {
        id: "process",
        name: "Procesos",
        text: "Control de procesos: lazos de control y consignas en plantas químicas o de alimentación.",
        evaluator: "simulador del proceso",
        out: "lazos y consignas",
        code: "score = error_consigna(planta) + energia(planta)",
      },
      {
        id: "grid",
        name: "Baterías",
        text: "Baterías y red: cuándo cargar, descargar y vender energía.",
        evaluator: "simulación de red y precios",
        out: "política de carga y venta",
        code: "score = -ingresos(bateria, precios)",
      },
      {
        id: "buildings",
        name: "Edificios",
        text: "Hospitales y oficinas, con benchmarks como BOPTEST o Sinergym.",
        evaluator: "BOPTEST o Sinergym",
        out: "controlador de climatización",
        code: "score = energia_hvac(edificio) + disconfort(edificio)",
      },
      {
        id: "robotics",
        name: "Robótica",
        text: "Políticas de movimiento evaluadas en MuJoCo.",
        evaluator: "MuJoCo",
        out: "política de movimiento",
        code: "score = -recompensa(mujoco.rollout(politica))",
      },
      {
        id: "trading",
        name: "Trading",
        text: "Estrategias con el backtest como evaluador.",
        evaluator: "backtest",
        out: "estrategia",
        code: "score = -rentabilidad(backtest(estrategia))",
      },
    ],
  },
  business: {
    title: "Modelo de negocio",
    tag: "planteamiento · aún sin clientes",
    steps: [
      {
        who: "El cliente aporta",
        text: "el gemelo digital (modelo EnergyPlus) de su centro de datos y datos de operación.",
      },
      {
        who: "CoolEvolve entrega",
        text: "un controlador en código, validado en simulación, con un informe de ahorro esperado.",
      },
      {
        who: "Cobro",
        text: "un porcentaje del ahorro verificado o una licencia anual.",
      },
    ],
    clientsLabel: "Clientes iniciales",
    clients:
      "Operadores de colocation, ingenierías de mantenimiento y fabricantes de sistemas de gestión de edificios.",
    expansionLabel: "Expansión",
    expansion: [
      "centros de datos",
      "hospitales y oficinas",
      "control de procesos",
      "planificación de fábrica",
    ],
    first: "primera parada",
  },
  risks: {
    title: "Riesgos y cómo se gestionan",
    lead: "Lo que puede salir mal, y el plan para cada caso.",
    mitigation: "Mitigación",
    items: [
      {
        risk: "Salto de la simulación a la realidad",
        mitigation:
          "El TFG vive en simulación; el piloto real es fase de startup. Validación en varios climas y cargas.",
      },
      {
        risk: "Trampas al evaluador",
        mitigation:
          "Restricciones duras, episodios de test ocultos y revisión manual del código ganador.",
      },
      {
        risk: "Coste de API",
        mitigation:
          "Modelos baratos para mutar y caros solo para refinar; episodios cortos para filtrar.",
      },
      {
        risk: "Simulación lenta",
        mitigation: "Paralelizar y empezar con episodios de semanas, no de años completos.",
      },
      {
        risk: "Que alguien lo publique antes",
        mitigation:
          "Velocidad, repo público pronto y diferenciación en rigor experimental y despliegue.",
      },
    ],
  },
  author: {
    title: "Sobre el autor",
    name: "Carlos López Parga",
    bio: "Estudiante de Ingeniería en Tecnologías Industriales en la ETSII-UPM (Madrid). Construye CoolEvolve como TFG con vocación de startup.",
    links: [
      {
        label: "GitHub",
        href: "https://github.com/carloslopezparga",
        handle: "github.com/carloslopezparga",
      },
      {
        label: "LinkedIn",
        href: "https://linkedin.com/in/carloslopezparga",
        handle: "linkedin.com/in/carloslopezparga",
      },
    ],
    closing: "Primera misión: enfriar la infraestructura de la IA.",
    cold: "página fría",
  },
  sources: {
    title: "Fuentes",
    items: [
      "IEA, Energy and AI (2025): consumo de los centros de datos en 2024 y previsión para 2030.",
      "IIR (Instituto Internacional de Refrigeración): peso de la refrigeración en el consumo de un centro de datos.",
      "Technology Magazine (septiembre de 2025): recorte del 40 % en refrigeración de Google con IA.",
      "Sinergym (Jiménez-Raboso et al., 2021): simulador y entorno de centro de datos sobre EnergyPlus.",
      "Agile RL through Separable Neural Architecture (arXiv 2601.23225): coste de los episodios de entrenamiento, rango de la IEA y peso del HVAC.",
      "AlphaEvolve (DeepMind, 2025) · CodeEvolve (arXiv 2510.14150) · ShinkaEvolve (ICLR 2026).",
      "GoalEvolve (arXiv 2608.16733) · ArchAgent v2 (arXiv 2608.09874).",
    ],
    foot: "CoolEvolve · proyecto en desarrollo · las cifras describen el problema y los objetivos, no logros conseguidos.",
  },
};
