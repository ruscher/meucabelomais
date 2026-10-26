// Exporta manual (A4) e apresentação (16:9) a partir das versões de impressão em dist/,
// garantindo que PDF e web usem exatamente o mesmo conteúdo. Requer `npm run build` antes.
import { execFileSync } from "node:child_process";
import { mkdir, stat } from "node:fs/promises";
import { join } from "node:path";
import { chromium } from "@playwright/test";
import { serve } from "./lib/serve.mjs";

const root = process.cwd();
const { base, close } = await serve(join(root, "dist"));

const browser = await chromium.launch();
/** @param {string} path @param {string} output @param {import("@playwright/test").Page["pdf"] extends (o: infer O) => any ? O : never} options @param {{width:number,height:number}} viewport */
async function exportPdf(path, output, options, viewport) {
  const page = await browser.newPage({ viewport });
  await page.goto(base + path, { waitUntil: "networkidle" });
  // Impressão não dispara lazy-load: força o carregamento de todas as imagens antes de gerar o PDF.
  await page.evaluate(async () => {
    const images = [...document.images];
    images.forEach((img) => { img.loading = "eager"; });
    await Promise.all(images.map((img) => (img.complete ? img.decode().catch(() => {}) : new Promise((r) => { img.onload = img.onerror = r; }))));
    await document.fonts.ready;
  });
  const broken = await page.evaluate(() => [...document.images].filter((i) => !i.naturalWidth).map((i) => i.getAttribute("src")));
  if (broken.length) console.warn(`Aviso (${path}): imagens não carregadas: ${broken.join(", ")}`);
  await mkdir(join(output, ".."), { recursive: true });
  await page.pdf({ path: output, printBackground: true, preferCSSPageSize: false, ...options });
  await page.close();
  const pages = execFileSync("pdfinfo", [output]).toString().match(/Pages:\s+(\d+)/)?.[1];
  console.log(`${output.replace(root + "/", "")}: ${pages} páginas`);
}

const manual = join(root, "deliverables/brand-book/manual-meu-cabelo-mais.pdf");
const deck = join(root, "deliverables/apresentacao-cliente/apresentacao-meu-cabelo-mais.pdf");
await exportPdf("/manual/impressao/", manual, { width: "210mm", height: "297mm" }, { width: 794, height: 1123 });
await exportPdf("/apresentacao/impressao/", deck, { width: "1920px", height: "1080px" }, { width: 1920, height: 1080 });
await browser.close();
close();

// Versão leve do manual para e-mail e celular (imagens a ~150 dpi).
const light = join(root, "deliverables/brand-book/manual-meu-cabelo-mais-leve.pdf");
execFileSync("gs", ["-q", "-dNOPAUSE", "-dBATCH", "-dSAFER", "-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.6", "-dPDFSETTINGS=/ebook", "-dDownsampleColorImages=true", "-dColorImageResolution=150", `-sOutputFile=${light}`, manual]);
for (const file of [manual, light, deck]) console.log(`${file.replace(root + "/", "")}: ${((await stat(file)).size / 1048576).toFixed(1)} MB`);
