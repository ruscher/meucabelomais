// Diagramas técnicos do manual, gerados da geometria real da nova marca (assets/brand/vector):
// anatomia, área de proteção, grade construtiva, testes de redução, padrões gráficos e imagens de auditoria.
import { execFileSync } from "node:child_process";
import { mkdir, readFile, rm, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { PALETA } from "../src/content/paleta.mjs";

const root = process.cwd();
const vector = join(root, "assets/brand/vector");
const out = join(root, "public/brand/diagramas");
const tests = join(root, "public/brand/testes");
const auditOut = join(root, "public/images/auditoria");
for (const d of [out, tests]) await rm(d, { recursive: true, force: true });
await Promise.all([out, tests, auditOut].map((p) => mkdir(p, { recursive: true })));

const partes = JSON.parse(await readFile(join(vector, "mcm-partes.json"), "utf8"));
const read = async (/** @type {string} */ name) => readFile(join(vector, `${name}.svg`), "utf8");
const body = (/** @type {string} */ svg) => svg.slice(svg.indexOf("<g id=\"simbolo\"") >= 0 ? svg.indexOf("<g id=\"simbolo\"") : svg.indexOf("<g id=\"wordmark\""), svg.lastIndexOf("</svg>"));
const vbOf = (/** @type {string} */ svg) => (svg.match(/viewBox="([^"]+)"/)?.[1] ?? "").split(" ").map(Number);
/** Caixa aproximada de um path absoluto (pontos de controle incluídos; suficiente para cotas). */
const caixa = (/** @type {string} */ d) => {
  const n = (d.match(/-?\d+(?:\.\d+)?/g) ?? []).map(Number);
  const xs = n.filter((_, i) => i % 2 === 0); const ys = n.filter((_, i) => i % 2 === 1);
  return { x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) };
};

const { petroleo, bronze, champagne, terracota } = Object.fromEntries(Object.entries(PALETA).map(([k, v]) => [k, v.hex]));
const GUIA = terracota;
const LABEL = `font-family="Lato, sans-serif" font-size="13" letter-spacing="1" fill="${petroleo}"`;

const master = await read("mcm-feminino-claro");
const [vx, vy, vw, vh] = vbOf(master);
// X = altura do “M” de “Meu” (versal do wordmark): unidade de proteção e de grade.
const M = caixa(partes.pecas["wm-meu-00-M"]);
const X = Math.round((M.y1 - M.y0) * 100) / 100;
const word = Object.entries(partes.pecas).filter(([k]) => k.startsWith("wm-")).map(([, d]) => caixa(d));
const wTop = Math.min(...word.map((b) => b.y0));
const wBase = M.y1;
const sup = partes.estrelas.superior;
const mono = ["m1", "m2", "c", "mecha-1", "mecha-2"].map((k) => caixa(partes.pecas[k]));
const monoBox = { x0: Math.min(...mono.map((b) => b.x0)), x1: Math.max(...mono.map((b) => b.x1)), y0: Math.min(...mono.map((b) => b.y0)), y1: Math.max(...mono.map((b) => b.y1)) };

const svgDoc = (/** @type {number[]} */ vb, /** @type {string} */ inner, bg = "#F7F1E9") => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb.join(" ")}" width="${Math.round(vb[2] * 1.6)}" height="${Math.round(vb[3] * 1.6)}"><rect x="${vb[0]}" y="${vb[1]}" width="${vb[2]}" height="${vb[3]}" fill="${bg}"/>${inner}</svg>`;
const write = async (/** @type {string} */ name, /** @type {string} */ svg, /** @type {number} */ width = 2000) => {
  await writeFile(join(out, `${name}.svg`), svg);
  execFileSync("rsvg-convert", ["-w", String(width), join(out, `${name}.svg`), "-o", join(out, `${name}.png`)]);
  execFileSync("magick", [join(out, `${name}.png`), "-quality", "86", join(out, `${name}.webp`)]);
};

