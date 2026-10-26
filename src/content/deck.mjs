// Apresentação 16:9 (1920 × 1080 px). A mesma marcação alimenta /apresentacao/ e o PDF.
import { ATMOSFERAS, CORES_APOIO, CORES_ORIGINAIS, CRITERIOS, ENTREGAVEIS, ESSENCIA, PROJETO, PROXIMOS_PASSOS, TAGLINES } from "./marca.mjs";
import { esc, item } from "./util.mjs";

/** @typedef {import("./util.mjs").Ctx} Ctx */
/** @typedef {{ titulo: string, html: string, cls?: string, thumb?: string }} Slide */

const pic = (/** @type {Ctx} */ ctx, /** @type {string} */ slug, cls = "bg") => ctx.sizes[slug]
  ? `<img class="${cls}" src="/mockups/${slug}-1600.webp" alt="${esc(item(ctx, slug)?.alt ?? "")}" width="${ctx.sizes[slug][0]}" height="${ctx.sizes[slug][1]}" decoding="async">`
  : `<div class="${cls} missing" role="img" aria-label="Imagem em produção"></div>`;
const cap = (/** @type {Ctx} */ ctx, /** @type {string} */ slug) => `<p class="s-cap">${esc(item(ctx, slug)?.titulo ?? "")} · simulação conceitual</p>`;
const foot = (/** @type {string} */ label) => `<footer class="s-foot"><span>Meu Cabelo Mais · proposta de identidade</span><span>${label}</span></footer>`;

