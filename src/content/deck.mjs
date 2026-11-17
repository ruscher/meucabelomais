// Apresentação 16:9 (1920 × 1080 px). A mesma marcação alimenta /apresentacao/ e o PDF.
import { CORES, ENTREGAVEIS, ESSENCIA, INSTITUCIONAL, PROJETO, PROXIMOS_PASSOS, SIMBOLO, UNIVERSOS } from "./marca.mjs";
import { DERIVADOS, PALETA } from "./paleta.mjs";
import { UNIVERSO_ROTULO, escolher, esc, item, universo } from "./util.mjs";

/** @typedef {import("./util.mjs").Ctx} Ctx */
/** @typedef {import("./util.mjs").Mockup} Mockup */
/** @typedef {{ titulo: string, html: string, cls?: string, thumb?: string }} Slide */

/** @param {Ctx} ctx @returns {Slide[]} */
export function slides(ctx) {
  const pic = (/** @type {string|undefined} */ slug, cls = "bg") => slug && ctx.sizes[slug]
    ? `<img class="${cls}" src="/mockups/${slug}-1600.webp" alt="${esc(item(ctx, slug)?.alt ?? "")}" width="${ctx.sizes[slug][0]}" height="${ctx.sizes[slug][1]}" decoding="async">`
    : `<div class="${cls} missing" role="img" aria-label="Imagem em produção"></div>`;
  const cap = (/** @type {string|undefined} */ slug) => slug && item(ctx, slug) ? `<p class="s-cap">${esc(/** @type {Mockup} */ (item(ctx, slug)).titulo)} · ${UNIVERSO_ROTULO[universo(/** @type {Mockup} */ (item(ctx, slug)))]} · simulação conceitual</p>` : "";
  const foot = (/** @type {number} */ n) => `<footer class="s-foot"><span>MeuCabeloMais · nova identidade</span><span>${String(n).padStart(2, "0")}</span></footer>`;
  /** Primeiro mockup disponível por universo/categoria (com fallback para qualquer categoria do universo). */
  const um = (/** @type {import("./util.mjs").Universo} */ u, /** @type {string|undefined} */ categoria, preferir = /** @type {string[]} */ ([]), excluir = /** @type {string[]} */ ([])) =>
    (escolher(ctx, { universo: u, categoria, preferir, excluir })[0] ?? escolher(ctx, { universo: u, excluir })[0])?.slug;
  const usados = /** @type {string[]} */ ([]);
  const pega = (/** @type {import("./util.mjs").Universo} */ u, /** @type {string|undefined} */ categoria, preferir = /** @type {string[]} */ ([])) => { const s = um(u, categoria, preferir, usados); if (s) usados.push(s); return s; };

  const fachadaC = pega("feminino-claro", "arquitetura", ["a01-fachada-diurna-clara"]);
  const fachadaA = pega("masculino-azul", "arquitetura", ["b01-fachada-azul"]);
  const recepC = pega("feminino-claro", "arquitetura", ["a03-recepcao-clara", "a04-balcao-recepcao-claro"]);
  const recepA = pega("masculino-azul", "arquitetura", ["b04-recepcao-azul", "b05-balcao-recepcao-azul"]);
  const papC = pega("feminino-claro", "papelaria");
  const papA = pega("masculino-azul", "papelaria");
  const vest = pega("institucional", "vestuario") ?? pega("masculino-azul", "vestuario") ?? pega("feminino-claro", "vestuario");
  const embC = pega("feminino-claro", "embalagens");
  const embA = pega("masculino-azul", "embalagens");
  const digi = pega("feminino-claro", "digital", ["a14-post-claro"]) ?? pega("masculino-azul", "digital");
  const digi2 = pega("feminino-claro", "digital", ["a16-smartphone-claro"]) ?? pega("masculino-azul", "digital");
  const landD = pega("institucional", "digital", ["c16-landing-dispositivos"]) ?? pega("masculino-azul", "digital", ["b15-notebook-azul"]);
  const final = pega("masculino-azul", "arquitetura", ["b03-letreiro-noturno"]) ?? fachadaA;

  /** Slide de imagem cheia com título. */
  const cheio = (/** @type {string} */ titulo, /** @type {string|undefined} */ slug, /** @type {string} */ eyebrow, /** @type {string} */ texto, n = 0) =>
    ({ titulo, cls: "s-full", thumb: slug, html: `${pic(slug)}<div class="shade"></div><div class="s-over"><p class="s-eyebrow">${eyebrow}</p><h2 class="s-h2">${titulo}</h2><p class="s-lead">${texto}</p></div>${cap(slug)}${n ? "" : ""}` });

  /** @type {Slide[]} */
  const list = [
    { titulo: "A nova era de MeuCabeloMais", cls: "s-azul s-cover", thumb: fachadaA, html: `<div class="cover-left"><img class="cover-mark" src="/brand/mcm-masculino-azul-metalico.svg" alt="MeuCabeloMais"><div><p class="s-eyebrow">Nova identidade · ${PROJETO.data}</p><p class="s-h1">A nova era de<br>MeuCabeloMais.</p></div></div><div class="cover-right">${pic(fachadaA)}</div>${cap(fachadaA)}` },

    { titulo: "Problema e oportunidade", cls: "s-claro", html: `<div class="s-grid two"><div><p class="s-eyebrow">Por que evoluir</p><h2 class="s-h2">Uma marca nova pede um sistema à altura.</h2></div>
      <div class="s-stack"><p class="s-lead">A nova arte chegou como imagem. Para virar marca, ela precisa de vetor real, cores exatas, regras e aplicações — e de espaço para dois públicos sem dividir a empresa em duas.</p>
      <ul class="s-list"><li>Uma referência PNG → um kit vetorial completo</li><li>Seis cores oficiais → um sistema de tokens</li><li>Duas atmosferas → uma única marca</li></ul></div></div>${foot(2)}` },

    { titulo: "Da referência ao vetor", cls: "s-claro", html: `<div class="s-grid wide"><img class="s-figure" src="/images/auditoria/nova-logo-comparacao.webp" alt="Master ajustado, kit gerado, sobreposição e diferenças" width="2030" height="1500">
      <div class="s-stack"><p class="s-eyebrow">Master vetorial</p><h2 class="s-h2">Um desenho, ajustado à mão.</h2><p class="s-lead">C, fios e nome redesenhados em curvas Bézier a partir do conceito. Todo o kit sai desse master, ponto a ponto.</p><p class="s-note">Sem imagem embutida e sem fonte. Mesmo resultado em três motores de renderização.</p></div></div>${foot(3)}` },

    { titulo: "O monograma e a mecha", cls: "s-azul", html: `<div class="s-grid two center"><img class="s-logo" src="/brand/mcm-monograma-masculino-azul-metalico.svg" alt="Monograma MCM metálico">
      <div class="s-stack"><p class="s-eyebrow">O símbolo</p><h2 class="s-h2">M · C · M, atravessados por um fio.</h2>${SIMBOLO.slice(0, 3).map(([t, d]) => `<p class="s-body"><strong>${t}.</strong> ${d}</p>`).join("")}<p class="s-note">Leitura criativa proposta, não fato histórico.</p></div></div>${foot(4)}` },

    { titulo: "Princípios visuais", cls: "s-claro", html: `<p class="s-eyebrow">Princípios</p><h2 class="s-h2">Um vetor. Duas luzes. Nenhuma promessa vazia.</h2>
      <div class="s-cards">${[["Mesmo símbolo", "Geometria idêntica em todas as versões."], ["Cor por contexto", "Universo muda cor e material, nunca a forma."], ["Bronze em comum", "O metal que une os dois universos."], ["Honestidade", "Simulações rotuladas; nada inventado."]].map(([a, b], i) => `<div><span>0${i + 1}</span><strong>${a}</strong><p>${b}</p></div>`).join("")}</div>${foot(5)}` },

    { titulo: "A paleta oficial", cls: "s-claro", html: `<p class="s-eyebrow">Paleta oficial</p><h2 class="s-h2">Seis cores. Grafia exata.</h2>
      <div class="s-palette">${CORES.map((c) => `<div style="background:${c.hex};color:${c.texto}"><strong>${c.nome}</strong><span>${c.hex}</span></div>`).join("")}</div>${foot(6)}` },

    { titulo: "Feminino — Claro", cls: "s-claro s-split", thumb: papC, html: `<div class="s-half s-pad"><p class="s-eyebrow">Universo 1</p><h2 class="s-h2">Feminino — Claro</h2><img class="s-sig" src="/brand/mcm-feminino-claro.svg" alt="Assinatura clara"><p class="s-body">${UNIVERSOS[0].resumo}</p><div class="s-chips">${UNIVERSOS[0].cores.map((c) => `<span style="background:${c}"></span>`).join("")}</div></div><div class="s-half">${pic(papC)}</div>${cap(papC)}` },

    { titulo: "Masculino — Azul", cls: "s-azul s-split", thumb: papA, html: `<div class="s-half">${pic(papA)}</div><div class="s-half s-pad"><p class="s-eyebrow">Universo 2</p><h2 class="s-h2">Masculino — Azul</h2><img class="s-sig" src="/brand/mcm-masculino-azul.svg" alt="Assinatura azul"><p class="s-body">${UNIVERSOS[1].resumo}</p><div class="s-chips">${UNIVERSOS[1].cores.map((c) => `<span style="background:${c}"></span>`).join("")}</div></div>${cap(papA)}` },

    { titulo: "As duas versões lado a lado", cls: "s-duo", html: `<div class="s-duo-half" style="background:${DERIVADOS.marfim.hex}"><img src="/brand/mcm-feminino-claro.svg" alt="Versão clara"><p>Feminino — Claro</p></div><div class="s-duo-half" style="background:${PALETA.petroleo.hex};color:${PALETA.champagne.hex}"><img src="/brand/mcm-masculino-azul.svg" alt="Versão azul"><p>Masculino — Azul</p></div><p class="s-duo-note">Mesmo vetor, mesmas proporções. Muda a luz.</p>` },

    { titulo: "Institucional e acabamentos", cls: "s-claro", html: `<div class="s-grid two center"><div class="s-plates"><div style="background:${PALETA.champagne.hex}"><img src="/brand/mcm-institucional.svg" alt="Institucional sobre champagne"></div><div style="background:${PALETA.petroleo.hex}"><img src="/brand/mcm-institucional.svg" alt="Institucional sobre petróleo"></div><div style="background:#fff"><img src="/brand/mcm-uma-cor-preto.svg" alt="Uma cor"></div><div style="background:${PALETA.petroleo.hex}"><img src="/brand/mcm-masculino-azul-metalico.svg" alt="Metálico"></div></div>
      <div class="s-stack"><p class="s-eyebrow">Sistema de formas</p><h2 class="s-h2">Bronze institucional, metálico editorial, uma cor para produção.</h2><p class="s-body">${INSTITUCIONAL.resumo}</p><p class="s-note">Tipografia de apoio: Bodoni Moda (títulos) e Lato (texto), ambas OFL.</p></div></div>${foot(10)}` },

    cheio("Fachada — Claro", fachadaC, "Arquitetura · Feminino — Claro", "Letras em relevo sobre fachada clara, com luz natural."),
    cheio("Fachada — Azul", fachadaA === final ? fachadaA : fachadaA, "Arquitetura · Masculino — Azul", "Bronze e champagne sobre azul-petróleo."),
    cheio("Recepção — Claro", recepC, "Ambiente · Feminino — Claro", "Madeira clara, pedra e a marca em relevo."),
    cheio("Recepção — Azul", recepA, "Ambiente · Masculino — Azul", "Parede petróleo, metal bronze, luz indireta."),
    cheio("Papelaria — Claro", papC === undefined ? undefined : pega("feminino-claro", "papelaria") ?? papC, "Papelaria · Feminino — Claro", "Papel marfim, hot stamping bronze."),
    cheio("Papelaria — Azul", pega("masculino-azul", "papelaria") ?? papA, "Papelaria · Masculino — Azul", "Cartão petróleo, foil champagne."),
    cheio("Uniformes e acessórios", vest, "Vestuário e objetos", "Bordado do monograma, crachá e acessórios."),
    { titulo: "Embalagens conceituais", cls: "s-claro s-two-pics", thumb: embC, html: `<div>${pic(embC, "inset")}${cap(embC)}</div><div>${pic(embA, "inset")}${cap(embA)}</div><div class="s-over-top"><p class="s-eyebrow">Embalagens · conceito, sem claims</p><h2 class="s-h3">Uma linha clara, uma linha azul.</h2></div>` },
    cheio("Digital e redes sociais", digi, "Digital", "Posts, stories e avatar com o símbolo reduzido."),
    cheio("Landing page — desktop", landD, "Landing conceitual", "Hero dividido em dois universos; a escolha é do visitante."),
    cheio("Landing page — mobile", digi2, "Landing conceitual · mobile", "Mobile-first, contraste AA, movimento reduzido respeitado."),

    { titulo: "Manual e governança", cls: "s-claro", html: `<div class="s-grid two center"><img class="s-figure" src="/brand/diagramas/protecao.webp" alt="Área de proteção" width="2000" height="1400">
      <div class="s-stack"><p class="s-eyebrow">Manual de marca</p><h2 class="s-h2">Regras claras para usar sem medo de errar.</h2><ul class="s-list"><li>Área de proteção de 1 X</li><li>Tamanhos mínimos testados</li><li>Contraste WCAG calculado</li><li>Usos incorretos e produção gráfica</li></ul></div></div>${foot(22)}` },

    { titulo: "Kit vetorial e entregáveis", cls: "s-azul", html: `<p class="s-eyebrow">Entregáveis</p><h2 class="s-h2">Tudo pronto para avaliar e orçar.</h2>
      <div class="s-cards">${ENTREGAVEIS.slice(0, 4).map(([t, d]) => `<div><strong>${t}</strong><p>${d}</p></div>`).join("")}</div>${foot(23)}` },

    { titulo: "Decisões para a cliente", cls: "s-claro", html: `<div class="s-grid two"><div><p class="s-eyebrow">Para aprovar</p><h2 class="s-h2">O que precisamos de você.</h2></div>
      <ul class="s-list">${["O master vetorial representa a nova marca", "Versão Feminino — Claro (ou tom sobre tom)", "Versão Masculino — Azul", "Assinatura institucional em bronze", "Grafia: MeuCabeloMais / Meu Cabelo Mais", "Segmento, oferta e dados reais de contato"].map((t) => `<li>${t}</li>`).join("")}</ul></div>${foot(24)}` },

    { titulo: "Próximas etapas", cls: "s-claro", html: `<p class="s-eyebrow">Próximas etapas</p><h2 class="s-h2">Da aprovação à produção.</h2>
      <ol class="s-steps">${PROXIMOS_PASSOS.map(([a, b]) => `<li><strong>${a}</strong><span>${b}</span></li>`).join("")}</ol>${foot(25)}` },

    { titulo: "Encerramento", cls: "s-full s-end", thumb: final, html: `${pic(final)}<div class="shade strong"></div><div class="s-over center"><img class="s-end-mark" src="/brand/mcm-masculino-azul-metalico.svg" alt="MeuCabeloMais"><p class="s-quote">${ESSENCIA.frase}</p></div>${cap(final)}` }
  ];
  return list;
}
