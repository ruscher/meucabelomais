// Templates do showroom e da landing conceito. Executados em Node no build (scripts/build-site.mjs):
// o HTML sai pronto, não indexável, e utilizável sem JavaScript.
import { CORES, DECISOES, ENTREGAVEIS, ESSENCIA, INSTITUCIONAL, PERSONALIDADE, PROJETO, PROXIMOS_PASSOS, SIMBOLO, STATUS, TAGLINES, TIPOGRAFIA, UNIVERSOS, VOZ } from "./content/marca.mjs";
import { DERIVADOS, PARES, nomeDaCor } from "./content/paleta.mjs";
import { manualPages } from "./content/manual.mjs";
import { slides } from "./content/deck.mjs";
import { UNIVERSO_ROTULO, disponiveis, escolher, esc, imagem, item, mockupFigure, mockupImg, status, universo } from "./content/util.mjs";

export { mockupImg };

/** @typedef {import("./content/util.mjs").Mockup} Mockup */
/** @typedef {import("./content/util.mjs").Ctx} Ctx */

const NAV = [["/apresentacao/", "Apresentação"], ["/manual/", "Manual"], ["/aplicacoes/", "Aplicações"], ["/decisoes/", "Aprovação"], ["/landing-conceito/", "Landing"]];

/** Logo em duas cores, trocado pelo universo ativo (CSS .so-claro/.so-azul). */
const logoDuplo = (/** @type {string} */ base, /** @type {string} */ alt, /** @type {number} */ w, /** @type {number} */ h, extra = "") =>
  `<img class="so-azul" src="/brand/${base}-masculino-azul.svg" alt="${alt}" width="${w}" height="${h}" ${extra}><img class="so-claro" src="/brand/${base}-feminino-claro.svg" alt="${alt}" width="${w}" height="${h}" ${extra}>`;

export function layout(/** @type {{ page: string, path: string, title: string, description: string, body: string, extraHead?: string, universo?: "claro"|"azul" }} */ o) {
  return `<!doctype html>
<html lang="pt-BR" data-page="${o.page}" data-universo="${o.universo ?? "azul"}" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(o.title)}</title>
<meta name="description" content="${esc(o.description)}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#244050">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="${esc(o.title)}">
<meta property="og:description" content="${esc(o.description)}">
<meta property="og:image" content="/brand/open-graph.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/brand/favicon.ico" sizes="48x48">
<link rel="icon" href="/brand/icone.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/brand/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/fonts/bodoni-moda.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/lato-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/tokens.css">
<link rel="stylesheet" href="/styles.css">
${o.extraHead ?? ""}
<script>(function(d){d.classList.replace("no-js","js");try{var u=localStorage.getItem("mcm-universo");if(u==="claro"||u==="azul")d.dataset.universo=u}catch(e){}})(document.documentElement)</script>
<script type="module" src="/site.js"></script>
</head>
<body>
<a class="skip-link" href="#conteudo">Ir para o conteúdo</a>
<header class="site-header">
  <a class="brand-link" href="/" aria-label="MeuCabeloMais — início">${logoDuplo("mcm-horizontal", "MeuCabeloMais", 210, 64)}</a>
  <div class="header-tools">
    <div class="universe-switch" role="group" aria-label="Universo visual">
      <button type="button" data-set-universo="claro" aria-pressed="false">Claro<span class="sr-only long"> — feminino</span></button>
      <button type="button" data-set-universo="azul" aria-pressed="true">Azul<span class="sr-only long"> — masculino</span></button>
    </div>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="menu-principal"><span></span><span></span><span></span><span class="sr-only">Abrir menu</span></button>
    <nav id="menu-principal" class="site-nav" aria-label="Navegação principal">
      ${NAV.map(([href, label]) => `<a href="${href}"${o.path === href ? ' aria-current="page"' : ""}>${label}</a>`).join("\n      ")}
    </nav>
  </div>
</header>
<main id="conteudo">
${o.body}
</main>
<footer class="site-footer">
  <div class="inner">
    <div><img src="/brand/mcm-horizontal-masculino-azul.svg" alt="MeuCabeloMais" width="210" height="64" loading="lazy"><p>Proposta da nova identidade em avaliação. Todas as aplicações são simulações conceituais, sujeitas à aprovação e à validação técnica de fornecedores.</p></div>
    <nav aria-label="Navegação do rodapé"><a href="/">Início</a>${NAV.map(([href, label]) => `<a href="${href}">${label}</a>`).join("")}</nav>
    <nav aria-label="Downloads"><a href="/downloads/manual-meu-cabelo-mais.pdf">Manual (PDF)</a><a href="/downloads/apresentacao-meu-cabelo-mais.pdf">Apresentação (PDF)</a><a href="/downloads/kit-institucional-meu-cabelo-mais.zip">Kit completo (ZIP)</a><a href="/downloads/kit-feminino-claro-meu-cabelo-mais.zip">Kit Claro (ZIP)</a><a href="/downloads/kit-masculino-azul-meu-cabelo-mais.zip">Kit Azul (ZIP)</a></nav>
    <p class="legal">${PROJETO.razao} · CNPJ informado pelo proprietário: ${PROJETO.cnpj} (uso público pendente de confirmação) · Showroom privado, não indexado, sem coleta de dados · Fontes Bodoni Moda e Lato sob SIL OFL · Imagens: renders 3D e peças gráficas próprias, identificadas em cada aplicação. Identidade anterior preservada na tag git identidade-v1.</p>
  </div>
</footer>
<dialog class="lightbox" aria-label="Aplicação ampliada">
  <div class="lightbox-bar"><span class="counter" aria-live="polite"></span><button class="icon-button" type="button" data-close aria-label="Fechar">×</button></div>
  <figure><img alt=""><figcaption><strong></strong><span></span></figcaption></figure>
  <button class="icon-button nav prev" type="button" data-prev aria-label="Imagem anterior">‹</button>
  <button class="icon-button nav next" type="button" data-next aria-label="Próxima imagem">›</button>
</dialog>
<div class="copy-toast" role="status" aria-live="polite"></div>
</body>
</html>
`;
}