/** @param {Ctx} ctx @returns {Slide[]} */
export function slides(ctx) {
  /** @type {Slide[]} */
  const list = [
    { titulo: "Capa", cls: "s-cover", thumb: "25-letreiro-aco-escovado", html: `<div class="cover-panel"><img class="cover-mark" src="/brand/assinatura-horizontal-fundo-escuro.svg" alt="Meu Cabelo Mais"><div><p class="s-eyebrow">Proposta de identidade · ${PROJETO.data}</p><h2 class="s-h1">Do símbolo<br>ao mundo.</h2></div></div><div class="cover-image">${pic(ctx, "25-letreiro-aco-escovado")}</div>${cap(ctx, "25-letreiro-aco-escovado")}` },

    { titulo: "A visão", cls: "s-paper", html: `<div class="s-grid two"><div><p class="s-eyebrow">A visão</p><h2 class="s-h1">Uma marca para se reconhecer.</h2></div>
      <div class="s-stack"><p class="s-lead">Uma marca brasileira de beleza e cuidado capilar que traduz sofisticação em uma experiência humana, clara e coerente.</p><p class="s-note">Posicionamento proposto. O modelo de operação, o público e os diferenciais serão confirmados no discovery.</p></div></div>${foot("02")}` },

    { titulo: "O Mais", cls: "s-split", html: `<div class="s-half"><img class="bg" src="/images/editorial-cachos-1200.webp" alt="Retrato de perfil em luz natural" width="1122" height="1402"></div>
      <div class="s-half s-pad s-dark"><p class="s-eyebrow">O nome</p><p class="s-quote">${ESSENCIA.frase}</p>
      <dl class="s-name">${ESSENCIA.nome.map(([w, t]) => `<div><dt>${w}</dt><dd>${t}</dd></div>`).join("")}</dl>
      <p class="s-note">Retrato de referência gerado por IA, para estudo de luz.</p></div>` },

    { titulo: "O símbolo", cls: "s-paper", html: `<div class="s-grid two center"><img class="s-logo" src="/brand/monograma-principal.svg" alt="Monograma Meu Cabelo Mais">
      <div class="s-stack"><p class="s-eyebrow">O símbolo</p><h2 class="s-h1">Um M didone atravessado por um C em crescente.</h2><p class="s-lead">Desenho original preservado sem alteração. O relevo em quatro camadas dá ao monograma o brilho de metal escovado.</p></div></div>${foot("04")}` },

    { titulo: "Claro e escuro", cls: "s-duo", html: `<div class="s-half s-center s-paper-bg"><img class="s-logo-md" src="/brand/logo-principal.svg" alt="Assinatura em cores originais"></div>
      <div class="s-half s-center s-dark"><img class="s-logo-md" src="/brand/logo-fundo-escuro.svg" alt="Assinatura para fundo escuro"></div>
      <p class="s-cap light">Assinatura principal · wordmark convertido em curvas e conferido pixel a pixel com o master</p>` },

    { titulo: "Paleta", cls: "s-paper", html: `<div class="s-head"><p class="s-eyebrow">Cor</p><h2 class="s-h2">Frieza mineral, calor de papel.</h2></div>
      <div class="s-palette">${CORES_APOIO.map((c) => `<div style="--c:${c.hex};--t:${c.texto}"><strong>${c.nome}</strong><span>${c.hex}</span></div>`).join("")}</div>
      <div class="s-palette mini">${CORES_ORIGINAIS.map((c) => `<div style="--c:${c.hex}" title="${c.nome}"></div>`).join("")}<span>Cores do master</span></div>${foot("06")}` },

    { titulo: "Tipografia", cls: "s-dark", html: `<div class="s-grid two"><div><p class="s-eyebrow">Tipografia</p><p class="s-type">Aa <em>Mais</em></p><p class="s-lead">Bodoni Moda para títulos. Lato para texto e interface. GFS Didot reservada ao wordmark.</p></div>
      <div class="s-stack s-type-list"><p class="t1">Há beleza no que muda</p><p class="t2">e no que permanece.</p><p class="t3">CUIDADO · PRESENÇA · ESCOLHA</p><p class="t4">Textos claros, frases curtas e muito respiro.</p></div></div>${foot("07")}` },

    { titulo: "Três atmosferas", cls: "s-paper", html: `<div class="s-head"><p class="s-eyebrow">Três atmosferas · um único logotipo</p><h2 class="s-h2">Escolha o clima, não a marca.</h2></div>
      <div class="s-routes">${ATMOSFERAS.map((a) => `<article>${pic(ctx, a.imagem, "r-img")}<div class="r-sw">${a.cores.map((c) => `<i style="--c:${c}"></i>`).join("")}</div><h3>${a.nome}</h3><p>${a.resumo}</p><span class="tag ${a.status === "Recomendada" ? "rec" : ""}">${a.status}</span></article>`).join("")}</div>${foot("08")}` },

    { titulo: "Recomendação", cls: "s-dark", html: `<div class="s-grid two"><div><p class="s-eyebrow">Recomendação</p><h2 class="s-h1">Editorial Silver.</h2><p class="s-lead">É a atmosfera mais fiel às cores do master e a que melhor se reproduz em metal, papel, bordado e tela.</p></div>
      <table class="s-table"><thead><tr><th></th>${ATMOSFERAS.map((a) => `<th>${a.nome}</th>`).join("")}</tr></thead><tbody>${Object.entries(CRITERIOS).map(([k, v]) => `<tr><th>${v}</th>${ATMOSFERAS.map((a) => `<td>${"●".repeat(a.notas[/** @type {keyof typeof a.notas} */ (k)])}<span class="off">${"●".repeat(5 - a.notas[/** @type {keyof typeof a.notas} */ (k)])}</span></td>`).join("")}</tr>`).join("")}</tbody></table></div>
      <p class="s-note abs">Notas comparativas da direção criativa — não substituem teste com público.</p>${foot("09")}` },

    { titulo: "Fachada", cls: "s-full", thumb: "01-fachada-diurna", html: `${pic(ctx, "01-fachada-diurna")}<div class="shade strong"></div><div class="s-copy bottom-left"><p class="s-eyebrow">Presença na rua</p><h2 class="s-h2">A primeira impressão, em aço escovado.</h2></div>${cap(ctx, "01-fachada-diurna")}` },
    { titulo: "Letreiro noturno", cls: "s-full", thumb: "02-letreiro-noturno", html: `${pic(ctx, "02-letreiro-noturno", "bg pos-bottom")}<div class="s-copy top-right"><p class="s-eyebrow">À noite</p><h2 class="s-h2">Luz que desenha o nome.</h2></div>${cap(ctx, "02-letreiro-noturno")}` },
    { titulo: "Recepção", cls: "s-full", thumb: "03-recepcao-principal", html: `${pic(ctx, "03-recepcao-principal")}<div class="shade strong"></div><div class="s-copy bottom-left"><p class="s-eyebrow">Recepção</p><h2 class="s-h2">O símbolo recebe.</h2></div>${cap(ctx, "03-recepcao-principal")}` },
    { titulo: "Experiência física", cls: "s-trio", thumb: "07-sinalizacao-interna", html: `${["04-balcao-recepcao", "07-sinalizacao-interna", "06-vidro-jateado"].map((s) => `<figure>${pic(ctx, s, "t-img")}<figcaption>${esc(item(ctx, s)?.titulo ?? "")}</figcaption></figure>`).join("")}<div class="s-copy over"><p class="s-eyebrow">Ambiente</p><h2 class="s-h3">Detalhes que orientam e acolhem.</h2></div>` },
    { titulo: "Papelaria", cls: "s-full", thumb: "27-conjunto-papelaria", html: `${pic(ctx, "27-conjunto-papelaria")}<div class="shade soft"></div><div class="s-copy top-right"><p class="s-eyebrow">Papelaria</p><h2 class="s-h2">Um sistema, do cartão à pasta.</h2></div>${cap(ctx, "27-conjunto-papelaria")}` },
    { titulo: "Acabamentos", cls: "s-split", thumb: "08-cartao-de-visita", html: `<div class="s-half wide">${pic(ctx, "08-cartao-de-visita")}</div><div class="s-half s-pad s-paper-bg"><p class="s-eyebrow">Acabamentos</p><h2 class="s-h3">Hot stamping prata, relevo seco e papel algodão.</h2><p class="s-lead">Acabamentos táteis comunicam cuidado antes de qualquer palavra.</p>${pic(ctx, "12-cartao-agradecimento", "inset")}</div>` },
    { titulo: "Embalagem", cls: "s-full", thumb: "28-kit-presente-aberto", html: `${pic(ctx, "28-kit-presente-aberto")}<div class="s-copy top-left dark-text"><p class="s-eyebrow">Embalagem</p><h2 class="s-h2">Abrir também é experiência.</h2></div>${cap(ctx, "28-kit-presente-aberto")}` },
    { titulo: "Linha de embalagens", cls: "s-trio", thumb: "14-sacola-premium", html: `${["14-sacola-premium", "16-frasco-cosmetico", "29-fita-personalizada"].map((s) => `<figure>${pic(ctx, s, "t-img")}<figcaption>${esc(item(ctx, s)?.titulo ?? "")}</figcaption></figure>`).join("")}<p class="s-note abs light">Sem produto, fórmula ou alegação definidos.</p>` },
    { titulo: "Vestuário e textura", cls: "s-split", thumb: "30-bordado-macro", html: `<div class="s-half wide">${pic(ctx, "30-bordado-macro")}</div><div class="s-half s-pad s-dark"><p class="s-eyebrow">Vestuário</p><h2 class="s-h3">Bordado tom sobre tom, discreto como uma assinatura.</h2>${pic(ctx, "19-uniforme", "inset tall pos-garment")}</div>` },
    { titulo: "Campanha", cls: "s-campaign", thumb: "24-story-vertical", html: `<div class="s-copy left-center"><p class="s-eyebrow">Campanha e redes</p><h2 class="s-h2">Uma imagem, uma frase, muito respiro.</h2><p class="s-lead">${TAGLINES[0]}</p></div><div class="phones">${pic(ctx, "23-post-instagram", "p1")}${pic(ctx, "24-story-vertical", "p2")}</div>` },
    { titulo: "Digital no desktop", cls: "s-split", thumb: "22-notebook-landing", html: `<div class="s-half s-pad s-paper-bg"><p class="s-eyebrow">Presença digital</p><h2 class="s-h3">O showroom, como você o vê agora.</h2><p class="s-lead">Capturas reais da página construída neste projeto, em notebook e smartphone.</p></div><div class="s-half wide">${pic(ctx, "22-notebook-landing")}</div>` },
    { titulo: "Digital no smartphone", cls: "s-split", thumb: "21-smartphone-landing", html: `<div class="s-half s-pad s-mist"><p class="s-eyebrow">No bolso</p><h2 class="s-h3">Leitura confortável, navegação clara, foco visível.</h2><p class="s-lead">Desenhado primeiro para telas pequenas, com contraste AA e movimento opcional.</p></div><div class="s-half wide">${pic(ctx, "21-smartphone-landing")}</div>` },
    { titulo: "Galeria", cls: "s-paper s-gallery", html: `<div class="s-head"><p class="s-eyebrow">Mais aplicações</p><h2 class="s-h3">${ctx.manifest.itens.length} simulações no catálogo completo.</h2></div><div class="mosaic">${["05-mesa-de-boas-vindas", "10-envelope", "15-caixa-rigida", "17-etiqueta-adesivo", "18-necessaire", "20-cracha", "26-placa-de-porta", "11-pasta-institucional"].map((s) => pic(ctx, s, "m-img")).join("")}</div>${foot("22")}` },
    { titulo: "Consistência", cls: "s-paper", html: `<div class="s-grid two"><div><p class="s-eyebrow">Manual de marca</p><h2 class="s-h2">Regras que protegem a assinatura.</h2><p class="s-lead">Grade de módulo x, área de proteção de 1x, reduções testadas, contraste verificado e usos incorretos ilustrados.</p></div>
      <img class="s-diagram" src="/brand/diagramas/protecao.webp" alt="Área de proteção da assinatura" width="2000" height="2000"></div>${foot("23")}` },
    { titulo: "Entregáveis", cls: "s-dark", html: `<div class="s-head"><p class="s-eyebrow">O que você recebe</p><h2 class="s-h2">Arquivos prontos para avaliar e orçar.</h2></div>
      <div class="s-cards">${ENTREGAVEIS.map(([t, d]) => `<div><h3>${t}</h3><p>${d}</p></div>`).join("")}</div><p class="s-note abs light">Artes-finais de produção são fechadas peça a peça, após medidas e provas aprovadas.</p>${foot("24")}` },
    { titulo: "Decisões", cls: "s-paper", html: `<div class="s-grid two"><div><p class="s-eyebrow">Para decidir</p><h2 class="s-h1">Quatro decisões simples.</h2></div>
      <ol class="s-list">${[["Aprovar a direção visual", "Editorial Silver ou outra atmosfera."], ["Escolher variantes", "Assinatura horizontal, padrão e tagline."], ["Validar o briefing", "Operação, público e diferenciais."], ["Informar dados reais", "Contatos, equipe, endereço e medidas."]].map(([a, b]) => `<li><strong>${a}</strong><span>${b}</span></li>`).join("")}</ol></div>${foot("25")}` },
    { titulo: "Próximos passos", cls: "s-mist", html: `<div class="s-head"><p class="s-eyebrow">Implantação</p><h2 class="s-h2">Da aprovação à produção.</h2></div><ol class="s-timeline">${PROXIMOS_PASSOS.map(([a, b]) => `<li><strong>${a}</strong><span>${b}</span></li>`).join("")}</ol>${foot("26")}` },
    { titulo: "Encerramento", cls: "s-dark s-pattern", html: `<div class="s-copy center"><img class="s-logo-close" src="/brand/monograma-perola.svg" alt="Monograma Meu Cabelo Mais"><p class="s-lead">Agradecemos a atenção.</p><p class="s-note light">Todas as aplicações são simulações conceituais, sujeitas à aprovação e à validação técnica.</p></div>` }
  ];
  return list;
}
