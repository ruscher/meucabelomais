// Utilitários de marcação compartilhados por site, manual e apresentação.
import { STATUS } from "./marca.mjs";

/** @typedef {{ slug: string, titulo: string, categoria: string, formato: string, origem: string, legenda: string, producao: string, alt: string }} Mockup */
/** @typedef {{ manifest: { origens: Record<string,string>, categorias: Record<string,string>, itens: Mockup[] }, sizes: Record<string, [number, number]>, print?: boolean }} Ctx */

export const esc = (/** @type {string} */ s) => String(s).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");

export const status = (/** @type {keyof typeof STATUS} */ key) => `<span class="status ${key}" title="${esc(STATUS[key].descricao)}">${STATUS[key].rotulo}</span>`;

export const item = (/** @type {Ctx} */ ctx, /** @type {string} */ slug) => ctx.manifest.itens.find((i) => i.slug === slug);

/** Imagem responsiva de mockup com dimensões reais (evita deslocamento de layout). */
export function mockupImg(/** @type {Ctx} */ ctx, /** @type {string} */ slug, { sizes = "(min-width: 900px) 50vw, 100vw", alt = "", eager = false, cls = "" } = {}) {
  const found = item(ctx, slug);
  const [w, h] = ctx.sizes[slug] ?? [1600, 1067];
  const text = alt || found?.alt || "";
  const loading = eager || ctx.print ? 'fetchpriority="high"' : 'loading="lazy"';
  return `<img ${cls ? `class="${cls}" ` : ""}src="/mockups/${slug}-1600.webp" srcset="/mockups/${slug}-800.webp 800w, /mockups/${slug}-1600.webp 1600w" sizes="${sizes}" width="${w}" height="${h}" alt="${esc(text)}" ${loading} decoding="async">`;
}

/** Figura de mockup com legenda honesta (origem + situação). */
export function mockupFigure(/** @type {Ctx} */ ctx, /** @type {string} */ slug, { sizes, cls = "figure" } = /** @type {{sizes?: string, cls?: string}} */ ({})) {
  const found = item(ctx, slug);
  if (!found || !ctx.sizes[slug]) return "";
  return `<figure class="${cls}">${mockupImg(ctx, slug, { sizes })}<figcaption>${esc(found.titulo)} — ${esc(found.legenda)}</figcaption></figure>`;
}

/** Razão de contraste WCAG 2.x entre duas cores hex. */
export function contrast(/** @type {string} */ a, /** @type {string} */ b) {
  const lum = (/** @type {string} */ hex) => {
    const [r, g, bl] = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255).map((c) => (c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
    return 0.2126 * r + 0.7152 * g + 0.0722 * bl;
  };
  const [l1, l2] = [lum(a), lum(b)].sort((x, y) => y - x);
  return (l1 + 0.05) / (l2 + 0.05);
}
