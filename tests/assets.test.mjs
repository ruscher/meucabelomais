// Integridade de marca, manifesto, entregáveis e conteúdo. Rodar após `npm run generate`.
import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { access, readdir, readFile } from "node:fs/promises";

const MASTER_SHA = "329ddae76900ba22e8f888f5e8cb507822444db386c5ea5b748316e08a1911fb";
const sha = (/** @type {Buffer} */ b) => createHash("sha256").update(b).digest("hex");
const exists = (/** @type {string} */ p) => access(p).then(() => true, () => false);
const manifest = JSON.parse(await readFile("src/data/mockups.json", "utf8"));

test("master preservado por hash", async () => {
  const [source, copy] = await Promise.all([readFile("material/logo-meu-cabelo-mais.svg"), readFile("assets/brand/source/logo-meu-cabelo-mais.svg")]);
  assert.equal(sha(source), MASTER_SHA);
  assert.equal(sha(copy), MASTER_SHA);
});

test("kit vetorial em curvas, sem dependência de fonte", async () => {
  const required = ["logo-principal", "logo-fundo-escuro", "logo-monocromatico-carvao", "logo-monocromatico-perola", "logo-uma-cor-preto", "logo-uma-cor-branco", "assinatura-horizontal", "wordmark", "monograma-principal", "monograma-face", "monograma-uma-cor-preto", "icone"];
  for (const name of required) {
    const svg = await readFile(`assets/brand/vector/${name}.svg`, "utf8");
    assert.ok(!svg.includes("<text"), `${name} contém <text>`);
    assert.ok(!/font-family/.test(svg), `${name} referencia fonte`);
    assert.match(svg, /viewBox="[\d.\- ]+"/);
    execFileSync("xmllint", ["--noout", `assets/brand/vector/${name}.svg`]);
  }
  // A versão editável é a única com texto vivo, e assim está identificada.
  assert.ok((await readFile("assets/brand/vector/logo-editavel-texto.svg", "utf8")).includes("<text"));
});

test("manifesto de mockups é consistente", () => {
  const slugs = manifest.itens.map((/** @type {{slug:string}} */ i) => i.slug);
  assert.equal(new Set(slugs).size, slugs.length, "slugs duplicados");
  assert.ok(slugs.length >= 24, "catálogo não pode encolher abaixo do conjunto original");
  for (const item of manifest.itens) {
    for (const field of ["titulo", "categoria", "formato", "origem", "legenda", "producao", "alt"]) assert.ok(item[field], `${item.slug}: ${field} ausente`);
    assert.ok(manifest.categorias[item.categoria], `${item.slug}: categoria inválida`);
    assert.ok(manifest.origens[item.origem], `${item.slug}: origem inválida`);
    assert.match(item.legenda, /conceitual|Peça conceitual/i, `${item.slug}: legenda não identifica simulação`);
  }
});

test("cada mockup do manifesto tem entrega e versões web", async () => {
  const missing = [];
  for (const { slug } of manifest.itens) {
    for (const file of [`deliverables/mockups/${slug}.jpg`, `public/mockups/${slug}-800.webp`, `public/mockups/${slug}-1600.webp`]) {
      if (!(await exists(file))) missing.push(file);
    }
  }
  assert.deepEqual(missing, []);
});

test("inventário corresponde ao manifesto e aos arquivos", async () => {
  const inventory = JSON.parse(await readFile("deliverables/mockups/inventario.json", "utf8"));
  assert.equal(inventory.total, manifest.itens.length);
  for (const entry of inventory.itens) {
    assert.equal(sha(await readFile(`deliverables/mockups/${entry.arquivo}`)), entry.sha256, entry.arquivo);
    assert.match(entry.situacao, /Conceito/);
  }
  const files = (await readdir("deliverables/mockups")).filter((f) => f.endsWith(".jpg"));
  assert.equal(files.length, manifest.itens.length, "arquivos órfãos em deliverables/mockups");
});

test("PDFs têm formato e paginação esperados", () => {
  const info = (/** @type {string} */ f) => execFileSync("pdfinfo", [f]).toString();
  const manual = info("deliverables/brand-book/manual-meu-cabelo-mais.pdf");
  assert.match(manual, /Page size:\s+595\.\d+ x 841\.\d+ pts \(A4\)/);
  assert.ok(Number(manual.match(/Pages:\s+(\d+)/)?.[1]) >= 28);
  const deck = info("deliverables/apresentacao-cliente/apresentacao-meu-cabelo-mais.pdf");
  assert.match(deck, /Page size:\s+1440 x 810 pts/);
  assert.ok(Number(deck.match(/Pages:\s+(\d+)/)?.[1]) >= 18);
  assert.ok(info("deliverables/brand-book/manual-meu-cabelo-mais-leve.pdf").includes("Pages:"));
});

test("licenças das fontes acompanham o projeto", async () => {
  for (const file of ["material/GFS_Didot/OFL.txt", "material/Bodoni_Moda,GFS_Didot/Bodoni_Moda/OFL.txt", "material/Lato/OFL.txt", "public/fonts/OFL-Lato.txt", "public/fonts/OFL-Bodoni-Moda.txt"]) {
    assert.match(await readFile(file, "utf8"), /SIL OPEN FONT LICENSE/i, file);
  }
});

test("nenhum contato, depoimento ou promessa inventados no conteúdo", async () => {
  const sources = ["src/pages.mjs", "src/content/marca.mjs", "src/content/manual.mjs", "src/content/deck.mjs", "scripts/render-pieces.mjs"];
  const { VOZ } = await import("../src/content/marca.mjs");
  // Contraexemplos do guia de voz ("nunca assim", "evitar") existem para serem mostrados como proibidos.
  const forbiddenExamples = [...VOZ.evitar, ...VOZ.exemplos.map(([, no]) => no)];
  let text = (await Promise.all(sources.map((f) => readFile(f, "utf8")))).join("\n");
  for (const example of forbiddenExamples) text = text.replaceAll(JSON.stringify(example).slice(1, -1), "");
  assert.doesNotMatch(text, /\(\d{2}\)\s?\d{4,5}-\d{4}/, "telefone");
  assert.doesNotMatch(text, /[\w.]+@[\w-]+\.(com|br)/, "e-mail");
  assert.doesNotMatch(text, /(resultado garantido|garantimos|cura\b|100% de crescimento|depoimento de)/i);
});
