import { Instrument_Sans, JetBrains_Mono, Syne } from "next/font/google";

/**
 * Titulares (sistema común, ver .design/DESIGN.md).
 * Solo se carga el corte 700: el 800 de Syne es mucho más ancho y desborda la maqueta.
 * Las peticiones de 800 (font-extrabold, fontWeight="800") se resuelven con este corte.
 */
export const syne = Syne({
  subsets: ["latin"],
  weight: "700",
  variable: "--font-syne",
  display: "swap",
});

/** Texto (sistema común). */
export const instrument = Instrument_Sans({
  subsets: ["latin"],
  variable: "--font-instrument",
  display: "swap",
});

/** Datos, código y telemetría. */
export const jbmono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-jbmono",
  display: "swap",
  preload: false, // Etiquetas pequeñas: deja el ancho de banda inicial al CSS y al titular.
});

export const fontVars = `${syne.variable} ${instrument.variable} ${jbmono.variable}`;
