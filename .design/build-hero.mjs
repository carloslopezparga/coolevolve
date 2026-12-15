// Genera docs/hero.svg (1200×400) con los tokens de .design/DESIGN.md.
//
//   npm ci && npm run hero          → escribe ../docs/hero.svg
//   npm run hero:check              → falla si ../docs/hero.svg no coincide
//
// El titular se traza como contornos de Syne 800 (GitHub sirve los SVG del
// README como <img>, sin fuentes web); el resto es texto vivo con fuentes de
// reserva. Sin imágenes binarias ni dependencias en tiempo de ejecución.

import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import opentype from "opentype.js";

const here = dirname(fileURLToPath(import.meta.url));
const OUT = join(here, "..", "docs", "hero.svg");

/* Tokens (ver DESIGN.md). */
const T = {
  bg: "#0b0b0b",
  ink: "#f2ede6",
  dim: "#aba59c", // tinta atenuada, 8,0:1 sobre el fondo
  accent: "#d9a441",
  stroke: "rgba(242,237,230,.14)",
  radius: 18,
  sans: "'Instrument Sans','Helvetica Neue',Helvetica,Arial,sans-serif",
};

/* Texto. Debe seguir siendo verdad: revisar cuando exista el motor en engine/. */
const COPY = {
  title: "coolevolve",
  status: "phase F0 · in development",
  repo: "github.com/carloslopezparga/coolevolve",
  lead: "Planned:",
  sub: "an LLM that evolves readable control code for data-centre cooling",
  loopLabel: "planned loop",
  loop: ["propose", "simulate", "score", "select"],
  note: "no engine code or results yet",
};

const W = 1200;
const H = 400;
const X0 = 64;
const X1 = W - X0;

const woff = readFileSync(join(here, "node_modules/@fontsource/syne/files/syne-latin-800-normal.woff"));
const syne = opentype.parse(woff.buffer.slice(woff.byteOffset, woff.byteOffset + woff.byteLength));

const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

function titlePath(size, baseline) {
  // Alinea el borde óptico de la primera letra con el margen.
  const box = syne.getPath(COPY.title, 0, 0, size).getBoundingBox();
  return syne.getPath(COPY.title, X0 - box.x1, baseline, size).toPathData(1);
}

function build() {
  const titleSize = 116;
  const loop = COPY.loop
    .map(
      (step, i) =>
        `<tspan fill="${T.accent}"${i ? ' dx="14"' : ""}>${String(i + 1).padStart(2, "0")}</tspan><tspan fill="${T.ink}" dx="6">${esc(step)}</tspan>`,
    )
    .join("");

  const desc = `${COPY.title}. ${COPY.lead} ${COPY.sub}. Status: ${COPY.status}; ${COPY.note}.`;

  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="t d">
<title id="t">${esc(COPY.title)}</title>
<desc id="d">${esc(desc)}</desc>
<rect x=".5" y=".5" width="${W - 1}" height="${H - 1}" rx="${T.radius}" fill="${T.bg}" stroke="${T.stroke}"/>
<g font-family="${T.sans}" font-size="15">
<circle cx="${X0 + 4}" cy="67" r="4" fill="${T.accent}"/>
<text x="${X0 + 18}" y="72" fill="${T.ink}">${esc(COPY.status)}</text>
<text x="${X1}" y="72" fill="${T.dim}" text-anchor="end">${esc(COPY.repo)}</text>
</g>
<path fill="${T.ink}" d="${titlePath(titleSize, 214)}"/>
<text x="${X0}" y="266" font-family="${T.sans}" font-size="26" fill="${T.ink}"><tspan fill="${T.accent}">${esc(COPY.lead)}</tspan> ${esc(COPY.sub)}</text>
<line x1="${X0}" y1="306.5" x2="${X1}" y2="306.5" stroke="${T.stroke}"/>
<g font-family="${T.sans}" font-size="15">
<text x="${X0}" y="346" fill="${T.dim}">${esc(COPY.loopLabel)}<tspan dx="20">${loop}</tspan></text>
<text x="${X1}" y="346" fill="${T.dim}" text-anchor="end">${esc(COPY.note)}</text>
</g>
</svg>
`;
}

const svg = build();

if (process.argv.includes("--check")) {
  let current = "";
  try {
    current = readFileSync(OUT, "utf8");
  } catch {
    // sin archivo: cuenta como diferencia
  }
  if (current !== svg) {
    console.error("docs/hero.svg no coincide con el generador: ejecuta `npm run hero` en .design/");
    process.exit(1);
  }
  console.log("docs/hero.svg al día");
} else {
  writeFileSync(OUT, svg);
  console.log(`escrito ${OUT} (${Buffer.byteLength(svg)} bytes)`);
}
