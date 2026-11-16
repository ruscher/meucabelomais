// Paleta oficial da nova identidade MCM — fonte única para kit vetorial, site, manual, deck e testes.
// Os seis HEX abaixo são prescritivos (assets/brand/source/paleta-oficial.png). Todo tom adicional é
// DERIVADO de forma rastreável (mistura linear em sRGB com branco, preto ou outro token) e está
// identificado como auxiliar. Nenhuma sétima cor de marca é introduzida.

/** @typedef {{ nome: string, hex: string, papel: string }} Token */

/** @type {Record<string, Token>} */
export const PALETA = {
  petroleo: { nome: "Azul-Petróleo Profundo", hex: "#244050", papel: "Fundo e universo masculino; contraste premium" },
  bronze: { nome: "Bronze Acobreado", hex: "#AE7851", papel: "Acabamentos, pontos de atenção, detalhes metálicos" },
  nude: { nome: "Nude Rosado / Areia", hex: "#AC8265", papel: "Apoio e componentes do universo feminino" },
  taupe: { nome: "Taupe Acinzentado", hex: "#806A62", papel: "Textos secundários e superfícies de apoio, onde houver contraste" },
  terracota: { nome: "Marrom Terracota Suave", hex: "#8A5E4B", papel: "Contrastes quentes, fundos de elementos, detalhes femininos" },
  champagne: { nome: "Champagne Claro", hex: "#EAD9C6", papel: "Fundo e universo feminino, áreas de respiro" }
};
export const HEX_OFICIAIS = Object.values(PALETA).map((t) => t.hex);

/** @param {string} hex @returns {[number, number, number]} */
export const toRgb = (hex) => /** @type {[number, number, number]} */ ([1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)));
/** @param {number[]} c */
const toHex = (c) => `#${c.map((v) => Math.round(Math.min(255, Math.max(0, v))).toString(16).padStart(2, "0")).join("").toUpperCase()}`;
/** Mistura linear em sRGB: t = 0 → a, t = 1 → b. @param {string} a @param {string} b @param {number} t */
export const mix = (a, b, t) => { const x = toRgb(a); const y = toRgb(b); return toHex(x.map((v, i) => v + (y[i] - v) * t)); };