// 1. Área de proteção: 1 X em volta da assinatura vertical.
{
  const m = X * 1.6;
  const vb = [vx - m, vy - m, vw + 2 * m, vh + 2 * m];
  const inner = `${body(master)}
  <rect x="${vx - X}" y="${vy - X}" width="${vw + 2 * X}" height="${vh + 2 * X}" fill="none" stroke="${GUIA}" stroke-width="1.6" stroke-dasharray="8 6"/>
  <rect x="${vx}" y="${vy}" width="${vw}" height="${vh}" fill="none" stroke="${GUIA}" stroke-width=".8" opacity=".6"/>
  ${[[vx - X, vy - X], [vx + vw, vy - X], [vx - X, vy + vh], [vx + vw, vy + vh]].map(([x, y]) => `<rect x="${x}" y="${y}" width="${X}" height="${X}" fill="${GUIA}" opacity=".12"/>`).join("")}
  <text x="${vx - X + 6}" y="${vy - X + 22}" ${LABEL}>X</text>
  <text x="${vx + vw / 2}" y="${vy + vh + X * 1.35}" text-anchor="middle" ${LABEL}>ÁREA DE PROTEÇÃO = 1 X · X = ALTURA DO “M” DO WORDMARK</text>`;
  await write("protecao", svgDoc(vb, inner));
}

// 2. Anatomia: chamadas para cada elemento.
{
  const m = 220;
  const vb = [vx - m, vy - 40, vw + 2 * m, vh + 80];
  const L = (/** @type {number} */ x1, /** @type {number} */ y1, /** @type {number} */ x2, /** @type {number} */ y2, /** @type {string} */ t, anchor = "end") =>
    `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${GUIA}" stroke-width="1.2"/><circle cx="${x1}" cy="${y1}" r="4" fill="${GUIA}"/><text x="${x2 + (anchor === "end" ? -8 : 8)}" y="${y2 + 5}" text-anchor="${anchor}" ${LABEL}>${t}</text>`;
  const c = caixa(partes.pecas.c);
  const m1 = caixa(partes.pecas.m1);
  const m2 = caixa(partes.pecas.m2);
  const me = caixa(partes.pecas["mecha-1"]);
  const fe = partes.filetes.esquerdo;
  const inner = `${body(master)}
  ${L(sup.cx, sup.cy, vx - 30, sup.cy, "ESTRELA SUPERIOR")}
  ${L(m1.x0 + 40, (m1.y0 + m1.y1) / 2, vx - 30, (m1.y0 + m1.y1) / 2, "M ESQUERDO")}
  ${L(c.x0 + 10, (c.y0 + c.y1) / 2 + 30, vx - 30, (m1.y0 + m1.y1) / 2 + 60, "C CENTRAL (COBRE)")}
  ${L(me.x1 - 30, me.y0 + 60, vx + vw + 30, me.y0 + 60, "MECHA · 2 FIOS", "start")}
  ${L(m2.x1 - 30, (m2.y0 + m2.y1) / 2, vx + vw + 30, (m2.y0 + m2.y1) / 2, "M DIREITO", "start")}
  ${L(M.x0 + 10, (M.y0 + M.y1) / 2, vx - 30, (M.y0 + M.y1) / 2, "WORDMARK")}
  ${L(fe.x0 + 40, fe.y, vx - 30, fe.y, "FILETES + ESTRELA")}`;
  await write("anatomia", svgDoc(vb, inner));
}

// 3. Grade construtiva: módulo X/2, eixo central, alinhamentos do monograma e do wordmark.
{
  const g = X / 2;
  const vb = [vx - 2 * g, vy - g, vw + 4 * g, vh + 2 * g];
  let linhas = "";
  for (let x = vx - 2 * g; x <= vx + vw + 2 * g; x += g) linhas += `<line x1="${x}" y1="${vb[1]}" x2="${x}" y2="${vb[1] + vb[3]}" stroke="${petroleo}" stroke-width=".5" opacity=".14"/>`;
  for (let y = vy - g; y <= vy + vh + g; y += g) linhas += `<line x1="${vb[0]}" y1="${y}" x2="${vb[0] + vb[2]}" y2="${y}" stroke="${petroleo}" stroke-width=".5" opacity=".14"/>`;
  const eixo = sup.cx;
  const inner = `${linhas}${body(master)}
  <line x1="${eixo}" y1="${vb[1]}" x2="${eixo}" y2="${vb[1] + vb[3]}" stroke="${GUIA}" stroke-width="1.2" stroke-dasharray="6 5"/>
  ${[monoBox.y0, monoBox.y1, wTop, wBase].map((y) => `<line x1="${vb[0]}" y1="${y}" x2="${vb[0] + vb[2]}" y2="${y}" stroke="${GUIA}" stroke-width=".9"/>`).join("")}
  <text x="${eixo + 8}" y="${vb[1] + 20}" ${LABEL}>EIXO DAS ESTRELAS</text>
  <text x="${vb[0] + 8}" y="${wBase + 18}" ${LABEL}>LINHA DE BASE</text>`;
  await write("grade", svgDoc(vb, inner));
}

