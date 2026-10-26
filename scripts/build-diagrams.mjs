// Diagramas técnicos do manual, gerados a partir dos vetores do kit (nada redesenhado à mão):
// anatomia, camadas do relevo, grade construtiva, área de proteção e testes reais de redução.
import { execFileSync } from "node:child_process";
import { mkdir, readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";

const root = process.cwd();
const vector = join(root, "assets/brand/vector");
const out = join(root, "public/brand/diagramas");
const tests = join(root, "public/brand/testes");
await Promise.all([out, tests].map((p) => mkdir(p, { recursive: true })));

const read = async (/** @type {string} */ name) => readFile(join(vector, `${name}.svg`), "utf8");
const inner = (/** @type {string} */ svg) => svg.slice(svg.indexOf("<defs>"), svg.lastIndexOf("</svg>"));
const vbOf = (/** @type {string} */ svg) => (svg.match(/viewBox="([^"]+)"/)?.[1] ?? "").split(" ").map(Number);

// Métricas medidas: GFS Didot cap height 689/1000 × corpo 27,777 (unidades do master); linha de base do wordmark.
const X = 0.689 * 27.777;
const BASELINE = 261.72153 - 8.7381309;
const INK = "#7086a2";
const LABEL = `font-family="Lato, sans-serif" font-size="4.2" letter-spacing=".5" fill="#545b66"`;

const principal = await read("logo-principal");
const [lx, ly, lw, lh] = vbOf(principal);
const pad = lh * 0.02 / 1.04;            // generate-brand aplica 2% de folga ao redor da caixa medida
const box = { x: lx + pad, y: ly + pad, w: lw - 2 * pad, h: lh - 2 * pad };
const svg = (/** @type {number[]} */ vb, /** @type {string} */ body) => `<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="${vb.join(" ")}" width="${Math.round(vb[2] * 5)}" height="${Math.round(vb[3] * 5)}">${body}</svg>\n`;
const f = (/** @type {number} */ n) => Math.round(n * 100) / 100;
const br = (/** @type {number} */ n) => String(Math.round(n * 10) / 10).replace(".", ",");

// 1. Grade construtiva: módulo x sobre a assinatura.
{
  const m = 2 * X;
  const vb = [box.x - m, box.y - m, box.w + 2 * m, box.h + 2 * m];
  const lines = [];
  for (let gx = box.x; gx <= box.x + box.w + 0.01; gx += X) lines.push(`<line x1="${f(gx)}" y1="${f(box.y - X)}" x2="${f(gx)}" y2="${f(box.y + box.h + X)}"/>`);
  for (let gy = box.y + box.h; gy >= box.y - 0.01; gy -= X) lines.push(`<line x1="${f(box.x - X)}" y1="${f(gy)}" x2="${f(box.x + box.w + X)}" y2="${f(gy)}"/>`);
  const body = `<rect x="${vb[0]}" y="${vb[1]}" width="${vb[2]}" height="${vb[3]}" fill="#f7f5f0"/>
<g stroke="${INK}" stroke-width=".18" opacity=".45">${lines.join("")}</g>
${inner(principal)}
<g stroke="#a3352b" stroke-width=".35" fill="none"><line x1="${f(box.x)}" y1="${f(BASELINE)}" x2="${f(box.x + box.w)}" y2="${f(BASELINE)}"/><line x1="${f(box.x)}" y1="${f(BASELINE - X)}" x2="${f(box.x + box.w)}" y2="${f(BASELINE - X)}" stroke-dasharray="1.2 1"/></g>
<text x="${f(box.x + box.w + 1.5)}" y="${f(BASELINE - X / 2 + 1.4)}" ${LABEL}>x</text>
<text x="${f(box.x)}" y="${f(box.y - X - 3)}" ${LABEL}>x = altura das maiúsculas do wordmark · assinatura ≈ ${br(box.w / X)}x × ${br(box.h / X)}x</text>`;
  await writeFile(join(out, "grade.svg"), svg(vb, body));
}

// 2. Área de proteção: 1x recomendado, 0,5x mínimo.
{
  const m = 2.2 * X;
  const vb = [box.x - m, box.y - m, box.w + 2 * m, box.h + 2 * m];
  const body = `<rect x="${vb[0]}" y="${vb[1]}" width="${vb[2]}" height="${vb[3]}" fill="#f7f5f0"/>
<rect x="${f(box.x - X)}" y="${f(box.y - X)}" width="${f(box.w + 2 * X)}" height="${f(box.h + 2 * X)}" fill="#c3d4d8" fill-opacity=".35" stroke="${INK}" stroke-width=".35" stroke-dasharray="2 1.4"/>
<rect x="${f(box.x - X / 2)}" y="${f(box.y - X / 2)}" width="${f(box.w + X)}" height="${f(box.h + X)}" fill="none" stroke="#a3352b" stroke-width=".25" stroke-dasharray=".8 .8"/>
<rect x="${f(box.x)}" y="${f(box.y)}" width="${f(box.w)}" height="${f(box.h)}" fill="#f7f5f0"/>
${inner(principal)}
${[[box.x - X, box.y - X], [box.x + box.w, box.y - X], [box.x - X, box.y + box.h], [box.x + box.w, box.y + box.h]].map(([cx, cy]) => `<rect x="${f(cx)}" y="${f(cy)}" width="${f(X)}" height="${f(X)}" fill="${INK}" fill-opacity=".55"/><text x="${f(cx + X / 2)}" y="${f(cy + X / 2 + 1.5)}" text-anchor="middle" font-family="Lato, sans-serif" font-size="4.4" fill="#fff">x</text>`).join("")}
<text x="${f(box.x - X)}" y="${f(box.y - X - 3)}" ${LABEL}>Área recomendada: 1x em todos os lados · mínimo absoluto 0,5x (linha vermelha)</text>`;
  await writeFile(join(out, "protecao.svg"), svg(vb, body));
}

// 3. Anatomia do monograma (face) com chamadas.
{
  const face = await read("monograma-face");
  const [mx, my, mw, mh] = vbOf(face);
  const vb = [mx - 78, my - 8, mw + 170, mh + 16];
  const notes = /** @type {[number[], number[], string, string][]} */ ([
    [[mx + mw * 0.12, my + mh * 0.04], [mx - 66, my + 10], "Crescente", "Traço do C, de fino a grosso"],
    [[mx + mw * 0.83, my + mh * 0.2], [mx + mw + 8, my + 18], "M didone", "Hastes retas, serifas finas e planas"],
    [[mx + mw * 0.47, my + mh * 0.47], [mx + mw + 8, my + mh * 0.5], "Entrelaçamento", "O C atravessa o M"],
    [[mx + mw * 0.82, my + mh * 0.95], [mx - 66, my + mh * 0.82], "Cauda", "Conduz o olhar ao nome"]
  ]);
  const body = `<rect x="${vb[0]}" y="${vb[1]}" width="${vb[2]}" height="${vb[3]}" fill="#f7f5f0"/>${inner(face)}
${notes.map(([[ax, ay], [tx, ty], t, d]) => `<circle cx="${f(ax)}" cy="${f(ay)}" r="1.3" fill="#a3352b"/><line x1="${f(ax)}" y1="${f(ay)}" x2="${f(tx < ax ? mx - 4 : tx - 3)}" y2="${f(ty - 1.5)}" stroke="#a3352b" stroke-width=".3"/><text x="${f(tx)}" y="${f(ty - 3)}" font-family="'Bodoni Moda 28pt', serif" font-size="6.5" fill="#1d2027">${t}</text><text x="${f(tx)}" y="${f(ty + 3.5)}" ${LABEL}>${d}</text>`).join("")}`;
  await writeFile(join(out, "anatomia.svg"), svg(vb, body));
}

// 4. Camadas do relevo: as quatro camadas do master isoladas e somadas.
{
  const mono = await read("monograma-principal");
  const [mx, my, mw, mh] = vbOf(mono);
  const ids = ["path100", "path101", "path102", "path103"];
  const names = ["Sombra", "Meio-tom", "Brilho", "Face", "Resultado"];
  for (const [i, keep] of [...ids, "todas"].entries()) {
    const body = inner(mono).replace(/<path id="(path10[0-3])"/g, (m, id) => keep === "todas" || id === keep ? m : `<path id="${id}" display="none"`);
    await writeFile(join(out, `camada-${i + 1}.svg`), svg([mx, my, mw, mh], `<title>${names[i]}</title>${keep === "path102" ? `<rect x="${mx}" y="${my}" width="${mw}" height="${mh}" fill="#c9ccd2"/>` : ""}${body}`));
  }
}

// 5. Padrão oficial: face do monograma em grade alternada (half-drop), tom sobre tom.
{
  const face = await read("monograma-uma-cor-preto");
  const [mx, my, mw, mh] = vbOf(face);
  const cell = 100;
  const h = cell * 0.62;
  const w = h * mw / mh;
  // Só a face (sem defs de gradiente), definida uma vez e reutilizada.
  const d = face.match(/<path id="path103"[^>]*\sd="([^"]+)"/)?.[1];
  const g1 = face.match(/<g id="monograma" transform="([^"]+)"/)?.[1];
  if (!d || !g1) throw new Error("face do monograma não encontrada");
  const place = (/** @type {number} */ cx, /** @type {number} */ cy) => `<use href="#m" x="${f(cx - w / 2)}" y="${f(cy - h / 2)}" width="${f(w)}" height="${f(h)}"/>`;
  const tile = [place(0, 0), place(cell, 0), place(0, cell), place(cell, cell), place(cell / 2, cell / 2)].join("");
  await writeFile(join(root, "public/brand/padrao.svg"), `<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${cell} ${cell}" width="${cell}" height="${cell}"><defs><symbol id="m" viewBox="${mx} ${my} ${mw} ${mh}"><path transform="${g1}" fill="#7086a2" fill-rule="evenodd" d="${d}"/></symbol></defs><g opacity=".16">${tile}</g></svg>\n`);
}