function galleryCards(/** @type {Ctx} */ ctx, /** @type {Mockup[]} */ items, sizes = "(min-width: 1200px) 25vw, (min-width: 640px) 50vw, 100vw") {
  return items.map((m) => {
    const u = universo(m);
    return `<button class="gallery-card" type="button" data-gallery data-category="${m.categoria}" data-universo="${u}" data-src="/mockups/${m.slug}-1600.webp" data-title="${esc(m.titulo)}" data-caption="${esc(`${UNIVERSO_ROTULO[u]} · ${m.legenda} ${ctx.manifest.origens[m.origem] ?? ""} Simulação conceitual.`)}" aria-label="Ampliar: ${esc(m.titulo)} (${UNIVERSO_ROTULO[u]})"><span class="frame">${mockupImg(ctx, m.slug, { sizes })}</span><span class="meta"><strong>${esc(m.titulo)}</strong><span>${UNIVERSO_ROTULO[u]} · ${esc(ctx.manifest.categorias[m.categoria] ?? m.categoria)} · Conceito</span></span></button>`;
  }).join("");
}

const swatch = (/** @type {{nome:string,hex:string,papel:string,rgb?:string,hsl?:string,texto?:string}} */ c) =>
  `<button class="swatch" type="button" data-copy="${c.hex}" style="--sw:${c.hex};--sw-text:${c.texto}" aria-label="Copiar ${c.nome} ${c.hex}"><strong>${c.nome}</strong><span>${c.papel}<br><span class="code">${c.hex}${c.rgb ? ` · RGB ${c.rgb}` : ""}${c.hsl ? `<br>HSL ${c.hsl}` : ""}</span></span></button>`;

const tabelaPares = () => `<div class="table-wrap"><table class="pairs"><thead><tr><th scope="col">Amostra</th><th scope="col">Texto</th><th scope="col">Fundo</th><th scope="col">Contraste</th><th scope="col">Uso permitido</th></tr></thead><tbody>${PARES.map((p) => `<tr><td><span class="sample" style="color:${p.texto};background:${p.fundo}">Aa Cuidado</span></td><td>${nomeDaCor(p.texto)} <span class="note">${p.texto}</span></td><td>${nomeDaCor(p.fundo)} <span class="note">${p.fundo}</span></td><td>${p.razao.toFixed(2).replace(".", ",")}:1</td><td>${p.nivel}</td></tr>`).join("")}</tbody></table></div>`;

/** Mídia de um universo: mockup do universo, ou o logo sobre o fundo dele. */
const midiaUniverso = (/** @type {Ctx} */ ctx, /** @type {typeof UNIVERSOS[number]} */ u, preferir = /** @type {string[]} */ ([])) => {
  const [m] = escolher(ctx, { universo: /** @type {any} */ (u.esquema), preferir });
  return m ? `<div class="media">${mockupImg(ctx, m.slug, { sizes: "(min-width: 900px) 45vw, 100vw" })}</div>` : `<div class="media logo"><img src="/brand/mcm-${u.esquema}.svg" alt="Assinatura ${u.nome}" width="900" height="590" loading="lazy"></div>`;
};

