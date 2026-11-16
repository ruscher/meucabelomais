// Peças gráficas digitais (redes sociais, e-mail, Open Graph) compostas em HTML com os vetores da nova
// marca MCM, fontes OFL e renders do projeto, capturadas em PNG pelo Chromium.
// Uso: node scripts/render-pieces.mjs <post|story|carrossel|email|og> <saida.png> [feminino-claro|masculino-azul|institucional]
// Cores: somente tokens de src/content/paleta.mjs.
import { launch } from "./lib/browser.mjs";
import { access, mkdir, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";
import { pathToFileURL } from "node:url";
import { DERIVADOS, PALETA, mix } from "../src/content/paleta.mjs";

const root = process.cwd();
const [piece, output, universo = "masculino-azul"] = process.argv.slice(2);
const url = (/** @type {string} */ p) => pathToFileURL(join(root, p)).href;
const exists = (/** @type {string} */ p) => access(join(root, p)).then(() => true, () => false);
/** Render do catálogo (assets/renders) se existir; senão, o JPG de entrega. @param {string} slug */
const R = async (slug) => (await exists(`assets/renders/${slug}.png`)) ? url(`assets/renders/${slug}.png`) : url(`deliverables/mockups/${slug}.jpg`);
const portrait = url("assets/photography/generated/editorial-cachos.png");
const brand = (/** @type {string} */ n) => url(`public/brand/${n}.svg`);

const H = Object.fromEntries(Object.entries(PALETA).map(([k, v]) => [k, v.hex]));
const D = Object.fromEntries(Object.entries(DERIVADOS).map(([k, v]) => [k, v.hex]));
/** Tema por universo: fundo, texto, secundário, acento e arquivos de marca. */
const TEMAS = {
  "feminino-claro": { fundo: D.marfim, sup: H.champagne, texto: H.petroleo, sec: D.taupeTexto, acento: H.terracota, linha: D.champagneBorda,
    logo: "mcm-feminino-claro", mono: "mcm-monograma-feminino-claro", word: "mcm-wordmark-feminino-claro", hor: "mcm-horizontal-feminino-claro" },
  "masculino-azul": { fundo: H.petroleo, sup: D.petroleoNoite, texto: H.champagne, sec: mix(H.champagne, H.petroleo, 0.22), acento: D.bronzeLuz, linha: D.petroleoBorda,
    logo: "mcm-masculino-azul", mono: "mcm-monograma-masculino-azul", word: "mcm-wordmark-masculino-azul", hor: "mcm-horizontal-masculino-azul" },
  institucional: { fundo: H.champagne, sup: D.areiaClara, texto: H.petroleo, sec: D.taupeTexto, acento: H.bronze, linha: D.champagneBorda,
    logo: "mcm-institucional", mono: "mcm-monograma-institucional", word: "mcm-wordmark-institucional", hor: "mcm-horizontal-institucional" }
};
const T = TEMAS[/** @type {keyof typeof TEMAS} */ (universo)];
if (!T) throw new Error(`Universo desconhecido: ${universo}`);
const azul = TEMAS["masculino-azul"];
const claro = TEMAS["feminino-claro"];

const base = `
@font-face { font-family: "Bodoni Moda"; src: url("${url("public/fonts/bodoni-moda.woff2")}"); font-weight: 400 900; }
@font-face { font-family: "Bodoni Moda"; src: url("${url("public/fonts/bodoni-moda-italic.woff2")}"); font-style: italic; font-weight: 400 900; }
@font-face { font-family: "Lato"; src: url("${url("public/fonts/lato-300.woff2")}"); font-weight: 300; }
@font-face { font-family: "Lato"; src: url("${url("public/fonts/lato-400.woff2")}"); font-weight: 400; }
@font-face { font-family: "Lato"; src: url("${url("public/fonts/lato-700.woff2")}"); font-weight: 700; }
* { box-sizing: border-box; margin: 0; }
body { width: var(--w); height: var(--h); overflow: hidden; font-family: Lato, sans-serif; color: ${T.texto}; background: ${T.fundo}; -webkit-font-smoothing: antialiased; }
.serif { font-family: "Bodoni Moda", serif; font-weight: 400; letter-spacing: -.02em; }
.label { font: 700 22px/1 Lato; letter-spacing: .22em; text-transform: uppercase; }
.cover { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
.frame { position: relative; width: var(--w); height: var(--h); overflow: hidden; }
.estrela { display:inline-block; width:22px; height:22px; background:${T.acento}; clip-path:polygon(50% 0,60% 40%,100% 50%,60% 60%,50% 100%,40% 60%,0 50%,40% 40%); }
`;
// Filete com estrela central, como o ornamento da marca (tom do acento do universo).
const ornamento = (/** @type {string} */ cor, largura = 420) => `<div style="display:flex;align-items:center;gap:18px;width:${largura}px">
  <i style="flex:1;height:2px;background:linear-gradient(90deg,transparent,${cor})"></i><span class="estrela" style="background:${cor}"></span><i style="flex:1;height:2px;background:linear-gradient(270deg,transparent,${cor})"></i></div>`;

/** @type {Record<string, () => Promise<{ w: number, h: number, html: string }>>} */
const pieces = {
  post: async () => ({ w: 1080, h: 1350, html: `
<div class="frame" style="background:${T.fundo}">
  <img class="cover" src="${portrait}" style="height:900px;object-position:50% 28%">
  <div style="position:absolute;left:0;right:0;top:820px;height:80px;background:linear-gradient(180deg,transparent,${T.fundo})"></div>
  <img src="${brand(T.mono)}" style="position:absolute;right:56px;top:52px;width:120px;filter:drop-shadow(0 6px 18px rgb(0 0 0/.25))">
  <div style="position:absolute;left:72px;right:72px;bottom:72px">
    <img src="${brand(T.word)}" style="height:42px;display:block;margin-bottom:34px">
    <h1 class="serif" style="font-size:84px;line-height:1;color:${T.texto}">${universo === "masculino-azul" ? "Presença<br><em style=\"color:" + T.acento + "\">começa em si</em>" : "Seu cabelo.<br><em style=\"color:" + T.acento + "\">Seu reconhecer</em>"}</h1>
    <div style="margin-top:36px">${ornamento(T.acento, 360)}</div>
  </div>
</div>` }),
  story: async () => ({ w: 1080, h: 1920, html: `
<div class="frame" style="background:${T.fundo};color:${T.texto}">
  <img class="cover" src="${portrait}" style="object-position:58% 30%">
  <div style="position:absolute;inset:0;background:linear-gradient(180deg,${T.fundo}22 25%,${T.fundo}f2 74%)"></div>
  <img src="${brand(T.mono)}" style="position:absolute;left:50%;transform:translateX(-50%);top:110px;width:170px">
  <div style="position:absolute;left:90px;right:90px;bottom:270px">
    <p class="label" style="color:${T.sec};margin-bottom:36px">Uma nova identidade</p>
    <h1 class="serif" style="font-size:108px;line-height:.98">Mais de você,<br><em style="color:${T.acento}">em cada fio</em></h1>
  </div>
  <div style="position:absolute;left:90px;right:90px;bottom:110px;display:flex;justify-content:space-between;align-items:center;border-top:1px solid ${T.linha};padding-top:36px">
    <span class="label" style="font-size:20px;color:${T.sec}">Conceito em aprovação</span>
    <img src="${brand(T.word)}" style="height:38px">
  </div>
</div>` }),
  carrossel: async () => ({ w: 3240, h: 1350, html: `
<div class="frame" style="display:grid;grid-template-columns:repeat(3,1080px)">
  <section style="position:relative;background:${azul.fundo};display:grid;place-items:center">
    <div style="text-align:center;display:grid;gap:64px;justify-items:center">
      <img src="${brand(azul.logo)}" style="width:560px">
      <p class="label" style="color:${azul.sec}">01 · Uma marca, dois universos</p>
    </div>
  </section>
  <section style="position:relative;background:${claro.fundo};color:${claro.texto};padding:110px 90px;display:flex;flex-direction:column;justify-content:space-between">
    <p class="label" style="color:${claro.sec}">02 · O nome</p>
    <div style="display:grid;gap:44px">${[["Meu", "proximidade e autonomia", claro.texto], ["Cabelo", "o território de cuidado", H.terracota], ["Mais", "expressão, presença, escolha", claro.texto]].map(([a, b, c]) => `<div style="border-top:1px solid ${claro.linha};padding-top:32px"><h2 class="serif" style="font-size:104px;line-height:1;color:${c}">${a}</h2><p style="font:300 34px/1.4 Lato;color:${claro.sec};margin-top:10px">${b}</p></div>`).join("")}</div>
    <img src="${brand(claro.mono)}" style="width:120px;align-self:flex-end">
  </section>
  <section style="position:relative;color:${H.champagne}">
    <img class="cover" src="${await R("b03-letreiro-noturno")}" style="object-position:60% 50%">
    <div style="position:absolute;inset:0;background:linear-gradient(180deg,${D.petroleoNoite}f0,${D.petroleoNoite}00 45%)"></div>
    <div style="position:absolute;left:90px;right:90px;top:110px">
      <p class="label" style="color:${D.bronzeLuz};margin-bottom:30px">03 · A assinatura</p>
      <h2 class="serif" style="font-size:70px;line-height:1">Presença começa <em>em si</em></h2>
    </div>
  </section>
</div>` }),
  email: async () => ({ w: 2000, h: 1250, html: `
<div class="frame" style="background:linear-gradient(135deg,${H.champagne},${H.nude});display:grid;place-items:center">
  <div style="width:1480px;background:#fff;border-radius:18px;box-shadow:0 60px 120px -40px ${H.petroleo}80;overflow:hidden">
    <div style="height:64px;background:${D.marfim};display:flex;align-items:center;gap:12px;padding:0 28px;border-bottom:1px solid ${D.champagneBorda}">${[H.terracota, H.bronze, H.nude].map((c) => `<i style="width:16px;height:16px;border-radius:50%;background:${c}"></i>`).join("")}<span style="margin-left:24px;font:400 22px Lato;color:${D.taupeTexto}">Nova mensagem</span></div>
    <div style="padding:56px 72px 64px;font:400 26px/1.6 Lato;color:${H.petroleo}">
      <p style="color:${D.taupeTexto};font-size:22px;border-bottom:1px solid ${D.areiaClara};padding-bottom:18px;margin-bottom:36px">Assunto: Proposta de identidade</p>
      <p>Olá,</p><p style="margin-top:18px">Compartilhamos a seguir a proposta de identidade para sua avaliação.</p><p style="margin-top:18px">Com cuidado,</p>
      <table style="margin-top:56px;border-collapse:collapse"><tr>
        <td style="padding-right:44px;border-right:1px solid ${D.champagneBorda};vertical-align:middle"><img src="${brand("mcm-monograma-feminino-claro")}" style="width:130px;display:block"></td>
        <td style="padding-left:44px;vertical-align:middle">
          <p class="serif" style="font-size:44px;color:${H.petroleo};line-height:1.1">[Nome completo]</p>
          <p class="label" style="font-size:16px;color:${H.terracota};margin-top:12px">[Função a confirmar]</p>
          <img src="${brand("mcm-wordmark-feminino-claro")}" style="height:34px;margin-top:26px;display:block">
          <p style="font-size:20px;color:${D.taupeTexto};margin-top:14px">[Telefone, e-mail e endereço a confirmar com a cliente]</p>
        </td></tr></table>
    </div>
  </div>
</div>` }),
  og: async () => ({ w: 1200, h: 630, html: `
<div class="frame" style="display:grid;grid-template-columns:560px 1fr;background:${azul.fundo};color:${H.champagne}">
  <div style="padding:64px 56px;display:flex;flex-direction:column;justify-content:space-between">
    <img src="${brand(azul.hor)}" style="width:400px">
    <div><p class="label" style="font-size:15px;color:${azul.sec};margin-bottom:22px">Proposta de identidade</p><h1 class="serif" style="font-size:58px;line-height:1.02">Uma marca para se <em style="color:${D.bronzeLuz}">reconhecer</em></h1></div>
  </div>
  <div style="position:relative"><img class="cover" src="${await R("b02-letreiro-azul-dia")}" style="object-position:55% 50%"></div>
</div>` })
};

const make = pieces[piece];
if (!make) throw new Error(`Peça desconhecida: ${piece}`);
const spec = await make();
const file = join(root, "assets/renders/.cache", `peca-${piece}-${universo}.html`);
await mkdir(dirname(file), { recursive: true });
await writeFile(file, `<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>${base}:root{--w:${spec.w}px;--h:${spec.h}px}</style></head><body>${spec.html}</body></html>`);
const browser = await launch();
const page = await browser.newPage({ viewport: { width: spec.w, height: spec.h }, deviceScaleFactor: piece === "og" || piece === "carrossel" ? 1 : 2 });
await page.goto(pathToFileURL(file).href, { waitUntil: "networkidle" });
await page.evaluate(() => document.fonts.ready);
const broken = await page.evaluate(() => [...document.images].filter((i) => !i.naturalWidth).map((i) => i.src));
if (broken.length) throw new Error(`Imagens ausentes em ${piece}: ${broken.join(", ")}`);
await mkdir(dirname(output), { recursive: true });
await page.screenshot({ path: output, type: output.endsWith(".jpg") ? "jpeg" : "png", ...(output.endsWith(".jpg") ? { quality: 88 } : {}) });
await browser.close();
console.log(`${piece} (${universo}) → ${output}`);
