import { spawn, execFileSync } from "node:child_process";
import { mkdir, cp } from "node:fs/promises";
import { join } from "node:path";
import { chromium } from "playwright";

const root = process.cwd();
const screenshotDir = join(root, "assets/screenshots");
const brandBookDir = join(root, "deliverables/brand-book");
const deckDir = join(root, "deliverables/apresentacao-cliente");
const digitalDir = join(root, "deliverables/kit-digital");
await Promise.all([screenshotDir, brandBookDir, deckDir, digitalDir].map((p) => mkdir(p, { recursive: true })));

const startServer = () => spawn("python3", ["-m", "http.server", "4173", "--directory", "dist"], { cwd: root, stdio: "ignore" });
const waitForServer = async () => {
  for (let i = 0; i < 50; i += 1) {
    try { const response = await fetch("http://127.0.0.1:4173/"); if (response.ok) return; } catch {}
    await new Promise((resolve) => setTimeout(resolve, 200));
  }
  throw new Error("Servidor de preview não respondeu.");
};

let server = startServer();
await waitForServer();
let browser = await chromium.launch({ headless: true });
let page = await browser.newPage({ viewport: { width: 1440, height: 1100 }, deviceScaleFactor: 1 });
await page.goto("http://127.0.0.1:4173/", { waitUntil: "networkidle" });
await page.evaluate(async () => {
  const images = [...document.querySelectorAll("img")];
  for (const image of images) {
    image.loading = "eager";
    if (!image.complete) await new Promise((resolve) => image.addEventListener("load", resolve, { once: true }));
    await image.decode().catch(() => undefined);
  }
});
await page.evaluate(async () => {
  const distance = 700;
  for (let y = 0; y < document.body.scrollHeight; y += distance) {
    window.scrollTo(0, y);
    await new Promise((resolve) => setTimeout(resolve, 80));
  }
  window.scrollTo(0, 0);
});
await page.waitForLoadState("networkidle");
await page.screenshot({ path: join(screenshotDir, "landing-desktop.png"), fullPage: true });
await page.setViewportSize({ width: 390, height: 844 });
await page.evaluate(async () => {
  const images = [...document.querySelectorAll("img")];
  for (const image of images) {
    image.loading = "eager";
    if (!image.complete) await new Promise((resolve) => image.addEventListener("load", resolve, { once: true }));
    await image.decode().catch(() => undefined);
  }
});
await page.evaluate(async () => {
  const distance = 650;
  for (let y = 0; y < document.body.scrollHeight; y += distance) {
    window.scrollTo(0, y);
    await new Promise((resolve) => setTimeout(resolve, 70));
  }
  window.scrollTo(0, 0);
});
await page.waitForLoadState("networkidle");
await page.screenshot({ path: join(screenshotDir, "landing-mobile.png"), fullPage: true });
await browser.close();
server.kill("SIGTERM");

execFileSync(process.execPath, [join(root, "scripts/generate-mockups.mjs")], { stdio: "inherit" });
execFileSync(process.execPath, [join(root, "scripts/build-site.mjs")], { stdio: "inherit" });

server = startServer();
await waitForServer();
browser = await chromium.launch({ headless: true });
page = await browser.newPage();
await page.goto("http://127.0.0.1:4173/manual/print.html", { waitUntil: "networkidle" });
await page.emulateMedia({ media: "print" });
await page.pdf({ path: join(brandBookDir, "manual-meu-cabelo-mais.pdf"), printBackground: true, preferCSSPageSize: true });
await page.goto("http://127.0.0.1:4173/apresentacao/print.html", { waitUntil: "networkidle" });
await page.pdf({ path: join(deckDir, "apresentacao-meu-cabelo-mais.pdf"), printBackground: true, preferCSSPageSize: true });
await browser.close();
server.kill("SIGTERM");

execFileSync("magick", [join(screenshotDir, "landing-desktop.png"), "-resize", "1200x630^", "-gravity", "center", "-extent", "1200x630", "-quality", "88", join(digitalDir, "open-graph.jpg")]);
execFileSync("gs", ["-sDEVICE=pdfwrite", "-dCompatibilityLevel=1.4", "-dPDFSETTINGS=/ebook", "-dNOPAUSE", "-dQUIET", "-dBATCH", `-sOutputFile=${join(brandBookDir, "guia-leve-meu-cabelo-mais.pdf")}`, join(brandBookDir, "manual-meu-cabelo-mais.pdf")]);
await mkdir(join(root, "public", "downloads"), { recursive: true });
await cp(join(brandBookDir, "manual-meu-cabelo-mais.pdf"), join(root, "public", "downloads", "manual-meu-cabelo-mais.pdf"));
await cp(join(brandBookDir, "guia-leve-meu-cabelo-mais.pdf"), join(root, "public", "downloads", "guia-leve-meu-cabelo-mais.pdf"));
await cp(join(deckDir, "apresentacao-meu-cabelo-mais.pdf"), join(root, "public", "downloads", "apresentacao-meu-cabelo-mais.pdf"));
console.log("PDFs e screenshots exportados.");