// 6. Testes reais de redução: rasterizações na resolução final, para exibir 1:1.
const sizes = { "logo-principal": [56, 80, 120, 160], "assinatura-horizontal": [100, 140, 200], "monograma-face": [16, 24, 32, 48], "icone": [16, 32, 48] };
for (const [name, list] of Object.entries(sizes)) {
  for (const px of list) {
    const target = join(tests, `${name}-${px}.png`);
    const big = join(tests, `.tmp-${name}.png`);
    const isWide = name === "assinatura-horizontal";
    execFileSync("rsvg-convert", [isWide ? "-w" : "-h", String(px * 8), join(vector, `${name}.svg`), "-o", big]);
    execFileSync("magick", [big, "-filter", "Lanczos", "-resize", isWide ? `${px}x` : `x${px}`, "-strip", target]);
  }
}
execFileSync("sh", ["-c", `rm -f ${tests}/.tmp-*.png`]);

// SVG usado em <img> não acessa webfonts da página: os diagramas com texto viram WebP (fontes do sistema, OFL).
for (const name of ["grade", "protecao", "anatomia"]) {
  const png = join(out, `${name}.png`);
  execFileSync("rsvg-convert", ["-w", "2000", "-b", "#f7f5f0", join(out, `${name}.svg`), "-o", png]);
  execFileSync("magick", [png, "-quality", "88", join(out, `${name}.webp`)]);
  execFileSync("rm", [png]);
}
console.log("Diagramas e testes de redução gerados.");
