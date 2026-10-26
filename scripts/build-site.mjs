import { cp, mkdir, readFile, rm, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";

const root = process.cwd();
const dist = join(root, "dist");
await rm(dist, { recursive: true, force: true });
await mkdir(dist, { recursive: true });

const copyIfPresent = async (from, to) => {
  try {
    await mkdir(dirname(to), { recursive: true });
    await cp(from, to, { recursive: true });
  } catch (error) {
    if (/** @type {NodeJS.ErrnoException} */ (error).code !== "ENOENT") throw error;
  }
};

await copyIfPresent(join(root, "public"), dist);
await copyIfPresent(join(root, "assets", "photography", "generated"), join(dist, "images", "source"));
await copyIfPresent(join(root, "deliverables", "brand-book"), join(dist, "downloads"));
await copyIfPresent(join(root, "deliverables", "apresentacao-cliente"), join(dist, "downloads"));
await copyIfPresent(join(root, "src", "styles.css"), join(dist, "styles.css"));
await copyIfPresent(join(root, "src", "site.js"), join(dist, "site.js"));

const template = await readFile(join(root, "src", "shell.html"), "utf8");
const pages = [
  ["landing", "", "Meu Cabelo Mais — identidade para reconhecer-se"],
  ["apresentacao", "apresentacao", "Apresentação — Meu Cabelo Mais"],
  ["manual", "manual", "Manual de marca — Meu Cabelo Mais"],
  ["aplicacoes", "aplicacoes", "Aplicações — Meu Cabelo Mais"]
];

for (const [page, route, title] of pages) {
  const html = template.replaceAll("{{PAGE}}", page).replaceAll("{{TITLE}}", title);
  const target = route ? join(dist, route, "index.html") : join(dist, "index.html");
  await mkdir(dirname(target), { recursive: true });
  await writeFile(target, html);
}

const sourceManual = join(root, "src", "print", "manual.html");
const sourceDeck = join(root, "src", "print", "apresentacao.html");
await copyIfPresent(sourceManual, join(dist, "manual", "print.html"));
await copyIfPresent(sourceDeck, join(dist, "apresentacao", "print.html"));

await mkdir(join(dist, "fonts"), { recursive: true });
await cp(join(root, "material", "GFS_Didot", "GFSDidot-Regular.ttf"), join(dist, "fonts", "GFSDidot-Regular.ttf"));
await cp(join(root, "material", "Bodoni_Moda,GFS_Didot", "Bodoni_Moda", "BodoniModa-VariableFont_opsz,wght.ttf"), join(dist, "fonts", "BodoniModa-Variable.ttf"));
await mkdir(join(dist, "images"), { recursive: true });
for (const [sourceName, targetName] of [
  ["editorial-cachos.png", "editorial-cachos.webp"],
  ["recepcao-base.png", "recepcao-base.webp"],
  ["fachada-base-dia.png", "fachada-base-dia.webp"],
  ["embalagens-base.png", "embalagens-base.webp"]
]) {
  const source = join(root, "assets", "photography", "generated", sourceName);
  const target = join(dist, "images", targetName);
  const { execFileSync } = await import("node:child_process");
  execFileSync("magick", [source, "-resize", "1800x1800>", "-quality", "85", target]);
}

try {
  await cp(join(root, "deliverables", "kit-digital", "open-graph.jpg"), join(dist, "brand", "open-graph.jpg"));
} catch {}

await writeFile(join(dist, "robots.txt"), "User-agent: *\nAllow: /\n");
console.log(`Site gerado em ${dist}`);