/* ------------------------------------------------------------------ Início (showroom) */
export function landing(/** @type {Ctx} */ ctx) {
  const heroClaro = imagem(ctx, "hero-claro", [1280, 1920, 2880], { alt: "Simulação conceitual do universo claro com a marca MeuCabeloMais", eager: true });
  const heroAzul = imagem(ctx, "hero-azul", [1280, 1920, 2880], { alt: "Simulação conceitual do universo azul com a marca MeuCabeloMais", eager: true });
  const temFoto = !!(heroClaro && heroAzul);
  const destaque = [...escolher(ctx, { universo: "feminino-claro", n: 4 }), ...escolher(ctx, { universo: "masculino-azul", n: 4 })];
  const pares = disponiveis(ctx).filter((m) => m.par && universo(m) === "feminino-claro" && ctx.sizes[m.par]).slice(0, 4);
  const body = `
<section class="opening${temFoto ? "" : " no-photo"}" aria-labelledby="titulo-abertura">
  ${temFoto ? `<div class="bg so-claro">${heroClaro}</div><div class="bg so-azul">${heroAzul}</div><p class="hero-caption">Simulação conceitual · render 3D com o vetor da marca</p>` : `<div class="opening-mark">${logoDuplo("mcm", "MeuCabeloMais", 900, 590, 'fetchpriority="high"')}</div>`}
  <div class="inner opening-copy">
    <p class="eyebrow">Nova identidade · ${PROJETO.data} ${status("conceito")}</p>
    <h1 id="titulo-abertura">Uma marca. <em>Dois universos.</em></h1>
    <p class="lead">O monograma M–C–M atravessado pela mecha, reconstruído em vetor e vestido em duas atmosferas igualmente premium: <strong>Feminino — Claro</strong> e <strong>Masculino — Azul</strong>. Troque o universo no topo da página a qualquer momento.</p>
    <div class="actions"><a class="button fill" href="/apresentacao/">Ver a apresentação <span class="arrow" aria-hidden="true">→</span></a><a class="button" href="#universos">Comparar universos</a></div>
  </div>
</section>

<section class="section" id="nova-marca">
  <div class="inner">
    <div class="section-head reveal"><div><p class="eyebrow">A nova marca ${status("validado")}</p><h2 class="h2">Da imagem de referência ao vetor real.</h2></div><p class="lead">A arte recebida em PNG foi reconstruída em curvas Bézier: monograma, mecha, estrelas, filetes e o nome. Nenhuma imagem embutida, nenhuma fonte — o mesmo desenho em qualquer escala.</p></div>
    <figure class="figure reveal"><img src="/images/auditoria/nova-logo-comparacao.webp" alt="Painel com a referência PNG, o SVG reconstruído, o contorno do SVG sobre a referência e o mapa de diferenças" width="2030" height="1500" loading="lazy"><figcaption>Referência original (sem alteração) · SVG reconstruído na paleta oficial · contorno sobreposto · mapa de diferenças. Relatório completo em assets/brand/audit/verificacao-svg.md.</figcaption></figure>
    <div class="facts" style="margin-top:1.5rem">
      <div class="fact">${status("validado")}<h3>Fidelidade medida</h3><p>Silhueta coincide 93% com a referência (IoU); o wordmark, 98%. As diferenças são refinamentos declarados.</p></div>
      <div class="fact">${status("validado")}<h3>Três motores</h3><p>librsvg, Inkscape e Chromium renderizam o mesmo desenho, sem perda de traço.</p></div>
      <div class="fact">${status("validado")}<h3>Kit completo</h3><p>56 SVGs, PDF e EPS para fornecedores, PNG transparente, ícones e favicons.</p></div>
      <div class="fact">${status("pendente")}<h3>Aprovação da cliente</h3><p>A reconstrução é fiel, não literal: um PNG com luz e relevo não define cada curva sozinho.</p></div>
    </div>
  </div>
</section>

<section class="section raised" id="simbolo">
  <div class="inner anatomy">
    <div class="logo-stage reveal">${logoDuplo("mcm-monograma", "Monograma MCM com a mecha e a estrela", 700, 640, 'loading="lazy"')}<span class="tag">Monograma · leitura proposta</span></div>
    <div class="stack reveal"><p class="eyebrow">O símbolo ${status("conceito")}</p><h2 class="h2">M · C · M, atravessados por um fio.</h2>
      <ol>${SIMBOLO.map(([t, d]) => `<li><strong>${t}</strong><p>${d}</p></li>`).join("")}</ol>
      <p class="note">Interpretação criativa proposta para a narrativa da marca — não descreve origem histórica.</p></div>
  </div>
</section>

<section class="section" id="universos" aria-labelledby="titulo-universos">
  <div class="inner">
    <div class="section-head reveal"><div><p class="eyebrow">Dois universos · uma marca</p><h2 class="h2" id="titulo-universos">Muda a luz. A marca continua inteira.</h2></div><p class="lead">Mesmo vetor, mesmas proporções, mesma mecha. Cada universo troca cor, materiais e ambiente — nunca o símbolo. Os dois ficam sempre disponíveis para qualquer pessoa.</p></div>
    <div class="universes">${UNIVERSOS.map((u) => `<article class="universe tema-${u.id}" aria-labelledby="u-${u.id}">
      <div class="logo-stage" style="min-height:auto;padding:2.5rem 1rem"><img src="/brand/mcm-${u.esquema}.svg" alt="Assinatura MeuCabeloMais — ${u.nome}" width="900" height="590" loading="lazy"></div>
      <p class="eyebrow">${status("conceito")}</p><h3 class="h3" id="u-${u.id}">${u.nome}</h3><p>${u.resumo}</p>
      <div class="chips" aria-label="Cores principais">${u.cores.map((c) => `<span style="--c:${c}" title="${nomeDaCor(c)} ${c}"></span>`).join("")}</div>
      <ul>${u.materiais.map((m) => `<li>${m}</li>`).join("")}</ul>
      ${midiaUniverso(ctx, u)}
      <div class="actions"><button class="button" type="button" data-set-universo="${u.id}">Navegar no universo ${u.curto}</button></div>
    </article>`).join("")}</div>
    <div class="cards" style="margin-top:1.5rem">${INSTITUCIONAL.regras.map(([t, d]) => `<div class="card"><h3>${t}</h3><p>${d}</p></div>`).join("")}</div>
  </div>
</section>

<section class="section sunken" id="institucional">
  <div class="inner split">
    <div class="logo-duo reveal"><div class="logo-stage tema-claro"><img src="/brand/mcm-institucional.svg" alt="Assinatura institucional em bronze sobre champagne" width="900" height="590" loading="lazy"><span class="tag">Sobre champagne</span></div><div class="logo-stage tema-azul"><img src="/brand/mcm-institucional.svg" alt="Assinatura institucional em bronze sobre azul-petróleo" width="900" height="590" loading="lazy"><span class="tag">Sobre petróleo</span></div></div>
    <div class="stack reveal"><p class="eyebrow">Assinatura institucional ${status("conceito")}</p><h2 class="h2">O bronze é o que os dois universos têm em comum.</h2><p class="lead">${INSTITUCIONAL.resumo}</p></div>
  </div>
</section>

<section class="section" id="cores">
  <div class="inner">
    <div class="section-head reveal"><div><p class="eyebrow">Paleta oficial · seis cores</p><h2 class="h2">Petróleo, bronze e a pele do papel.</h2></div><p class="lead">Os seis HEX são prescritivos e aparecem com a grafia exata em todos os arquivos. Tons de fundo, borda e brilho são derivados com fórmula registrada. Clique para copiar.</p></div>
    <div class="swatches reveal">${CORES.map(swatch).join("")}</div>
    <p class="eyebrow" style="margin:2.5rem 0 1rem">Tons auxiliares derivados ${status("conceito")}</p>
    <div class="swatches">${Object.values(DERIVADOS).slice(0, 8).map((d) => swatch({ nome: d.formula, hex: d.hex, papel: d.uso, texto: ["#F7F1E9", "#F0E4D7", "#CCBAAA", "#C9A486", "#F3EAE0"].includes(d.hex) ? "#244050" : "#EAD9C6" })).join("")}</div>
    <h3 class="h3" style="margin:3rem 0 1rem">Contraste verificado (WCAG 2.2)</h3>
    ${tabelaPares()}
    <p class="note" style="margin-top:.75rem">Bronze sobre petróleo e sobre champagne não atinge contraste para texto: use-o em ornamentos, logotipo e detalhes. Para links e texto, use os derivados indicados.</p>
  </div>
</section>

<section class="section tight raised" id="tipografia">
  <div class="inner">
    <div class="type-specimens reveal">
      <div class="specimen"><p class="eyebrow">Bodoni Moda · títulos · OFL</p><p class="big">Aa <span class="serif-italic">Mais</span></p><p>${TIPOGRAFIA[1].uso}</p></div>
      <div class="specimen"><p class="eyebrow">Lato · texto e interface · OFL</p><p class="sans-big">Cuidado, presença e escolha.</p><p>${TIPOGRAFIA[2].uso} ${TIPOGRAFIA[0].uso}</p></div>
    </div>
  </div>
</section>

<section class="section" id="aplicacoes">
  <div class="inner">
    <div class="section-head reveal"><div><p class="eyebrow">Aplicações · simulações conceituais</p><h2 class="h2">Do letreiro ao cartão, nos dois universos.</h2></div><p class="lead">${disponiveis(ctx).length} aplicações em arquitetura, papelaria, embalagens, vestuário e digital. Nenhuma representa instalação ou produto existente.</p></div>
    ${destaque.length ? `<div class="gallery">${galleryCards(ctx, destaque)}</div>` : '<p class="empty-note">As simulações estão sendo renderizadas com a nova marca.</p>'}
    <div class="actions" style="margin-top:2.5rem"><a class="button fill" href="/aplicacoes/">Ver todas as aplicações <span class="arrow" aria-hidden="true">→</span></a></div>
  </div>
</section>

${pares.length ? `<section class="section raised" id="comparativo">
  <div class="inner">
    <div class="section-head reveal"><div><p class="eyebrow">Mesma peça, outro universo</p><h2 class="h2">Diferença de ambiente e cor, não de símbolo.</h2></div></div>
    <div class="stack" style="--stack:2rem">${pares.map((m) => { const p = /** @type {Mockup} */ (item(ctx, /** @type {string} */ (m.par))); return `<div class="compare reveal"><figure>${mockupImg(ctx, m.slug, { sizes: "(min-width: 720px) 50vw, 100vw" })}<figcaption>${esc(m.titulo)} · Feminino — Claro</figcaption></figure><figure>${mockupImg(ctx, p.slug, { sizes: "(min-width: 720px) 50vw, 100vw" })}<figcaption>${esc(p.titulo)} · Masculino — Azul</figcaption></figure></div>`; }).join("")}</div>
  </div>
</section>` : ""}

<section class="section" id="voz">
  <div class="inner split">
    <div class="stack reveal"><p class="eyebrow">Voz ${status("conceito")}</p><h2 class="h2">Clara, calma, próxima e precisa.</h2><p class="lead">A marca nunca promete resultado. Ela convida, explica e respeita o tempo de cada pessoa.</p>
      <ul class="steps" style="margin-top:2rem">${PERSONALIDADE.map(([a, b]) => `<li><span><strong>${a}</strong><span>${b}</span></span></li>`).join("")}</ul></div>
    <div class="stack reveal"><p class="eyebrow">Taglines propostas ${status("pendente")}</p>
      <ul class="steps">${TAGLINES.map((t) => `<li><span><strong class="serif-italic">${t}</strong></span></li>`).join("")}</ul>
      <p class="note">Evitar: ${VOZ.evitar.join(", ")}.</p><p class="quote" style="font-size:var(--fs-xl)">${ESSENCIA.frase}</p></div>
  </div>
</section>

<section class="section sunken" id="proximos-passos">
  <div class="inner split">
    <div class="stack reveal"><p class="eyebrow">Próximos passos</p><h2 class="h2">Decisões simples para seguir adiante.</h2><p class="lead">O que falta depende de escolhas e informações que só a cliente pode dar.</p><div class="actions"><a class="button fill" href="/decisoes/">Abrir painel de aprovação <span class="arrow" aria-hidden="true">→</span></a></div></div>
    <ol class="steps reveal">${PROXIMOS_PASSOS.map(([a, b]) => `<li><span><strong>${a}</strong><span>${b}</span></span></li>`).join("")}</ol>
  </div>
</section>

<section class="section" id="downloads">
  <div class="inner">
    <div class="section-head reveal"><div><p class="eyebrow">Entregáveis</p><h2 class="h2">Tudo o que acompanha a proposta.</h2></div></div>
    <div class="downloads">${ENTREGAVEIS.map(([t, d, href]) => `<a class="download" href="${href}"><h3>${t}</h3><p>${d}</p><span class="link">${href.endsWith("/") ? "Abrir" : "Baixar"}</span></a>`).join("")}</div>
  </div>
</section>`;
  return layout({ page: "inicio", path: "/", title: "MeuCabeloMais — nova identidade", description: "Showroom da nova identidade MeuCabeloMais: monograma MCM reconstruído em vetor, universos Feminino — Claro e Masculino — Azul, paleta, aplicações e aprovação.", body });
}

