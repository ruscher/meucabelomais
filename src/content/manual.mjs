// Manual de marca: uma fonte de conteúdo para /manual/ (responsivo) e para o PDF A4 (scripts/export-pdfs.mjs).
// Cada página é uma página do PDF; `soImpressao` marca capa, sumário e contracapa.
import cmyk from "../data/cores-cmyk.json" with { type: "json" };
import { CORES_APOIO, CORES_ORIGINAIS, DECISOES, ESSENCIA, PERSONALIDADE, POSICIONAMENTO, PROJETO, TAGLINES, TIPOGRAFIA, VOZ, rgb } from "./marca.mjs";
import { contrast, esc, mockupFigure, status } from "./util.mjs";

/** @typedef {import("./util.mjs").Ctx} Ctx */
/** @typedef {{ id: string, no: string, titulo: string, status?: "conceito"|"pendente"|"validado", html: string, soImpressao?: boolean, tema?: string }} Pagina */

const plate = (/** @type {string} */ src, /** @type {string} */ alt, /** @type {string} */ cap, cls = "") => `<div class="plate ${cls}"><img src="${src}" alt="${esc(alt)}" loading="lazy"><span class="cap">${cap}</span></div>`;
const cmykText = (/** @type {string} */ hex, /** @type {"fogra39"|"fogra29"} */ k) => {
  const v = /** @type {Record<string, Record<string, number[]>>} */ (cmyk.cores)[hex.toUpperCase()]?.[k];
  return v ? v.join(" · ") : "—";
};
const ratio = (/** @type {string} */ a, /** @type {string} */ b) => {
  const r = contrast(a, b);
  return `${r.toFixed(1).replace(".", ",")}:1 ${r >= 7 ? "AAA" : r >= 4.5 ? "AA" : r >= 3 ? "AA (texto grande)" : "Somente decorativo"}`;
};

