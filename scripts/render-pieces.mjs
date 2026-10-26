// Peças gráficas digitais (redes sociais, e-mail, Open Graph) compostas em HTML com os vetores,
// fontes OFL e imagens do projeto, capturadas em PNG pelo Chromium.
// Uso: node scripts/render-pieces.mjs <post|story|carrossel|email|og> <saida.png>
import { mkdir, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { pathToFileURL } from "node:url";
import { chromium } from "@playwright/test";

const root = process.cwd();
const [piece, output] = process.argv.slice(2);
const url = (/** @type {string} */ p) => pathToFileURL(join(root, p)).href;
const R = (/** @type {string} */ p) => url(`assets/renders/${p}.png`);
const portrait = url("assets/photography/generated/editorial-cachos.png");

const base = `
@font-face { font-family: "Bodoni Moda"; src: url("${url("public/fonts/bodoni-moda.woff2")}"); font-weight: 400 900; }
@font-face { font-family: "Bodoni Moda"; src: url("${url("public/fonts/bodoni-moda-italic.woff2")}"); font-style: italic; font-weight: 400 900; }
@font-face { font-family: "Lato"; src: url("${url("public/fonts/lato-300.woff2")}"); font-weight: 300; }
@font-face { font-family: "Lato"; src: url("${url("public/fonts/lato-400.woff2")}"); font-weight: 400; }
@font-face { font-family: "Lato"; src: url("${url("public/fonts/lato-700.woff2")}"); font-weight: 700; }
* { box-sizing: border-box; margin: 0; }
body { width: var(--w); height: var(--h); overflow: hidden; font-family: Lato, sans-serif; color: #1d2027; background: #eeeae2; -webkit-font-smoothing: antialiased; }
.serif { font-family: "Bodoni Moda", serif; font-weight: 400; letter-spacing: -.02em; }
.label { font: 700 22px/1 Lato; letter-spacing: .22em; text-transform: uppercase; }
.cover { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.frame { position: relative; width: var(--w); height: var(--h); overflow: hidden; }
`;

/** @type {Record<string, { w: number, h: number, html: string }>} */
const pieces = {
  post: { w: 1080, h: 1350, html: `
<div class="frame" style="background:#eeeae2">
  <img class="cover" src="${portrait}" style="height:930px;object-position:50% 28%">
  <img src="${url("public/brand/monograma-perola.svg")}" style="position:absolute;right:56px;top:56px;width:84px">
  <div style="position:absolute;left:72px;right:72px;bottom:70px">
    <p class="label" style="color:#545b66;margin-bottom:28px">Meu Cabelo Mais</p>
    <h1 class="serif" style="font-size:86px;line-height:1">Seu cabelo.<br><em>Seu reconhecer</em></h1>
  </div>
</div>` },
  story: { w: 1080, h: 1920, html: `
<div class="frame" style="background:#1d2027;color:#eeeae2">
  <img class="cover" src="${portrait}" style="object-position:58% 30%">
  <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgb(29 32 39/.15) 30%,rgb(29 32 39/.92) 78%)"></div>
  <img src="${url("public/brand/monograma-perola.svg")}" style="position:absolute;left:50%;transform:translateX(-50%);top:120px;width:110px">
  <div style="position:absolute;left:90px;right:90px;bottom:250px">
    <p class="label" style="opacity:.8;margin-bottom:36px">Uma nova identidade</p>
    <h1 class="serif" style="font-size:112px;line-height:.98">Mais de você,<br><em style="color:#c3d4d8">em cada fio</em></h1>
  </div>
  <div style="position:absolute;left:90px;right:90px;bottom:110px;display:flex;justify-content:space-between;align-items:center;border-top:1px solid rgb(238 234 226/.25);padding-top:36px">
    <span class="label" style="font-size:20px;opacity:.75">Conceito em aprovação</span>
    <img src="${url("public/brand/wordmark-fundo-escuro.svg")}" style="height:40px">
  </div>
</div>` },
  carrossel: { w: 3240, h: 1350, html: `
<div class="frame" style="display:grid;grid-template-columns:repeat(3,1080px)">
  <section style="position:relative;background:#1d2027 url('${url("public/brand/padrao.svg")}') 0 0 / 190px auto repeat;color:#eeeae2;display:grid;place-items:center">
    <div style="position:relative;text-align:center;display:grid;gap:56px;justify-items:center;background:radial-gradient(closest-side,#1d2027 60%,transparent);padding:120px">
      <img src="${url("public/brand/logo-fundo-escuro.svg")}" style="width:430px">
      <p class="label" style="opacity:.75">01 · Conheça a marca</p>
    </div>
  </section>
  <section style="position:relative;background:#eeeae2;padding:110px 90px;display:flex;flex-direction:column;justify-content:space-between">
    <p class="label" style="color:#545b66">02 · O nome</p>
    <div style="display:grid;gap:44px">${[["Meu", "proximidade e autonomia"], ["Cabelo", "o território de cuidado"], ["Mais", "expressão, presença, escolha"]].map(([a, b]) => `<div style="border-top:1px solid rgb(29 32 39/.15);padding-top:32px"><h2 class="serif" style="font-size:104px;line-height:1">${a}</h2><p style="font:300 34px/1.4 Lato;color:#545b66;margin-top:10px">${b}</p></div>`).join("")}</div>
    <img src="${url("public/brand/monograma-principal.svg")}" style="width:90px;align-self:flex-end">
  </section>
  <section style="position:relative;color:#eeeae2">
    <img class="cover" src="${R("02-letreiro-noturno")}" style="object-position:64% 100%">
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,rgb(17 19 24/.9),rgb(17 19 24/0) 45%)"></div>
    <div style="position:absolute;left:90px;right:90px;top:110px">
      <p class="label" style="opacity:.8;margin-bottom:30px">03 · A assinatura</p>
      <h2 class="serif" style="font-size:70px;line-height:1">Presença começa <em>em si</em></h2>
    </div>
  </section>
</div>` },
  email: { w: 2000, h: 1250, html: `
<div class="frame" style="background:linear-gradient(135deg,#d8d4c9,#c3d4d8);display:grid;place-items:center">
  <div style="width:1480px;background:#fff;border-radius:18px;box-shadow:0 60px 120px -40px rgb(29 32 39/.45);overflow:hidden">
    <div style="height:64px;background:#f2f1ee;display:flex;align-items:center;gap:12px;padding:0 28px;border-bottom:1px solid #e3e1dc">${["#e2b4ab", "#e6d3a7", "#b7d0b5"].map((c) => `<i style="width:16px;height:16px;border-radius:50%;background:${c}"></i>`).join("")}<span style="margin-left:24px;font:400 22px Lato;color:#7a7f88">Nova mensagem</span></div>
    <div style="padding:56px 72px 64px;font:400 26px/1.6 Lato;color:#3a3f48">
      <p style="color:#9aa0a8;font-size:22px;border-bottom:1px solid #eee;padding-bottom:18px;margin-bottom:36px">Assunto: Proposta de identidade</p>
      <p>Olá,</p><p style="margin-top:18px">Compartilhamos a seguir a proposta de identidade para sua avaliação.</p><p style="margin-top:18px">Com cuidado,</p>
      <table style="margin-top:56px;border-collapse:collapse"><tr>
        <td style="padding-right:44px;border-right:1px solid #d8d4c9;vertical-align:middle"><img src="${url("public/brand/monograma-principal.svg")}" style="width:96px;display:block"></td>
        <td style="padding-left:44px;vertical-align:middle">
          <p class="serif" style="font-size:44px;color:#1d2027;line-height:1.1">Nome Completo</p>
          <p class="label" style="font-size:16px;color:#688494;margin-top:12px">Função · a confirmar</p>
          <img src="${url("public/brand/wordmark.svg")}" style="height:34px;margin-top:26px;display:block">
          <p style="font-size:20px;color:#9aa0a8;margin-top:14px">Telefone, e-mail e endereço a confirmar com a cliente</p>
        </td></tr></table>
    </div>
  </div>
</div>` },
  og: { w: 1200, h: 630, html: `
<div class="frame" style="display:grid;grid-template-columns:520px 1fr;background:#1d2027;color:#eeeae2">
  <div style="padding:70px 60px;display:flex;flex-direction:column;justify-content:space-between">
    <img src="${url("public/brand/assinatura-horizontal-fundo-escuro.svg")}" style="width:340px">
    <div><p class="label" style="font-size:15px;opacity:.75;margin-bottom:22px">Proposta de identidade</p><h1 class="serif" style="font-size:60px;line-height:1.02">Uma marca para se <em style="color:#c3d4d8">reconhecer</em></h1></div>
  </div>
  <div style="position:relative"><img class="cover" src="${url("public/images/hero-letreiro-1920.webp")}" style="object-position:72% 50%"></div>
</div>` }
};

const spec = pieces[piece];
if (!spec) throw new Error(`Peça desconhecida: ${piece}`);
const file = join(root, "assets/renders/.cache", `peca-${piece}.html`);
await mkdir(dirname(file), { recursive: true });
await writeFile(file, `<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>${base}:root{--w:${spec.w}px;--h:${spec.h}px}</style></head><body>${spec.html}</body></html>`);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: spec.w, height: spec.h }, deviceScaleFactor: piece === "og" ? 1 : piece === "carrossel" ? 1 : 2 });
await page.goto(pathToFileURL(file).href, { waitUntil: "networkidle" });
await page.evaluate(() => document.fonts.ready);
const broken = await page.evaluate(() => [...document.images].filter((i) => !i.naturalWidth).map((i) => i.src));
if (broken.length) throw new Error(`Imagens ausentes em ${piece}: ${broken.join(", ")}`);
await mkdir(dirname(output), { recursive: true });
await page.screenshot({ path: output, type: output.endsWith(".jpg") ? "jpeg" : "png", ...(output.endsWith(".jpg") ? { quality: 88 } : {}) });
await browser.close();
console.log(`${piece} → ${output}`);