/* ------------------------------------------------------------------ Aplicações */
export function aplicacoes(/** @type {Ctx} */ ctx) {
  const items = disponiveis(ctx);
  const universos = /** @type {const} */ (["feminino-claro", "masculino-azul", "institucional"]);
  const porU = Object.fromEntries(universos.map((u) => [u, items.filter((i) => universo(i) === u).length]));
  const porC = Object.fromEntries(Object.keys(ctx.manifest.categorias).map((c) => [c, items.filter((i) => i.categoria === c).length]));
  const body = `
<section class="page-intro inner">
  <p class="breadcrumbs">Catálogo · ${items.length} aplicações ${status("conceito")}</p>
  <h1>A marca em escala real.</h1>
  <p class="lead">Cada cena foi construída sem marca e recebeu o vetor verdadeiro depois — como geometria 3D importada dos SVGs ou como textura gerada dos mesmos arquivos. Origem e universo aparecem ao ampliar.</p>
  <div class="counter-row">${universos.map((u) => `<div><strong>${porU[u]}</strong><span>${UNIVERSO_ROTULO[u]}</span></div>`).join("")}</div>
</section>
<section class="section" style="padding-top:0">
  <div class="inner">
    <div class="notice" style="margin-bottom:2rem">${status("conceito")}<p>Simulações para avaliação de linguagem. Medidas, materiais, fixações e textos legais precisam de validação com fornecedores antes de qualquer produção.</p></div>
    <div class="filter-group"><p class="eyebrow" id="f-universo">Universo</p><div class="filters" role="group" aria-labelledby="f-universo"><button class="filter" type="button" data-filter-kind="universo" data-filter="todos" aria-pressed="true">Todos<span class="count">${items.length}</span></button>${universos.map((u) => `<button class="filter" type="button" data-filter-kind="universo" data-filter="${u}" aria-pressed="false">${UNIVERSO_ROTULO[u]}<span class="count">${porU[u]}</span></button>`).join("")}</div></div>
    <div class="filter-group"><p class="eyebrow" id="f-categoria">Suporte</p><div class="filters" role="group" aria-labelledby="f-categoria"><button class="filter" type="button" data-filter-kind="categoria" data-filter="todos" aria-pressed="true">Todos</button>${Object.entries(ctx.manifest.categorias).map(([k, v]) => `<button class="filter" type="button" data-filter-kind="categoria" data-filter="${k}" aria-pressed="false">${v}<span class="count">${porC[k]}</span></button>`).join("")}</div></div>
    <p class="sr-only" aria-live="polite" data-filter-status></p>
    ${items.length ? `<div class="gallery">${galleryCards(ctx, items)}</div>` : '<p class="empty-note">As simulações estão sendo renderizadas com a nova marca.</p>'}
    <div class="cards" style="margin-top:3rem">${Object.entries(ctx.manifest.origens).map(([k, v]) => `<div class="card"><p class="eyebrow">${k === "render-3d" ? "Render 3D" : k === "ia-composicao" ? "Base IA + composição" : "Peça gráfica"} · ${items.filter((i) => i.origem === k).length}</p><p>${v}</p></div>`).join("")}</div>
  </div>
</section>`;
  return layout({ page: "aplicacoes", path: "/aplicacoes/", title: "Aplicações — MeuCabeloMais", description: "Catálogo de simulações conceituais da nova identidade MeuCabeloMais nos universos Claro, Azul e institucional.", body });
}

