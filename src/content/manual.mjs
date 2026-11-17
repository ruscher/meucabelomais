// Manual de marca da nova identidade MCM: uma fonte de conteúdo para /manual/ (responsivo) e para o PDF A4.
// Cada página é uma página do PDF; `soImpressao` marca capa, ficha/sumário e contracapa.
import cmyk from "../data/cores-cmyk.json" with { type: "json" };
import { CORES, DECISOES, ESSENCIA, INSTITUCIONAL, PERSONALIDADE, POSICIONAMENTO, PROJETO, PROXIMOS_PASSOS, SIMBOLO, TAGLINES, TIPOGRAFIA, UNIVERSOS, VOZ } from "./marca.mjs";
import { DERIVADOS, ESQUEMAS, METAIS, PALETA, PARES, TEMAS, nomeDaCor } from "./paleta.mjs";
import { UNIVERSO_ROTULO, escolher, esc, mockupFigure, status } from "./util.mjs";

/** @typedef {import("./util.mjs").Ctx} Ctx */
/** @typedef {{ id: string, no: string, titulo: string, status?: "conceito"|"pendente"|"validado"|"aprovado", html: string, soImpressao?: boolean, tema?: string }} Pagina */

const MARFIM = DERIVADOS.marfim.hex;
const plate = (/** @type {string} */ src, /** @type {string} */ alt, /** @type {string} */ cap, fundo = MARFIM, cls = "", imgCls = "") => {
  const escuro = [PALETA.petroleo.hex, DERIVADOS.petroleoNoite.hex, PALETA.terracota.hex, "#000000", PALETA.taupe.hex].includes(fundo);
  return `<div class="plate ${cls}" style="--pl:${fundo};--pl-text:${escuro ? PALETA.champagne.hex : PALETA.petroleo.hex}"><img${imgCls ? ` class="${imgCls}"` : ""} src="${src}" alt="${esc(alt)}" loading="lazy"><span class="cap">${cap}</span></div>`;
};
const cmykText = (/** @type {string} */ hex, /** @type {"fogra39"|"fogra29"} */ k) => /** @type {Record<string, Record<string, number[]>>} */ (cmyk.cores)[hex.toUpperCase()]?.[k]?.join(" · ") ?? "—";
const lista = (/** @type {string[]} */ itens) => `<ul class="checklist">${itens.map((t) => `<li>${t}</li>`).join("")}</ul>`;
const spec = (/** @type {[string, string][]} */ linhas) => `<table class="spec"><tbody>${linhas.map(([a, b]) => `<tr><th>${a}</th><td>${b}</td></tr>`).join("")}</tbody></table>`;
const nada = `<p class="note">Imagem em produção nesta categoria — a página será atualizada com os renders finais.</p>`;

