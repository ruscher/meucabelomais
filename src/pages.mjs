// Templates do showroom. Executados em Node no build (scripts/build-site.mjs): o HTML sai pronto,
// indexável apenas se a cliente decidir, e utilizável sem JavaScript.
import { ATMOSFERAS, CORES_APOIO, CORES_ORIGINAIS, CRITERIOS, DECISOES, ENTREGAVEIS, ESSENCIA, PERSONALIDADE, POSICIONAMENTO, PROJETO, PROXIMOS_PASSOS, STATUS, TAGLINES, TIPOGRAFIA, VOZ, rgb } from "./content/marca.mjs";
import { manualPages } from "./content/manual.mjs";
import { slides } from "./content/deck.mjs";
import { esc, mockupFigure, mockupImg, status } from "./content/util.mjs";

export { mockupImg };

/** @typedef {import("./content/util.mjs").Mockup} Mockup */
/** @typedef {import("./content/util.mjs").Ctx} Ctx */

const NAV = [["/apresentacao/", "Apresentação"], ["/manual/", "Manual"], ["/aplicacoes/", "Aplicações"], ["/decisoes/", "Decisões"]];

export function layout(/** @type {{ page: string, path: string, title: string, description: string, body: string, image?: string, extraHead?: string }} */ o) {
  return `<!doctype html>
<html lang="pt-BR" data-page="${o.page}" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(o.title)}</title>
<meta name="description" content="${esc(o.description)}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#eeeae2">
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
<link rel="stylesheet" href="/styles.css">
${o.page === "inicio" ? '<link rel="preload" as="image" href="/images/hero-letreiro-1920.webp" imagesrcset="/images/hero-letreiro-1280.webp 1280w, /images/hero-letreiro-1920.webp 1920w, /images/hero-letreiro-2880.webp 2880w" imagesizes="100vw" fetchpriority="high">' : ""}
${o.extraHead ?? ""}
<script>document.documentElement.classList.replace("no-js","js")</script>
<script type="module" src="/site.js"></script>
</head>
<body>
<a class="skip-link" href="#conteudo">Ir para o conteúdo</a>
<header class="site-header">
  <a class="brand-link" href="/" aria-label="Meu Cabelo Mais — início"><img src="/brand/assinatura-horizontal.svg" alt="Meu Cabelo Mais" width="257" height="63"></a>
  <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="menu-principal"><span></span><span></span><span></span><span class="sr-only">Abrir menu</span></button>
  <nav id="menu-principal" class="site-nav" aria-label="Navegação principal">
    ${NAV.map(([href, label]) => `<a href="${href}"${o.path === href ? ' aria-current="page"' : ""}>${label}</a>`).join("\n    ")}
  </nav>
</header>
<main id="conteudo">
${o.body}
</main>
<footer class="site-footer">
  <div class="inner">
    <div><img src="/brand/assinatura-horizontal-fundo-escuro.svg" alt="Meu Cabelo Mais" width="257" height="63" loading="lazy"><p>Proposta de identidade em avaliação. Todas as aplicações são simulações conceituais, sujeitas à aprovação e à validação técnica de fornecedores.</p></div>
    <nav aria-label="Navegação do rodapé"><a href="/">Início</a>${NAV.map(([href, label]) => `<a href="${href}">${label}</a>`).join("")}<a href="/landing-conceito/">Landing conceito</a></nav>
    <nav aria-label="Downloads"><a href="/downloads/manual-meu-cabelo-mais.pdf">Manual (PDF)</a><a href="/downloads/apresentacao-meu-cabelo-mais.pdf">Apresentação (PDF)</a><a href="/downloads/kit-identidade-meu-cabelo-mais.zip">Kit de identidade (ZIP)</a></nav>
    <p class="legal">${PROJETO.razao} · CNPJ informado pelo proprietário: ${PROJETO.cnpj} (uso público pendente de confirmação) · Showroom privado, não indexado, sem coleta de dados · Fontes GFS Didot, Bodoni Moda e Lato sob SIL OFL · Imagens: renders 3D originais e bases geradas por IA, identificadas em cada peça.</p>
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
  return items.map((item) => {
    const wide = item.formato === "paisagem" || item.formato === "panorama" || item.formato === "faixa";
    return `<button class="gallery-card${wide ? " wide" : ""}" type="button" data-gallery data-category="${item.categoria}" data-src="/mockups/${item.slug}-1600.webp" data-title="${esc(item.titulo)}" data-caption="${esc(item.legenda)} ${esc(ctx.manifest.origens[item.origem])}" aria-label="Ampliar: ${esc(item.titulo)}">${mockupImg(ctx, item.slug, { sizes: wide ? "(min-width: 1200px) 50vw, 100vw" : sizes })}<span class="meta"><strong>${esc(item.titulo)}</strong><span>${esc(ctx.manifest.categorias[item.categoria])} · Conceito</span></span></button>`;
  }).join("");
}

const swatch = (/** @type {{nome:string,hex:string,papel:string,texto?:string}} */ c, small = false) => {
  const light = !c.texto && parseInt(c.hex.slice(1, 3), 16) > 150;
  const text = c.texto ?? (light ? "#1d2027" : "#eeeae2");
  return `<button class="swatch${small ? " small" : ""}" type="button" data-copy="${c.hex}" style="--sw:${c.hex};--sw-text:${text}" aria-label="Copiar ${c.nome} ${c.hex}"><strong>${c.nome}</strong><span>${c.papel}<br><span class="code">${c.hex} · RGB ${rgb(c.hex)}</span></span></button>`;
};

/* ------------------------------------------------------------------ Início */
export function landing(/** @type {Ctx} */ ctx) {
  const destaque = ["01-fachada-diurna", "03-recepcao-principal", "27-conjunto-papelaria", "28-kit-presente-aberto", "08-cartao-de-visita", "14-sacola-premium", "02-letreiro-noturno", "18-necessaire"]
    .map((s) => ctx.manifest.itens.find((i) => i.slug === s)).filter(/** @type {(i: Mockup | undefined) => i is Mockup} */ ((i) => !!i && !!ctx.sizes[i.slug]));
  const body = `
<section class="hero">
  <picture><img src="/images/hero-letreiro-1920.webp" srcset="/images/hero-letreiro-1280.webp 1280w, /images/hero-letreiro-1920.webp 1920w, /images/hero-letreiro-2880.webp 2880w" sizes="100vw" width="2880" height="1440" alt="Letreiro Meu Cabelo Mais em aço escovado sobre pedra clara, com sombra de folhagem" fetchpriority="high"></picture>
  <div class="inner hero-copy">
    <p class="eyebrow">Proposta de identidade · ${PROJETO.data}</p>
    <h1>Uma marca para se <em>reconhecer</em></h1>
    <p class="lead">Identidade, aplicações e regras de uso de Meu Cabelo Mais reunidas em um só lugar — para avaliar com calma, decidir com segurança e implantar com consistência.</p>
    <div class="actions"><a class="button fill" href="/apresentacao/">Ver a apresentação <span class="arrow" aria-hidden="true">→</span></a><a class="button" href="/aplicacoes/">Explorar aplicações</a></div>
  </div>
  <p class="hero-caption">Simulação conceitual · render 3D com o logotipo vetorial original</p>
</section>

<section class="section" id="essencia">
  <div class="inner split">
    <div class="stack reveal" style="--stack:2rem">
      <p class="eyebrow">A essência ${status("conceito")}</p>
      <p class="quote">${ESSENCIA.frase}</p>
      <div class="name-grid">${ESSENCIA.nome.map(([w, t]) => `<div><strong>${w}</strong><p>${t}</p></div>`).join("")}</div>
    </div>
    <figure class="figure reveal"><img src="/images/editorial-cachos-1200.webp" srcset="/images/editorial-cachos-800.webp 800w, /images/editorial-cachos-1200.webp 1200w" sizes="(min-width: 900px) 45vw, 100vw" width="1122" height="1402" alt="Retrato de perfil de uma mulher com cabelos cacheados em luz natural suave" loading="lazy"><figcaption>Direção fotográfica de referência · imagem gerada por IA, sem marca, para estudo de luz e tom.</figcaption></figure>
  </div>
</section>

<section class="section pearl" id="identidade">
  <div class="inner">
    <div class="section-head reveal"><div><p class="eyebrow">Identidade</p><h2 class="h2">O monograma original, preservado em cada detalhe.</h2></div><p class="lead">O arquivo master da cliente não foi alterado. O wordmark em GFS Didot foi convertido em curvas e conferido pixel a pixel; a versão para fundo escuro passou a usar tons claros do próprio master.</p></div>
    <div class="logo-pair reveal">
      <div class="logo-stage"><img src="/brand/logo-principal.svg" alt="Assinatura principal Meu Cabelo Mais em cores originais" width="751" height="777" loading="lazy"><span class="tag">Principal · fundo claro</span></div>
      <div class="logo-stage on-dark"><img src="/brand/logo-fundo-escuro.svg" alt="Assinatura Meu Cabelo Mais para fundo escuro" width="751" height="777" loading="lazy"><span class="tag">Fundo escuro</span></div>
    </div>
    <div class="facts">
      <div class="fact">${status("validado")}<h3>Master intacto</h3><p>SHA-256 ${PROJETO.masterSha.slice(0, 8)}… idêntico ao original em todas as etapas.</p></div>
      <div class="fact">${status("validado")}<h3>Wordmark em curvas</h3><p>Sem dependência de fonte instalada; diferença em relação ao master apenas de suavização de borda.</p></div>
      <div class="fact">${status("pendente")}<h3>Assinatura horizontal</h3><p>Variante proposta para testeiras, cabeçalhos e espaços estreitos.</p></div>
      <div class="fact">${status("pendente")}<h3>Versões de uma cor</h3><p>Usam a face do monograma, sem camadas de relevo — para gravação, bordado e recorte.</p></div>
    </div>
  </div>
</section>

<section class="section" id="cores">
  <div class="inner">
    <div class="section-head reveal"><div><p class="eyebrow">Cor</p><h2 class="h2">Frieza mineral, calor de papel.</h2></div><p class="lead">As cores do master permanecem intocadas. A paleta de apoio traduz o mesmo brilho prateado para superfícies, papel e tela. Clique em uma amostra para copiar o código.</p></div>
    <p class="eyebrow" style="margin-bottom:1rem">Do master</p>
    <div class="swatches reveal">${CORES_ORIGINAIS.map((c) => swatch(c, true)).join("")}</div>
    <p class="eyebrow" style="margin:2.5rem 0 1rem">Apoio ${status("pendente")}</p>
    <div class="swatches reveal">${CORES_APOIO.map((c) => swatch(c)).join("")}</div>
  </div>
</section>

<section class="section tight" id="tipografia">
  <div class="inner">
    <div class="type-specimens reveal">
      <div class="specimen"><p class="eyebrow">Bodoni Moda · títulos</p><p class="big">Aa <span class="serif-italic">Mais</span></p><p>${TIPOGRAFIA[1].uso}</p></div>
      <div class="specimen"><p class="eyebrow">Lato · texto e interface</p><p class="sans-big">Cuidado, presença e escolha.</p><p>${TIPOGRAFIA[2].uso} GFS Didot fica reservada ao wordmark.</p></div>
    </div>
  </div>
</section>

<section class="section dark" id="atmosferas">
  <div class="inner">
    <div class="section-head reveal"><div><p class="eyebrow">Três atmosferas · um único logotipo</p><h2 class="h2">Escolha o clima, não a marca.</h2></div><p class="lead">As atmosferas mudam materiais, contraste e temperatura de cor. O logotipo é sempre o mesmo. Recomendamos Editorial Silver pelos critérios abaixo.</p></div>
    <div class="tabs" role="tablist" aria-label="Atmosferas">${ATMOSFERAS.map((a, i) => `<button class="tab" role="tab" id="tab-${a.id}" aria-controls="painel-${a.id}" aria-selected="${i === 0}" tabindex="${i === 0 ? 0 : -1}">${a.nome}</button>`).join("")}</div>
    ${ATMOSFERAS.map((a, i) => `<div class="route" role="tabpanel" id="painel-${a.id}" aria-labelledby="tab-${a.id}"${i ? " hidden" : ""}>
      <div class="route-media">${ctx.sizes[a.imagem] ? mockupImg(ctx, a.imagem, { sizes: "(min-width: 960px) 55vw, 100vw" }) : ""}<div class="chips" aria-hidden="true">${a.cores.map((c) => `<span style="--c:${c}"></span>`).join("")}</div></div>
      <div class="route-body"><p class="eyebrow">${a.status}</p><h3 class="h3">${a.nome}</h3><p class="lead">${a.resumo}</p>
        <dl class="scores">${Object.entries(a.notas).map(([k, v]) => `<div><dt>${CRITERIOS[/** @type {keyof typeof CRITERIOS} */ (k)]}</dt><dd>${v}/5</dd><span class="meter" aria-hidden="true"><i style="--v:${v}"></i></span></div>`).join("")}</dl>
        <p style="font-size:var(--fs-xs);color:var(--muted)">Notas comparativas da direção criativa, não pesquisa com público.</p></div>
    </div>`).join("")}
  </div>
</section>

<section class="section" id="aplicacoes">
  <div class="inner">
    <div class="section-head reveal"><div><p class="eyebrow">Aplicações · simulações conceituais</p><h2 class="h2">A mesma marca, do letreiro ao cartão.</h2></div><p class="lead">${ctx.manifest.itens.length} cenas mostram a identidade em arquitetura, papelaria, embalagens, vestuário e digital. Nenhuma representa instalação ou produto existente.</p></div>
    <div class="gallery">${galleryCards(ctx, destaque)}</div>
    <div class="actions" style="margin-top:2.5rem"><a class="button fill" href="/aplicacoes/">Ver todas as aplicações <span class="arrow" aria-hidden="true">→</span></a></div>
  </div>
</section>

<section class="section mist" id="voz">
  <div class="inner split">
    <div class="stack reveal"><p class="eyebrow">Voz ${status("conceito")}</p><h2 class="h2">Clara, calma, próxima e precisa.</h2><p class="lead">A marca nunca promete resultado. Ela convida, explica e respeita o tempo de cada pessoa.</p>
      <ul class="steps" style="margin-top:2rem">${PERSONALIDADE.map(([a, b]) => `<li><span><strong>${a}</strong><span>${b}</span></span></li>`).join("")}</ul></div>
    <div class="stack reveal"><p class="eyebrow">Taglines propostas ${status("pendente")}</p>
      <ul class="steps">${TAGLINES.map((t) => `<li><span><strong class="serif-italic">${t}</strong></span></li>`).join("")}</ul>
      <p style="font-size:var(--fs-sm);color:var(--muted)">Evitar: ${VOZ.evitar.join(", ")}.</p></div>
  </div>
</section>

<section class="section" id="proximos-passos">
  <div class="inner split">
    <div class="stack reveal"><p class="eyebrow">Próximos passos</p><h2 class="h2">Decisões simples para seguir adiante.</h2><p class="lead">A identidade está pronta para ser avaliada. O que falta depende de escolhas e informações que só a cliente pode dar.</p><div class="actions"><a class="button fill" href="/decisoes/">Ver painel de decisões <span class="arrow" aria-hidden="true">→</span></a></div></div>
    <ol class="steps reveal">${PROXIMOS_PASSOS.map(([a, b]) => `<li><span><strong>${a}</strong><span>${b}</span></span></li>`).join("")}</ol>
  </div>
</section>

<section class="section pearl" id="downloads">
  <div class="inner">
    <div class="section-head reveal"><div><p class="eyebrow">Entregáveis</p><h2 class="h2">Tudo o que acompanha a proposta.</h2></div></div>
    <div class="downloads">${ENTREGAVEIS.map(([t, d, href]) => `<a class="download" href="${href}"><h3>${t}</h3><p>${d}</p><span class="link">${href.endsWith("/") ? "Abrir" : "Baixar"}</span></a>`).join("")}</div>
  </div>
</section>`;
  return layout({ page: "inicio", path: "/", title: "Meu Cabelo Mais — proposta de identidade", description: "Showroom da proposta de identidade Meu Cabelo Mais: marca, cores, tipografia, atmosferas, aplicações e próximos passos.", body });
}

/* ------------------------------------------------------------------ Aplicações */
export function aplicacoes(/** @type {Ctx} */ ctx) {
  const items = ctx.manifest.itens.filter((i) => ctx.sizes[i.slug]);
  const counts = Object.fromEntries(Object.keys(ctx.manifest.categorias).map((c) => [c, items.filter((i) => i.categoria === c).length]));
  const body = `
<section class="page-intro inner">
  <p class="breadcrumbs">Catálogo · ${items.length} aplicações ${status("conceito")}</p>
  <h1>Uma identidade em escala real.</h1>
  <p class="lead">Cada cena foi construída sem marca e recebeu o logotipo verdadeiro depois — como geometria 3D importada dos vetores ou como textura gerada dos mesmos arquivos. A origem de cada imagem aparece ao ampliá-la.</p>
</section>
<section class="section" style="padding-top:0">
  <div class="inner">
    <div class="notice" style="margin-bottom:2rem"><span class="status conceito">Conceito</span><p>Simulações para avaliação de linguagem. Medidas, materiais, fixações e textos legais precisam de validação com fornecedores antes de qualquer produção.</p></div>
    <div class="filters" role="group" aria-label="Filtrar aplicações"><button class="filter" type="button" data-filter="todos" aria-pressed="true">Todas<span class="count">${items.length}</span></button>${Object.entries(ctx.manifest.categorias).map(([k, v]) => `<button class="filter" type="button" data-filter="${k}" aria-pressed="false">${v}<span class="count">${counts[k]}</span></button>`).join("")}</div>
    <p class="sr-only" aria-live="polite" data-filter-status></p>
    <div class="gallery">${galleryCards(ctx, items)}</div>
    <div class="cards" style="margin-top:3rem">${Object.entries(ctx.manifest.origens).map(([k, v]) => `<div class="card"><p class="eyebrow">${k === "render-3d" ? "Render 3D" : k === "ia-composicao" ? "Base IA + composição" : "Peça gráfica"} · ${items.filter((i) => i.origem === k).length}</p><p>${v}</p></div>`).join("")}</div>
  </div>
</section>`;
  return layout({ page: "aplicacoes", path: "/aplicacoes/", title: "Aplicações — Meu Cabelo Mais", description: "Catálogo de simulações conceituais da identidade Meu Cabelo Mais em arquitetura, papelaria, embalagens, vestuário e digital.", body });
}

/* ------------------------------------------------------------------ Manual */
export function manual(/** @type {Ctx} */ ctx) {
  const pages = manualPages(ctx).filter((p) => !p.soImpressao);
  const body = `
<section class="page-intro inner">
  <p class="breadcrumbs">Manual de marca · versão ${PROJETO.versao} · ${PROJETO.data}</p>
  <h1>Manual de aplicação da marca.</h1>
  <p class="lead">A mesma estrutura do PDF, página por página. Regras verificadas, propostas e pendências aparecem identificadas.</p>
  <div class="actions" style="margin-top:2rem"><a class="button fill" href="/downloads/manual-meu-cabelo-mais.pdf">Baixar PDF completo</a><a class="button" href="/downloads/manual-meu-cabelo-mais-leve.pdf">Versão leve</a><a class="button" href="/downloads/kit-identidade-meu-cabelo-mais.zip">Kit de identidade</a></div>
</section>
<section class="section" style="padding-top:2rem">
  <div class="inner manual-layout">
    <nav class="toc" aria-label="Capítulos do manual"><p class="eyebrow">Sumário</p><ol>${pages.map((p) => `<li><a href="#${p.id}"><span>${p.no}</span><span>${p.titulo}</span></a></li>`).join("")}</ol></nav>
    <div class="manual-pages">${pages.map((p) => `<article class="mpage" id="${p.id}"><header class="mpage-head"><span class="no">${p.no}</span><h2>${p.titulo}</h2>${p.status ? status(p.status) : ""}</header><div class="body">${p.html}</div></article>`).join("")}</div>
  </div>
</section>`;
  return layout({ page: "manual", path: "/manual/", title: "Manual de marca — Meu Cabelo Mais", description: "Manual interativo da identidade Meu Cabelo Mais, sincronizado com o PDF.", body });
}

/* ------------------------------------------------------------------ Apresentação */
// Slides distantes carregam imagens sob demanda (site.js hidrata o atual e os vizinhos).
const deferImages = (/** @type {string} */ html) => html.replace(/<img([^>]*?) src="/g, '<img$1 data-src="');

export function apresentacao(/** @type {Ctx} */ ctx) {
  const list = slides(ctx);
  const body = `
<section class="page-intro inner" style="padding-bottom:1.5rem">
  <p class="breadcrumbs">Apresentação à cliente · ${list.length} slides</p>
  <h1>Meu Cabelo Mais, do símbolo ao mundo.</h1>
  <div class="actions"><a class="button fill" href="/downloads/apresentacao-meu-cabelo-mais.pdf">Baixar PDF</a><button class="button" type="button" data-fullscreen>Tela cheia</button></div>
</section>
<section class="deck-viewer" aria-roledescription="apresentação" aria-label="Apresentação Meu Cabelo Mais">
  <div class="deck-stage" tabindex="0" data-deck aria-live="polite">${list.map((s, i) => `<section class="slide ${s.cls ?? ""}${i === 0 ? " is-current" : ""}" aria-roledescription="slide" aria-label="${i + 1} de ${list.length}: ${esc(s.titulo)}"${i ? ' aria-hidden="true"' : ""}>${i < 2 ? s.html : deferImages(s.html)}</section>`).join("")}</div>
  <div class="deck-controls"><button class="icon-button" type="button" data-deck-prev aria-label="Slide anterior">‹</button><span class="counter" data-deck-counter>1 / ${list.length}</span><button class="icon-button" type="button" data-deck-next aria-label="Próximo slide">›</button></div>
  <div class="deck-progress inner" aria-hidden="true"><i></i></div>
  <div class="inner"><p style="text-align:center;font-size:var(--fs-xs);color:#a3a7b0;margin-top:.8rem">Use ← → ou deslize. F para tela cheia.</p>
    <nav class="deck-thumbs" aria-label="Ir para slide">${list.map((s, i) => `<button type="button" data-goto="${i}"${i === 0 ? ' aria-current="true"' : ""}>${s.thumb && ctx.sizes[s.thumb] ? mockupImg(ctx, s.thumb, { sizes: "160px" }) : `<img src="/images/slide-placeholder.svg" alt="" width="160" height="90">`}<span>${String(i + 1).padStart(2, "0")} · ${esc(s.titulo)}</span></button>`).join("")}</nav></div>
</section>`;
  return layout({ page: "apresentacao", path: "/apresentacao/", title: "Apresentação — Meu Cabelo Mais", description: "Apresentação navegável da proposta de identidade Meu Cabelo Mais, idêntica ao PDF 16:9.", body, extraHead: '<link rel="stylesheet" href="/deck.css">' });
}

/* ------------------------------------------------------------------ Decisões */
export function decisoes(/** @type {Ctx} */ _ctx) {
  const total = DECISOES.flatMap((g) => g.itens);
  const body = `
<section class="page-intro inner">
  <p class="breadcrumbs">Painel de decisões</p>
  <h1>O que está proposto, pendente e verificado.</h1>
  <p class="lead">${total.filter((i) => i[1] === "pendente").length} itens aguardam a cliente; ${total.filter((i) => i[1] === "validado").length} já foram verificados tecnicamente. Nenhum dado comercial foi inventado para preencher lacunas.</p>
  <div class="actions" style="margin-top:1.5rem">${Object.keys(STATUS).map((k) => status(/** @type {keyof typeof STATUS} */ (k))).join("")}</div>
</section>
<section class="section" style="padding-top:1rem">
  <div class="inner">
    ${DECISOES.map((g) => `<div class="decision-group"><h2>${g.grupo}</h2><ul class="decision-list">${g.itens.map(([t, s, d]) => `<li><strong>${t}</strong><p>${d}</p>${status(/** @type {keyof typeof STATUS} */ (s))}</li>`).join("")}</ul></div>`).join("")}
  </div>
</section>
<section class="section pearl">
  <div class="inner split">
    <div class="stack"><p class="eyebrow">Sequência recomendada</p><h2 class="h2">Da aprovação à produção.</h2></div>
    <ol class="steps">${PROXIMOS_PASSOS.map(([a, b]) => `<li><span><strong>${a}</strong><span>${b}</span></span></li>`).join("")}</ol>
  </div>
</section>
<section class="section">
  <div class="inner">
    <div class="section-head"><div><p class="eyebrow">Arquivos</p><h2 class="h2">Entregáveis disponíveis.</h2></div></div>
    <div class="downloads">${ENTREGAVEIS.map(([t, d, href]) => `<a class="download" href="${href}"><h3>${t}</h3><p>${d}</p><span class="link">${href.endsWith("/") ? "Abrir" : "Baixar"}</span></a>`).join("")}</div>
  </div>
</section>`;
  return layout({ page: "decisoes", path: "/decisoes/", title: "Decisões — Meu Cabelo Mais", description: "O que está proposto, o que falta aprovar e o que já foi verificado na identidade Meu Cabelo Mais.", body });
}

/* ------------------------------------------------------------------ Landing conceito */
export function landingConceito(/** @type {Ctx} */ ctx) {
  const body = `
<p class="prototype-bar">Protótipo de landing comercial — hipótese de comunicação, sem serviços, preços ou contatos reais. <a href="/decisoes/">Ver pendências</a></p>
<section class="lc-hero">
  <div class="copy">
    <p class="eyebrow">Meu Cabelo Mais ${status("conceito")}</p>
    <h1>Seu cabelo. <span class="serif-italic">Seu reconhecer</span></h1>
    <p class="lead">Um lugar para cuidar do cabelo com tempo, atenção e respeito à sua história. <em>(Texto de hipótese — depende do modelo de operação.)</em></p>
    <div class="actions"><span class="button fill" aria-disabled="true" role="link">Canal de contato em definição</span><a class="button" href="#como-funciona">Como poderia funcionar</a></div>
  </div>
  <div class="media">${mockupImg(ctx, "03-recepcao-principal", { sizes: "(min-width: 960px) 50vw, 100vw", eager: true })}</div>
</section>
<section class="section" id="filosofia">
  <div class="inner">
    <div class="section-head"><div><p class="eyebrow">Filosofia</p><h2 class="h2">Princípios antes de promessas.</h2></div><p class="lead">Estes princípios valem qualquer que seja a operação. São a base para a comunicação pública depois do discovery.</p></div>
    <div class="cards">${[["Clareza", "Explicar o que é real, o que é proposta e o que depende de validação."], ["Respeito", "Representar diversidade de texturas, idades e jornadas, sem estereótipos."], ["Cuidado", "Tempo e atenção como valores, não como argumentos de urgência."], ["Responsabilidade", "Nenhuma promessa de resultado, nenhum depoimento fabricado."]].map(([a, b], i) => `<div class="card"><span class="num">0${i + 1}</span><h3>${a}</h3><p>${b}</p></div>`).join("")}</div>
  </div>
</section>
<section class="section mist" id="como-funciona">
  <div class="inner split">
    <div class="stack"><p class="eyebrow">Jornada exemplificativa ${status("pendente")}</p><h2 class="h2">Como poderia ser a experiência.</h2><p class="lead">Estrutura de jornada para validar com a cliente. Nenhuma etapa descreve serviço existente.</p></div>
    <ol class="steps">${[["Primeiro contato", "Canal oficial a definir (e-mail, WhatsApp ou formulário com política de privacidade)."], ["Conversa inicial", "Entender expectativas e história — formato a definir."], ["Experiência", "Depende do modelo de operação confirmado."], ["Acompanhamento", "Somente se fizer parte da oferta real."]].map(([a, b]) => `<li><span><strong>${a}</strong><span>${b}</span></span></li>`).join("")}</ol>
  </div>
</section>
<section class="section">
  <div class="inner split">
    ${mockupFigure(ctx, "28-kit-presente-aberto", { sizes: "(min-width: 900px) 50vw, 100vw" })}
    <div class="stack"><p class="eyebrow">Possíveis diferenciais ${status("pendente")}</p><h2 class="h2">Hipóteses de posicionamento.</h2>
      <div class="hypothesis"><strong>Hipótese 1 · Experiência estética coerente</strong><p>Do letreiro à embalagem, a mesma linguagem transmite cuidado e consistência.</p></div>
      <div class="hypothesis"><strong>Hipótese 2 · Comunicação responsável</strong><p>Informação clara, sem promessas — diferencial a comprovar frente ao mercado.</p></div>
      <div class="hypothesis"><strong>Hipótese 3 · Atendimento personalizado</strong><p>Só pode ser comunicado se a operação real oferecer.</p></div>
    </div>
  </div>
</section>
<section class="section pearl">
  <div class="inner narrow faq">
    <p class="eyebrow">Perguntas frequentes · estrutura</p><h2 class="h2" style="margin-block:1rem 2rem">O que esta página ainda não responde.</h2>
    ${[["Quais serviços ou produtos são oferecidos?", "Ainda não definido. A resposta pública será escrita após a cliente confirmar a oferta."], ["Onde fica e como entrar em contato?", "Endereço e canais oficiais estão pendentes. Nenhum contato fictício é exibido."], ["Há resultados garantidos?", "A marca não promete resultados. Se houver atuação em saúde, a comunicação passará por revisão técnica, jurídica e regulatória."], ["Meus dados serão coletados aqui?", "Não. Este protótipo não tem formulário ativo e não coleta dados pessoais."]].map(([q, a]) => `<details><summary>${q}</summary><p>${a}</p></details>`).join("")}
  </div>
</section>`;
  return layout({ page: "landing-conceito", path: "/landing-conceito/", title: "Landing conceito — Meu Cabelo Mais", description: "Protótipo de landing comercial da Meu Cabelo Mais — hipótese de comunicação sem serviços ou contatos reais.", body });
}
