// Capturas reais do showroom (evidência de UI e telas dos mockups digitais). Requer `npm run build`.
import { mkdir } from "node:fs/promises";
import { join } from "node:path";
import { chromium } from "@playwright/test";
import { serve } from "./lib/serve.mjs";

const root = process.cwd();
const out = join(root, "assets/screenshots");
await mkdir(out, { recursive: true });
const { base, close } = await serve(join(root, "dist"));
const browser = await chromium.launch();
for (const [name, route, width, height, scale] of /** @type {[string, string, number, number, number][]} */ ([
  ["showroom-desktop", "/", 1440, 900, 2], ["showroom-mobile", "/", 390, 844, 3],
  ["aplicacoes-desktop", "/aplicacoes/", 1440, 900, 1], ["apresentacao-desktop", "/apresentacao/", 1440, 900, 1], ["manual-desktop", "/manual/", 1440, 900, 1]
])) {
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: scale, reducedMotion: "reduce" });
  await page.goto(base + route, { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: join(out, `${name}.png`) });
  await page.close();
}
await browser.close();
close();
console.log("Capturas salvas em assets/screenshots/");
