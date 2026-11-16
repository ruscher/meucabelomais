// Gera o kit da nova identidade MCM a partir de assets/brand/vector/mcm-partes.json
// (reconstrução vetorial da referência, ver scripts/vetorizar_referencia.py).
// Todas as variantes compartilham exatamente a mesma geometria; só mudam cor e acabamento.
import { execFileSync } from "node:child_process";
import { cp, mkdir, readFile, rm, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { launch } from "./lib/browser.mjs";
import { PALETA, ESQUEMAS, METAIS, mix } from "../src/content/paleta.mjs";

const root = process.cwd();
const partes = JSON.parse(await readFile(join(root, "assets/brand/vector/mcm-partes.json"), "utf8"));
const vector = join(root, "assets/brand/vector");
const raster = join(root, "assets/brand/raster");
const icons = join(root, "assets/brand/icons");
const publicBrand = join(root, "public/brand");
const deliver = join(root, "deliverables/identidade-vetorial");
for (const generated of [deliver, raster, icons]) await rm(generated, { recursive: true, force: true });
// Remove variantes antigas do kit (a geometria anterior está preservada na tag git identidade-v1 e em archive/).
const { readdir } = await import("node:fs/promises");
for (const f of await readdir(vector)) if (f.endsWith(".svg") || f === "estrela-poligono-3d.json") await rm(join(vector, f));
for (const f of await readdir(publicBrand).catch(() => [])) if (/\.(svg|png|ico)$/.test(f)) await rm(join(publicBrand, f));
await Promise.all([vector, raster, icons, publicBrand, ...["svg", "pdf", "eps", "png"].map((d) => join(deliver, d))].map((p) => mkdir(p, { recursive: true })));

// ------------------------------------------------------------------ geometria
/** @typedef {{ id: string, papel: string, d: string }} Peca */
const P = partes.pecas;
/** @type {Peca[]} */
const MONOGRAMA = [
  { id: "m-esquerdo", papel: "letra", d: P.m1 },
  { id: "m-direito", papel: "letra", d: P.m2 },
  { id: "m-direito-haste", papel: "letra", d: P["m2-haste"] },
  { id: "c", papel: "cobre", d: P.c },
  { id: "mecha-2", papel: "mecha2", d: P["mecha-2"] },
  { id: "mecha-1", papel: "mecha1", d: P["mecha-1"] }
];
const ESTRELA_SUP = { id: "estrela-superior", papel: "estrela", d: partes.estrelas.superior.d };
const letras = Object.keys(P).filter((k) => k.startsWith("wm-")).sort((a, b) => Number(a.split("-")[2]) - Number(b.split("-")[2]));
/** @param {string} palavra */
const palavra = (palavra) => letras.filter((k) => k.split("-")[1] === palavra)
  .map((k) => ({ id: `${palavra}-${k.split("-").slice(3).join("-")}-${Number(k.split("-")[2])}`, papel: palavra === "cabelo" ? "cobre" : "letra", d: P[k] }));
const WORDMARK = { meu: palavra("meu"), cabelo: palavra("cabelo"), mais: palavra("mais") };
/** @type {Peca[]} */
const ORNAMENTO = [
  { id: "filete-esquerdo", papel: "filete", d: partes.filetes.esquerdo.d },
  { id: "estrela-inferior", papel: "estrela", d: partes.estrelas.inferior.d },
  { id: "filete-direito", papel: "filete", d: partes.filetes.direito.d }
];

// ------------------------------------------------------------------ pintura
/** @typedef {Record<string, string>} Esquema  papel → cor ou url(#gradiente) */
/** @param {Peca[]} pecas @param {Esquema} cor @param {string} [prefixo] */
const pintar = (pecas, cor, prefixo = "") => pecas.map((p) => `<path id="${prefixo}${p.id}" fill="${cor[p.papel]}" d="${p.d}"/>`).join("");

/**
 * @param {Esquema} cor
 * @param {{ monograma?: boolean, estrela?: boolean, wordmark?: boolean, ornamento?: boolean, prefixo?: string }} o
 */
const arte = (cor, { monograma = true, estrela = true, wordmark = true, ornamento = true, prefixo = "" } = {}) => [
  monograma || estrela ? `<g id="${prefixo}simbolo">${monograma ? `<g id="${prefixo}monograma">${pintar(MONOGRAMA.slice(0, 4), cor, prefixo)}</g><g id="${prefixo}mecha">${pintar(MONOGRAMA.slice(4), cor, prefixo)}</g>` : ""}${estrela ? pintar([ESTRELA_SUP], cor, prefixo) : ""}</g>` : "",
  wordmark ? `<g id="${prefixo}wordmark"><g id="${prefixo}meu">${pintar(WORDMARK.meu, cor, prefixo)}</g><g id="${prefixo}cabelo">${pintar(WORDMARK.cabelo, cor, prefixo)}</g><g id="${prefixo}mais">${pintar(WORDMARK.mais, cor, prefixo)}</g></g>` : "",
  ornamento ? `<g id="${prefixo}ornamento">${pintar(ORNAMENTO, cor, prefixo)}</g>` : ""
].join("");

// Gradientes metálicos: cada peça recebe luz de cima (objectBoundingBox), como na referência.
// Todas as paradas derivam dos seis HEX oficiais (ver src/content/paleta.mjs → METAIS).
/** @param {string} nome @param {Record<string, string[]>} metal */
const defsMetal = (nome, metal) => Object.entries(metal).map(([papel, stops]) =>
  `<linearGradient id="${nome}-${papel}" x1="0" y1="0" x2="0.18" y2="1">${stops.map((c, i) => `<stop offset="${(i / (stops.length - 1)).toFixed(2)}" stop-color="${c}"/>`).join("")}</linearGradient>`).join("");
/** @param {string} nome @param {Record<string, string[]>} metal @returns {Esquema} */
const esquemaMetal = (nome, metal) => Object.fromEntries(Object.keys(metal).map((papel) => [papel, `url(#${nome}-${papel})`]));
/** @param {string} c @returns {Esquema} */
const umaCor = (c) => ({ letra: c, cobre: c, mecha1: c, mecha2: c, estrela: c, filete: c });

// ------------------------------------------------------------------ medição
const browser = await launch();
const page = await browser.newPage();
/** @param {string} body @returns {Promise<{x:number,y:number,width:number,height:number}>} */
const medir = async (body) => {
  await page.setContent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1254 1254" width="1254" height="1254"><g id="m">${body}</g></svg>`);
  return page.evaluate(() => {
    const b = /** @type {SVGGraphicsElement} */ (/** @type {unknown} */ (document.getElementById("m"))).getBBox();
    return { x: b.x, y: b.y, width: b.width, height: b.height };
  });
};
const flat = ESQUEMAS["masculino-azul"].cores;
const caixa = {
  completo: await medir(arte(flat)),
  simbolo: await medir(arte(flat, { wordmark: false, ornamento: false })),
  monograma: await medir(arte(flat, { estrela: false, wordmark: false, ornamento: false })),
  wordmark: await medir(arte(flat, { monograma: false, estrela: false, ornamento: false })),
  wordmarkOrnamento: await medir(arte(flat, { monograma: false, estrela: false }))
};

const r3 = (/** @type {number} */ v) => Math.round(v * 100) / 100;
/** @param {{x:number,y:number,width:number,height:number}} b @param {number} pad @returns {number[]} */
const vbox = (b, pad) => [b.x - pad, b.y - pad, b.width + pad * 2, b.height + pad * 2].map(r3);
// Margem técnica de 4% da altura (a área de proteção oficial é maior e está no manual).
const VB = {
  completo: vbox(caixa.completo, caixa.completo.height * 0.04),
  simbolo: vbox(caixa.simbolo, caixa.simbolo.height * 0.04),
  monograma: vbox(caixa.monograma, caixa.monograma.height * 0.04),
  wordmark: vbox(caixa.wordmark, caixa.wordmark.height * 0.08),
  wordmarkOrnamento: vbox(caixa.wordmarkOrnamento, caixa.wordmarkOrnamento.height * 0.06)
};

// Assinatura horizontal (derivada): símbolo à esquerda, wordmark centrado na altura do bojo do C.
const horizontal = (/** @type {Esquema} */ cor) => {
  const s = caixa.simbolo;
  const w = caixa.wordmark;
  const escala = (s.height * 0.34) / w.height; // wordmark com ~1/3 da altura do símbolo
  const gap = s.width * 0.1;
  const wx = s.x + s.width + gap - w.x * escala;
  const wy = s.y + s.height * 0.56 - (w.height * escala) / 2 - w.y * escala;
  const body = `${arte(cor, { wordmark: false, ornamento: false })}<g transform="translate(${r3(wx)} ${r3(wy)}) scale(${r3(escala * 1000) / 1000})">${arte(cor, { monograma: false, estrela: false, ornamento: false })}</g>`;
  const b = { x: s.x, y: s.y, width: s.width + gap + w.width * escala, height: s.height };
  return { body, vb: vbox(b, s.height * 0.06) };
};

// ------------------------------------------------------------------ documentos
const SHA = partes.sha256_fonte.slice(0, 8);
/** @param {string} titulo @param {number[]} vb @param {string} body @param {{ defs?: string, fundo?: string, extra?: string }} [o] */
const svgDoc = (titulo, vb, body, { defs = "", fundo, extra = "" } = {}) => `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb.join(" ")}" width="${Math.round(vb[2] * 2)}" height="${Math.round(vb[3] * 2)}" role="img" aria-labelledby="titulo"${extra}>
<title id="titulo">${titulo}</title>
<!-- Meu Cabelo Mais · nova identidade MCM · reconstrução vetorial da referência (SHA-256 ${SHA}…) · paths Bézier, sem fontes nem imagens. -->
${defs ? `<defs>${defs}</defs>` : ""}${fundo ? `<rect x="${vb[0]}" y="${vb[1]}" width="${vb[2]}" height="${vb[3]}" fill="${fundo}"/>` : ""}
${body}
</svg>
`;

/** @type {[string, string, string][]} nome, título, conteúdo SVG */
const saidas = [];
/** @param {string} nome @param {string} titulo @param {number[]} vb @param {string} body @param {Parameters<typeof svgDoc>[3]} [o] */
const add = (nome, titulo, vb, body, o) => saidas.push([nome, titulo, svgDoc(titulo, vb, body, o)]);

// Assinaturas completas por universo (cores chapadas) e versões metálicas editoriais.
for (const [chave, esq] of Object.entries(ESQUEMAS)) {
  add(`mcm-${chave}`, `MeuCabeloMais — ${esq.nome}`, VB.completo, arte(esq.cores));
  add(`mcm-${chave}-com-fundo`, `MeuCabeloMais — ${esq.nome}, com fundo de apresentação`, vbox(caixa.completo, caixa.completo.height * 0.16), arte(esq.cores), { fundo: esq.fundo });
  const h = horizontal(esq.cores);
  add(`mcm-horizontal-${chave}`, `Assinatura horizontal — ${esq.nome}`, h.vb, h.body);
  add(`mcm-monograma-${chave}`, `Monograma MCM — ${esq.nome}`, VB.simbolo, arte(esq.cores, { wordmark: false, ornamento: false }));
  add(`mcm-wordmark-${chave}`, `Wordmark MeuCabeloMais — ${esq.nome}`, VB.wordmark, arte(esq.cores, { monograma: false, estrela: false, ornamento: false }));
}
for (const [chave, metal] of Object.entries(METAIS)) {
  const defs = defsMetal(chave, metal.paradas);
  const cor = esquemaMetal(chave, metal.paradas);
  add(`mcm-${chave}`, `MeuCabeloMais — ${metal.nome}`, VB.completo, arte(cor), { defs });
  add(`mcm-${chave}-com-fundo`, `MeuCabeloMais — ${metal.nome}, com fundo`, vbox(caixa.completo, caixa.completo.height * 0.16), arte(cor), { defs, fundo: metal.fundo });
  add(`mcm-monograma-${chave}`, `Monograma MCM — ${metal.nome}`, VB.simbolo, arte(cor, { wordmark: false, ornamento: false }), { defs });
}
// Uma cor: hot stamping, gravação, bordado, recorte, carimbo.
for (const [chave, c] of Object.entries({ preto: "#000000", branco: "#FFFFFF", petroleo: PALETA.petroleo.hex, champagne: PALETA.champagne.hex, bronze: PALETA.bronze.hex })) {
  add(`mcm-uma-cor-${chave}`, `MeuCabeloMais — uma cor (${chave})`, VB.completo, arte(umaCor(c)));
  add(`mcm-monograma-uma-cor-${chave}`, `Monograma MCM — uma cor (${chave})`, VB.simbolo, arte(umaCor(c), { wordmark: false, ornamento: false }));
  const h = horizontal(umaCor(c));
  add(`mcm-horizontal-uma-cor-${chave}`, `Assinatura horizontal — uma cor (${chave})`, h.vb, h.body);
  add(`mcm-wordmark-uma-cor-${chave}`, `Wordmark — uma cor (${chave})`, VB.wordmark, arte(umaCor(c), { monograma: false, estrela: false, ornamento: false }));
}
// Arquivos exigidos pelo briefing, com nomes fixos.
add("mcm-master-contornos", "MeuCabeloMais — master em contornos (masculino azul, chapado)", VB.completo, arte(ESQUEMAS["masculino-azul"].cores));
add("mcm-monograma", "Monograma MCM — master", VB.simbolo, arte(ESQUEMAS["masculino-azul"].cores, { wordmark: false, ornamento: false }));
add("mcm-wordmark", "Wordmark MeuCabeloMais — master", VB.wordmark, arte(ESQUEMAS["masculino-azul"].cores, { monograma: false, estrela: false, ornamento: false }));
add("mcm-wordmark-ornamento", "Wordmark com filetes e estrela — master", VB.wordmarkOrnamento, arte(ESQUEMAS["masculino-azul"].cores, { monograma: false, estrela: false }));
add("mcm-flat-uma-cor", "MeuCabeloMais — uma cor (preto), para produção", VB.completo, arte(umaCor("#000000")));
// Símbolo reduzido (sem a estrela, que some abaixo de ~24 px) para favicon e avatar.
for (const [chave, c] of Object.entries({ "masculino-azul": ESQUEMAS["masculino-azul"].cores, "feminino-claro": ESQUEMAS["feminino-claro"].cores })) {
  add(`mcm-simbolo-reduzido-${chave}`, `Símbolo reduzido — ${chave}`, VB.monograma, arte(c, { estrela: false, wordmark: false, ornamento: false }));
}

// Master editável: camadas nomeadas (Inkscape), papéis de cor em classes com variáveis CSS e guias ocultas.
const papeis = ["letra", "cobre", "mecha1", "mecha2", "estrela", "filete"];
const classe = Object.fromEntries(papeis.map((p) => [p, `var(--mcm-${p})`]));
const estilo = `<style>
  /* Troque as cores aqui (ou sobrescreva as variáveis no CSS do site). Padrão: universo masculino azul. */
  svg { ${papeis.map((p) => `--mcm-${p}: ${ESQUEMAS["masculino-azul"].cores[p]};`).join(" ")} }
</style>`;
const camada = (/** @type {string} */ id, /** @type {string} */ rotulo, /** @type {string} */ c) => `<g id="camada-${id}" inkscape:groupmode="layer" inkscape:label="${rotulo}">${c}</g>`;
const ed = (/** @type {Peca[]} */ pecas) => pecas.map((p) => `<path id="${p.id}" class="${p.papel}" style="fill:${classe[p.papel]}" d="${p.d}"/>`).join("");
const sup = partes.estrelas.superior;
const inf = partes.estrelas.inferior;
const guias = `<g id="camada-guias" inkscape:groupmode="layer" inkscape:label="Guias de construção" style="display:none" fill="none" stroke="#e5484d" stroke-width="0.6">
  <line x1="${sup.cx}" y1="${VB.completo[1]}" x2="${sup.cx}" y2="${VB.completo[1] + VB.completo[3]}"/>
  <circle cx="${sup.cx}" cy="${sup.cy}" r="${sup.ry}"/><circle cx="${inf.cx}" cy="${inf.cy}" r="${inf.ry}"/>
  ${Object.values(caixa).map((b) => `<rect x="${r3(b.x)}" y="${r3(b.y)}" width="${r3(b.width)}" height="${r3(b.height)}"/>`).join("")}
</g>`;
const editavel = svgDoc("MeuCabeloMais — master editável (camadas e papéis de cor)", VB.completo,
  `${estilo}${camada("monograma", "Monograma M–C–M", ed(MONOGRAMA.slice(0, 4)))}${camada("mecha", "Mecha (fios)", ed(MONOGRAMA.slice(4)))}${camada("estrela", "Estrela superior", ed([ESTRELA_SUP]))}${camada("wordmark", "Wordmark MeuCabeloMais", `<g id="meu">${ed(WORDMARK.meu)}</g><g id="cabelo">${ed(WORDMARK.cabelo)}</g><g id="mais">${ed(WORDMARK.mais)}</g>`)}${camada("ornamento", "Filetes e estrela inferior", ed(ORNAMENTO))}${guias}`,
  { extra: ' xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"' });
saidas.push(["mcm-master-editavel", "Master editável", editavel]);

// Ícones de aplicativo: símbolo reduzido em quadrado com margem ótica.
const lado = Math.max(caixa.monograma.width, caixa.monograma.height) * 1.36;
const icVb = [caixa.monograma.x + caixa.monograma.width / 2 - lado / 2, caixa.monograma.y + caixa.monograma.height / 2 - lado / 2, lado, lado].map(r3);
for (const [chave, esq] of [["masculino-azul", ESQUEMAS["masculino-azul"]], ["feminino-claro", ESQUEMAS["feminino-claro"]]]) {
  const e = /** @type {typeof ESQUEMAS[string]} */ (esq);
  add(`mcm-icone-${chave}`, `Ícone MCM — ${e.nome}`, icVb, arte(e.cores, { estrela: false, wordmark: false, ornamento: false }), { fundo: e.fundo });
}

for (const [nome, , svg] of saidas) {
  await writeFile(join(vector, `${nome}.svg`), svg);
  await cp(join(vector, `${nome}.svg`), join(deliver, "svg", `${nome}.svg`));
}
await browser.close();
for (const [nome] of saidas) execFileSync("xmllint", ["--noout", join(vector, `${nome}.svg`)]);

// ------------------------------------------------------------------ exportações
// PDF e EPS vetoriais para fornecedores (rsvg-convert/cairo).
const paraFornecedor = ["mcm-master-contornos", "mcm-feminino-claro", "mcm-masculino-azul", "mcm-institucional", "mcm-flat-uma-cor", "mcm-uma-cor-branco", "mcm-monograma-uma-cor-preto", "mcm-horizontal-uma-cor-preto", "mcm-masculino-azul-metalico", "mcm-feminino-claro-metalico"];
for (const nome of paraFornecedor) {
  execFileSync("rsvg-convert", ["-f", "pdf", join(vector, `${nome}.svg`), "-o", join(deliver, "pdf", `${nome}.pdf`)]);
  execFileSync("rsvg-convert", ["-f", "eps", join(vector, `${nome}.svg`), "-o", join(deliver, "eps", `${nome}.eps`)]);
}
const render = (/** @type {string} */ input, /** @type {string} */ output, /** @type {number} */ width) => execFileSync("rsvg-convert", ["-w", String(width), input, "-o", output]);
/** @type {[string, number[]][]} */
const rasters = [
  ["mcm-feminino-claro", [640, 1200, 2400]], ["mcm-masculino-azul", [640, 1200, 2400]], ["mcm-institucional", [1200, 2400]],
  ["mcm-masculino-azul-metalico", [1200, 2400]], ["mcm-feminino-claro-metalico", [1200, 2400]],
  ["mcm-masculino-azul-com-fundo", [1200, 2400]], ["mcm-feminino-claro-com-fundo", [1200, 2400]], ["mcm-masculino-azul-metalico-com-fundo", [1200, 2400]],
  ["mcm-horizontal-feminino-claro", [800, 1600, 3200]], ["mcm-horizontal-masculino-azul", [800, 1600, 3200]],
  ["mcm-monograma-feminino-claro", [256, 512, 1024, 2048]], ["mcm-monograma-masculino-azul", [256, 512, 1024, 2048]],
  ["mcm-uma-cor-preto", [2400]], ["mcm-uma-cor-branco", [2400]], ["mcm-monograma-uma-cor-preto", [2048]], ["mcm-monograma-uma-cor-branco", [2048]]
];
for (const [nome, larguras] of rasters) {
  for (const w of larguras) {
    const out = join(raster, `${nome}-${w}.png`);
    render(join(vector, `${nome}.svg`), out, w);
    execFileSync("magick", [out, "-quality", "88", "-define", "webp:alpha-quality=100", join(raster, `${nome}-${w}.webp`)]);
    if (w === Math.max(...larguras)) await cp(out, join(deliver, "png", `${nome}-${w}.png`));
  }
}

// Ícones e favicons (padrão do site: universo masculino azul; feminino incluído no kit).
for (const chave of ["masculino-azul", "feminino-claro"]) {
  const base = join(icons, `icone-${chave}-1024.png`);
  render(join(vector, `mcm-icone-${chave}.svg`), base, 1024);
  for (const size of [16, 32, 48, 180, 192, 512]) {
    execFileSync("magick", [base, "-filter", "Lanczos", "-resize", `${size}x${size}`, "-strip", join(icons, `icone-${chave}-${size}.png`)]);
  }
  await cp(join(icons, `icone-${chave}-512.png`), join(deliver, "png", `icone-${chave}-512.png`));
}
execFileSync("magick", [join(icons, "icone-masculino-azul-48.png"), join(icons, "icone-masculino-azul-32.png"), join(icons, "icone-masculino-azul-16.png"), join(icons, "favicon.ico")]);

// Site: vetores usados nas páginas + ícones.
const noSite = saidas.map(([n]) => n).filter((n) => !n.includes("-uma-cor-") || /preto|branco/.test(n));
for (const nome of noSite) await cp(join(vector, `${nome}.svg`), join(publicBrand, `${nome}.svg`));
await cp(join(icons, "icone-masculino-azul-180.png"), join(publicBrand, "apple-touch-icon.png"));
await cp(join(icons, "icone-masculino-azul-192.png"), join(publicBrand, "icone-192.png"));
await cp(join(icons, "icone-masculino-azul-512.png"), join(publicBrand, "icone-512.png"));
await cp(join(icons, "favicon.ico"), join(publicBrand, "favicon.ico"));
await cp(join(vector, "mcm-icone-masculino-azul.svg"), join(publicBrand, "icone.svg"));

// ------------------------------------------------------------------ LEIA-ME do kit
const lista = saidas.map(([n, t]) => `- \`${n}.svg\` — ${t}`).join("\n");
await writeFile(join(deliver, "LEIA-ME.md"), `# Kit de identidade — MeuCabeloMais (nova marca MCM)

Todos os arquivos derivam da reconstrução vetorial da referência
\`assets/brand/source/nova-logo-mcm-referencia.png\` (SHA-256 \`${partes.sha256_fonte.slice(0, 8)}…\`).
São paths Bézier reais: sem imagens embutidas, sem fontes, sem links externos.

## Qual arquivo usar

| Uso | Arquivo |
| --- | --- |
| Site e redes (fundo azul-petróleo) | \`svg/mcm-masculino-azul.svg\`, \`png/mcm-masculino-azul-2400.png\` |
| Site e redes (fundo claro / champagne) | \`svg/mcm-feminino-claro.svg\`, \`png/mcm-feminino-claro-2400.png\` |
| Documentos e peças institucionais (os dois fundos) | \`svg/mcm-institucional.svg\` |
| Apresentações e capas (acabamento metálico) | \`svg/mcm-masculino-azul-metalico.svg\`, \`svg/mcm-feminino-claro-metalico.svg\` |
| Gráfica: hot stamping, relevo seco, clichê, carimbo | \`pdf/mcm-flat-uma-cor.pdf\`, \`eps/mcm-flat-uma-cor.eps\`, \`svg/mcm-uma-cor-*.svg\` |
| Bordado (enviar para digitalização) | \`svg/mcm-monograma-uma-cor-preto.svg\` (≥ 25 mm de altura) |
| Fachada e letreiro (corte de letras-caixa) | \`pdf/mcm-horizontal-uma-cor-preto.pdf\`, \`pdf/mcm-master-contornos.pdf\` |
| Favicon e avatar | \`png/icone-masculino-azul-512.png\`, \`png/icone-feminino-claro-512.png\` |
| Edição (camadas e cores por variável) | \`svg/mcm-master-editavel.svg\` |

## Arquivos SVG
${lista}

## Situação
- Assinatura vertical, monograma, wordmark e ornamentos: **reconstrução fiel da referência**, pendente de aprovação da cliente
  (relatório: \`docs/01-auditoria-nova-identidade.md\` e \`assets/brand/audit/verificacao-svg.md\`).
- Assinatura horizontal, símbolo reduzido e ícones: **derivações propostas**.
- PDFs/EPS servem para orçamento e prova. **Não são artes-finais aprovadas**: medidas, substrato, cor e prova física dependem de cada peça.
- CMYK é indicativo (ver manual); Pantone só após prova com o fornecedor.
`);
console.log(`${saidas.length} SVGs gerados; caixa da assinatura ${r3(caixa.completo.width)}×${r3(caixa.completo.height)} px-ref.`);
void mix;
