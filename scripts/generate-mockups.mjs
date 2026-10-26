// Gera os mockups a partir de src/data/mockups.json (fonte única para site, PDFs, inventário e testes).
//   node scripts/generate-mockups.mjs              → só deriva (JPEG de entrega, WebP web, inventário)
//   node scripts/generate-mockups.mjs --render     → também renderiza no Blender / Playwright
//   node scripts/generate-mockups.mjs --render --only 01-fachada-diurna,25-letreiro-aco-escovado
// Renders brutos ficam em assets/renders/<slug>.png (não versionados; reproduzíveis).
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { access, mkdir, readdir, readFile, rm, writeFile } from "node:fs/promises";
import { join } from "node:path";

const root = process.cwd();
const manifest = JSON.parse(await readFile(join(root, "src/data/mockups.json"), "utf8"));
const renders = join(root, "assets/renders");
const cache = join(renders, ".cache");
const finalDir = join(root, "deliverables/mockups");
const webDir = join(root, "public/mockups");
await Promise.all([renders, cache, finalDir, webDir].map((p) => mkdir(p, { recursive: true })));

const argv = process.argv.slice(2);
const doRender = argv.includes("--render");
const onlyArg = argv.find((a) => a.startsWith("--only"));
const only = onlyArg ? (onlyArg.includes("=") ? onlyArg.split("=")[1] : argv[argv.indexOf(onlyArg) + 1]).split(",") : null;
const exists = async (/** @type {string} */ p) => access(p).then(() => true, () => false);
const magick = (/** @type {string[]} */ ...args) => execFileSync("magick", args, { stdio: ["ignore", "pipe", "inherit"] }).toString().trim();
const blender = (/** @type {string} */ scene, /** @type {string} */ out, /** @type {string[]} */ args) =>
  execFileSync("blender", ["-b", "--factory-startup", "-P", join(root, "scripts/blender/scenes", `${scene}.py`), "--", out, ...args], { env: { ...process.env, MCM_ROOT: root }, stdio: ["ignore", "ignore", "inherit"] });

/** @typedef {{ slug: string, titulo: string, categoria: string, formato: string, origem: string, fonte: any, legenda: string, producao: string, alt: string }} Item */
/** @param {Item} item */
async function produce(item) {
  const out = join(renders, `${item.slug}.png`);
  const { fonte } = item;
  if (fonte.tipo === "blender") {
    blender(fonte.cena, out, fonte.args);
  } else if (fonte.tipo === "composicao") {
    // Base de IA ampliada para 2400 px + letras 3D com sombra real (shadow catcher) na região medida.
    const letters = join(cache, `${item.slug}-letras.png`);
    blender(fonte.cena, letters, fonte.args);
    const base = join(cache, `${item.slug}-base.png`);
    magick(join(root, "assets/photography/generated", fonte.base), "-filter", "Lanczos", "-resize", "2400x1351!", base);
    const [x, y, w, h] = fonte.regiao;
    const sized = join(cache, `${item.slug}-letras-${w}.png`);
    magick(letters, "-filter", "Lanczos", "-resize", `${w}x${h}!`, sized);
    // Leve grão comum às duas camadas para unificar a textura da foto e do render.
    magick(base, sized, "-geometry", `+${x}+${y}`, "-composite", "-crop", "2400x1350+0+0", "+repage", "-attenuate", "0.25", "+noise", "Gaussian", out);
  } else if (fonte.tipo === "html") {
    execFileSync("node", [join(root, "scripts/render-pieces.mjs"), fonte.pagina, out], { stdio: "inherit" });
  }
}

/** @param {Item} item */
async function derive(item) {
  const raw = join(renders, `${item.slug}.png`);
  const jpg = join(finalDir, `${item.slug}.jpg`);
  if (!(await exists(raw))) {
    if (await exists(jpg)) return "mantido";
    console.warn(`Aviso: render ausente (${item.slug}). Rode com --render; o teste de entregáveis acusará a falta.`);
    return "pendente";
  }
  const [w, h] = magick(raw, "-format", "%w %h", "info:").split(" ").map(Number);
  // Rótulo discreto na peça de entrega: a cena é simulação, não instalação existente.
  const size = Math.round(Math.max(w, h) * 0.0105);
  const pad = Math.round(size * 2.2);
  const lum = Number(magick(raw, "-gravity", "SouthEast", "-crop", `${size * 26}x${size * 4}+0+0`, "+repage", "-colorspace", "Gray", "-format", "%[fx:mean]", "info:"));
  const ink = lum > 0.55 ? "rgba(29,32,39,0.72)" : "rgba(238,234,226,0.78)";
  magick(raw, "-gravity", "SouthEast", "-font", "Lato-Regular", "-pointsize", String(size), "-kerning", String(size * 0.12), "-fill", ink,
    "-annotate", `+${pad}+${pad}`, "SIMULAÇÃO CONCEITUAL · MEU CABELO MAIS", "-sampling-factor", "4:4:4", "-quality", "92", "-strip", jpg);
  for (const width of [800, 1600]) {
    magick(raw, "-filter", "Lanczos", "-resize", `${width}x${width}>`, "-quality", width === 800 ? "80" : "84", "-define", "webp:method=6", "-strip", join(webDir, `${item.slug}-${width}.webp`));
  }
  return `${w}×${h}`;
}

