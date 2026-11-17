// Integridade da nova marca, kit, paleta, manifesto, entregáveis e conteúdo. Rodar após `npm run generate`.
import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { access, readdir, readFile } from "node:fs/promises";
import { HEX_OFICIAIS, contrasteExato } from "../src/content/paleta.mjs";

const sha = (/** @type {Buffer} */ b) => createHash("sha256").update(b).digest("hex");
const exists = (/** @type {string} */ p) => access(p).then(() => true, () => false);
const manifest = JSON.parse(await readFile("src/data/mockups.json", "utf8"));
const VEC = "assets/brand/vector";

test("referências e legado preservados por hash", async () => {
  const esperado = {
    "assets/brand/source/nova-logo-mcm-referencia.png": "4571d56cd3b5081b4b9e6e9a61feccf597b5d12c5988eb7970483c2657b49486",
    "assets/brand/source/nova-logo-mcm-referencia-clara.png": "770b1535bfc933ecfc375b89fabd9c336b1c80ab39ec94728939a3930ee5beb9",
    "assets/brand/source/mcm-master-ajustado.svg": "d90a45d7258901f9766a9ea67e3d40d29f84c2dc8e21c5131d69f9e5a0278361",
    "assets/brand/source/paleta-oficial.png": "761ea844b72ab62de99036baee1223406634c566f6df6c0e19244297d7848b0a",
    "archive/identidade-v1/logo-meu-cabelo-mais.svg": "329ddae76900ba22e8f888f5e8cb507822444db386c5ea5b748316e08a1911fb",
    "material/logo-meu-cabelo-mais.svg": "329ddae76900ba22e8f888f5e8cb507822444db386c5ea5b748316e08a1911fb"
  };
  for (const [f, h] of Object.entries(esperado)) assert.equal(sha(await readFile(f)), h, f);
  assert.match(await readFile("archive/identidade-v1/MANIFESTO.md", "utf8"), /identidade-v1/);
});

