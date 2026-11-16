// QA visual: captura todas as rotas em 7 viewports (320 a 1920 px) e verifica erros de console, recursos 404,
// imagens quebradas e rolagem horizontal. Saída: assets/screenshots/qa/ (não versionada).
import { launch } from "./lib/browser.mjs";
import { mkdir, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { serve } from "./lib/serve.mjs";

const root = process.cwd();
const out = join(root, "assets/screenshots/qa");
await mkdir(out, { recursive: true });
const { base, close } = await serve(join(root, "dist"));
const routes = ["/", "/aplicacoes/", "/manual/", "/apresentacao/", "/decisoes/", "/landing-conceito/"];
const viewports = [[320, 640], [375, 812], [390, 844], [768, 1024], [1024, 768], [1440, 900], [1920, 1080]];
const only = process.argv[2];
const browser = await launch();
const report = [];
for (const [width, height] of viewports) {
  const context = await browser.newContext({ viewport: { width, height }, reducedMotion: "reduce" });
  for (const route of routes.filter((r) => !only || r === only)) {
    const page = await context.newPage();
    const problems = [];
    page.on("console", (m) => { if (m.type() === "error") problems.push(`console: ${m.text()}`); });
    page.on("response", (r) => { if (r.status() >= 400) problems.push(`${r.status()} ${r.url().replace(base, "")}`); });
    await page.goto(base + route, { waitUntil: "networkidle" });
    // Rola como um usuário para disparar o carregamento sob demanda antes da captura.
    const total = await page.evaluate(() => document.documentElement.scrollHeight);
    for (let y = 0; y < total; y += height) { await page.mouse.wheel(0, height); await page.waitForTimeout(60); }
    await page.waitForLoadState("networkidle");
    await page.evaluate(() => window.scrollTo(0, 0));
    const metrics = await page.evaluate(() => ({
      overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
      broken: [...document.images].filter((i) => i.complete && !i.naturalWidth && i.getAttribute("src")).map((i) => i.getAttribute("src")),
      offenders: [...document.querySelectorAll("body *")].filter((el) => el.getBoundingClientRect().right > document.documentElement.clientWidth + 1 && !el.closest(".deck-stage, .lightbox")).slice(0, 5).map((el) => el.tagName + "." + el.className)
    }));
    if (metrics.overflow > 0) problems.push(`overflow horizontal ${metrics.overflow}px: ${metrics.offenders.join(", ")}`);
    if (metrics.broken.length) problems.push(`imagens quebradas: ${metrics.broken.join(", ")}`);
    const name = `${route === "/" ? "inicio" : route.replaceAll("/", "")}-${width}x${height}.png`;
    await page.screenshot({ path: join(out, name), fullPage: true });
    report.push({ route, viewport: `${width}×${height}`, problems });
    if (problems.length) console.log(`✗ ${route} @ ${width}×${height}\n  ${problems.join("\n  ")}`);
    await page.close();
  }
  await context.close();
}
await browser.close();
close();
await writeFile(join(out, "relatorio.json"), JSON.stringify(report, null, 2));
const failed = report.filter((r) => r.problems.length).length;
console.log(`${report.length} capturas · ${failed} com problemas`);
process.exitCode = failed ? 1 : 0;
