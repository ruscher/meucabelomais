// Capturas reais do showroom (evidência de UI e telas dos mockups digitais). Requer `npm run build`.
import { launch } from "./lib/browser.mjs";
import { mkdir } from "node:fs/promises";
import { join } from "node:path";
import { serve } from "./lib/serve.mjs";

const root = process.cwd();
const out = join(root, "assets/screenshots");
await mkdir(out, { recursive: true });
const { base, close } = await serve(join(root, "dist"));
const browser = await launch();
for (const [name, route, width, height, scale, universo] of /** @type {[string, string, number, number, number, string][]} */ ([
  ["showroom-desktop", "/", 1440, 900, 2, "azul"], ["showroom-desktop-claro", "/", 1440, 900, 2, "claro"],
  ["showroom-mobile", "/", 390, 844, 3, "azul"], ["showroom-mobile-claro", "/", 390, 844, 3, "claro"],
  ["landing-desktop", "/landing-conceito/", 1440, 900, 2, "azul"], ["landing-tablet", "/landing-conceito/", 820, 1180, 2, "claro"], ["landing-mobile", "/landing-conceito/", 390, 844, 3, "claro"],
  ["aplicacoes-desktop", "/aplicacoes/", 1440, 900, 1, "azul"], ["apresentacao-desktop", "/apresentacao/", 1440, 900, 1, "azul"], ["manual-desktop", "/manual/", 1440, 900, 1, "claro"]
])) {
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: scale, reducedMotion: "reduce" });
  await page.addInitScript((u) => { try { localStorage.setItem("mcm-universo", u); } catch { /* sem armazenamento */ } }, universo);
  await page.goto(base + route, { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: join(out, `${name}.png`) });
  await page.close();
}
await browser.close();
close();
console.log("Capturas salvas em assets/screenshots/");