/** @param {string} hex */
export const rgbTexto = (hex) => toRgb(hex).join(" · ");
/** @param {string} hex */
export const hsl = (hex) => {
  const [r, g, b] = toRgb(hex).map((v) => v / 255);
  const max = Math.max(r, g, b); const min = Math.min(r, g, b); const l = (max + min) / 2;
  if (max === min) return `0° 0% ${Math.round(l * 100)}%`;
  const d = max - min; const s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
  const h = max === r ? (g - b) / d + (g < b ? 6 : 0) : max === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return `${Math.round(h * 60)}° ${Math.round(s * 100)}% ${Math.round(l * 100)}%`;
};
/** Luminância relativa WCAG 2.x. @param {string} hex */
const lum = (hex) => { const [r, g, b] = toRgb(hex).map((v) => { const c = v / 255; return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
/** Razão de contraste WCAG. @param {string} a @param {string} b */
export const contrasteExato = (/** @type {string} */ a, /** @type {string} */ b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05); };
/** @param {string} a @param {string} b */
export const contraste = (a, b) => Math.floor(contrasteExato(a, b) * 100) / 100;

const { petroleo, bronze, nude, taupe, terracota, champagne } = Object.fromEntries(Object.entries(PALETA).map(([k, v]) => [k, v.hex]));

/** Tons auxiliares DERIVADOS (não são cores de marca). Fórmula registrada para rastreabilidade. */
export const DERIVADOS = {
  marfim: { hex: mix(champagne, "#FFFFFF", 0.62), formula: "Champagne + 62% branco", uso: "Fundo off-white do universo feminino" },
  areiaClara: { hex: mix(champagne, "#FFFFFF", 0.3), formula: "Champagne + 30% branco", uso: "Superfícies elevadas, cartões no tema claro" },
  champagneBorda: { hex: mix(champagne, taupe, 0.28), formula: "Champagne + 28% taupe", uso: "Bordas e divisores no tema claro" },
  petroleoNoite: { hex: mix(petroleo, "#000000", 0.38), formula: "Petróleo + 38% preto", uso: "Fundo mais profundo do universo masculino, sombras" },
  petroleoElevado: { hex: mix(petroleo, champagne, 0.1), formula: "Petróleo + 10% champagne", uso: "Superfícies elevadas no tema azul" },
  petroleoBorda: { hex: mix(petroleo, champagne, 0.22), formula: "Petróleo + 22% champagne", uso: "Bordas e divisores no tema azul" },
  bronzeLuz: { hex: mix(bronze, champagne, 0.45), formula: "Bronze + 45% champagne", uso: "Brilho do metal, links e foco em fundo azul" },
  bronzeSombra: { hex: mix(bronze, terracota, 0.6), formula: "Bronze + 60% terracota", uso: "Sombra do metal" },
  terracotaTexto: { hex: mix(terracota, "#000000", 0.18), formula: "Terracota + 18% preto", uso: "Links e destaques legíveis sobre fundo claro (AA)" },
  taupeTexto: { hex: mix(taupe, "#000000", 0.12), formula: "Taupe + 12% preto", uso: "Texto secundário legível sobre marfim (AA)" },
  champagneLuz: { hex: mix(champagne, "#FFFFFF", 0.45), formula: "Champagne + 45% branco", uso: "Brilho máximo do metal champagne" }
};
const D = Object.fromEntries(Object.entries(DERIVADOS).map(([k, v]) => [k, v.hex]));

/**
 * Esquemas de cor do logotipo: papel → cor. Papéis: letra (Ms, “Meu”, “Mais”), cobre (C e “Cabelo”),
 * mecha1/mecha2 (fios), estrela e filete.
 */
export const ESQUEMAS = {
  "masculino-azul": {
    nome: "Masculino — Azul", fundo: petroleo, status: "conceito",
    descricao: "Champagne sobre azul-petróleo, C e “Cabelo” em bronze. Tradução chapada da referência dourada.",
    cores: { letra: champagne, cobre: bronze, mecha1: champagne, mecha2: nude, estrela: bronze, filete: bronze }
  },
  "feminino-claro": {
    nome: "Feminino — Claro", fundo: D.marfim, status: "conceito",
    descricao: "Petróleo sobre marfim, C e “Cabelo” em terracota, mecha em nude e taupe. Segue a versão clara enviada pela cliente.",
    cores: { letra: petroleo, cobre: terracota, mecha1: nude, mecha2: taupe, estrela: bronze, filete: bronze }
  },
  institucional: {
    nome: "Institucional — Bronze", fundo: champagne, status: "conceito",
    descricao: "Bronze e nude, o metal comum aos dois universos: a mesma peça funciona sobre champagne e sobre petróleo.",
    cores: { letra: bronze, cobre: bronze, mecha1: nude, mecha2: nude, estrela: bronze, filete: bronze }
  },
  "feminino-tom-sobre-tom": {
    nome: "Feminino — Tom sobre tom (alternativa)", fundo: champagne, status: "pendente",
    descricao: "Alternativa proposta: terracota e bronze sobre champagne, sem o petróleo. Mais suave, menor contraste.",
    cores: { letra: terracota, cobre: bronze, mecha1: nude, mecha2: taupe, estrela: bronze, filete: bronze }
  }
};

/** Acabamentos metálicos (apresentação/capa): paradas de gradiente, todas derivadas da paleta. */
export const METAIS = {
  "masculino-azul-metalico": {
    nome: "Masculino — Azul, metálico editorial", fundo: petroleo,
    paradas: {
      letra: [D.champagneLuz, champagne, mix(champagne, bronze, 0.42)],
      cobre: [D.bronzeLuz, bronze, D.bronzeSombra],
      mecha1: [D.champagneLuz, champagne, nude],
      mecha2: [champagne, nude, terracota],
      estrela: [D.bronzeLuz, bronze],
      filete: [D.bronzeLuz, bronze]
    }
  },
  "feminino-claro-metalico": {
    nome: "Feminino — Claro, metálico editorial", fundo: D.marfim,
    paradas: {
      letra: [mix(petroleo, champagne, 0.16), petroleo, D.petroleoNoite],
      cobre: [bronze, terracota, mix(terracota, "#000000", 0.15)],
      mecha1: [champagne, nude, taupe],
      mecha2: [nude, taupe, terracota],
      estrela: [D.bronzeLuz, bronze],
      filete: [D.bronzeLuz, bronze]
    }
  }
};

/** Tokens semânticos por tema do site/UI. Componentes só usam estes nomes. */
export const TEMAS = {
  claro: {
    nome: "Feminino — Claro",
    "--surface": D.marfim, "--surface-raised": D.areiaClara, "--surface-sunken": champagne, "--surface-contrast": petroleo,
    "--text-primary": petroleo, "--text-secondary": D.taupeTexto, "--text-on-contrast": champagne,
    "--color-brand-primary": petroleo, "--color-brand-accent": terracota, "--accent": D.terracotaTexto, "--accent-soft": nude,
    "--border": D.champagneBorda, "--focus": terracota, "--metal": bronze,
    "--button-bg": petroleo, "--button-text": champagne, "--button-hover": D.petroleoNoite
  },
  azul: {
    nome: "Masculino — Azul",
    "--surface": petroleo, "--surface-raised": D.petroleoElevado, "--surface-sunken": D.petroleoNoite, "--surface-contrast": champagne,
    "--text-primary": champagne, "--text-secondary": mix(champagne, petroleo, 0.22), "--text-on-contrast": petroleo,
    "--color-brand-primary": champagne, "--color-brand-accent": bronze, "--accent": D.bronzeLuz, "--accent-soft": nude,
    "--border": D.petroleoBorda, "--focus": D.bronzeLuz, "--metal": bronze,
    "--button-bg": champagne, "--button-text": petroleo, "--button-hover": D.champagneLuz
  }
};

/** Pares texto/fundo documentados no manual, com contraste calculado (não estimado). */
export const PARES = [
  [petroleo, D.marfim], [petroleo, champagne], [champagne, petroleo], [D.bronzeLuz, petroleo], [bronze, petroleo],
  [terracota, D.marfim], [D.terracotaTexto, D.marfim], [taupe, D.marfim], [D.taupeTexto, D.marfim], [bronze, champagne],
  [nude, D.marfim], [champagne, terracota], [D.marfim, taupe], [champagne, D.petroleoNoite]
].map(([texto, fundo]) => {
  const e = contrasteExato(texto, fundo);
  const r = contraste(texto, fundo);
  return { texto, fundo, razao: r, nivel: e >= 7 ? "AAA" : e >= 4.5 ? "AA" : e >= 3 ? "AA grande / gráficos" : "Somente decorativo" };
});

/** Nome legível de um HEX (oficial ou derivado). @param {string} hex */
export const nomeDaCor = (hex) => Object.values(PALETA).find((t) => t.hex === hex)?.nome
  ?? Object.entries(DERIVADOS).find(([, v]) => v.hex === hex)?.[1].formula ?? hex;

/** CSS dos tokens semânticos: :root = azul (referência), [data-universo] e classes .tema-* forçam um universo. */
export const temaCss = () => {
  const bloco = (/** @type {Record<string, string>} */ t) => Object.entries(t).filter(([k]) => k.startsWith("--")).map(([k, v]) => `${k}:${v}`).join(";");
  const oficiais = Object.entries(PALETA).map(([k, v]) => `--mcm-${k}:${v.hex}`).join(";");
  const deriv = Object.entries(DERIVADOS).map(([k, v]) => `--mcm-${k.replace(/[A-Z]/g, (m) => `-${m.toLowerCase()}`)}:${v.hex}`).join(";");
  return `/* Gerado de src/content/paleta.mjs — não editar. */
:root{${oficiais};${deriv};color-scheme:dark;${bloco(TEMAS.azul)}}
:root[data-universo="claro"],.tema-claro{color-scheme:light;${bloco(TEMAS.claro)}}
:root[data-universo="azul"],.tema-azul{color-scheme:dark;${bloco(TEMAS.azul)}}
`;
};