test("kit vetorial: arquivos exigidos, paths reais, sem raster, fonte ou link externo", async () => {
  const exigidos = ["mcm-master-editavel", "mcm-master-contornos", "mcm-monograma", "mcm-wordmark", "mcm-feminino-claro", "mcm-masculino-azul", "mcm-institucional", "mcm-flat-uma-cor"];
  const todos = (await readdir(VEC)).filter((f) => f.endsWith(".svg"));
  for (const n of exigidos) assert.ok(todos.includes(`${n}.svg`), `${n}.svg ausente`);
  assert.ok(todos.length >= 40, `kit com só ${todos.length} SVGs`);
  for (const f of todos) {
    const svg = await readFile(`${VEC}/${f}`, "utf8");
    assert.ok(!/<image|data:image/.test(svg), `${f}: raster embutido`);
    assert.ok(!/<text|font-family/.test(svg), `${f}: depende de fonte`);
    assert.ok(!/(href|src)="(https?:|\/\/)/.test(svg), `${f}: link externo`);
    assert.ok(!/<filter|clip-path/.test(svg), `${f}: filtro/recorte desnecessário`);
    assert.match(svg, /viewBox="[\d.\- ]+"/, `${f}: viewBox`);
    assert.ok((svg.match(/<path/g) ?? []).length >= 1, `${f}: sem paths`);
    execFileSync("xmllint", ["--noout", `${VEC}/${f}`]);
  }
  const ed = await readFile(`${VEC}/mcm-master-editavel.svg`, "utf8");
  for (const camada of ["camada-monograma", "camada-mecha", "camada-wordmark", "camada-ornamento", "camada-guias"]) assert.ok(ed.includes(camada), camada);
});

test("mesma geometria em todos os universos", async () => {
  const geometria = async (/** @type {string} */ f) => [...(await readFile(`${VEC}/${f}.svg`, "utf8")).matchAll(/<path id="([^"]+)"[^>]*\sd="([^"]+)"/g)].map((m) => `${m[1]}:${m[2]}`).sort();
  const base = await geometria("mcm-masculino-azul");
  assert.ok(base.length >= 15, `peças: ${base.length}`); // 6 do monograma + estrela + 5 do wordmark + 3 do ornamento
  for (const f of ["mcm-feminino-claro", "mcm-institucional", "mcm-flat-uma-cor", "mcm-masculino-azul-metalico", "mcm-feminino-claro-metalico", "mcm-master-contornos"]) {
    assert.deepEqual(await geometria(f), base, f);
  }
});

test("reconstrução auditada: fidelidade e motores registrados", async () => {
  const md = await readFile("assets/brand/audit/verificacao-svg.md", "utf8");
  const iou = Number(md.match(/\*\*Total\*\* \| \*\*([\d.]+)\*\*/)?.[1]);
  assert.ok(iou >= 0.99, `IoU kit × master ${iou}`);
  assert.match(md, /Inkscape/);
  assert.match(md, /Chromium/);
  assert.ok(await exists("assets/brand/audit/nova-logo-comparacao.png"));
});

test("seis HEX oficiais na paleta, nos tokens, no manual e na documentação", async () => {
  assert.deepEqual(HEX_OFICIAIS, ["#244050", "#AE7851", "#AC8265", "#806A62", "#8A5E4B", "#EAD9C6"]);
  const fontes = [await readFile("dist/tokens.css", "utf8"), await readFile("docs/03-sistema-de-marca-e-paleta.md", "utf8"), await readFile("dist/manual/index.html", "utf8")];
  for (const texto of fontes) for (const hex of HEX_OFICIAIS) assert.ok(texto.toUpperCase().includes(hex), hex);
});

test("componentes usam tokens: nenhum HEX solto no CSS do site", async () => {
  for (const f of ["src/styles.css"]) {
    const css = (await readFile(f, "utf8")).replace(/\/\*[\s\S]*?\*\//g, "");
    const soltos = [...css.matchAll(/#[0-9a-fA-F]{6}\b/g)].map((m) => m[0]).filter((h) => !["#c0392b", "#EAD9C6"].includes(h));
    assert.deepEqual(soltos, [], f);
  }
});

test("pares de texto do tema passam WCAG AA", async () => {
  const { TEMAS } = await import("../src/content/paleta.mjs");
  for (const t of Object.values(TEMAS)) {
    const m = /** @type {Record<string,string>} */ (t);
    for (const [txt, bg] of [["--text-primary", "--surface"], ["--text-secondary", "--surface"], ["--text-primary", "--surface-raised"], ["--accent", "--surface"], ["--button-text", "--button-bg"]]) {
      assert.ok(contrasteExato(m[txt], m[bg]) >= 4.5, `${t.nome}: ${txt} sobre ${bg} = ${contrasteExato(m[txt], m[bg]).toFixed(2)}`);
    }
  }
});

test("manifesto: ≥ 36 aplicações, ≥ 12 por universo, pares válidos", () => {
  const slugs = manifest.itens.map((/** @type {{slug:string}} */ i) => i.slug);
  assert.equal(new Set(slugs).size, slugs.length, "slugs duplicados");
  assert.ok(manifest.itens.length >= 36, `${manifest.itens.length} aplicações`);
  for (const u of ["feminino-claro", "masculino-azul", "institucional"]) {
    const n = manifest.itens.filter((/** @type {{universo:string}} */ i) => i.universo === u).length;
    assert.ok(n >= 12, `${u}: ${n}`);
  }
  for (const item of manifest.itens) {
    assert.ok(manifest.categorias[item.categoria], `${item.slug}: categoria`);
    assert.ok(manifest.origens[item.origem], `${item.slug}: origem`);
    if (item.par) assert.ok(slugs.includes(item.par), `${item.slug}: par ${item.par} inexistente`);
    assert.ok(item.alt?.length > 20, `${item.slug}: alt`);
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
    assert.ok(entry.universo, `${entry.arquivo}: universo`);
    assert.ok(Math.max(entry.largura, entry.altura) >= 2000, `${entry.arquivo}: resolução ${entry.largura}×${entry.altura}`);
  }
  const files = (await readdir("deliverables/mockups")).filter((f) => f.endsWith(".jpg"));
  assert.equal(files.length, manifest.itens.length, "arquivos órfãos em deliverables/mockups");
});

test("PDFs: manual A4 com 30–45 páginas úteis e deck 16:9 com 24–32 slides", () => {
  const info = (/** @type {string} */ f) => execFileSync("pdfinfo", [f]).toString();
  const manual = info("deliverables/brand-book/manual-meu-cabelo-mais.pdf");
  assert.match(manual, /Page size:\s+595\.\d+ x 841\.\d+ pts \(A4\)/);
  const pm = Number(manual.match(/Pages:\s+(\d+)/)?.[1]);
  assert.ok(pm - 3 >= 30 && pm - 3 <= 45, `manual com ${pm} páginas`);
  const deck = info("deliverables/apresentacao-cliente/apresentacao-meu-cabelo-mais.pdf");
  assert.match(deck, /Page size:\s+1440 x 810 pts/);
  const pd = Number(deck.match(/Pages:\s+(\d+)/)?.[1]);
  assert.ok(pd >= 24 && pd <= 32, `deck com ${pd} slides`);
});

test("pacotes de entrega por universo existem e contêm o LEIA-ME", () => {
  for (const z of ["kit-institucional", "kit-feminino-claro", "kit-masculino-azul"]) {
    const lista = execFileSync("python3", ["-I", "-m", "zipfile", "-l", `dist/downloads/${z}-meu-cabelo-mais.zip`]).toString();
    assert.match(lista, /LEIA-ME\.md/, z);
    assert.match(lista, /\.svg/, z);
  }
});

test("site sem resquícios visíveis da identidade anterior", async () => {
  const paginas = ["index.html", "aplicacoes/index.html", "manual/index.html", "apresentacao/index.html", "decisoes/index.html", "landing-conceito/index.html"];
  for (const p of paginas) {
    const html = await readFile(`dist/${p}`, "utf8");
    for (const legado of ["logo-principal.svg", "assinatura-horizontal.svg", "monograma-principal.svg", "Editorial Silver", "Deep Signature", "GFS Didot", "#1d2027", "Meu Cabelo Mias", "MeuCabeloMias"]) {
      assert.ok(!html.includes(legado), `${p}: ${legado}`);
    }
    assert.match(html, /MeuCabeloMais/, `${p}: grafia da marca`);
  }
  const css = await readFile("dist/styles.css", "utf8");
  assert.ok(!/--carvao|--pervinca|--gelo/.test(css), "tokens antigos no CSS");
});

test("licenças das fontes acompanham o projeto", async () => {
  for (const file of ["material/Bodoni_Moda,GFS_Didot/Bodoni_Moda/OFL.txt", "material/Lato/OFL.txt", "public/fonts/OFL-Lato.txt", "public/fonts/OFL-Bodoni-Moda.txt"]) {
    assert.match(await readFile(file, "utf8"), /SIL OPEN FONT LICENSE/i, file);
  }
});

test("nenhum contato, depoimento ou promessa inventados no conteúdo", async () => {
  const sources = ["src/pages.mjs", "src/content/marca.mjs", "src/content/manual.mjs", "src/content/deck.mjs", "scripts/render-pieces.mjs"];
  const { VOZ } = await import("../src/content/marca.mjs");
  const forbiddenExamples = [...VOZ.evitar, ...VOZ.exemplos.map(([, no]) => no)];
  let text = (await Promise.all(sources.map((f) => readFile(f, "utf8")))).join("\n");
  for (const example of forbiddenExamples) text = text.replaceAll(JSON.stringify(example).slice(1, -1), "");
  assert.doesNotMatch(text, /\(\d{2}\)\s?\d{4,5}-\d{4}/, "telefone");
  assert.doesNotMatch(text, /[\w.]+@[\w-]+\.(com|br)\b/, "e-mail");
  assert.doesNotMatch(text, /(resultado garantido|garantimos|cura\b|100% de crescimento|depoimento de)/i);
});
