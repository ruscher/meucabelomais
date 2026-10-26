// Gera o kit de identidade a partir de assets/brand/vector/logo-curvas.svg
// (derivado do master por scripts/outline-wordmark.mjs). O master nunca é escrito.
import { execFileSync } from "node:child_process";
import { cp, mkdir, readFile, rm, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { chromium } from "@playwright/test";

const root = process.cwd();
const curves = await readFile(join(root, "assets/brand/vector/logo-curvas.svg"), "utf8");
const master = await readFile(join(root, "assets/brand/source/logo-meu-cabelo-mais.svg"), "utf8");
const vector = join(root, "assets/brand/vector");
const raster = join(root, "assets/brand/raster");
const icons = join(root, "assets/brand/icons");
const publicBrand = join(root, "public/brand");
const deliver = join(root, "deliverables/identidade-vetorial");
for (const generated of [deliver, raster, icons]) await rm(generated, { recursive: true, force: true });
await Promise.all([vector, raster, icons, publicBrand, join(deliver, "svg"), join(deliver, "pdf"), join(deliver, "eps"), join(deliver, "png")].map((path) => mkdir(path, { recursive: true })));

const pathData = (/** @type {string} */ id) => {
  const match = curves.match(new RegExp(`<path[^>]*?id="${id}"[^>]*?\\sd="([^"]+)"`));
  if (!match) throw new Error(`path ${id} não encontrado`);
  return match[1];
};
const gradients = curves.slice(curves.indexOf("<defs"), curves.indexOf("</defs>"))
  .replace(/\s+inkscape:collect="always"/g, "")
  .replace(/<defs[^>]*>/, "");

// Geometria original, na ordem de pintura do master.
const MONOGRAM_LAYERS = [["path100", "url(#linearGradient105)"], ["path101", "url(#linearGradient104)"], ["path102", "#ffffff"], ["path103", "url(#linearGradient103)"]];
const MONOGRAM_FACE = "path103";
const G1 = "translate(-2.8617044)";
const G2 = "translate(0,-8.7381309)";
const G107 = "matrix(0.18435628,0,0,0.18435628,-242.24197,-3.630518)";

// Tons claros para fundo escuro, derivados de cores do próprio master (#E9E9E8, #CCCCCC, #9AB5CC).
const darkDefs = `<linearGradient id="mcmClaroA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4f2ed"/><stop offset=".5" stop-color="#e9e9e8"/><stop offset="1" stop-color="#cfd3d6"/></linearGradient><linearGradient id="mcmClaroB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#cccccc"/><stop offset=".5" stop-color="#b9bcc8"/><stop offset="1" stop-color="#9ab5cc"/></linearGradient>`;

/**
 * @param {{ monogram?: "original"|"face"|false, wordmark?: boolean, mono?: string, word?: "original"|"claro", star?: string }} options
 */
const artwork = ({ monogram = "original", wordmark = true, mono, word = "original", star }) => {
  const parts = [];
  if (monogram) {
    const layers = monogram === "face" ? [[MONOGRAM_FACE, mono ?? "url(#linearGradient103)"]] : MONOGRAM_LAYERS.map(([id, fill]) => [id, mono ?? fill]);
    parts.push(`<g id="monograma" transform="${G1}">${layers.map(([id, fill]) => `<path id="${id}" fill="${fill}" fill-rule="evenodd" d="${pathData(id)}"/>`).join("")}</g>`);
  }
  if (wordmark) {
    const fills = mono ? { meu: mono, mais: mono, cabelo: mono, star: mono } : word === "claro"
      ? { meu: "url(#mcmClaroA)", mais: "url(#mcmClaroA)", cabelo: "url(#mcmClaroB)", star: star ?? "#c3d4d8" }
      : { meu: "url(#linearGradient108)", mais: "url(#linearGradient107)", cabelo: "url(#linearGradient110)", star: star ?? "#374553" };
    parts.push(`<g id="assinatura" transform="${G2}"><path id="meu" fill="${fills.meu}" d="${pathData("text106-curvas")}"/><g transform="${G107}"><path id="mais" fill="${fills.mais}" d="${pathData("text107-curvas")}"/><path id="estrela" fill="${fills.star}" fill-rule="evenodd" d="${pathData("path107")}"/></g><path id="cabelo" fill="${fills.cabelo}" d="${pathData("text109-curvas")}"/></g>`);
  }
  return parts.join("");
};

// Mede as caixas reais no Chromium para recortar sem folga arbitrária.
const browser = await chromium.launch();
const page = await browser.newPage();
const measure = async (/** @type {string} */ body) => {
  await page.setContent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 297" width="2100" height="2970"><defs>${gradients}</defs><g id="m">${body}</g></svg>`);
  return page.evaluate(() => {
    const box = /** @type {SVGGraphicsElement} */ (/** @type {unknown} */ (document.getElementById("m"))).getBBox();
    return { x: box.x, y: box.y, width: box.width, height: box.height };
  });
};
const fullBox = await measure(artwork({}));
const monoBox = await measure(artwork({ wordmark: false }));
const wordBox = await measure(artwork({ monogram: false }));
const faceBox = await measure(artwork({ monogram: "face", wordmark: false }));

const round = (/** @type {number} */ v) => Math.round(v * 1000) / 1000;
/** @param {{x:number,y:number,width:number,height:number}} box @param {number} pad */
const viewBox = (box, pad) => [box.x - pad, box.y - pad, box.width + pad * 2, box.height + pad * 2].map(round);
/** @param {string} title @param {number[]} vb @param {string} body @param {string} [background] */
const svgDocument = (title, vb, body, background) => `<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="${vb.join(" ")}" width="${Math.round(vb[2] * 4)}" height="${Math.round(vb[3] * 4)}" role="img" aria-labelledby="titulo">
<title id="titulo">${title}</title>
<!-- Meu Cabelo Mais · derivado do master (SHA-256 329ddae7…11fb) · wordmark em curvas GFS Didot (OFL). -->
<defs>${gradients}${darkDefs}</defs>${background ? `<rect x="${vb[0]}" y="${vb[1]}" width="${vb[2]}" height="${vb[3]}" fill="${background}"/>` : ""}
${body}
</svg>
`;

// Assinatura horizontal (variante proposta): monograma à esquerda, wordmark centrado oticamente.
const horizontal = (/** @type {Parameters<typeof artwork>[0]} */ options) => {
  const monoHeight = wordBox.height * 2.9;
  const s = monoHeight / monoBox.height;
  const gap = wordBox.height * 0.6;
  const tx = -monoBox.x * s;
  const ty = -monoBox.y * s;
  const wx = monoBox.width * s + gap - wordBox.x;
  const wy = monoHeight * 0.53 - wordBox.height / 2 - wordBox.y;
  const body = `<g transform="translate(${round(tx)} ${round(ty)}) scale(${round(s)})">${artwork({ ...options, wordmark: false })}</g><g transform="translate(${round(wx)} ${round(wy)})">${artwork({ ...options, monogram: false })}</g>`;
  return { body, box: { x: 0, y: 0, width: monoBox.width * s + gap + wordBox.width, height: monoHeight } };
};
const h = horizontal({});
const hDark = horizontal({ word: "claro" });
const hMono = (/** @type {string} */ color) => horizontal({ monogram: "face", mono: color });

const CHARCOAL = "#1d2027";
const PEARL = "#eeeae2";
const pad = fullBox.height * 0.02;
const monoPad = monoBox.height * 0.02;
const hPad = h.box.height * 0.1;
const variants = [
  ["logo-principal", "Assinatura principal — cores originais, fundo claro", viewBox(fullBox, pad), artwork({})],
  ["logo-fundo-escuro", "Assinatura para fundo escuro — wordmark em tons claros do master", viewBox(fullBox, pad), artwork({ word: "claro" })],
  ["logo-monocromatico-carvao", "Assinatura monocromática carvão", viewBox(fullBox, pad), artwork({ monogram: "face", mono: CHARCOAL })],
  ["logo-monocromatico-perola", "Assinatura monocromática pérola", viewBox(fullBox, pad), artwork({ monogram: "face", mono: PEARL })],
  ["logo-uma-cor-preto", "Assinatura uma cor preta — gravação, clichê, recorte", viewBox(fullBox, pad), artwork({ monogram: "face", mono: "#000000" })],
  ["logo-uma-cor-branco", "Assinatura uma cor branca — vazado, vinil, serigrafia", viewBox(fullBox, pad), artwork({ monogram: "face", mono: "#ffffff" })],
  ["assinatura-horizontal", "Assinatura horizontal — variante proposta", viewBox(h.box, hPad), h.body],
  ["assinatura-horizontal-fundo-escuro", "Assinatura horizontal para fundo escuro — variante proposta", viewBox(hDark.box, hPad), hDark.body],
  ["assinatura-horizontal-carvao", "Assinatura horizontal monocromática — variante proposta", viewBox(h.box, hPad), hMono(CHARCOAL).body],
  ["assinatura-horizontal-perola", "Assinatura horizontal pérola — variante proposta", viewBox(h.box, hPad), hMono(PEARL).body],
  ["wordmark", "Wordmark Meu Cabelo Mais — cores originais", viewBox(wordBox, wordBox.height * 0.08), artwork({ monogram: false })],
  ["wordmark-fundo-escuro", "Wordmark para fundo escuro", viewBox(wordBox, wordBox.height * 0.08), artwork({ monogram: false, word: "claro" })],
  ["monograma-principal", "Monograma — cores originais", viewBox(monoBox, monoPad), artwork({ wordmark: false })],
  ["monograma-face", "Monograma simplificado — face sem relevo, para tamanhos pequenos", viewBox(faceBox, monoPad), artwork({ monogram: "face", wordmark: false })],
  ["monograma-carvao", "Monograma monocromático carvão", viewBox(faceBox, monoPad), artwork({ monogram: "face", wordmark: false, mono: CHARCOAL })],
  ["monograma-perola", "Monograma monocromático pérola", viewBox(faceBox, monoPad), artwork({ monogram: "face", wordmark: false, mono: PEARL })],
  ["monograma-uma-cor-preto", "Monograma uma cor preta — gravação, bordado, clichê", viewBox(faceBox, monoPad), artwork({ monogram: "face", wordmark: false, mono: "#000000" })],
  ["monograma-uma-cor-branco", "Monograma uma cor branca", viewBox(faceBox, monoPad), artwork({ monogram: "face", wordmark: false, mono: "#ffffff" })]
];

// Ícone: face do monograma em pérola sobre carvão, quadrado com margem ótica.
const iconSide = Math.max(faceBox.width, faceBox.height) * 1.34;
const iconBox = { x: faceBox.x + faceBox.width / 2 - iconSide / 2, y: faceBox.y + faceBox.height / 2 - iconSide / 2, width: iconSide, height: iconSide };
const iconVb = viewBox(iconBox, 0);
const iconSvg = svgDocument("Meu Cabelo Mais — ícone", iconVb, `<rect x="${iconVb[0]}" y="${iconVb[1]}" width="${iconVb[2]}" height="${iconVb[3]}" fill="${CHARCOAL}"/>${artwork({ monogram: "face", wordmark: false, mono: PEARL })}`);

// Mantém a versão editável (texto vivo) ao lado das curvas, com viewBox normalizado.
const editable = master
  .replace('width="210mm"', `width="${Math.round((fullBox.width + pad * 2) * 4)}"`)
  .replace('height="297mm"', `height="${Math.round((fullBox.height + pad * 2) * 4)}"`)
  .replace('viewBox="0 0 210 297"', `viewBox="${viewBox(fullBox, pad).join(" ")}"`);

for (const legacy of ["logo-fundo-claro", "logo-monocromatico-claro", "logo-monocromatico-escuro", "logo-uma-cor", "monograma-claro", "monograma-escuro"]) {
  await rm(join(vector, `${legacy}.svg`), { force: true });
}
for (const [name, title, vb, body] of variants) {
  const svg = svgDocument(String(title), /** @type {number[]} */ (vb), String(body));
  await writeFile(join(vector, `${name}.svg`), svg);
  await cp(join(vector, `${name}.svg`), join(deliver, "svg", `${name}.svg`));
}
await writeFile(join(vector, "icone.svg"), iconSvg);
await writeFile(join(vector, "logo-editavel-texto.svg"), editable);
await cp(join(vector, "icone.svg"), join(deliver, "svg", "icone.svg"));
await cp(join(vector, "logo-editavel-texto.svg"), join(deliver, "svg", "logo-editavel-texto-requer-gfs-didot.svg"));

// Vetores para fornecedores: PDF e EPS das versões de uma cor e principal.
for (const name of ["logo-principal", "logo-uma-cor-preto", "monograma-uma-cor-preto", "assinatura-horizontal-carvao", "logo-monocromatico-carvao"]) {
  execFileSync("rsvg-convert", ["-f", "pdf", join(vector, `${name}.svg`), "-o", join(deliver, "pdf", `${name}.pdf`)]);
  execFileSync("rsvg-convert", ["-f", "eps", join(vector, `${name}.svg`), "-o", join(deliver, "eps", `${name}.eps`)]);
}

const render = (/** @type {string} */ input, /** @type {string} */ output, /** @type {number} */ width) => execFileSync("rsvg-convert", ["-w", String(width), input, "-o", output]);
for (const [name, widths] of /** @type {[string, number[]][]} */ ([["logo-principal", [320, 640, 1200, 2400]], ["logo-fundo-escuro", [640, 1200, 2400]], ["assinatura-horizontal", [800, 1600, 3200]], ["assinatura-horizontal-fundo-escuro", [1600, 3200]], ["monograma-principal", [128, 256, 512, 1024, 2048]], ["monograma-perola", [1024]], ["monograma-carvao", [1024]], ["logo-uma-cor-preto", [2400]], ["logo-uma-cor-branco", [2400]], ["monograma-uma-cor-preto", [2048]], ["monograma-uma-cor-branco", [2048]]])) {
  for (const width of widths) {
    const output = join(raster, `${name}-${width}.png`);
    render(join(vector, `${name}.svg`), output, width);
    execFileSync("magick", [output, "-quality", "88", join(raster, `${name}-${width}.webp`)]);
    if (width === Math.max(...widths)) await cp(output, join(deliver, "png", `${name}-${width}.png`));
  }
}

// Ícones e favicons.
render(join(vector, "icone.svg"), join(icons, "icone-1024.png"), 1024);
for (const size of [16, 32, 48, 180, 192, 512]) {
  execFileSync("magick", [join(icons, "icone-1024.png"), "-filter", "Lanczos", "-resize", `${size}x${size}`, "-strip", join(icons, `icone-${size}.png`)]);
}
execFileSync("magick", [join(icons, "icone-48.png"), join(icons, "icone-32.png"), join(icons, "icone-16.png"), join(icons, "favicon.ico")]);
await cp(join(icons, "icone-512.png"), join(deliver, "png", "icone-512.png"));

for (const stale of ["logo.svg", "logo-claro.svg", "monograma.svg", "favicon-16.png", "favicon-32.png", "favicon-48.png"]) await rm(join(publicBrand, stale), { force: true });
for (const name of ["logo-principal", "logo-fundo-escuro", "logo-monocromatico-carvao", "logo-monocromatico-perola", "logo-uma-cor-preto", "assinatura-horizontal", "assinatura-horizontal-fundo-escuro", "monograma-principal", "monograma-face", "monograma-perola", "monograma-carvao", "wordmark", "wordmark-fundo-escuro", "icone"]) {
  await cp(join(vector, `${name}.svg`), join(publicBrand, `${name}.svg`));
}
await cp(join(icons, "icone-180.png"), join(publicBrand, "apple-touch-icon.png"));
await cp(join(icons, "icone-192.png"), join(publicBrand, "icone-192.png"));
await cp(join(icons, "icone-512.png"), join(publicBrand, "icone-512.png"));
await cp(join(icons, "favicon.ico"), join(publicBrand, "favicon.ico"));
// Estrela poligonal (amostrada no Chromium) apenas para importação 3D: o importador SVG do Blender
// interpreta mal os segmentos de comprimento zero do path original e a preenche vazada.
await page.setContent(`<svg xmlns="http://www.w3.org/2000/svg"><path id="e" d="${pathData("path107")}"/></svg>`);
const starPolygon = await page.evaluate(() => {
  const path = /** @type {SVGPathElement} */ (/** @type {unknown} */ (document.getElementById("e")));
  const total = path.getTotalLength();
  const points = [];
  for (let i = 0; i < 160; i++) {
    const p = path.getPointAtLength((total * i) / 160);
    points.push(`${p.x.toFixed(3)},${p.y.toFixed(3)}`);
  }
  return `M${points.join("L")}Z`;
});
await writeFile(join(vector, "estrela-poligono-3d.json"), JSON.stringify({ path107: starPolygon }));
await browser.close();

const index = `# Kit de identidade — Meu Cabelo Mais

Todos os arquivos derivam do master preservado (\`assets/brand/source/logo-meu-cabelo-mais.svg\`, SHA-256 \`329ddae7…11fb\`).
O wordmark foi convertido em curvas a partir do GFS Didot (SIL OFL), com posições medidas no Chromium e diferença
residual apenas de antialiasing em relação ao master (ver \`docs/04-especificacoes-de-producao.md\`).

## svg/
${variants.map(([name, title]) => `- \`${name}.svg\` — ${title}`).join("\n")}
- \`icone.svg\` — ícone de aplicativo/favicon (monograma pérola sobre carvão)
- \`logo-editavel-texto-requer-gfs-didot.svg\` — versão com texto vivo, apenas para edição; requer a fonte instalada

## pdf/ e eps/
Vetores para orçamento com fornecedores (gravação, clichê, recorte, bordado). **Não são artes-finais aprovadas**:
medidas, substrato, cor e prova física ainda precisam ser definidos por peça.

## png/
Rasterizações em alta resolução com fundo transparente e o ícone 512 px.

## Situação
- Assinatura principal, monograma e versões de cor: **derivados fiéis do master**.
- Assinaturas horizontais e wordmark isolado: **variantes propostas**, pendentes de aprovação.
- Versões de uma cor usam apenas a face do monograma (sem as camadas de relevo), para não engrossar a silhueta.
`;
await writeFile(join(deliver, "LEIA-ME.md"), index);
console.log(`${variants.length} variantes + ícone gerados; caixas medidas: assinatura ${round(fullBox.width)}×${round(fullBox.height)}`);