/* ------------------------------------------------------------------ Manual */
export function manual(/** @type {Ctx} */ ctx) {
  const pages = manualPages(ctx).filter((p) => !p.soImpressao);
  const body = `
<section class="page-intro inner">
  <p class="breadcrumbs">Manual de marca · versão ${PROJETO.versao} · ${PROJETO.data}</p>
  <h1>Manual da nova identidade.</h1>
  <p class="lead">A mesma estrutura do PDF, página por página. Regras verificadas, propostas e pendências aparecem identificadas.</p>
  <div class="actions"><a class="button fill" href="/downloads/manual-meu-cabelo-mais.pdf">Baixar PDF completo</a><a class="button" href="/downloads/kit-institucional-meu-cabelo-mais.zip">Kit de identidade</a></div>
</section>
<section class="section" style="padding-top:2rem">
  <div class="inner manual-layout">
    <nav class="toc" aria-label="Capítulos do manual"><p class="eyebrow">Sumário</p><ol>${pages.map((p) => `<li><a href="#${p.id}"><span>${p.no}</span><span>${p.titulo}</span></a></li>`).join("")}</ol></nav>
    <div class="manual-pages">${pages.map((p) => `<article class="mpage${p.tema ? ` tema-${p.tema}` : ""}" id="${p.id}"><header class="mpage-head"><span class="no">${p.no}</span><h2>${p.titulo}</h2>${p.status ? status(p.status) : ""}</header><div class="body">${p.html}</div></article>`).join("")}</div>
  </div>
</section>`;
  return layout({ page: "manual", path: "/manual/", title: "Manual de marca — MeuCabeloMais", description: "Manual interativo da nova identidade MeuCabeloMais, sincronizado com o PDF.", body });
}