const items = /** @type {Item[]} */ (manifest.itens).filter((i) => !only || only.includes(i.slug));
for (const item of items) {
  if (doRender) {
    process.stdout.write(`render ${item.slug}… `);
    await produce(item);
  }
  console.log(`${item.slug}: ${await derive(item)}`);
}

// Extras fora do catálogo (ex.: hero do showroom) → public/images.
for (const extra of manifest.extras ?? []) {
  if (only && !only.includes(extra.slug)) continue;
  const raw = join(renders, `${extra.slug}.png`);
  if (doRender) blender(extra.fonte.cena, raw, extra.fonte.args);
  if (!(await exists(raw))) continue;
  await mkdir(join(root, "public/images"), { recursive: true });
  for (const width of extra.larguras) magick(raw, "-filter", "Lanczos", "-resize", `${width}x`, "-quality", "84", "-define", "webp:method=6", "-strip", join(root, "public/images", `${extra.slug}-${width}.webp`));
  console.log(`${extra.slug}: extra`);
}

// Retrato editorial (base gerada por IA) em WebP responsivo para o site.
await mkdir(join(root, "public/images"), { recursive: true });
for (const width of [800, 1200]) {
  magick(join(root, "assets/photography/generated/editorial-cachos.png"), "-resize", `${width}x`, "-quality", "82", "-strip", join(root, "public/images", `editorial-cachos-${width}.webp`));
}

// Remove derivados que não pertencem mais ao manifesto (inclui PNGs e WebPs do formato antigo).
const slugs = new Set(manifest.itens.map((/** @type {Item} */ i) => i.slug));
for (const file of await readdir(finalDir)) {
  const match = file.match(/^(.+)\.jpg$/);
  if (file.endsWith(".png") || (match && !slugs.has(match[1]))) await rm(join(finalDir, file));
}
for (const file of await readdir(webDir)) {
  const match = file.match(/^(.+)-(800|1600)\.webp$/);
  if (!match || !slugs.has(match[1])) await rm(join(webDir, file));
}

// Inventário de entrega: origem, licença, situação e integridade de cada arquivo.
const inventory = [];
for (const item of manifest.itens) {
  const file = join(finalDir, `${item.slug}.jpg`);
  if (!(await exists(file))) continue;
  const [w, h] = magick(file, "-format", "%w %h", "info:").split(" ").map(Number);
  inventory.push({
    arquivo: `${item.slug}.jpg`, titulo: item.titulo, categoria: manifest.categorias[item.categoria], largura: w, altura: h,
    origem: manifest.origens[item.origem], situacao: "Conceito — simulação de aplicação, não arte-final de produção",
    producao: item.producao, sha256: createHash("sha256").update(await readFile(file)).digest("hex")
  });
}
await writeFile(join(finalDir, "inventario.json"), `${JSON.stringify({ gerado: "scripts/generate-mockups.mjs", total: inventory.length, itens: inventory }, null, 2)}\n`);
console.log(`${inventory.length} mockups no inventário.`);

// Dimensões reais das versões web: o build do site lê este arquivo e não depende de ImageMagick.
/** @type {Record<string, [number, number]>} */
const dimensions = {};
for (const item of manifest.itens) {
  const file = join(webDir, `${item.slug}-1600.webp`);
  if (await exists(file)) dimensions[item.slug] = /** @type {[number, number]} */ (magick(file, "-format", "%w %h", "info:").split(" ").map(Number));
}
await writeFile(join(root, "src/data/dimensoes.json"), `${JSON.stringify(dimensions, null, 2)}\n`);

// Pacote do kit de identidade para download (sem ferramentas de desenvolvimento).
const kitZip = join(root, "deliverables/kit-identidade-meu-cabelo-mais.zip");
await rm(kitZip, { force: true });
execFileSync("zip", ["-qr", "-X", kitZip, "identidade-vetorial", "kit-digital"], { cwd: join(root, "deliverables") });
