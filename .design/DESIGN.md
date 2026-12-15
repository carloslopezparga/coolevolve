# Sistema de diseño

Sistema común a todos los repos. Este archivo fija los tokens y las reglas; las excepciones propias de `coolevolve` están al final.

## Tokens

| Token | Valor | Uso |
|---|---|---|
| Fondo | `#0b0b0b` | Fondo de página y de piezas (hero, imagen OG) |
| Tinta | `#f2ede6` | Texto principal y titulares |
| Acento | `#d9a441` (ámbar) | Estado activo, foco, cifras clave, marcas pequeñas |
| Trazo | `1px rgba(242,237,230,.14)` | Bordes, divisores y retículas |
| Radio | `18px` | Contenedores: paneles, tarjetas, chips, el propio hero |
| Titulares | Syne | Títulos y logotipo |
| Texto | Instrument Sans | Cuerpo, subtítulos y etiquetas |

### Derivados

Salen de los anteriores y existen solo para cubrir huecos; no son colores nuevos de marca.

| Token | Valor | Por qué |
|---|---|---|
| Tinta atenuada | `#aba59c` | Texto secundario. 8,0:1 sobre el fondo |
| Superficie 1 | `#131312` | Paneles y bloques de código sobre el fondo |
| Superficie 2 | `#1b1a19` | Segundo nivel de superficie |

### Contraste (WCAG)

| Par | Ratio |
|---|---|
| Tinta sobre fondo | 16,9:1 |
| Tinta atenuada sobre fondo | 8,0:1 |
| Ámbar sobre fondo | 8,8:1 |
| Fondo sobre ámbar (botón lleno) | 8,8:1 |
| Tinta atenuada sobre superficie 2 | 7,1:1 |

## Reglas

1. **Un acento.** El ámbar marca lo que importa ahora: estado, foco, la cifra clave. No se usa como fondo de bloques grandes ni para texto largo.
2. **Trazo, no sombra.** Las piezas se separan con el trazo de 1px. Sin sombras, resplandores ni desenfoques.
3. **Radio de 18px en contenedores.** En elementos más bajos que 36px (chips) el radio los deja en píldora; es lo esperado. Las marcas de esquina (`.crop`) siguen el mismo radio.
4. **Jerarquía con dos familias.** Syne solo en titulares y logotipo; Instrument Sans en todo lo demás. Sin antetítulos en mayúsculas espaciadas.
5. **Pesos de Syne.** En la web, 700. El 800 de Syne es un corte mucho más ancho: solo para una palabra suelta a tamaño de cartel con el ancho comprobado (el titular de `docs/hero.svg`).
6. **Texto honesto.** Ningún asset afirma algo que el código no respalde. Lo ilustrativo se etiqueta como tal.
7. **Movimiento.** Toda animación respeta `prefers-reduced-motion`.
8. **Fuentes web** con `font-display: swap` y fuente de reserva: Syne → Avenir Next, Century Gothic, Helvetica Neue, Arial; Instrument Sans → Helvetica Neue, Helvetica, Arial.

## Dónde viven los tokens en este repo

| Archivo | Qué contiene |
|---|---|
| `web/app/globals.css` | Variables CSS (`:root`) y tema de Tailwind |
| `web/app/fonts.ts` | Carga de Syne e Instrument Sans con `next/font` |
| `web/lib/thermal.ts` | Acento del scroll y rampa de datos (ver excepciones) |
| `web/lib/highlight.ts` | Tema de resaltado de código (fondo, tinta, ámbar) |
| `web/lib/og.tsx` | Colores de la imagen Open Graph |
| `.design/build-hero.mjs` | Tokens del hero del README |

## Excepciones de coolevolve

- **Acento térmico.** La web «se enfría mientras lees»: `Telemetry` interpola `--accent` con el scroll a partir de `ACCENT_STOPS` (`web/lib/thermal.ts`). Arranca en el ámbar del sistema y termina en cian (`#3fd0e0`). Para un acento ámbar fijo basta con poner todos los stops a `#D9A441`.
- **Rampa de datos.** `--hot-*`, `--cool-*`, `--ice` y `RAMP` codifican temperatura en las visualizaciones (muro de racks, gráficos, diff de código). Son datos, no acento de interfaz; su paso intermedio ya es el ámbar del sistema.
- **Mono auxiliar.** JetBrains Mono para datos, código y telemetría. No forma parte del sistema común.
- **Pendiente:**
  - La imagen Open Graph ya usa los colores del sistema, pero sigue con Archivo, porque `next/og` necesita el TTF en `web/assets/fonts/` y añadir el de Syne es un binario nuevo.
  - Las cajas hechas con utilidades de Tailwind (`border border-rule` sin `.panel`) mantienen esquinas rectas.
  - Los `fontVariationSettings: "wdth"` en línea de algunos componentes no tienen efecto con Syne (no tiene eje de anchura). Se pueden quitar.
