// Gera docs/03-sistema-de-marca-e-paleta.md a partir da paleta (fonte única). `node scripts/doc-paleta.mjs`
import { readFile, writeFile } from "node:fs/promises";
import { DERIVADOS, ESQUEMAS, METAIS, PALETA, PARES, TEMAS, hsl, nomeDaCor, rgbTexto } from "../src/content/paleta.mjs";
import { INSTITUCIONAL, UNIVERSOS } from "../src/content/marca.mjs";

const cmyk = JSON.parse(await readFile("src/data/cores-cmyk.json", "utf8")).cores;
const L = [];
L.push("# 03 · Sistema de marca e paleta", "", "Gerado por `node scripts/doc-paleta.mjs` a partir de `src/content/paleta.mjs` — não editar à mão.", "");
L.push("## Seis cores oficiais (prescritivas)", "", "| Nome | HEX | RGB | HSL | CMYK FOGRA39* | CMYK FOGRA29* | Papel |", "| --- | --- | --- | --- | --- | --- | --- |");
for (const t of Object.values(PALETA)) L.push(`| ${t.nome} | \`${t.hex}\` | ${rgbTexto(t.hex)} | ${hsl(t.hex)} | ${cmyk[t.hex].fogra39.join(" ")} | ${cmyk[t.hex].fogra29.join(" ")} | ${t.papel} |`);
L.push("", "\\* CMYK indicativo (sRGB → FOGRA39L couché / FOGRA29L não revestido, intenção relativa colorimétrica). Depende de prova de cor. Pantone somente após correspondência validada pelo fornecedor.", "");
L.push("## Tons auxiliares derivados (não são cores de marca)", "", "| Fórmula | HEX | Uso |", "| --- | --- | --- |");
for (const d of Object.values(DERIVADOS)) L.push(`| ${d.formula} | \`${d.hex}\` | ${d.uso} |`);
L.push("", "## Esquemas do logotipo (papel → cor)", "", "| Esquema | Fundo | Letras | C e “Cabelo” | Fio 1 | Fio 2 | Estrelas/filetes | Situação |", "| --- | --- | --- | --- | --- | --- | --- | --- |");
for (const e of Object.values(ESQUEMAS)) L.push(`| ${e.nome} | \`${e.fundo}\` | \`${e.cores.letra}\` | \`${e.cores.cobre}\` | \`${e.cores.mecha1}\` | \`${e.cores.mecha2}\` | \`${e.cores.estrela}\` | ${e.status} |`);
L.push("", "## Acabamentos metálicos (apresentação)", "");
for (const m of Object.values(METAIS)) L.push(`- **${m.nome}**: ${Object.entries(m.paradas).map(([k, v]) => `${k} ${v.join("→")}`).join("; ")}.`);
L.push("", "## Tokens semânticos da interface", "", "| Token | Claro | Azul |", "| --- | --- | --- |");
const tc = /** @type {Record<string, string>} */ (TEMAS.claro);
const ta = /** @type {Record<string, string>} */ (TEMAS.azul);
for (const k of Object.keys(tc).filter((x) => x.startsWith("--"))) L.push(`| \`${k}\` | \`${tc[k]}\` | \`${ta[k]}\` |`);
L.push("", "## Contraste WCAG 2.2 (calculado)", "", "| Texto | Fundo | Razão | Uso |", "| --- | --- | --- | --- |");
for (const p of PARES) L.push(`| ${nomeDaCor(p.texto)} \`${p.texto}\` | ${nomeDaCor(p.fundo)} \`${p.fundo}\` | ${p.razao.toFixed(2)}:1 | ${p.nivel} |`);
L.push("", "## Universos", "");
for (const u of UNIVERSOS) L.push(`### ${u.nome}`, "", u.resumo, "", `- Materiais: ${u.materiais.join("; ")}.`, `- Fotografia: ${u.fotografia}`, `- Evitar: ${u.evitar}`, "");
L.push("### Institucional", "", INSTITUCIONAL.resumo, "", ...INSTITUCIONAL.regras.map(([a, b]) => `- **${a}**: ${b}`), "");
L.push("## Regras gerais", "", "- O vetor é único: universos mudam cor, material e ambiente, nunca a geometria.", "- Bronze não é cor de texto (contraste < 3:1 sobre petróleo e champagne).", "- Nenhum HEX solto em componentes: usar tokens (`dist/tokens.css`).", "- Os universos são caminhos estéticos; a navegação nunca restringe por gênero.", "");
await writeFile("docs/03-sistema-de-marca-e-paleta.md", L.join("\n"));
console.log("docs/03 gerado");
