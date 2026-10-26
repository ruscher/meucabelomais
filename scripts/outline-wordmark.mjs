// Converte o wordmark do master em curvas sem alterar o master.
// 1. Chromium (HarfBuzz) mede a posição de cada glifo, com kerning e letter-spacing do arquivo original.
// 2. fontTools (Python) desenha os contornos do GFS Didot nessas posições.
// Saída: assets/brand/vector/logo-curvas.svg — base de todas as variantes em curvas.
import { execFileSync } from "node:child_process";
import { readFile, writeFile, mkdir } from "node:fs/promises";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { chromium } from "@playwright/test";

const root = process.cwd();
const master = join(root, "assets/brand/source/logo-meu-cabelo-mais.svg");
const font = join(root, "material/GFS_Didot/GFSDidot-Regular.ttf");
const work = join(root, "assets/brand/audit/curvas");
await mkdir(work, { recursive: true });

const svg = await readFile(master, "utf8");
const browser = await chromium.launch();
const page = await browser.newPage();
// Abre o SVG como documento XML (como o Inkscape o salvou) com a fonte original injetada.
const probe = join(work, "medicao.svg");
await writeFile(probe, svg.replace("<defs", `<style>@font-face{font-family:'GFS Didot';src:url('${pathToFileURL(font)}')}</style>\n  <defs`));
await page.goto(pathToFileURL(probe).href);
await page.evaluate(() => document.fonts.ready);
await page.waitForFunction(() => document.fonts.check("12px 'GFS Didot'"));
const glyphs = await page.evaluate(() => [...document.querySelectorAll("text")].map((text) => {
  const content = text.textContent ?? "";
  const tspan = text.querySelector("tspan");
  const size = parseFloat(getComputedStyle(tspan ?? text).fontSize);
  return { id: text.id, size, chars: [...content].map((char, index) => {
    const point = /** @type {SVGTextContentElement} */ (text).getStartPositionOfChar(index);
    return { char, x: point.x, y: point.y };
  }) };
}));
await browser.close();

const layout = join(work, "layout.json");
await writeFile(layout, JSON.stringify(glyphs, null, 2));
const output = join(root, "assets/brand/vector/logo-curvas.svg");
execFileSync("python3", [join(root, "scripts/outline_glyphs.py"), master, font, layout, output], { stdio: "inherit" });
console.log(`Wordmark em curvas: ${output}`);