// 4. Padrões gráficos: mecha repetida em diagonal e campo de estrelas (para papel de seda, verso de cartão, fundos).
{
  const mecha = `${partes.pecas["mecha-1"]} ${partes.pecas["mecha-2"]}`;
  const mb = caixa(mecha);
  const w = mb.x1 - mb.x0; const h = mb.y1 - mb.y0;
  const tile = (/** @type {string} */ fundo, /** @type {string} */ cor, /** @type {string} */ estrela) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${Math.round(w * 2.2)} ${Math.round(h * 1.1)}" width="${Math.round(w * 2.2)}" height="${Math.round(h * 1.1)}"><rect width="100%" height="100%" fill="${fundo}"/>
  <g fill="${cor}" opacity=".9"><path transform="translate(${-mb.x0 + w * 0.1} ${-mb.y0 + h * 0.05})" d="${mecha}"/><path transform="translate(${-mb.x0 + w * 1.2} ${-mb.y0 + h * 0.05})" d="${mecha}"/></g>
  <g fill="${estrela}"><path transform="translate(${-sup.cx + w * 0.3} ${-sup.cy + h * 0.2})" d="${partes.estrelas.superior.d}"/><path transform="translate(${-sup.cx + w * 1.95} ${-sup.cy + h * 0.88})" d="${partes.estrelas.superior.d}"/></g></svg>`;
  await writeFile(join(out, "padrao-mecha-claro.svg"), tile("#F0E4D7", PALETA.nude.hex, bronze));
  await writeFile(join(out, "padrao-mecha-azul.svg"), tile(petroleo, "#384F5C", bronze));
  const estrelas = (/** @type {string} */ fundo, /** @type {string} */ cor) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" width="240" height="240"><rect width="240" height="240" fill="${fundo}"/><g fill="${cor}">${[[60, 60, 1], [180, 180, 1], [180, 60, 0.45], [60, 180, 0.45]].map(([x, y, s]) => `<path transform="translate(${x} ${y}) scale(${s}) translate(${-sup.cx} ${-sup.cy})" d="${partes.estrelas.superior.d}"/>`).join("")}</g></svg>`;
  await writeFile(join(out, "padrao-estrelas-claro.svg"), estrelas(champagne, bronze));
  await writeFile(join(out, "padrao-estrelas-azul.svg"), estrelas(petroleo, bronze));
}

// 5. Testes reais de redução (PNG no tamanho de uso, sem reamostragem pelo navegador).
for (const [nome, larguras] of /** @type {[string, number[]][]} */ ([["mcm-masculino-azul", [80, 120, 160, 240]], ["mcm-feminino-claro", [80, 120, 160, 240]], ["mcm-monograma-masculino-azul", [24, 32, 48, 64]], ["mcm-simbolo-reduzido-masculino-azul", [16, 24, 32]], ["mcm-horizontal-masculino-azul", [120, 160, 240]], ["mcm-horizontal-feminino-claro", [120, 160, 240]]])) {
  for (const w of larguras) execFileSync("rsvg-convert", ["-w", String(w), join(vector, `${nome}.svg`), "-o", join(tests, `${nome}-${w}.png`)]);
}

// 6. Imagens de auditoria para o site (comparação e zoom).
for (const f of ["nova-logo-comparacao", "nova-logo-zoom"]) {
  execFileSync("magick", [join(root, "assets/brand/audit", `${f}.png`), "-quality", "84", join(auditOut, `${f}.webp`)]);
}
console.log(`Diagramas gerados (X = ${X} px-ref).`);