/* ------------------------------------------------------------------ Apresentação */
// Slides distantes carregam imagens sob demanda (site.js hidrata o atual e os vizinhos).
const deferImages = (/** @type {string} */ html) => html.replace(/<img([^>]*?) src="/g, '<img$1 data-src="');

export function apresentacao(/** @type {Ctx} */ ctx) {
  const list = slides(ctx);
  const body = `
<section class="page-intro inner" style="padding-bottom:1.5rem">
  <p class="breadcrumbs">Apresentação à cliente · ${list.length} slides</p>
  <h1>A nova era de MeuCabeloMais.</h1>
  <div class="actions"><a class="button fill" href="/downloads/apresentacao-meu-cabelo-mais.pdf">Baixar PDF</a><button class="button" type="button" data-fullscreen>Tela cheia</button></div>
</section>
<section class="deck-viewer" aria-roledescription="apresentação" aria-label="Apresentação MeuCabeloMais">
  <div class="deck-stage" tabindex="0" data-deck aria-live="polite">${list.map((s, i) => `<section class="slide ${s.cls ?? ""}${i === 0 ? " is-current" : ""}" aria-roledescription="slide" aria-label="${i + 1} de ${list.length}: ${esc(s.titulo)}"${i ? ' aria-hidden="true"' : ""}>${i < 2 ? s.html : deferImages(s.html)}</section>`).join("")}</div>
  <div class="deck-controls"><button class="icon-button" type="button" data-deck-prev aria-label="Slide anterior">‹</button><span class="counter" data-deck-counter>1 / ${list.length}</span><button class="icon-button" type="button" data-deck-next aria-label="Próximo slide">›</button></div>
  <div class="deck-progress inner" aria-hidden="true"><i></i></div>
  <div class="inner"><p style="text-align:center;font-size:var(--fs-xs);opacity:.75;margin-top:.8rem">Use ← → ou deslize. F para tela cheia.</p>
    <nav class="deck-thumbs" aria-label="Ir para slide">${list.map((s, i) => `<button type="button" data-goto="${i}"${i === 0 ? ' aria-current="true"' : ""}>${s.thumb && ctx.sizes[s.thumb] ? mockupImg(ctx, s.thumb, { sizes: "160px" }) : `<img src="/images/slide-placeholder.svg" alt="" width="160" height="90" loading="lazy">`}<span>${String(i + 1).padStart(2, "0")} · ${esc(s.titulo)}</span></button>`).join("")}</nav></div>
</section>`;
  return layout({ page: "apresentacao", path: "/apresentacao/", title: "Apresentação — MeuCabeloMais", description: "Apresentação navegável da nova identidade MeuCabeloMais, idêntica ao PDF 16:9.", body, extraHead: '<link rel="stylesheet" href="/deck.css">' });
}

/* ------------------------------------------------------------------ Aprovação e pendências */
export function decisoes(/** @type {Ctx} */ _ctx) {
  const total = DECISOES.flatMap((g) => g.itens);
  const conta = (/** @type {string} */ s) => total.filter((i) => i[1] === s).length;
  const emConceito = ["Narrativa do monograma e da mecha", "Universo Feminino — Claro", "Universo Masculino — Azul", "Assinatura institucional em bronze", "Padrões gráficos da mecha e das estrelas", "Direção fotográfica", "Landing comercial conceitual", "Aplicações 3D e gráficas", "Taglines"];
  const body = `
<section class="page-intro inner">
  <p class="breadcrumbs">Aprovação e pendências</p>
  <h1>O que está aprovado, proposto, pendente e verificado.</h1>
  <p class="lead">Nenhum dado comercial foi inventado para preencher lacunas. “Validação técnica” significa verificado neste projeto — não substitui a aprovação da cliente.</p>
  <div class="counter-row">${Object.entries(STATUS).map(([k, v]) => `<div><strong>${k === "conceito" ? emConceito.length : conta(k)}</strong><span>${v.rotulo}</span></div>`).join("")}</div>
</section>
<section class="section" style="padding-top:1rem">
  <div class="inner">
    ${DECISOES.map((g) => `<div class="decision-group"><h2>${g.grupo}</h2><ul class="decision-list">${g.itens.map(([t, s, d]) => `<li><strong>${t}</strong><p>${d}</p>${status(/** @type {keyof typeof STATUS} */ (s))}</li>`).join("")}</ul></div>`).join("")}
    <div class="decision-group"><h2>Em conceito (proposta criativa)</h2><ul class="checklist">${emConceito.map((t) => `<li>${t}</li>`).join("")}</ul></div>
  </div>
</section>
<section class="section raised">
  <div class="inner split">
    <div class="stack"><p class="eyebrow">O que a cliente está aprovando</p><h2 class="h2">Checklist simples.</h2><p class="lead">Marque mentalmente cada item na reunião; o que ficar em aberto vira pendência registrada.</p></div>
    <ul class="checklist">${["A reconstrução vetorial representa a nova marca", "Feminino — Claro: cores e atmosfera", "Masculino — Azul: cores e atmosfera", "Assinatura institucional em bronze", "Grafia: MeuCabeloMais (logo) / Meu Cabelo Mais (texto)", "Tipografia de apoio (Bodoni Moda + Lato)", "Paleta oficial e tons derivados", "Uso dos universos sem restrição por gênero", "Seguir para discovery e dados reais", "Autorizar provas físicas com fornecedores"].map((t) => `<li>${t}</li>`).join("")}</ul>
  </div>
</section>
<section class="section">
  <div class="inner split">
    <div class="stack"><p class="eyebrow">Sequência recomendada</p><h2 class="h2">Da aprovação à produção.</h2></div>
    <ol class="steps">${PROXIMOS_PASSOS.map(([a, b]) => `<li><span><strong>${a}</strong><span>${b}</span></span></li>`).join("")}</ol>
  </div>
</section>
<section class="section sunken">
  <div class="inner">
    <div class="section-head"><div><p class="eyebrow">Arquivos</p><h2 class="h2">Entregáveis disponíveis.</h2></div></div>
    <div class="downloads">${ENTREGAVEIS.map(([t, d, href]) => `<a class="download" href="${href}"><h3>${t}</h3><p>${d}</p><span class="link">${href.endsWith("/") ? "Abrir" : "Baixar"}</span></a>`).join("")}</div>
  </div>
</section>`;
  return layout({ page: "decisoes", path: "/decisoes/", title: "Aprovação — MeuCabeloMais", description: "Aprovado, conceito, pendente e validação técnica da nova identidade MeuCabeloMais.", body });
}

/* ------------------------------------------------------------------ Landing comercial conceitual */
export function landingConceito(/** @type {Ctx} */ ctx) {
  const [claro] = escolher(ctx, { universo: "feminino-claro", categoria: "arquitetura" }).concat(escolher(ctx, { universo: "feminino-claro" }));
  const [azul] = escolher(ctx, { universo: "masculino-azul", categoria: "arquitetura" }).concat(escolher(ctx, { universo: "masculino-azul" }));
  const lado = (/** @type {"claro"|"azul"} */ id, /** @type {Mockup|undefined} */ m, /** @type {string} */ titulo, /** @type {string} */ texto) => `<div class="lc-side tema-${id}">
      ${m ? `<div class="bg">${mockupImg(ctx, m.slug, { sizes: "(min-width: 960px) 50vw, 100vw", eager: true })}</div>` : ""}
      <p class="eyebrow">${id === "claro" ? "Universo Claro" : "Universo Azul"}</p><h2>${titulo}</h2><p>${texto}</p>
      <div class="actions"><a class="button fill" href="#${id}">Conhecer o universo ${id === "claro" ? "Claro" : "Azul"}</a></div>
    </div>`;
  const servicos = (/** @type {"claro"|"azul"} */ id) => `<section class="section tema-${id}" id="${id}" aria-labelledby="t-${id}">
    <div class="inner">
      <div class="section-head"><div><p class="eyebrow">${id === "claro" ? "Universo Claro" : "Universo Azul"} <span class="demo-tag">Conteúdo demonstrativo</span></p><h2 class="h2" id="t-${id}">${id === "claro" ? "Luz natural, tempo e atenção." : "Calma, precisão e acolhimento."}</h2></div><p class="lead">Os blocos abaixo mostram como a oferta poderia ser apresentada. Nomes, descrições e preços dependem do briefing validado.</p></div>
      <div class="cards">${["Cuidado diário", "Atendimento com hora marcada", "Produtos da marca", "Orientação personalizada"].map((t, i) => `<div class="card"><span class="num">0${i + 1}</span><h3>${t}</h3><p>Texto de exemplo para validar estrutura e tom. Não descreve serviço ou produto existente.</p><p><span class="demo-tag">Demonstrativo</span></p></div>`).join("")}</div>
    </div>
  </section>`;
  const body = `
<p class="prototype-bar">Protótipo de landing comercial — hipótese de comunicação, sem serviços, preços ou contatos reais. <a href="/decisoes/">Ver pendências</a></p>
<section class="section tight" aria-labelledby="lc-titulo">
  <div class="inner lc-intro">
    ${logoDuplo("mcm", "MeuCabeloMais", 900, 590, 'fetchpriority="high"')}
    <h1 id="lc-titulo">Cuidar do cabelo com tempo, atenção e do seu jeito.</h1>
    <p class="lead">Dois ambientes, a mesma marca. Escolha por onde começar — você pode mudar quando quiser. <em>(Texto de hipótese.)</em></p>
  </div>
</section>
<section class="lc-split" aria-label="Escolha um universo">
  ${lado("claro", claro, "Leve, luminoso, editorial.", "Marfim, champagne e madeira clara. Para quem prefere uma atmosfera suave.")}
  ${lado("azul", azul, "Profundo, sereno, preciso.", "Azul-petróleo, bronze e pedra escura. Para quem prefere uma atmosfera densa.")}
</section>
<section class="section raised" id="proposta">
  <div class="inner split">
    <div class="stack"><p class="eyebrow">A proposta <span class="demo-tag">Copy conceitual</span></p><h2 class="h2">Atenção antes de promessa.</h2><p class="lead">MeuCabeloMais quer ser um lugar — físico ou digital, a definir — onde o cuidado com o cabelo começa por ouvir. Sem fórmulas prontas, sem pressa.</p></div>
    <div class="cards">${[["Clareza", "Explicar o que é real, o que é proposta e o que depende de avaliação."], ["Respeito", "Todas as texturas, idades e jornadas, sem estereótipos."], ["Escolha", "Os dois universos ficam abertos a todas as pessoas."], ["Responsabilidade", "Nenhuma promessa de resultado, nenhum depoimento fabricado."]].map(([a, b]) => `<div class="card"><h3>${a}</h3><p>${b}</p></div>`).join("")}</div>
  </div>
</section>
${servicos("claro")}
${servicos("azul")}
<section class="section" id="jornada">
  <div class="inner split">
    <div class="stack"><p class="eyebrow">Jornada exemplificativa ${status("pendente")}</p><h2 class="h2">Como poderia ser a experiência.</h2><p class="lead">Estrutura para validar com a cliente. Nenhuma etapa descreve serviço existente.</p></div>
    <ol class="steps">${[["Primeiro contato", "Canal oficial a definir (e-mail, WhatsApp ou formulário com política de privacidade)."], ["Conversa inicial", "Entender expectativas e história — formato a definir."], ["Experiência", "Depende do segmento e da oferta confirmados."], ["Acompanhamento", "Somente se fizer parte da oferta real."]].map(([a, b]) => `<li><span><strong>${a}</strong><span>${b}</span></span></li>`).join("")}</ol>
  </div>
</section>
<section class="section sunken" id="confianca">
  <div class="inner narrow stack">
    <p class="eyebrow">Confiança</p><h2 class="h2">Sem números inventados.</h2>
    <p class="lead">Avaliações, depoimentos, profissionais e certificações só aparecerão aqui quando houver dados verificáveis e autorizados. Até lá, este espaço fica intencionalmente vazio.</p>
  </div>
</section>
<section class="section" id="faq">
  <div class="inner narrow faq">
    <p class="eyebrow">Perguntas frequentes · estrutura</p><h2 class="h2" style="margin-block:1rem 2rem">O que esta página ainda não responde.</h2>
    ${[["Quais serviços ou produtos são oferecidos?", "Ainda não definido. A resposta pública será escrita após a cliente confirmar a oferta."], ["O universo Claro é só para mulheres e o Azul só para homens?", "Não. São atmosferas visuais. Qualquer pessoa navega, agenda e compra em qualquer um deles."], ["Onde fica e como entrar em contato?", "Endereço e canais oficiais estão pendentes. Nenhum contato fictício é exibido."], ["Há resultados garantidos?", "A marca não promete resultados. Se houver atuação em saúde, a comunicação passará por revisão técnica, jurídica e regulatória."], ["Meus dados serão coletados aqui?", "Não. Este protótipo não tem formulário ativo, cookies de rastreamento nem analytics."]].map(([q, a]) => `<details><summary>${q}</summary><p>${a}</p></details>`).join("")}
    <div class="actions" style="margin-top:2rem"><span class="button fill" aria-disabled="true" role="link">Agendamento em definição</span><span class="button" aria-disabled="true" role="link">WhatsApp em definição</span></div>
  </div>
</section>
<footer class="lc-footer" aria-label="Rodapé da landing">
  <div class="inner">
    <div class="stack"><img src="/brand/mcm-horizontal-institucional.svg" alt="MeuCabeloMais" width="210" height="64" loading="lazy" style="width:210px"><p>${PROJETO.razao} · CNPJ <span class="placeholder">uso público a confirmar</span></p></div>
    <div class="stack"><p class="eyebrow">Contato</p><p>Endereço: <span class="placeholder">[a definir]</span></p><p>Telefone/WhatsApp: <span class="placeholder">[a definir]</span></p><p>E-mail: <span class="placeholder">[a definir]</span></p></div>
    <div class="stack"><p class="eyebrow">Institucional</p><p><span class="placeholder">Política de privacidade — rascunho pendente</span></p><p><span class="placeholder">Termos de uso — pendente</span></p><p>Acessibilidade: navegação por teclado, contraste AA e respeito à preferência de movimento reduzido.</p></div>
  </div>
</footer>`;
  return layout({ page: "landing-conceito", path: "/landing-conceito/", title: "Landing conceito — MeuCabeloMais", description: "Protótipo de landing comercial da MeuCabeloMais nos universos Claro e Azul — hipótese de comunicação sem serviços ou contatos reais.", body });
}

void mockupFigure;
