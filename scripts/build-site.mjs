// Gera o site estático em dist/: páginas pré-renderizadas, versões de impressão (fonte dos PDFs) e downloads.
import { execFileSync } from "node:child_process";
import { cp, mkdir, readFile, readdir, rm, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { aplicacoes, apresentacao, decisoes, landing, landingConceito, manual } from "../src/pages.mjs";
import { manualPages } from "../src/content/manual.mjs";
import { slides } from "../src/content/deck.mjs";
import { PROJETO, STATUS } from "../src/content/marca.mjs";
import { temaCss } from "../src/content/paleta.mjs";

const root = process.cwd();
const dist = join(root, "dist");
await rm(dist, { recursive: true, force: true });
await mkdir(dist, { recursive: true });

/** @type {Map<string, string>} */
const dimCache = new Map();
/** Dimensões intrínsecas de um arquivo local (SVG: width/height da raiz; raster: identify). */
const dimensoes = async (/** @type {string} */ src) => {
  if (dimCache.has(src)) return dimCache.get(src) ?? "";
  let attrs = "";
  try {
    const file = join(root, "public", src);
    if (src.endsWith(".svg")) {
      const tag = (await readFile(file, "utf8")).match(/<svg[^>]*>/)?.[0] ?? "";
      const [w, h] = [tag.match(/\swidth="([\d.]+)"/)?.[1], tag.match(/\sheight="([\d.]+)"/)?.[1]];
      if (w && h) attrs = `width="${Math.round(Number(w))}" height="${Math.round(Number(h))}"`;
    } else if (/\.(webp|png|jpe?g)$/.test(src)) {
      const [w, h] = execFileSync("magick", ["identify", "-format", "%w %h", `${file}[0]`]).toString().split(" ");
      attrs = `width="${w}" height="${h}"`;
    }
  } catch { /* arquivo gerado depois ou externo: fica sem atributos */ }
  dimCache.set(src, attrs);
  return attrs;
};
/** Acrescenta width/height às imagens locais que não os têm (sem salto de layout ao carregar sob demanda). */
const dimensionar = async (/** @type {string} */ html) => {
  const tags = [...new Set(html.match(/<img\b[^>]*>/g) ?? [])].filter((t) => !/\swidth=/.test(t) && /\ssrc="\/[^"]+"/.test(t));
  for (const tag of tags) {
    const attrs = await dimensoes(/** @type {string} */ (tag.match(/\ssrc="\/([^"?#]+)"/)?.[1]));
    if (attrs) html = html.split(tag).join(tag.replace(/^<img\b/, `<img ${attrs}`));
  }
  return html;
};

const write = async (/** @type {string} */ path, /** @type {string} */ content) => {
  await mkdir(dirname(join(dist, path)), { recursive: true });
  await writeFile(join(dist, path), path.endsWith(".html") ? await dimensionar(content) : content);
};
const copyIfPresent = async (/** @type {string} */ from, /** @type {string} */ to) => {
  try { await mkdir(dirname(to), { recursive: true }); await cp(from, to, { recursive: true }); }
  catch (error) { if (/** @type {NodeJS.ErrnoException} */ (error).code !== "ENOENT") throw error; }
};

// Estáticos.
await cp(join(root, "public"), dist, { recursive: true });
for (const file of ["styles.css", "deck.css", "print.css", "site.js"]) await cp(join(root, "src", file), join(dist, file));

// Tokens de cor gerados da paleta oficial (única fonte de HEX do site).
await write("tokens.css", temaCss());
await write("images/slide-placeholder.svg", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 90"><rect width="160" height="90" fill="#EAD9C6"/></svg>');

// Dimensões reais dos mockups (evitam salto de layout e alimentam srcset).
const manifest = JSON.parse(await readFile(join(root, "src/data/mockups.json"), "utf8"));
const webps = (await readdir(join(root, "public/mockups"))).filter((f) => f.endsWith("-1600.webp"));
/** @type {Record<string, [number, number]>} */
const sizes = {};
if (webps.length) {
  const out = execFileSync("magick", ["identify", "-format", "%f %w %h\n", ...webps.map((f) => join(root, "public/mockups", f))]).toString();
  for (const line of out.trim().split("\n")) {
    const [file, w, h] = line.split(" ");
    sizes[file.replace("-1600.webp", "")] = [Number(w), Number(h)];
  }
}
const images = new Set(await readdir(join(dist, "images")).catch(() => []));
const ctx = { manifest, sizes, images };
const missing = manifest.itens.filter((/** @type {{slug:string}} */ i) => !sizes[i.slug]).map((/** @type {{slug:string}} */ i) => i.slug);
if (missing.length) console.warn(`Aviso: ${missing.length} mockups ainda sem imagem web: ${missing.join(", ")}`);

// Páginas.
await write("index.html", landing(ctx));
await write("aplicacoes/index.html", aplicacoes(ctx));
await write("manual/index.html", manual(ctx));
await write("apresentacao/index.html", apresentacao(ctx));
await write("decisoes/index.html", decisoes(ctx));
await write("landing-conceito/index.html", landingConceito(ctx));
await write("404.html", (await readFile(join(dist, "index.html"), "utf8")).replace(/<main id="conteudo">[\s\S]*<\/main>/, '<main id="conteudo"><section class="page-intro inner"><p class="breadcrumbs">Erro 404</p><h1>Página não encontrada.</h1><div class="actions"><a class="button fill" href="/">Voltar ao início</a></div></section></main>').replace(/<title>[^<]*<\/title>/, "<title>Página não encontrada — Meu Cabelo Mais</title>"));

// Versões de impressão (Playwright → PDF). Mesmo conteúdo da web.
const printCtx = { ...ctx, print: true };
const printHead = (/** @type {string} */ title, /** @type {string} */ css, universo = "claro") => `<!doctype html><html lang="pt-BR" data-universo="${universo}"><head><meta charset="utf-8"><title>${title}</title><link rel="stylesheet" href="/tokens.css"><link rel="stylesheet" href="/styles.css">${css}<link rel="stylesheet" href="/print.css"></head>`;
const pages = manualPages(printCtx);
await write("manual/impressao/index.html", `${printHead("Manual de marca — Meu Cabelo Mais", "")}<body class="print-manual">${pages.map((p, i) => `
<section class="sheet ${p.tema === "capa" ? "capa" : p.tema ? `tema-${p.tema}` : ""}" id="${p.id}">
  ${p.tema === "capa" ? "" : `<header class="sheet-head"><span>Meu Cabelo Mais · Manual de marca ${PROJETO.versao}</span><span>${p.titulo}</span></header>
  <div class="sheet-title"><span class="no">${p.no}</span><h2>${p.titulo}</h2>${p.status ? `<span class="status ${p.status}">${STATUS[p.status]?.rotulo ?? p.status}</span>` : ""}</div>`}
  <div class="sheet-body">${p.id === "ficha" ? `${p.html}<div class="sheet-toc"><p class="eyebrow">Sumário</p><ol>${pages.filter((x) => !x.soImpressao).map((x) => `<li><span>${x.no}</span>${x.titulo}</li>`).join("")}</ol></div>` : p.html}</div>
  ${p.tema === "capa" ? "" : `<footer class="sheet-foot"><span>${PROJETO.data}</span><span>${String(i + 1).padStart(2, "0")} / ${pages.length}</span></footer>`}
</section>`).join("")}</body></html>`);
const deck = slides(printCtx);
await write("apresentacao/impressao/index.html", `${printHead("Apresentação — Meu Cabelo Mais", '<link rel="stylesheet" href="/deck.css">')}<body class="print-deck">${deck.map((s) => `<section class="slide ${s.cls ?? ""}">${s.html}</section>`).join("")}</body></html>`);

// Downloads: PDFs e kits compactados por universo (sem ferramentas de desenvolvimento).
await mkdir(join(dist, "downloads"), { recursive: true });
for (const [from, to] of [["brand-book/manual-meu-cabelo-mais.pdf", "manual-meu-cabelo-mais.pdf"], ["apresentacao-cliente/apresentacao-meu-cabelo-mais.pdf", "apresentacao-meu-cabelo-mais.pdf"]]) {
  await copyIfPresent(join(root, "deliverables", from), join(dist, "downloads", to));
}
const kitDir = join(root, "deliverables/identidade-vetorial");
const zip = (/** @type {string} */ nome, /** @type {string} */ cwd, /** @type {string[]} */ arquivos) => {
  if (arquivos.length) execFileSync("python3", ["-I", join(root, "scripts/lib/zip.py"), join(dist, "downloads", nome), cwd, ...arquivos]);
};
const todos = (await readdir(kitDir, { recursive: true })).map(String).filter((f) => /\.(svg|pdf|eps|png|md)$/.test(f));
zip("kit-institucional-meu-cabelo-mais.zip", kitDir, todos);
for (const [u, nome] of [["feminino-claro", "kit-feminino-claro-meu-cabelo-mais.zip"], ["masculino-azul", "kit-masculino-azul-meu-cabelo-mais.zip"]]) {
  zip(nome, kitDir, todos.filter((f) => f.includes(u) || f.includes("uma-cor") || f.endsWith("LEIA-ME.md")));
}
const deckDir = join(root, "deliverables/apresentacao-cliente");
zip("apresentacao-cliente-meu-cabelo-mais.zip", deckDir, (await readdir(deckDir).catch(() => [])).map(String).filter((f) => f.endsWith(".pdf")));

await copyIfPresent(join(root, "deliverables/kit-digital/open-graph.jpg"), join(dist, "brand/open-graph.jpg"));
await write("site.webmanifest", JSON.stringify({ name: "MeuCabeloMais", short_name: "MeuCabeloMais", lang: "pt-BR", start_url: "/", display: "standalone", background_color: "#F7F1E9", theme_color: "#244050", icons: [{ src: "/brand/icone-192.png", sizes: "192x192", type: "image/png" }, { src: "/brand/icone-512.png", sizes: "512x512", type: "image/png" }] }, null, 2));
// Showroom privado: não indexar até decisão da cliente.
await write("robots.txt", "User-agent: *\nDisallow: /\n");
console.log(`Site gerado em ${dist} (${Object.keys(sizes).length} mockups com imagem).`);
