// Captura a landing conceitual (dist/landing-conceito/) nos temas claro e azul para as telas dos
// dispositivos 3D (scripts/blender/scenes/dispositivos.py). Requer `npm run build` antes.
// Saída: assets/renders/.cache/telas/showroom-{desktop,mobile}-{claro,azul}.png
import { mkdir } from "node:fs/promises";
import { join } from "node:path";
import { launch } from "../lib/browser.mjs";
import { serve } from "../lib/serve.mjs";

const root = process.cwd();
const out = join(root, "assets/renders/.cache/telas");
await mkdir(out, { recursive: true });
const { base, close } = await serve(join(root, "dist"));
const browser = await launch();
for (const [nome, viewport] of /** @type {[string, {width:number,height:number}][]} */ ([["showroom-desktop", { width: 1440, height: 900 }], ["showroom-mobile", { width: 390, height: 844 }]])) {
  for (const universo of ["claro", "azul"]) {
    const page = await browser.newPage({ viewport, deviceScaleFactor: 2, reducedMotion: "reduce" });
    await page.goto(`${base}/landing-conceito/`, { waitUntil: "networkidle" });
    const botao = page.locator(`[data-set-universo="${universo}"]`).first();
    if (await botao.count()) await botao.click();
    else await page.evaluate((u) => { document.documentElement.dataset.universo = u; }, universo);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(400);
    await page.screenshot({ path: join(out, `${nome}-${universo}.png`) });
    await page.close();
  }
}
await browser.close();
close();
console.log(`Telas salvas em ${out}`);
