// Medição local de desempenho (Chromium/Playwright): LCP, CLS e bytes transferidos por rota.
// Rede local, sem throttling: os números indicam peso e estabilidade, não experiência em 4G real.
import { join } from "node:path";
import { chromium } from "@playwright/test";
import { serve } from "./lib/serve.mjs";

const { base, close } = await serve(join(process.cwd(), "dist"));
const browser = await chromium.launch();
for (const [label, viewport] of /** @type {[string, {width:number,height:number}][]} */ ([["móvel 390×844", { width: 390, height: 844 }], ["desktop 1440×900", { width: 1440, height: 900 }]])) {
  for (const route of ["/", "/aplicacoes/", "/manual/", "/apresentacao/"]) {
    const page = await browser.newPage({ viewport });
    await page.addInitScript(() => {
      // @ts-ignore
      window.__lcp = 0; window.__cls = 0;
      // @ts-ignore
      new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lcp = e.startTime; }).observe({ type: "largest-contentful-paint", buffered: true });
      // @ts-ignore
      new PerformanceObserver((l) => { for (const e of l.getEntries()) if (!e.hadRecentInput) window.__cls += e.value; }).observe({ type: "layout-shift", buffered: true });
    });
    await page.goto(base + route, { waitUntil: "networkidle" });
    await page.waitForTimeout(500);
    // @ts-ignore
    const { lcp, cls, bytes } = await page.evaluate(() => ({
      // @ts-ignore
      lcp: window.__lcp, cls: window.__cls,
      bytes: [/** @type {PerformanceNavigationTiming} */ (performance.getEntriesByType("navigation")[0]), ...performance.getEntriesByType("resource")].reduce((sum, e) => sum + (/** @type {PerformanceResourceTiming} */ (e).encodedBodySize || 0), 0)
    }));
    console.log(`${label.padEnd(17)} ${route.padEnd(15)} LCP ${Math.round(lcp)} ms · CLS ${cls.toFixed(3)} · ${(bytes / 1024).toFixed(0)} KB na carga inicial`);
    await page.close();
  }
}
await browser.close();
close();
