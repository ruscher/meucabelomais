// Utilitários de marcação compartilhados por site, manual e apresentação.
import { STATUS } from "./marca.mjs";
import { contrasteExato } from "./paleta.mjs";

/** @typedef {"feminino-claro"|"masculino-azul"|"institucional"} Universo */
/** @typedef {{ slug: string, titulo: string, categoria: string, formato: string, origem: string, legenda: string, producao: string, alt: string, universo?: Universo, par?: string }} Mockup */
/** @typedef {{ manifest: { origens: Record<string,string>, categorias: Record<string,string>, itens: Mockup[] }, sizes: Record<string, [number, number]>, images?: Set<string>, print?: boolean }} Ctx */

export const UNIVERSO_ROTULO = /** @type {Record<Universo, string>} */ ({ "feminino-claro": "Feminino — Claro", "masculino-azul": "Masculino — Azul", institucional: "Institucional" });

export const esc = (/** @type {string} */ s) => String(s).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");

export const status = (/** @type {keyof typeof STATUS} */ key) => `<span class="status ${key}" title="${esc(STATUS[key].descricao)}">${STATUS[key].rotulo}</span>`;

export const item = (/** @type {Ctx} */ ctx, /** @type {string} */ slug) => ctx.manifest.itens.find((i) => i.slug === slug);
export const universo = (/** @type {Mockup} */ m) => m.universo ?? "institucional";
/** Itens com imagem web disponível. @param {Ctx} ctx */
export const disponiveis = (ctx) => ctx.manifest.itens.filter((i) => ctx.sizes[i.slug]);

/**
 * Escolhe até n mockups com imagem, por universo e/ou categoria, preferindo os slugs indicados.
 * @param {Ctx} ctx @param {{ universo?: Universo, categoria?: string, n?: number, preferir?: string[], excluir?: string[] }} o
 */
export function escolher(ctx, { universo: u, categoria, n = 1, preferir = [], excluir = [] } = {}) {
  const ok = disponiveis(ctx).filter((i) => (!u || universo(i) === u) && (!categoria || i.categoria === categoria) && !excluir.includes(i.slug));
  const pref = preferir.map((s) => ok.find((i) => i.slug === s)).filter((i) => !!i);
  return [...new Set([...pref, ...ok])].slice(0, n);
}

/** Imagem responsiva de mockup com dimensões reais (evita deslocamento de layout). */
export function mockupImg(/** @type {Ctx} */ ctx, /** @type {string} */ slug, { sizes = "(min-width: 900px) 50vw, 100vw", alt = "", eager = false, cls = "" } = {}) {
  const found = item(ctx, slug);
  const [w, h] = ctx.sizes[slug] ?? [1600, 1067];
  const text = alt || found?.alt || "";
  const loading = eager || ctx.print ? 'fetchpriority="high"' : 'loading="lazy"';
  return `<img ${cls ? `class="${cls}" ` : ""}src="/mockups/${slug}-1600.webp" srcset="/mockups/${slug}-800.webp 800w, /mockups/${slug}-1600.webp 1600w" sizes="${sizes}" width="${w}" height="${h}" alt="${esc(text)}" ${loading} decoding="async">`;
}

/** Figura de mockup com legenda honesta (universo + situação). */
export function mockupFigure(/** @type {Ctx} */ ctx, /** @type {string} */ slug, { sizes, cls = "figure" } = /** @type {{sizes?: string, cls?: string}} */ ({})) {
  const found = item(ctx, slug);
  if (!found || !ctx.sizes[slug]) return "";
  return `<figure class="${cls}">${mockupImg(ctx, slug, { sizes })}<figcaption>${esc(found.titulo)} · ${UNIVERSO_ROTULO[universo(found)]} · simulação conceitual</figcaption></figure>`;
}

/** Imagem de /public/images com srcset, se existir (ex.: hero-claro-1920.webp). */
export function imagem(/** @type {Ctx} */ ctx, /** @type {string} */ base, /** @type {number[]} */ larguras, { alt = "", sizes = "100vw", eager = false, cls = "" } = {}) {
  const ok = larguras.filter((w) => ctx.images?.has(`${base}-${w}.webp`));
  if (!ok.length) return "";
  const max = ok[ok.length - 1];
  return `<img ${cls ? `class="${cls}" ` : ""}src="/images/${base}-${ok[Math.min(1, ok.length - 1)]}.webp" srcset="${ok.map((w) => `/images/${base}-${w}.webp ${w}w`).join(", ")}" sizes="${sizes}" width="${max}" height="${Math.round(max / 2)}" alt="${esc(alt)}" ${eager ? 'fetchpriority="high"' : 'loading="lazy"'} decoding="async">`;
}

/** Razão de contraste WCAG 2.x entre duas cores hex. */
export const contrast = (/** @type {string} */ a, /** @type {string} */ b) => contrasteExato(a, b);