/** @param {Ctx} ctx @returns {Pagina[]} */
export function manualPages(ctx) {
  const fig = (/** @type {string} */ slug) => mockupFigure(ctx, slug, { sizes: "(min-width: 900px) 40vw, 100vw" });
  /** @type {Omit<Pagina, "no">[]} */
  const pages = [
    { id: "capa", titulo: "Capa", soImpressao: true, tema: "capa", html: `
      <div class="cover"><img class="cover-logo" src="/brand/logo-fundo-escuro.svg" alt="Meu Cabelo Mais">
      <div><p class="eyebrow">Manual de marca · versão ${PROJETO.versao}</p><h1>Identidade, cuidado e presença.</h1><p>${PROJETO.data} · proposta para aprovação</p></div></div>` },

    { id: "ficha", titulo: "Ficha do projeto", soImpressao: true, html: `
      <div class="cols-2"><div class="stack"><p class="lead">Este manual reúne as regras para usar a identidade Meu Cabelo Mais com consistência — e deixa visível o que ainda é proposta.</p>
      <table class="spec"><tbody>
        <tr><th>Marca</th><td>${PROJETO.nome}</td></tr>
        <tr><th>Razão social</th><td>${PROJETO.razao} (informada pelo proprietário)</td></tr>
        <tr><th>Versão</th><td>${PROJETO.versao} · ${PROJETO.data}</td></tr>
        <tr><th>Master</th><td>assets/brand/source/logo-meu-cabelo-mais.svg<br>SHA-256 ${PROJETO.masterSha.slice(0, 16)}…</td></tr>
        <tr><th>Situação</th><td>Identidade original preservada; aplicações e variantes em aprovação</td></tr>
      </tbody></table></div>
      <div class="stack"><p class="eyebrow">Legenda de situação</p>
        <p>${status("validado")} Verificado tecnicamente neste projeto.</p>
        <p>${status("conceito")} Proposta criativa para avaliação.</p>
        <p>${status("pendente")} Depende de decisão ou dado da cliente.</p>
        <p class="note">Todas as imagens de aplicação são simulações conceituais. Nenhuma representa instalação, produto ou serviço existente.</p></div></div>` },

    { id: "essencia", titulo: "Conceito e essência", status: "conceito", html: `
      <div class="cols-2"><div class="stack"><p class="quote">${ESSENCIA.frase}</p>${ESSENCIA.manifesto.map((l) => `<p class="lead">${l}</p>`).join("")}</div>
      <div class="name-grid">${ESSENCIA.nome.map(([w, t]) => `<div><strong>${w}</strong><p>${t}</p></div>`).join("")}</div></div>
      <figure class="figure strip"><img src="/images/editorial-cachos-1200.webp" alt="Retrato de perfil em luz natural" width="1122" height="1402" loading="lazy" style="object-position:50% 30%"><figcaption>Referência de tom · imagem gerada por IA para estudo de luz.</figcaption></figure>
      <p class="note">A leitura do nome é uma proposta de narrativa, não uma origem histórica declarada pela empresa.</p>` },

    { id: "posicionamento", titulo: "Posicionamento e personalidade", status: "pendente", html: `
      <div class="cols-2"><div class="stack"><p class="eyebrow">Posicionamento proposto</p><p class="lead">${POSICIONAMENTO.proposta}</p><p class="eyebrow">Proposta de valor</p><p>${POSICIONAMENTO.valor}</p>
        <p class="eyebrow">A validar no discovery</p><ul class="bullets">${POSICIONAMENTO.aValidar.map((v) => `<li>${v}</li>`).join("")}</ul></div>
      <div class="stack"><p class="eyebrow">Personalidade</p><ul class="steps">${PERSONALIDADE.map(([a, b]) => `<li><span><strong>${a}</strong><span>${b}</span></span></li>`).join("")}</ul>
        <p class="eyebrow">Arquétipos de referência</p>${POSICIONAMENTO.arquetipos.map(([a, b]) => `<p><strong>${a}.</strong> ${b}</p>`).join("")}</div></div>
      ${mockupFigure(ctx, "01-fachada-diurna", { cls: "figure strip", sizes: "100vw" })}` },

    { id: "monograma", titulo: "Monograma e anatomia", status: "validado", html: `
      <img class="diagram" src="/brand/diagramas/anatomia.webp" alt="Anatomia do monograma: crescente, M didone, entrelaçamento e cauda" width="2000" height="1145" loading="lazy">
      <p class="eyebrow">Construção do relevo no master — quatro camadas sobrepostas</p>
      <div class="layers">${["Sombra", "Meio-tom", "Brilho", "Face", "Resultado"].map((n, i) => `<figure><img src="/brand/diagramas/camada-${i + 1}.svg" alt="Camada ${n} do monograma" loading="lazy"><figcaption>${i + 1 < 5 ? `${i + 1}. ` : "= "}${n}</figcaption></figure>`).join("")}</div>
      <p class="note">O relevo é parte do desenho original e é mantido nas versões coloridas. Versões de uma cor usam apenas a face (camada 4).</p>` },

    { id: "assinaturas", titulo: "Assinaturas", status: "pendente", html: `
      <div class="cols-2">${plate("/brand/logo-principal.svg", "Assinatura principal", "Principal · vertical")}${plate("/brand/monograma-principal.svg", "Monograma", "Monograma isolado")}</div>
      <div class="cols-2">${plate("/brand/assinatura-horizontal.svg", "Assinatura horizontal", "Horizontal · proposta")}${plate("/brand/wordmark.svg", "Wordmark", "Wordmark · proposta")}</div>
      <table class="spec"><thead><tr><th>Versão</th><th>Quando usar</th><th>Situação</th></tr></thead><tbody>
        <tr><td>Principal vertical</td><td>Sempre que houver espaço: capas, recepção, embalagens, perfis.</td><td>${status("validado")}</td></tr>
        <tr><td>Monograma</td><td>Avatares, ícones, padrões, relevos, bordados e espaços quadrados.</td><td>${status("validado")}</td></tr>
        <tr><td>Horizontal</td><td>Testeiras, cabeçalhos, assinaturas de e-mail, faixas estreitas.</td><td>${status("pendente")}</td></tr>
        <tr><td>Wordmark isolado</td><td>Fitas, lombadas, rodapés — quando o monograma já está presente.</td><td>${status("pendente")}</td></tr>
      </tbody></table>` },

    { id: "grade", titulo: "Grade construtiva", status: "validado", html: `
      <div class="cols-2"><img class="diagram" src="/brand/diagramas/grade.webp" alt="Assinatura sobre grade modular de módulo x" width="2000" height="2028" loading="lazy">
      <div class="stack"><p class="lead">O módulo <strong>x</strong> é a altura das maiúsculas do wordmark. Todas as medidas de proporção, proteção e alinhamento derivam dele.</p>
        <table class="spec"><tbody><tr><th>Assinatura</th><td>≈ 9,6x de largura × 10x de altura</td></tr><tr><th>Monograma</th><td>≈ 8,7x de altura</td></tr><tr><th>Respiro monograma–nome</th><td>≈ 0,23x (do master; não alterar)</td></tr><tr><th>Horizontal</th><td>Monograma com 2,9× a altura do wordmark; vão de 0,6× essa altura</td></tr></tbody></table>
        <p class="note">Proporções medidas sobre os vetores; nunca reconstruir a assinatura manualmente — use sempre os arquivos do kit.</p></div></div>` },

    { id: "protecao", titulo: "Área de proteção", status: "pendente", html: `
      <div class="cols-2"><img class="diagram" src="/brand/diagramas/protecao.webp" alt="Área de proteção da assinatura com margem de 1x" width="2000" height="2000" loading="lazy">
      <div class="stack"><p class="lead">Nenhum texto, borda, imagem ou elemento gráfico invade a área de proteção.</p>
        <table class="spec"><tbody><tr><th>Recomendado</th><td>1x em todos os lados</td></tr><tr><th>Mínimo absoluto</th><td>0,5x — somente em formatos muito restritos</td></tr><tr><th>Exemplo medido</th><td>Assinatura com 60 mm de largura → x ≈ 6,3 mm → proteção recomendada de 6,3 mm</td></tr></tbody></table></div></div>` },

    { id: "reducao", titulo: "Redução mínima", status: "pendente", html: `
      <p class="lead">Rasterizações reais na resolução final, exibidas em tamanho natural (1 px de imagem = 1 px CSS). A legibilidade de impressão depende de prova física.</p>
      <div class="reduction">
        ${[56, 80, 120, 160].map((px) => `<figure><img src="/brand/testes/logo-principal-${px}.png" alt="Assinatura a ${px} px de altura" style="height:${px}px;width:auto"><figcaption>${px} px${px === 56 ? " · ilegível — evitar" : px === 80 ? " · mínimo digital" : ""}</figcaption></figure>`).join("")}
      </div>
      <div class="reduction">
        ${[16, 24, 32, 48].map((px) => `<figure><img src="/brand/testes/monograma-face-${px}.png" alt="Monograma a ${px} px" style="height:${px}px;width:auto"><figcaption>Monograma ${px} px</figcaption></figure>`).join("")}
        ${[16, 32, 48].map((px) => `<figure><img src="/brand/testes/icone-${px}.png" alt="Ícone a ${px} px" style="height:${px}px;width:auto"><figcaption>Ícone ${px} px</figcaption></figure>`).join("")}
      </div>
      <div class="reduction">${[100, 140, 200].map((px) => `<figure><img src="/brand/testes/assinatura-horizontal-${px}.png" alt="Assinatura horizontal a ${px} px de largura" style="width:${px}px;height:auto"><figcaption>Horizontal ${px} px${px === 100 ? " · evitar" : px === 140 ? " · mínimo" : ""}</figcaption></figure>`).join("")}</div>
      <table class="spec"><thead><tr><th>Versão</th><th>Tela (testado)</th><th>Impressão (a provar)</th></tr></thead><tbody>
        <tr><td>Assinatura vertical</td><td>80 px de altura</td><td>25 mm de altura</td></tr>
        <tr><td>Assinatura horizontal</td><td>140 px de largura</td><td>35 mm de largura</td></tr>
        <tr><td>Monograma (face)</td><td>16 px</td><td>6 mm</td></tr>
      </tbody></table>` },

    { id: "cor-aplicacao", titulo: "Positivo, negativo e uma cor", status: "validado", html: `
      <div class="cols-3">
        ${plate("/brand/logo-principal.svg", "Assinatura em cores originais sobre papel", "Original · papel")}
        ${plate("/brand/logo-fundo-escuro.svg", "Assinatura para fundo escuro", "Fundo escuro · carvão", "dark-plate")}
        ${plate("/brand/logo-principal.svg", "Assinatura original sobre gelo", "Original · gelo", "mist-plate")}
        ${plate("/brand/logo-monocromatico-carvao.svg", "Assinatura monocromática carvão", "Monocromática carvão", "pearl-plate")}
        ${plate("/brand/logo-monocromatico-perola.svg", "Assinatura monocromática pérola", "Monocromática pérola", "dark-plate")}
        ${plate("/brand/logo-uma-cor-preto.svg", "Assinatura uma cor preta", "Uma cor · preto 100%")}
      </div>` },

    { id: "fundos", titulo: "Fundos e restrições", status: "conceito", html: `
      <div class="cols-3">
        <div class="plate photo-plate" style="background-image:url('/mockups/25-letreiro-aco-escovado-800.webp')"><img src="/brand/logo-monocromatico-carvao.svg" alt="Assinatura carvão sobre foto clara" loading="lazy"><span class="cap">Foto clara e calma · ok</span></div>
        <div class="plate photo-plate" style="background-image:url('/mockups/02-letreiro-noturno-800.webp')"><img src="/brand/logo-fundo-escuro.svg" alt="Assinatura clara sobre foto escura" loading="lazy"><span class="cap">Foto escura · versão fundo escuro</span></div>
        <div class="plate photo-plate dont" style="background-image:url('/mockups/01-fachada-diurna-800.webp')"><img src="/brand/logo-principal.svg" alt="Exemplo incorreto: assinatura sobre fundo movimentado" loading="lazy"><span class="cap">Fundo movimentado · evitar</span></div>
      </div>
      <ul class="bullets"><li>Prefira superfícies lisas: papel, pérola, gelo, carvão e ardósia.</li><li>Sobre fotografia, use áreas de baixo detalhe e verifique contraste.</li><li>A versão colorida com gradientes é para fundos claros; em fundos escuros use a versão fundo escuro.</li></ul>` },

    { id: "cores", titulo: "Cores", status: "validado", html: `
      <p class="eyebrow">Cores do master (extraídas dos gradientes do SVG)</p>
      <div class="swatches">${CORES_ORIGINAIS.map((c) => `<div class="swatch small" style="--sw:${c.hex};--sw-text:${parseInt(c.hex.slice(1, 3), 16) > 150 ? "#1d2027" : "#eeeae2"}"><strong>${c.nome}</strong><span>${c.papel}<br>${c.hex} · RGB ${rgb(c.hex)}</span></div>`).join("")}</div>
      <p class="eyebrow">Paleta de apoio ${status("pendente")}</p>
      <div class="swatches">${CORES_APOIO.map((c) => `<div class="swatch small" style="--sw:${c.hex};--sw-text:${c.texto}"><strong>${c.nome}</strong><span>${c.papel}<br>${c.hex} · RGB ${rgb(c.hex)}</span></div>`).join("")}</div>
      <p class="note">Proporção sugerida: 60% papel/pérola · 25% carvão/ardósia · 10% gelo/pervinca · 5% prata ou metal.</p>` },

    { id: "cmyk", titulo: "CMYK, Pantone e prova de cor", status: "pendente", html: `
      <div class="color-bars">${[...CORES_APOIO].map((c) => `<span style="--c:${c.hex}"></span>`).join("")}</div>
      <p class="lead">Valores CMYK abaixo são referências iniciais calculadas por perfil ICC — não substituem prova no papel e no processo reais.</p>
      <div class="table-wrap"><table class="spec"><thead><tr><th>Cor</th><th>HEX</th><th>CMYK couché (FOGRA39)</th><th>CMYK não revestido (FOGRA29)</th></tr></thead><tbody>
        ${[...CORES_ORIGINAIS.slice(0, 4), ...CORES_APOIO].map((c) => `<tr><td><span class="dot" style="--c:${c.hex}"></span>${c.nome}</td><td>${c.hex}</td><td>${cmykText(c.hex, "fogra39")}</td><td>${cmykText(c.hex, "fogra29")}</td></tr>`).join("")}
      </tbody></table></div>
      <p class="note">Método: ${esc(cmyk.metodo)} Pantone: nenhuma correspondência é declarada — a gráfica deve propor a referência com guia físico e prova aprovada. Prata metálica (foil, tinta ou metal) é escolhida por amostra, não por número.</p>` },

    { id: "tipografia", titulo: "Tipografia", status: "pendente", html: `
      <div class="type-grid">
        <div><p class="eyebrow">Bodoni Moda · títulos</p><p class="t-display">Mais perto de si.</p><p class="t-display-italic">reconhecer</p></div>
        <div><p class="eyebrow">Lato · texto e interface</p><p class="t-sans">Cuidado com tempo, atenção e respeito à história de cada pessoa.</p><p class="t-label">RECEPÇÃO · ATENDIMENTO · SALA 01</p></div>
      </div>
      <div class="alphabet serif"><p>Aa Bb Cc Dd Ee Ff Gg Hh Ii Jj Kk Ll Mm Nn Oo Pp Qq Rr Ss Tt Uu Vv Ww Xx Yy Zz</p><p class="it">Áá Ãã Çç Éé Êê Íí Óó Õõ Úú · 0123456789 · “ ” – —</p></div>
      <div class="alphabet sans"><p>Aa Bb Cc Dd Ee Ff Gg Hh Ii Jj Kk Ll Mm Nn Oo Pp Qq Rr Ss Tt Uu Vv Ww Xx Yy Zz</p><p class="light">Áá Ãã Çç Éé Êê Íí Óó Õõ Úú · 0123456789 · Light 300 · Regular 400 · <strong>Bold 700</strong></p></div>
      <table class="spec"><thead><tr><th>Família</th><th>Uso</th><th>Licença</th></tr></thead><tbody>${TIPOGRAFIA.map((t) => `<tr><td>${t.familia}</td><td>${t.uso}</td><td>${t.licenca}</td></tr>`).join("")}</tbody></table>` },

    { id: "hierarquia", titulo: "Pesos, espaçamento e hierarquia", status: "conceito", html: `
      <table class="spec"><thead><tr><th>Nível</th><th>Família / peso</th><th>Corpo (tela)</th><th>Entrelinha</th><th>Tracking</th></tr></thead><tbody>
        <tr><td class="t-row-display">Display</td><td>Bodoni Moda 400</td><td>64–100 px</td><td>1,0</td><td>−1,5%</td></tr>
        <tr><td class="t-row-h2">Título</td><td>Bodoni Moda 400</td><td>32–60 px</td><td>1,05</td><td>−1,5%</td></tr>
        <tr><td class="t-row-h3">Subtítulo</td><td>Bodoni Moda 400 itálico</td><td>24–36 px</td><td>1,15</td><td>0</td></tr>
        <tr><td>Texto</td><td>Lato 400</td><td>16–18 px</td><td>1,6</td><td>0</td></tr>
        <tr><td class="t-row-label">RÓTULO</td><td>Lato 700 caixa alta</td><td>11–12 px</td><td>1,4</td><td>+16 a 18%</td></tr>
      </tbody></table>
      <div class="editorial-sample"><p class="eyebrow">Exemplo editorial</p><h3>Há beleza no que muda e no que permanece.</h3><p>No gesto de cuidar, no tempo de olhar e na liberdade de se reconhecer. Títulos curtos, uma ideia por bloco, muito respiro.</p></div>` },

    { id: "grafismos", titulo: "Padrão, filetes e ícones", status: "pendente", html: `
      <div class="cols-2"><div class="pattern-sample" role="img" aria-label="Padrão do monograma em grade alternada, tom sobre tom"></div>
      <div class="stack"><p class="lead">Padrão: face do monograma em grade alternada (half-drop), tom sobre tom, com 8–14% de opacidade. Uso em papel de seda, verso de cartões, forros e fundos digitais.</p>
        <div class="rules-sample"><span></span><span class="double"></span><span class="silver"></span></div>
        <p class="note">Filetes de 0,5 pt em prata ou carvão; duplo para fechamentos. Ícones lineares de traço 1,5 px, terminais retos, sem preenchimento.</p>
        <div class="icons" aria-hidden="true">${["M4 12h16M14 6l6 6-6 6", "M5 8h14v11H5zM5 8V6h14v2M9 4v4M15 4v4", "M12 21s7-6.2 7-11a7 7 0 1 0-14 0c0 4.8 7 11 7 11zM12 12.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5z", "M4 6h16v12H4zM4 7l8 6 8-6"].map((d) => `<svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="currentColor" stroke-width="1.5"><path d="${d}"/></svg>`).join("")}</div></div></div>` },

    { id: "fotografia", titulo: "Direção fotográfica", status: "conceito", html: `
      <div class="cols-2"><figure class="figure"><img src="/images/editorial-cachos-1200.webp" alt="Retrato de perfil em luz natural suave" width="1122" height="1402" loading="lazy"><figcaption>Referência de luz e tom · imagem gerada por IA para estudo, não para campanha.</figcaption></figure>
      <div class="stack"><p class="lead">Luz natural lateral, pele com textura real, cabelos de todas as texturas, enquadramentos íntimos e silenciosos.</p>
        <table class="spec"><tbody><tr><th>Luz</th><td>Janela lateral, 5000–5600 K, sombras suaves e direcionais</td></tr><tr><th>Cor</th><td>Pretos azulados, brancos quentes, saturação contida</td></tr><tr><th>Pessoas</th><td>Diversidade real de idade, tom de pele e textura; sem retoque plástico</td></tr><tr><th>Evitar</th><td>Antes e depois, poses de banco de imagens, dourado e rosa saturados</td></tr></tbody></table>
        <p class="note">Campanhas reais exigem fotografia original com autorização de uso de imagem.</p></div></div>` },

    { id: "linguagem", titulo: "Linguagem e chamadas", status: "conceito", html: `
      <div class="cols-2"><div class="stack"><p class="eyebrow">Escrevemos assim</p>${VOZ.exemplos.map(([ok]) => `<p class="say ok">${ok}</p>`).join("")}<p class="eyebrow">Palavras que usamos</p><p>${VOZ.usar.join(" · ")}</p></div>
      <div class="stack"><p class="eyebrow">Nunca assim</p>${VOZ.exemplos.map(([, no]) => `<p class="say no">${no}</p>`).join("")}<p class="eyebrow">Palavras que evitamos</p><p>${VOZ.evitar.join(" · ")}</p></div></div>
      <p class="eyebrow">Taglines propostas ${status("pendente")}</p><p class="taglines">${TAGLINES.map((t) => `<span>${t}</span>`).join("")}</p>
      <p class="note">Chamadas para ação descrevem a próxima etapa real (“Conhecer a proposta”, “Falar com a equipe”) e só aparecem quando o destino existe.</p>` },

    { id: "campanhas", titulo: "Campanhas e redes sociais", status: "conceito", html: `
      <div class="cols-3">${fig("23-post-instagram")}${fig("24-story-vertical")}${fig("31-carrossel")}</div>
      <p class="note">Uma imagem protagonista, uma frase, muito respiro. Monograma como assinatura discreta; assinatura completa apenas no último quadro de carrosséis.</p>` },

    { id: "papelaria", titulo: "Papelaria", status: "conceito", html: `
      <div class="cols-2">${fig("27-conjunto-papelaria")}${fig("08-cartao-de-visita")}</div>
      <table class="spec"><thead><tr><th>Peça</th><th>Formato</th><th>Acabamento sugerido</th></tr></thead><tbody>
        <tr><td>Cartão de visita</td><td>90 × 50 mm</td><td>Algodão 600 g/m², hot stamping prata, verso carvão</td></tr>
        <tr><td>Papel timbrado</td><td>A4</td><td>Offset/algodão 120 g/m²</td></tr>
        <tr><td>Envelope</td><td>DL 220 × 110 mm</td><td>Texturizado, lacre ou adesivo com relevo</td></tr>
        <tr><td>Pasta</td><td>230 × 310 mm</td><td>Cartão 350 g/m² carvão, hot stamping prata</td></tr>
      </tbody></table>` },

    { id: "arquitetura", titulo: "Fachada, recepção e sinalização", status: "conceito", html: `
      <div class="cols-2">${fig("01-fachada-diurna")}${fig("02-letreiro-noturno")}</div>
      <div class="cols-3">${fig("03-recepcao-principal")}${fig("07-sinalizacao-interna")}${fig("06-vidro-jateado")}</div>
      <p class="note">Letreiros exigem projeto de fixação, elétrica (retroiluminação), resistência ao tempo e aprovação municipal. Dimensões são indicativas.</p>` },

    { id: "embalagens", titulo: "Embalagens e kits", status: "conceito", html: `
      <div class="cols-2">${fig("28-kit-presente-aberto")}${fig("14-sacola-premium")}</div>
      <div class="cols-3">${fig("15-caixa-rigida")}${fig("16-frasco-cosmetico")}${fig("17-etiqueta-adesivo")}</div>
      <p class="note">Nenhuma embalagem tem produto, fórmula, volume ou alegação definidos. Rotulagem de cosméticos segue normas sanitárias aplicáveis e exige revisão técnica.</p>` },

    { id: "vestuario", titulo: "Vestuário e identificação", status: "conceito", html: `
      <div class="cols-2">${fig("19-uniforme")}${fig("30-bordado-macro")}</div>
      <div class="cols-2">${fig("18-necessaire")}${fig("20-cracha")}</div>
      <p class="note">Bordado e gravação usam a versão de uma cor (face do monograma). Validar largura mínima de linha e vazados com amostra.</p>` },

    { id: "digital", titulo: "Aplicações digitais", status: "conceito", html: `
      <div class="cols-2">${fig("22-notebook-landing")}${fig("21-smartphone-landing")}</div>
      ${fig("32-assinatura-email")}
      <table class="spec"><tbody><tr><th>Avatar</th><td>Ícone (monograma pérola sobre carvão), 1:1</td></tr><tr><th>Favicon</th><td>icone.svg + favicon.ico 16/32/48</td></tr><tr><th>Imagem de compartilhamento</th><td>1200 × 630 px, kit digital</td></tr></tbody></table>` },

    { id: "incorreto", titulo: "Usos incorretos", status: "validado", html: `
      <div class="misuse">
        ${[["transform:scaleX(1.3) scaleY(.85)", "Distorcer"], ["transform:rotate(-14deg)", "Inclinar"], ["filter:hue-rotate(150deg) saturate(2)", "Recolorir"], ["filter:drop-shadow(6px 8px 4px rgb(0 0 0 / .6))", "Sombra casual"], ["opacity:.25", "Baixo contraste"], ["outline:2px solid #1d2027;outline-offset:6px", "Molduras"]].map(([css, label]) => `<figure class="dont"><div class="plate"><img src="/brand/logo-principal.svg" alt="Exemplo incorreto: ${label}" style="${css}" loading="lazy"></div><figcaption>${label}</figcaption></figure>`).join("")}
        <figure class="dont"><div class="plate"><div class="rearranged"><img src="/brand/wordmark.svg" alt=""><img src="/brand/monograma-principal.svg" alt="Exemplo incorreto: elementos reorganizados"></div></div><figcaption>Reorganizar elementos</figcaption></figure>
        <figure class="dont"><div class="plate"><div class="resized"><img src="/brand/monograma-principal.svg" alt="Exemplo incorreto: proporção alterada entre monograma e nome"><img src="/brand/wordmark.svg" alt=""></div></div><figcaption>Alterar proporções</figcaption></figure>
        <figure class="dont"><div class="plate photo-plate" style="background-image:url('/images/editorial-cachos-800.webp')"><img src="/brand/logo-principal.svg" alt="Exemplo incorreto: logo sobre área com detalhe" loading="lazy"></div><figcaption>Sobre detalhe fotográfico</figcaption></figure>
        <figure class="dont"><div class="plate"><img src="/brand/logo-principal.svg" alt="Exemplo incorreto: contorno adicionado" style="filter:drop-shadow(1px 0 0 #a3352b) drop-shadow(-1px 0 0 #a3352b) drop-shadow(0 1px 0 #a3352b) drop-shadow(0 -1px 0 #a3352b)" loading="lazy"></div><figcaption>Contornos e efeitos</figcaption></figure>
        <figure class="dont"><div class="plate dark-plate"><img src="/brand/logo-principal.svg" alt="Exemplo incorreto: versão clara em fundo escuro" loading="lazy"></div><figcaption>Versão errada no fundo escuro</figcaption></figure>
        <figure class="dont"><div class="plate"><img src="/brand/wordmark.svg" alt="Exemplo incorreto: wordmark redesenhado em outra fonte" style="filter:blur(.3px)" loading="lazy"><p class="fake-wordmark">Meu Cabelo Mais</p></div><figcaption>Redigitar o nome em outra fonte</figcaption></figure>
      </div>` },

    { id: "acessibilidade", titulo: "Acessibilidade e contraste", status: "validado", html: `
      <div class="table-wrap"><table class="spec"><thead><tr><th>Texto</th><th>Fundo</th><th>Contraste (WCAG 2.2)</th></tr></thead><tbody>
        ${[["#1D2027", "#EEEAE2"], ["#545B66", "#EEEAE2"], ["#30404E", "#EEEAE2"], ["#EEEAE2", "#1D2027"], ["#C3D4D8", "#1D2027"], ["#7086A2", "#1D2027"], ["#7086A2", "#EEEAE2"], ["#A5A8B2", "#EEEAE2"]].map(([a, b]) => `<tr><td><span class="dot" style="--c:${a}"></span>${a}</td><td><span class="dot" style="--c:${b}"></span>${b}</td><td>${ratio(a, b)}</td></tr>`).join("")}
      </tbody></table></div>
      <div class="contrast-samples">${[["#1D2027", "#EEEAE2", "Texto principal"], ["#EEEAE2", "#1D2027", "Texto em carvão"], ["#C3D4D8", "#1D2027", "Destaque em carvão"], ["#A5A8B2", "#EEEAE2", "Prata: só decorativo"]].map(([a, b, l]) => `<div style="color:${a};background:${b}"><strong>Aa</strong><span>${l}</span><em>${contrast(a, b).toFixed(1).replace(".", ",")}:1</em></div>`).join("")}</div>
      <ul class="bullets"><li>Pervinca e prata não são cores de texto em fundo claro.</li><li>Texto alternativo da marca: “Meu Cabelo Mais”.</li><li>Movimento opcional e desligado com “reduzir movimento”; foco sempre visível.</li><li>Corpo mínimo de 16 px para texto corrido em tela.</li></ul>` },

    { id: "producao", titulo: "Produção e fornecedores", status: "pendente", html: `
      <table class="spec"><thead><tr><th>Processo</th><th>Arquivo</th><th>Cuidados</th></tr></thead><tbody>
        <tr><td>Hot stamping / relevo seco</td><td>PDF/EPS uma cor (face)</td><td>Clichê a partir do vetor; prova no substrato; evitar detalhes abaixo de 0,3 mm</td></tr>
        <tr><td>Letras-caixa e placas</td><td>PDF uma cor + desenho técnico</td><td>Espessura, afastadores, fixação, elétrica, normas locais</td></tr>
        <tr><td>Bordado</td><td>SVG uma cor</td><td>Digitalização por bordadeira; testar vazados e largura mínima</td></tr>
        <tr><td>Vinil, jateado, recorte</td><td>SVG/PDF uma cor</td><td>Sem gradientes; conferir menores contraformas</td></tr>
        <tr><td>Impressão em cores</td><td>PDF da assinatura principal</td><td>Perfil ICC do processo e prova de cor aprovada</td></tr>
      </tbody></table>
      <p class="eyebrow">Checklist por peça antes de produzir</p>
      <ol class="checklist">${["Formato final e tolerâncias", "Sangria de 3 mm e área segura de 5 mm", "Substrato, gramatura e acabamento", "Perfil de cor do processo", "Arquivo em curvas, sem fontes", "Prova física (cor e relevo)", "Quantidade e prazo", "Aprovação assinada da cliente"].map((t) => `<li>${t}</li>`).join("")}</ol>
      <p class="note">Nenhum arquivo deste kit é arte-final de produção.</p>` },

    { id: "arquivos", titulo: "Arquivos e direitos de uso", status: "validado", html: `
      <table class="spec"><thead><tr><th>Pasta</th><th>Conteúdo</th></tr></thead><tbody>
        <tr><td>identidade-vetorial/svg</td><td>20 vetores em curvas + versão editável com texto vivo</td></tr>
        <tr><td>identidade-vetorial/pdf, eps</td><td>Versões para orçamento com fornecedores</td></tr>
        <tr><td>identidade-vetorial/png</td><td>Rasterizações transparentes em alta resolução e ícone</td></tr>
        <tr><td>mockups</td><td>Simulações em JPEG de alta qualidade + inventario.json com origem e situação</td></tr>
        <tr><td>brand-book, apresentacao-cliente</td><td>Este manual e o deck 16:9</td></tr>
      </tbody></table>
      <div class="icon-row"><img src="/brand/icone-512.png" alt="Ícone 512 px" width="96" height="96"><img src="/brand/icone-192.png" alt="Ícone 192 px" width="64" height="64"><img src="/brand/testes/icone-48.png" alt="Favicon 48 px" width="48" height="48"><img src="/brand/testes/icone-32.png" alt="Favicon 32 px" width="32" height="32"><img src="/brand/testes/icone-16.png" alt="Favicon 16 px" width="16" height="16"><span>Ícone de aplicativo e favicons</span></div>
      <ul class="bullets"><li>Logotipo: propriedade da cliente; master preservado sem alteração.</li><li>Fontes: GFS Didot, Bodoni Moda e Lato — SIL Open Font License 1.1, uso comercial permitido.</li><li>Imagens: renders 3D originais deste projeto; bases fotográficas de fachada, recepção e retrato geradas por IA, sem pessoas reais identificáveis.</li></ul>` },

    { id: "pendencias", titulo: "Pendências de aprovação", status: "pendente", html: `
      ${DECISOES.filter((g) => g.grupo !== "Já verificado").map((g) => `<p class="eyebrow">${g.grupo}</p><ul class="decision-list">${g.itens.map(([t, s, d]) => `<li><strong>${t}</strong><p>${d}</p>${status(/** @type {"pendente"} */ (s))}</li>`).join("")}</ul>`).join("")}` },

    { id: "contracapa", titulo: "Contracapa", soImpressao: true, tema: "capa", html: `
      <div class="cover back"><img class="cover-logo" src="/brand/monograma-perola.svg" alt="Monograma Meu Cabelo Mais"><p>Meu Cabelo Mais · Manual de marca ${PROJETO.versao} · ${PROJETO.data}</p></div>` }
  ];
  return pages.map((p, i) => ({ ...p, no: String(i + 1).padStart(2, "0") }));
}