/** @param {Ctx} ctx @returns {Pagina[]} */
export function manualPages(ctx) {
  const fig = (/** @type {string} */ slug) => mockupFigure(ctx, slug, { sizes: "(min-width: 900px) 40vw, 100vw" });
  /** Duas figuras da categoria: uma clara e uma azul (ou o que houver). */
  const dupla = (/** @type {string} */ categoria, preferir = /** @type {string[]} */ ([])) => {
    const c = escolher(ctx, { universo: "feminino-claro", categoria, preferir });
    const a = escolher(ctx, { universo: "masculino-azul", categoria, preferir });
    const itens = [...c, ...a];
    if (itens.length < 2) itens.push(...escolher(ctx, { categoria, n: 2, excluir: itens.map((i) => i.slug) }));
    return itens.length ? `<div class="cols-2">${itens.slice(0, 2).map((i) => fig(i.slug)).join("")}</div>` : nada;
  };
  const tres = (/** @type {string} */ categoria, excluir = /** @type {string[]} */ ([])) => {
    const itens = escolher(ctx, { categoria, n: 3, excluir });
    return itens.length ? `<div class="cols-3">${itens.map((i) => fig(i.slug)).join("")}</div>` : "";
  };

  /** @type {Omit<Pagina, "no">[]} */
  const pages = [
    { id: "capa", titulo: "Capa", soImpressao: true, tema: "capa", html: `
      <div class="cover"><img class="cover-logo" src="/brand/mcm-masculino-azul-metalico.svg" alt="MeuCabeloMais">
      <div><p class="eyebrow">Manual de marca · versão ${PROJETO.versao}</p><h1>Uma marca. Dois universos.</h1><p>${PROJETO.data} · proposta para aprovação</p></div></div>` },

    { id: "ficha", titulo: "Ficha do projeto e sumário", soImpressao: true, html: `
      <div class="cols-2"><div class="stack"><p class="lead">Este manual reúne as regras para usar a nova identidade MeuCabeloMais com consistência — e deixa visível o que ainda é proposta.</p>
      ${spec([["Marca", `${PROJETO.nome} (grafia do logotipo: ${PROJETO.grafia})`], ["Razão social", `${PROJETO.razao} (informada pelo proprietário)`], ["Versão", `${PROJETO.versao} · ${PROJETO.data}`], ["Referência", `assets/brand/source/nova-logo-mcm-referencia.png<br>SHA-256 ${PROJETO.referenciaSha.slice(0, 16)}…`], ["Identidade anterior", `Arquivada (tag git identidade-v1)`]])}</div>
      <div class="stack"><p class="eyebrow">Legenda de situação</p>
        <p>${status("aprovado")} Aprovado pela cliente.</p><p>${status("validado")} Verificado tecnicamente neste projeto.</p>
        <p>${status("conceito")} Proposta criativa para avaliação.</p><p>${status("pendente")} Depende de decisão ou dado da cliente.</p>
        <p class="note">Todas as imagens de aplicação são simulações conceituais. Nenhuma representa instalação, produto ou serviço existente.</p></div></div>` },

    { id: "introducao", titulo: "Introdução e visão", status: "conceito", html: `
      <div class="cols-2"><div class="stack"><p class="quote">${ESSENCIA.frase}</p>${ESSENCIA.manifesto.map((l) => `<p class="lead">${l}</p>`).join("")}</div>
      <div class="stack">${plate("/brand/mcm-masculino-azul.svg", "Assinatura no universo azul", "Masculino — Azul", PALETA.petroleo.hex)}${plate("/brand/mcm-feminino-claro.svg", "Assinatura no universo claro", "Feminino — Claro")}</div></div>
      <p class="note">A nova marca substitui a identidade anterior (monograma em crescente, arquivado). Este manual cobre somente a nova marca MCM.</p>` },

    { id: "posicionamento", titulo: "Conceito, essência e posicionamento", status: "conceito", html: `
      <div class="cols-2"><div class="stack"><p class="eyebrow">Proposta de posicionamento</p><p class="lead">${POSICIONAMENTO.proposta}</p><p>${POSICIONAMENTO.valor}</p><p><strong>Promessa ética:</strong> ${POSICIONAMENTO.promessa}</p></div>
      <div class="stack"><p class="eyebrow">O nome</p><div class="name-grid">${ESSENCIA.nome.map(([w, t]) => `<div><strong>${w}</strong><p>${t}</p></div>`).join("")}</div>
      <p class="eyebrow">A validar com a cliente ${status("pendente")}</p>${lista(POSICIONAMENTO.aValidar)}</div></div>` },

    { id: "personalidade", titulo: "Personalidade e tom de voz", status: "conceito", html: `
      <div class="cols-2"><div class="stack"><p class="eyebrow">Personalidade</p><ul class="steps">${PERSONALIDADE.map(([a, b]) => `<li><span><strong>${a}</strong><span>${b}</span></span></li>`).join("")}</ul></div>
      <div class="stack"><p class="eyebrow">Escrever assim / não assim</p>${spec(VOZ.exemplos.map(([a, b]) => [a, `<s>${b}</s>`]))}
      <p><strong>Palavras de apoio:</strong> ${VOZ.usar.join(", ")}.</p><p><strong>Evitar:</strong> ${VOZ.evitar.join(", ")}.</p>
      <p class="eyebrow">Taglines propostas ${status("pendente")}</p><p class="serif-italic">${TAGLINES.join(" · ")}</p></div></div>` },

    { id: "moodboard", titulo: "Referências e moodboard próprio", status: "conceito", html: `
      <div class="cols-2">${UNIVERSOS.map((u) => { const [m] = escolher(ctx, { universo: /** @type {any} */ (u.esquema) }); return `<div class="stack"><p class="eyebrow">${u.nome}</p>${m ? fig(m.slug) : plate(`/brand/mcm-${u.esquema}.svg`, u.nome, u.nome, u.id === "azul" ? PALETA.petroleo.hex : MARFIM)}<div class="chips" style="display:flex;gap:.4rem">${u.cores.map((c) => `<span style="--c:${c}"></span>`).join("")}</div><p>${u.resumo}</p><p class="note">Materiais: ${u.materiais.join("; ")}.</p></div>`; }).join("")}</div>
      <p class="note">Moodboard composto só com imagens produzidas neste projeto. Referências de navegação e conteúdo (manual.com.br, forhers.com) foram estudadas como padrões abstratos; nenhum layout, texto ou imagem foi copiado.</p>` },

    { id: "referencia-vetor", titulo: "A nova marca: o master vetorial", status: "validado", html: `
      <img class="diagram" src="/images/auditoria/nova-logo-comparacao.webp" alt="Master ajustado, kit gerado na paleta oficial, contorno sobreposto e mapa de diferenças" loading="lazy">
      <div class="cols-2"><div class="stack">${spec([["Origem", "Conceito em PNG vetorizado e depois ajustado à mão no Inkscape: bojo do C, os dois fios da mecha e o nome em três palavras, com pingo do “i” redondo."], ["Fonte única", "O master SVG alimenta todas as peças: um script lê as curvas e gera cores, versões, ícones, diagramas e mockups 3D."], ["Fidelidade", "Kit × master: IoU 1,000 em todas as regiões. librsvg, Inkscape e Chromium com a mesma cobertura."]])}</div>
      <div class="stack"><p>O master é o desenho: <strong>as cores dele não são copiadas</strong>. Cada peça recebe a paleta oficial pelo papel que tem (letra, cobre, fio, estrela, filete). Para ajustar uma curva, edite o master e gere o kit de novo.</p><p class="note">Relatório completo: assets/brand/audit/verificacao-svg.md.</p></div></div>` },

    { id: "anatomia", titulo: "Anatomia da marca", status: "validado", html: `
      <img class="diagram" src="/brand/diagramas/anatomia.webp" alt="Anatomia: estrela superior, M esquerdo, C central, mecha com dois fios, M direito, wordmark, filetes e estrela" loading="lazy">
      <div class="cols-4">${SIMBOLO.map(([t, d]) => `<div class="stack" style="--stack:.5rem"><p class="eyebrow">${t}</p><p class="note">${d}</p></div>`).join("")}</div>` },

    { id: "monograma", titulo: "Monograma, mecha e estrelas", status: "conceito", html: `
      <div class="cols-3">${plate("/brand/mcm-monograma-masculino-azul.svg", "Monograma azul", "Monograma · azul", PALETA.petroleo.hex)}${plate("/brand/mcm-monograma-feminino-claro.svg", "Monograma claro", "Monograma · claro")}${plate("/brand/mcm-simbolo-reduzido-masculino-azul.svg", "Símbolo reduzido", "Símbolo reduzido (sem estrela)", PALETA.petroleo.hex)}</div>
      <div class="cols-2"><div class="stack"><p>O monograma é o símbolo autônomo da marca: avatar, selo, hot stamping, bordado e favicon. A estrela superior acompanha o monograma sempre que ele tiver mais de 48 px ou 12 mm; abaixo disso usa-se o <strong>símbolo reduzido</strong>.</p></div>
      <div class="stack">${lista(["Nunca separar a mecha do C nem redesenhar os fios", "Nunca girar o monograma (a mecha sobe para a direita)", "A ordem de pintura é fixa: Ms e C embaixo, fios por cima", "Os sulcos entre fios e letras fazem parte do desenho"])}</div></div>` },

    { id: "wordmark", titulo: "Wordmark e grafia", status: "pendente", html: `
      ${plate("/brand/mcm-wordmark-masculino-azul.svg", "Wordmark MeuCabeloMais", "Wordmark · azul", PALETA.petroleo.hex, "", "")}
      <div class="cols-2"><div class="stack"><p>O wordmark está desenhado no master e é entregue em curvas. São três palavras com espaço entre elas — “Cabelo” ao centro, em cobre — e o pingo do “i” é redondo. O espaçamento é parte do desenho.</p>
      ${spec([["No logotipo", "Meu Cabelo Mais (três palavras, M, C e M maiúsculos)"], ["Em textos corridos", "Meu Cabelo Mais (separado) — proposta"], ["Em URLs e @", "meucabelomais (minúsculas)"]])}</div>
      <div class="stack"><p class="eyebrow">Regras</p>${lista(["Não redigitar o nome em outra fonte para substituir o logotipo", "Não alterar o espacejamento entre letras ou palavras", "Não colorir “Meu” e “Mais” em cobre: o cobre é de “Cabelo”", "Wordmark isolado só onde o monograma já aparece por perto"])}</div></div>` },

    { id: "grade", titulo: "Grade e proporção", status: "validado", html: `
      <img class="diagram" src="/brand/diagramas/grade.webp" alt="Assinatura vertical sobre grade de módulo X/2, com eixo das estrelas e linhas de alinhamento" loading="lazy">
      <div class="cols-2"><p>Módulo de construção: <strong>X/2</strong>, sendo X a altura do “M” de “Meu”. As duas estrelas compartilham o mesmo eixo vertical, que é o eixo ótico da assinatura.</p><p class="note">A grade documenta a geometria do master; ela não força o desenho a coincidir com a grade, que serve para posicionar a marca em layouts.</p></div>` },

    { id: "protecao", titulo: "Área de proteção", status: "conceito", html: `
      <div class="cols-2"><img class="diagram" src="/brand/diagramas/protecao.webp" alt="Área de proteção de 1 X em volta da assinatura" loading="lazy">
      <div class="stack"><p class="lead">Nenhum texto, borda ou imagem entra a menos de <strong>1 X</strong> da assinatura.</p>${spec([["Assinatura vertical", "1 X em todos os lados"], ["Assinatura horizontal", "1 X; 0,5 X em testeiras com altura restrita"], ["Monograma", "0,5 X do próprio monograma"], ["Sobre fotografia", "Área calma, sem textura forte atrás do wordmark"]])}</div></div>` },

    { id: "reducao", titulo: "Tamanhos mínimos", status: "validado", html: `
      <div class="ladder">${[80, 120, 160, 240].map((w) => `<figure><img src="/brand/testes/mcm-masculino-azul-${w}.png" alt="Assinatura a ${w} px" width="${w}" style="width:${w}px;background:${PALETA.petroleo.hex};padding:6px"><figcaption>${w} px</figcaption></figure>`).join("")}</div>
      <div class="ladder">${[24, 32, 48, 64].map((w) => `<figure><img src="/brand/testes/mcm-monograma-masculino-azul-${w}.png" alt="Monograma a ${w} px" width="${w}" style="width:${w}px;background:${PALETA.petroleo.hex};padding:4px"><figcaption>${w} px</figcaption></figure>`).join("")}${[16, 24, 32].map((w) => `<figure><img src="/brand/testes/mcm-simbolo-reduzido-masculino-azul-${w}.png" alt="Símbolo reduzido a ${w} px" width="${w}" style="width:${w}px;background:${PALETA.petroleo.hex};padding:3px"><figcaption>reduzido ${w} px</figcaption></figure>`).join("")}</div>
      ${spec([["Assinatura vertical", "≥ 160 px de largura na tela · ≥ 35 mm impressa (abaixo disso o wordmark perde as serifas)"], ["Assinatura horizontal", "≥ 160 px · ≥ 40 mm"], ["Monograma com estrela", "≥ 48 px · ≥ 12 mm"], ["Símbolo reduzido", "16–47 px (favicon, avatar)"], ["Bordado", "monograma ≥ 25 mm de altura, sujeito a teste de ponto"]])}
      <p class="note">PNGs renderizados no tamanho exato de uso (sem reamostragem pelo navegador).</p>` },

    { id: "assinaturas", titulo: "Assinatura principal e composições", status: "pendente", html: `
      <div class="cols-2">${plate("/brand/mcm-masculino-azul.svg", "Assinatura vertical", "Vertical · principal", PALETA.petroleo.hex)}${plate("/brand/mcm-horizontal-masculino-azul.svg", "Assinatura horizontal", "Horizontal · derivada", PALETA.petroleo.hex)}</div>
      <div class="cols-2">${plate("/brand/mcm-monograma-feminino-claro.svg", "Monograma", "Monograma")}${plate("/brand/mcm-wordmark-ornamento.svg", "Wordmark com ornamento", "Wordmark + ornamento", PALETA.petroleo.hex)}</div>
      <p class="note">A vertical é a assinatura da referência. Horizontal, wordmark isolado e símbolo reduzido são derivações propostas.</p>` },

    { id: "feminino-claro", titulo: "Versão Feminino — Claro", status: "pendente", tema: "claro", html: `
      <div class="cols-2">${plate("/brand/mcm-feminino-claro.svg", "Assinatura Feminino — Claro", "Sobre marfim")}${plate("/brand/mcm-feminino-claro.svg", "Assinatura Feminino — Claro sobre champagne", "Sobre champagne", PALETA.champagne.hex)}</div>
      <div class="cols-2"><div class="stack">${spec(Object.entries(ESQUEMAS["feminino-claro"].cores).map(([k, v]) => [k, `${nomeDaCor(v)} <span class="note">${v}</span>`]))}</div>
      <div class="stack"><p>${ESQUEMAS["feminino-claro"].descricao}</p><p>${UNIVERSOS[0].fotografia}</p><p><strong>Evitar:</strong> ${UNIVERSOS[0].evitar}</p>
      ${plate("/brand/mcm-feminino-tom-sobre-tom.svg", "Alternativa tom sobre tom", "Alternativa · tom sobre tom (pendente)", PALETA.champagne.hex)}</div></div>` },

    { id: "masculino-azul", titulo: "Versão Masculino — Azul", status: "pendente", tema: "azul", html: `
      <div class="cols-2">${plate("/brand/mcm-masculino-azul.svg", "Assinatura Masculino — Azul", "Sobre petróleo", PALETA.petroleo.hex)}${plate("/brand/mcm-masculino-azul.svg", "Assinatura Masculino — Azul sobre petróleo-noite", "Sobre petróleo-noite (derivado)", DERIVADOS.petroleoNoite.hex)}</div>
      <div class="cols-2"><div class="stack">${spec(Object.entries(ESQUEMAS["masculino-azul"].cores).map(([k, v]) => [k, `${nomeDaCor(v)} <span class="note">${v}</span>`]))}</div>
      <div class="stack"><p>${ESQUEMAS["masculino-azul"].descricao}</p><p>${UNIVERSOS[1].fotografia}</p><p><strong>Evitar:</strong> ${UNIVERSOS[1].evitar}</p></div></div>` },

    { id: "institucional", titulo: "Assinatura institucional e convivência", status: "pendente", html: `
      <div class="cols-2">${plate("/brand/mcm-institucional.svg", "Institucional sobre champagne", "Sobre champagne", PALETA.champagne.hex)}${plate("/brand/mcm-institucional.svg", "Institucional sobre petróleo", "Sobre petróleo", PALETA.petroleo.hex)}</div>
      <p class="lead">${INSTITUCIONAL.resumo}</p>
      ${spec(/** @type {[string, string][]} */ (INSTITUCIONAL.regras))}` },

    { id: "monocromia", titulo: "Monocromia, alto contraste e negativo", status: "conceito", html: `
      <div class="cols-4">${plate("/brand/mcm-uma-cor-preto.svg", "Uma cor preta", "Preto", "#FFFFFF")}${plate("/brand/mcm-uma-cor-branco.svg", "Uma cor branca", "Branco (negativo)", "#000000")}${plate("/brand/mcm-uma-cor-petroleo.svg", "Uma cor petróleo", "Petróleo", PALETA.champagne.hex)}${plate("/brand/mcm-uma-cor-champagne.svg", "Uma cor champagne", "Champagne", PALETA.petroleo.hex)}</div>
      <div class="cols-2"><p>As versões de uma cor mantêm todos os elementos; a separação entre fios e letras é feita pelos <strong>sulcos</strong> do desenho, não por cor. Por isso funcionam em hot stamping, gravação, carimbo, recorte de vinil e serigrafia.</p>${plate("/brand/mcm-uma-cor-bronze.svg", "Uma cor bronze", "Bronze (foil)", PALETA.petroleo.hex)}</div>` },

    { id: "metalico", titulo: "Acabamento metálico editorial", status: "conceito", html: `
      <div class="cols-2">${plate("/brand/mcm-masculino-azul-metalico.svg", "Metálico azul", "Metálico · azul", PALETA.petroleo.hex)}${plate("/brand/mcm-feminino-claro-metalico.svg", "Metálico claro", "Metálico · claro")}</div>
      <div class="cols-2"><p>O brilho dourado da referência é uma representação de material. Aqui ele é recriado com gradientes derivados da paleta — sem um sétimo HEX de marca — e só é usado em capas, telas e peças de apresentação.</p>${spec(Object.entries(METAIS["masculino-azul-metalico"].paradas).slice(0, 3).map(([k, v]) => [k, v.join(" → ")]))}</div>` },

    { id: "paleta", titulo: "Paleta oficial — seis cores", status: "validado", html: `
      <div class="swatches fixas" style="--cols:3">${CORES.map((c) => `<div class="swatch" style="--sw:${c.hex};--sw-text:${c.texto};min-height:9rem"><strong>${c.nome}</strong><span class="code">${c.hex}<br>RGB ${c.rgb}<br>HSL ${c.hsl}</span></div>`).join("")}</div>
      <div class="table-wrap"><table class="spec"><thead><tr><th>Cor</th><th>Papel</th><th>CMYK FOGRA39 (couché)</th><th>CMYK FOGRA29 (não revestido)</th></tr></thead><tbody>${CORES.map((c) => `<tr><td>${c.nome}<br><span class="note">${c.hex}</span></td><td>${c.papel}</td><td>${cmykText(c.hex, "fogra39")}</td><td>${cmykText(c.hex, "fogra29")}</td></tr>`).join("")}</tbody></table></div>
      <p class="note">CMYK indicativo por conversão ICC (sRGB → FOGRA, intenção relativa colorimétrica). Depende de prova no papel e processo reais. Pantone: somente após correspondência validada pelo fornecedor — nenhum código é sugerido aqui.</p>` },

    { id: "derivados", titulo: "Tons auxiliares derivados", status: "conceito", html: `
      <div class="swatches fixas" style="--cols:4">${Object.values(DERIVADOS).map((d) => `<div class="swatch" style="--sw:${d.hex};--sw-text:${["#F7F1E9", "#F0E4D7", "#CCBAAA", "#C9A486", "#F3EAE0"].includes(d.hex) ? PALETA.petroleo.hex : PALETA.champagne.hex};min-height:7rem"><strong style="font-size:1rem">${d.formula}</strong><span class="code">${d.hex}<br>${d.uso}</span></div>`).join("")}</div>
      <p>Derivados são misturas lineares em sRGB dos seis HEX com branco, preto ou outro token, sempre com a fórmula registrada. <strong>Não são cores de marca</strong> e não aparecem no logotipo chapado.</p>` },

    { id: "contraste", titulo: "Distribuição cromática e contraste", status: "validado", html: `
      <div class="cols-2"><div class="stack" style="--stack:.5rem"><p class="eyebrow">Claro</p><div class="proporcao" style="grid-template-columns:55fr 20fr 15fr 6fr 4fr"><span style="background:${MARFIM}"></span><span style="background:${PALETA.champagne.hex}"></span><span style="background:${PALETA.petroleo.hex}"></span><span style="background:${PALETA.terracota.hex}"></span><span style="background:${PALETA.bronze.hex}"></span></div><p class="note">55 marfim · 20 champagne · 15 petróleo · 6 terracota · 4 bronze</p></div>
      <div class="stack" style="--stack:.5rem"><p class="eyebrow">Azul</p><div class="proporcao" style="grid-template-columns:55fr 15fr 18fr 8fr 4fr"><span style="background:${PALETA.petroleo.hex}"></span><span style="background:${DERIVADOS.petroleoNoite.hex}"></span><span style="background:${PALETA.champagne.hex}"></span><span style="background:${PALETA.bronze.hex}"></span><span style="background:${PALETA.taupe.hex}"></span></div><p class="note">55 petróleo · 15 petróleo-noite · 18 champagne · 8 bronze · 4 taupe</p></div></div>
      <div class="table-wrap"><table class="spec compact"><thead><tr><th>Amostra</th><th>Texto</th><th>Fundo</th><th>Razão</th><th>Uso</th></tr></thead><tbody>${PARES.map((p) => `<tr><td><span style="color:${p.texto};background:${p.fundo};padding:.1rem .4rem;border-radius:2px;border:1px solid rgb(128 106 98 / .3)">Aa</span></td><td>${nomeDaCor(p.texto)}</td><td>${nomeDaCor(p.fundo)}</td><td>${p.razao.toFixed(2).replace(".", ",")}:1</td><td>${p.nivel}</td></tr>`).join("")}</tbody></table></div>` },

    { id: "tipografia", titulo: "Tipografia, licenças e hierarquia", status: "pendente", html: `
      <div class="cols-2"><div class="stack"><p style="font:400 3.2rem/1 var(--serif)">Aa Bodoni <span class="serif-italic">Moda</span></p><p style="font:400 1.9rem/1.2 var(--serif)">Cuidado com tempo e atenção.</p><p style="font:300 1.5rem/1.3 var(--sans)">Lato Light · Lato Regular · <strong>Lato Bold</strong></p><p class="eyebrow">Rótulo em caixa alta · Lato Bold · +18%</p></div>
      <div class="stack">${spec(TIPOGRAFIA.map((t) => [t.familia, `${t.uso}<br><span class="note">${t.licenca}</span>`]))}
      ${spec([["H1", "Bodoni Moda 400 · 40–96 px · entrelinha 1,05"], ["H2", "Bodoni Moda 400 · 32–60 px"], ["Texto", "Lato 400 · 17 px · entrelinha 1,65"], ["Rótulo", "Lato 700 · 12 px · caixa alta · +0,18 em"], ["Fallback", "Didot/Georgia · Helvetica Neue/Arial"]])}</div></div>` },

    { id: "apoio", titulo: "Elementos de apoio: padrões e grafismos", status: "conceito", html: `
      <div class="cols-3"><div class="pattern-tile" style="background-image:url(/brand/diagramas/padrao-mecha-azul.svg)" role="img" aria-label="Padrão de mechas em petróleo"></div><div class="pattern-tile" style="background-image:url(/brand/diagramas/padrao-mecha-claro.svg)" role="img" aria-label="Padrão de mechas em areia"></div><div class="pattern-tile" style="background-image:url(/brand/diagramas/padrao-estrelas-claro.svg);background-size:90px" role="img" aria-label="Padrão de estrelas sobre champagne"></div></div>
      <p>Os grafismos derivam da própria marca: o par de fios da mecha e a estrela de quatro pontas. Use-os em papel de seda, verso de cartões, fundos de embalagem e telas de carregamento — sempre com opacidade baixa e nunca junto do logotipo completo na mesma área.</p>
      ${lista(["No máximo um grafismo por peça", "Estrelas isoladas como marcadores e separadores", "Filete + estrela como divisor editorial", "Padrões nunca sobre texto corrido"])}
      <div class="cols-2">${plate("/brand/mcm-wordmark-ornamento.svg", "Wordmark com filete e estrela", "Divisor editorial", PALETA.petroleo.hex)}${plate("/brand/mcm-simbolo-reduzido-feminino-claro.svg", "Símbolo como selo", "Selo / carimbo", PALETA.champagne.hex)}</div>` },

    { id: "incorreto", titulo: "Usos incorretos", status: "conceito", html: `
      <div class="cols-4">
        ${plate("/brand/mcm-masculino-azul.svg", "Logo distorcido", "Não distorcer", PALETA.petroleo.hex, "wrong", "distort-x")}
        ${plate("/brand/mcm-masculino-azul.svg", "Logo girado", "Não girar", PALETA.petroleo.hex, "wrong", "rotate")}
        ${plate("/brand/mcm-masculino-azul.svg", "Logo com sombra", "Não aplicar sombra", PALETA.petroleo.hex, "wrong", "shadow")}
        ${plate("/brand/mcm-masculino-azul.svg", "Logo transparente", "Não reduzir opacidade", PALETA.petroleo.hex, "wrong", "thin")}
        ${plate("/brand/mcm-feminino-claro.svg", "Logo claro sobre petróleo", "Versão errada para o fundo", PALETA.petroleo.hex, "wrong")}
        ${plate("/brand/mcm-masculino-azul.svg", "Logo azul sobre marfim", "Contraste insuficiente", MARFIM, "wrong")}
        ${plate("/brand/mcm-uma-cor-bronze.svg", "Bronze sobre nude", "Bronze sobre nude", PALETA.nude.hex, "wrong")}
        ${plate("/brand/mcm-monograma-masculino-azul.svg", "Monograma pequeno", "Monograma com estrela abaixo de 48 px", PALETA.petroleo.hex, "wrong")}
      </div>
      ${lista(["Não recriar o logotipo com fontes", "Não trocar as cores entre os papéis (ex.: “Meu” em cobre)", "Não colocar sobre fotografia com textura forte", "Não usar gradiente metálico em tamanhos pequenos ou em produção física"])}` },

    { id: "papelaria", titulo: "Papelaria e materiais institucionais", status: "conceito", html: `
      ${dupla("papelaria")}${tres("papelaria", escolher(ctx, { categoria: "papelaria", n: 2 }).map((i) => i.slug))}
      ${spec([["Cartão de visita", "90 × 50 mm · 600 g/m² · hot stamping no monograma · dados reais pendentes"], ["Papel timbrado", "A4 · 120 g/m² · margens 20 mm · assinatura horizontal no topo"], ["Envelope", "DL 220 × 110 mm · selo com monograma"], ["Pasta", "230 × 310 mm · bolso interno · vinco a definir com a gráfica"]])}` },

    { id: "fachada", titulo: "Fachadas, letreiros e sinalização", status: "conceito", html: `
      ${dupla("arquitetura", ["fachada"])}
      ${spec([["Letras-caixa", "Bronze escovado ou champagne pintado, recuo de 30–40 mm, iluminação indireta (backlight) — medidas pendentes"], ["Placa de porta", "Monograma gravado; versão de uma cor"], ["Sinalização interna", "Lato Bold caixa alta, pictogramas lineares; altura de letra conforme distância de leitura"], ["Aprovação", "Depende de projeto executivo, prefeitura e fornecedor"]])}` },

    { id: "ambientes", titulo: "Recepção e ambientes internos", status: "conceito", html: `
      ${tres("arquitetura")}
      <p>Universo claro: madeira clara, travertino, linho, luz natural. Universo azul: parede petróleo, pedra escura, madeira natural, luz indireta. A marca entra como relevo, metal ou pintura — nunca como impressão adesiva grande.</p>` },

    { id: "uniformes", titulo: "Uniformes, bordados e acessórios", status: "conceito", html: `
      ${dupla("vestuario")}
      ${spec([["Bordado", "Monograma uma cor, ≥ 25 mm; linha champagne em tecido petróleo ou petróleo em linho cru"], ["Crachá", "Nome e função reais pendentes — usar placeholders"], ["Tecidos", "Sarja, linho, algodão; sem estampas chamativas"]])}` },

    { id: "embalagens", titulo: "Embalagens, sacolas, etiquetas e cartões", status: "conceito", html: `
      ${dupla("embalagens")}${tres("embalagens", [])}
      <p class="note">Embalagens conceituais: sem nome de produto, sem claims, sem informação regulatória. Rótulos reais exigem revisão técnica e legal.</p>` },

    { id: "digital", titulo: "Redes sociais e campanhas", status: "conceito", html: `
      ${dupla("digital")}
      ${lista(["Avatar: símbolo reduzido sobre petróleo (ou marfim)", "Posts: um universo por peça; o outro aparece em série", "Texto curto, sem promessa de resultado", "Fotos com autorização de imagem documentada"])}` },

    { id: "ui", titulo: "Site, landing e componentes de interface", status: "conceito", html: `
      <div class="cols-2">${["claro", "azul"].map((t) => `<div class="tema-${t}" style="background:var(--surface);color:var(--text-primary);padding:1.25rem;border-radius:8px;display:grid;gap:.8rem"><p class="eyebrow">Tema ${t === "claro" ? "Feminino — Claro" : "Masculino — Azul"}</p><p style="font:400 1.6rem/1.1 var(--serif)">Cuidado com tempo.</p><p style="color:var(--text-secondary)">Texto secundário de apoio.</p><div class="actions"><span class="button fill">Primário</span><span class="button">Secundário</span></div><p><a href="#ui" style="color:var(--accent)">Link de texto</a> · ${status("pendente")}</p></div>`).join("")}</div>
      <div class="table-wrap"><table class="spec"><thead><tr><th>Token semântico</th><th>Claro</th><th>Azul</th></tr></thead><tbody>${Object.keys(TEMAS.claro).filter((k) => k.startsWith("--")).map((k) => `<tr><td><code>${k}</code></td><td>${/** @type {Record<string,string>} */ (TEMAS.claro)[k]}</td><td>${/** @type {Record<string,string>} */ (TEMAS.azul)[k]}</td></tr>`).join("")}</tbody></table></div>
      <p class="note">Componentes usam somente tokens semânticos; nenhum HEX direto. Foco visível, alvos ≥ 44 px, movimento reduzido respeitado.</p>` },

    { id: "fotografia", titulo: "Direção de fotografia", status: "conceito", html: `
      <div class="cols-2">${UNIVERSOS.map((u) => `<div class="stack"><p class="eyebrow">${u.nome}</p><p>${u.fotografia}</p><p><strong>Evitar:</strong> ${u.evitar}</p></div>`).join("")}</div>
      ${lista(["Diversidade real de pele, textura de fio, idade adulta e corpo", "Autorização de uso de imagem para toda pessoa fotografada", "Nada de antes/depois, laudos ou imagens que sugiram resultado clínico", "Pessoas sintéticas nunca apresentadas como clientes ou profissionais", "Retoque mínimo: textura de pele e fio preservadas"])}` },

    { id: "producao", titulo: "Reprodução gráfica", status: "pendente", html: `
      ${spec([["Tela (RGB)", "SVG ou PNG do kit; nunca recomprimir o PNG em JPEG com fundo"], ["Offset (CMYK)", "PDF vetorial do kit; CMYK indicativo FOGRA39/29; prova de cor obrigatória"], ["Hot stamping", "mcm-flat-uma-cor.pdf; foil bronze ou champagne; monograma ≥ 12 mm, assinatura ≥ 40 mm"], ["Relevo seco", "Uma cor, sem filetes finos abaixo de 0,3 mm na escala final"], ["Vinil de recorte", "Uma cor; estrelas e pontas da mecha precisam de teste de descolagem"], ["Metal (letra-caixa)", "Contornos do PDF; pontas da mecha podem exigir espessura mínima de chapa"], ["Bordado", "Digitalização profissional a partir do monograma uma cor; teste de ponto antes do lote"], ["Gravação a laser", "Uma cor; validar profundidade e material"]])}
      <p class="note">Filetes finos e pontas da mecha são os pontos críticos de produção: validar escala mínima com cada fornecedor.</p>` },

    { id: "fornecedores", titulo: "Limitações, segurança e fornecedores", status: "pendente", html: `
      <div class="cols-2"><div class="stack"><p class="eyebrow">Limitações conhecidas</p>${lista(["Qualquer ajuste de curva entra pelo master SVG, nunca nas variantes", "Gradiente metálico não existe em produção física: usar foil ou pintura", "Cores impressas variam com papel, tinta e luz", "Mockups não substituem arte-final com medidas"])}</div>
      <div class="stack"><p class="eyebrow">Ao contratar fornecedores</p>${lista(["Enviar PDF vetorial + este manual", "Exigir prova física ou virtual antes do lote", "Registrar Pantone/foil escolhidos após a prova", "Arquivar a arte-final aprovada com data"])}</div></div>` },

    { id: "arquivos", titulo: "Arquivos finais e handoff", status: "validado", html: `
      ${spec([["Web e redes", "svg/mcm-masculino-azul.svg · svg/mcm-feminino-claro.svg · png/*-2400.png"], ["Gráfica", "pdf/mcm-flat-uma-cor.pdf · pdf/mcm-master-contornos.pdf · eps/*.eps"], ["Bordado", "svg/mcm-monograma-uma-cor-preto.svg"], ["Hot stamping", "pdf/mcm-flat-uma-cor.pdf (foil) · svg/mcm-uma-cor-bronze.svg (prova)"], ["Fachada", "pdf/mcm-horizontal-uma-cor-preto.pdf · pdf/mcm-master-contornos.pdf"], ["Favicon/avatar", "png/icone-masculino-azul-512.png · png/icone-feminino-claro-512.png"], ["Edição", "svg/mcm-master-editavel.svg (camadas e variáveis de cor)"], ["Pacotes", "kit-institucional · kit-feminino-claro · kit-masculino-azul · apresentação"]])}
      <p class="note">Kits em /downloads/. Cada pacote inclui um LEIA-ME com o que usar em web, gráfica, bordado, hot stamping, fachada e redes.</p>` },

    { id: "qualidade", titulo: "Checklist de qualidade e próximos passos", status: "conceito", html: `
      <div class="cols-2"><div class="stack"><p class="eyebrow">Antes de publicar qualquer peça</p>${lista(["Versão certa para o fundo (claro/azul/institucional)", "Área de proteção de 1 X respeitada", "Tamanho mínimo respeitado", "Grafia MeuCabeloMais conferida", "Sem promessa de resultado nem dado inventado", "Contraste AA em todo texto", "Arquivo do kit — nunca um print de tela"])}</div>
      <div class="stack"><p class="eyebrow">Próximos passos</p><ol class="steps">${PROXIMOS_PASSOS.map(([a, b]) => `<li><span><strong>${a}</strong><span>${b}</span></span></li>`).join("")}</ol></div></div>` },

    { id: "pendencias", titulo: "Pendências e decisões da cliente", status: "pendente", html: `
      ${DECISOES.slice(0, 3).map((g) => `<p class="eyebrow">${g.grupo}</p><ul class="checklist">${g.itens.map(([t]) => `<li>${t}</li>`).join("")}</ul>`).join("")}
      <p class="note">Painel atualizado em /decisoes/.</p>` },

    { id: "contracapa", titulo: "Contracapa", soImpressao: true, tema: "capa", html: `
      <div class="cover back"><img class="cover-logo" src="/brand/mcm-monograma-masculino-azul-metalico.svg" alt="Monograma MCM"><p>${PROJETO.razao} · manual de marca ${PROJETO.versao} · ${PROJETO.data}<br>Documento de proposta — sujeito à aprovação da cliente.</p></div>` }
  ];
  let n = 0;
  return pages.map((p) => ({ ...p, no: p.soImpressao ? "" : String(++n).padStart(2, "0") }));
}

void UNIVERSO_ROTULO;
