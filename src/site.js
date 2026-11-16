// @ts-check
// Interações progressivas do showroom. O HTML chega pronto do build; este arquivo só adiciona comportamento.

const $ = (/** @type {string} */ sel, /** @type {ParentNode} */ root = document) => root.querySelector(sel);
const $$ = (/** @type {string} */ sel, /** @type {ParentNode} */ root = document) => /** @type {HTMLElement[]} */ ([...root.querySelectorAll(sel)]);
const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

/* Menu móvel */
const menuButton = /** @type {HTMLButtonElement|null} */ ($(".menu-toggle"));
const menu = $(".site-nav");
const setMenu = (/** @type {boolean} */ open) => {
  menu?.classList.toggle("open", open);
  menuButton?.setAttribute("aria-expanded", String(open));
  const label = menuButton?.querySelector(".sr-only");
  if (label) label.textContent = open ? "Fechar menu" : "Abrir menu";
};
menuButton?.addEventListener("click", () => setMenu(menuButton.getAttribute("aria-expanded") !== "true"));
menu?.addEventListener("click", (e) => { if (e.target instanceof HTMLAnchorElement) setMenu(false); });
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && menuButton?.getAttribute("aria-expanded") === "true") { setMenu(false); menuButton.focus(); } });

/* Revelação suave ao rolar */
if (!reduceMotion && "IntersectionObserver" in window) {
  const io = new IntersectionObserver((entries) => entries.forEach((entry) => {
    if (entry.isIntersecting) { entry.target.classList.add("in"); io.unobserve(entry.target); }
  }), { rootMargin: "0px 0px -8% 0px" });
  $$(".reveal").forEach((el) => io.observe(el));
} else {
  $$(".reveal").forEach((el) => el.classList.add("in"));
}

/* Galeria + lightbox com navegação */
const dialog = /** @type {HTMLDialogElement|null} */ ($("dialog.lightbox"));
if (dialog) {
  const img = /** @type {HTMLImageElement} */ ($("figure img", dialog));
  const title = /** @type {HTMLElement} */ ($("figcaption strong", dialog));
  const caption = /** @type {HTMLElement} */ ($("figcaption span", dialog));
  const counter = /** @type {HTMLElement} */ ($(".counter", dialog));
  /** @type {HTMLElement[]} */ let set = [];
  let index = 0;
  /** @type {HTMLElement|null} */ let opener = null;
  const show = (/** @type {number} */ i) => {
    index = (i + set.length) % set.length;
    const card = set[index];
    img.src = card.dataset.src ?? "";
    img.alt = card.querySelector("img")?.alt ?? "";
    title.textContent = card.dataset.title ?? "";
    caption.textContent = card.dataset.caption ?? "";
    counter.textContent = `${index + 1} / ${set.length}`;
    // Pré-carrega a vizinha para navegação instantânea.
    const next = set[(index + 1) % set.length];
    if (next?.dataset.src) new Image().src = next.dataset.src;
  };
  $$("[data-gallery]").forEach((card) => card.addEventListener("click", () => {
    const gallery = card.closest(".gallery") ?? document;
    set = $$("[data-gallery]", gallery).filter((c) => !c.hidden);
    opener = card;
    show(set.indexOf(card));
    dialog.showModal();
  }));
  $("[data-close]", dialog)?.addEventListener("click", () => dialog.close());
  $("[data-prev]", dialog)?.addEventListener("click", () => show(index - 1));
  $("[data-next]", dialog)?.addEventListener("click", () => show(index + 1));
  dialog.addEventListener("keydown", (e) => {
    if (e.key === "ArrowRight") { e.preventDefault(); show(index + 1); }
    if (e.key === "ArrowLeft") { e.preventDefault(); show(index - 1); }
  });
  dialog.addEventListener("click", (e) => { if (e.target === dialog) dialog.close(); });
  dialog.addEventListener("close", () => { opener?.focus(); img.removeAttribute("src"); });
  let touchX = 0;
  dialog.addEventListener("touchstart", (e) => { touchX = e.touches[0].clientX; }, { passive: true });
  dialog.addEventListener("touchend", (e) => {
    const dx = e.changedTouches[0].clientX - touchX;
    if (Math.abs(dx) > 50) show(index + (dx < 0 ? 1 : -1));
  });
}

/* Filtros do catálogo: universo × suporte (combinados) */
const filterStatus = $("[data-filter-status]");
/** @type {Record<string, string>} */
const activeFilters = { universo: "todos", categoria: "todos" };
$$("[data-filter]").forEach((button) => button.addEventListener("click", () => {
  const kind = button.dataset.filterKind ?? "categoria";
  activeFilters[kind] = button.dataset.filter ?? "todos";
  $$("[data-filter]").filter((b) => (b.dataset.filterKind ?? "categoria") === kind).forEach((other) => other.setAttribute("aria-pressed", String(other === button)));
  let visible = 0;
  $$("[data-gallery]").forEach((card) => {
    const ok = (activeFilters.universo === "todos" || card.dataset.universo === activeFilters.universo)
      && (activeFilters.categoria === "todos" || card.dataset.category === activeFilters.categoria);
    card.hidden = !ok;
    if (ok) visible++;
  });
  if (filterStatus) filterStatus.textContent = visible + " aplicações exibidas.";
}));

/* Universo visual (Claro / Azul): troca tokens via <html data-universo>, lembra a escolha. */
const universeLive = document.createElement("p");
universeLive.className = "sr-only";
universeLive.setAttribute("aria-live", "polite");
document.body.append(universeLive);
const syncUniverse = () => {
  const u = document.documentElement.dataset.universo;
  $$(".universe-switch [data-set-universo]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.setUniverso === u)));
};
$$("[data-set-universo]").forEach((button) => button.addEventListener("click", () => {
  const u = button.dataset.setUniverso === "claro" ? "claro" : "azul";
  document.documentElement.dataset.universo = u;
  try { localStorage.setItem("mcm-universo", u); } catch { /* navegação privada */ }
  syncUniverse();
  universeLive.textContent = u === "claro" ? "Universo Feminino — Claro ativado." : "Universo Masculino — Azul ativado.";
}));
syncUniverse();

/* Abas (padrão WAI-ARIA, setas movem o foco) */
const tabs = $$('[role="tab"]');
const selectTab = (/** @type {HTMLElement} */ tab) => {
  tabs.forEach((t) => {
    const on = t === tab;
    t.setAttribute("aria-selected", String(on));
    t.tabIndex = on ? 0 : -1;
    const panel = document.getElementById(t.getAttribute("aria-controls") ?? "");
    if (panel) panel.hidden = !on;
  });
};
tabs.forEach((tab, i) => {
  tab.addEventListener("click", () => selectTab(tab));
  tab.addEventListener("keydown", (e) => {
    const delta = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
    if (!delta) return;
    const next = tabs[(i + delta + tabs.length) % tabs.length];
    next.focus();
    selectTab(next);
  });
});

/* Copiar código de cor */
const toast = $(".copy-toast");
$$("[data-copy]").forEach((el) => el.addEventListener("click", async () => {
  const value = el.dataset.copy ?? "";
  try {
    await navigator.clipboard.writeText(value);
    if (toast) toast.textContent = `${value} copiado`;
  } catch {
    if (toast) toast.textContent = value;
  }
  toast?.classList.add("show");
  setTimeout(() => toast?.classList.remove("show"), 1600);
}));

/* Sumário do manual acompanha a leitura */
const tocLinks = $$(".toc a");
if (tocLinks.length && "IntersectionObserver" in window) {
  const byId = new Map(tocLinks.map((a) => [a.getAttribute("href")?.slice(1), a]));
  const io = new IntersectionObserver((entries) => entries.forEach((entry) => {
    if (!entry.isIntersecting) return;
    tocLinks.forEach((a) => a.removeAttribute("aria-current"));
    byId.get(entry.target.id)?.setAttribute("aria-current", "true");
  }), { rootMargin: "-30% 0px -60% 0px" });
  $$(".mpage").forEach((page) => io.observe(page));
}

/* Visualizador de slides */
const stage = /** @type {HTMLElement|null} */ ($("[data-deck]"));
if (stage) {
  const slides = $$(".slide", stage);
  const counterEl = $("[data-deck-counter]");
  const progress = /** @type {HTMLElement|null} */ ($(".deck-progress i"));
  const thumbs = $$("[data-goto]");
  let current = 0;
  const fit = () => stage.style.setProperty("--scale", String(stage.clientWidth / 1920));
  const hydrate = (/** @type {number} */ n) => slides[n]?.querySelectorAll("img[data-src]").forEach((img) => {
    img.setAttribute("src", img.getAttribute("data-src") ?? "");
    img.removeAttribute("data-src");
  });
  const go = (/** @type {number} */ i, focusThumb = false) => {
    current = Math.max(0, Math.min(slides.length - 1, i));
    [current - 1, current, current + 1, current + 2].forEach(hydrate);
    slides.forEach((s, n) => {
      s.classList.toggle("is-current", n === current);
      s.setAttribute("aria-hidden", String(n !== current));
    });
    if (counterEl) counterEl.textContent = `${current + 1} / ${slides.length}`;
    progress?.style.setProperty("--p", `${((current + 1) / slides.length) * 100}%`);
    thumbs.forEach((t, n) => t.toggleAttribute("aria-current", n === current));
    if (focusThumb) thumbs[current]?.scrollIntoView({ block: "nearest", behavior: reduceMotion ? "auto" : "smooth" });
    history.replaceState(null, "", `#${current + 1}`);
  };
  new ResizeObserver(fit).observe(stage);
  fit();
  go(Math.max(0, Number(location.hash.slice(1)) - 1 || 0));
  $("[data-deck-prev]")?.addEventListener("click", () => go(current - 1));
  $("[data-deck-next]")?.addEventListener("click", () => go(current + 1));
  thumbs.forEach((t) => t.addEventListener("click", () => { go(Number(t.dataset.goto)); stage.focus({ preventScroll: true }); }));
  // Ao entrar em tela cheia ou imprimir pelo navegador, carrega tudo.
  addEventListener("beforeprint", () => slides.forEach((_, n) => hydrate(n)));
  const fullscreen = () => (document.fullscreenElement ? document.exitFullscreen() : stage.requestFullscreen?.());
  $("[data-fullscreen]")?.addEventListener("click", fullscreen);
  document.addEventListener("fullscreenchange", fit);
  document.addEventListener("keydown", (e) => {
    // Atalhos só quando o foco está no visualizador (ou em lugar nenhum): não sequestra a página.
    const t = e.target;
    const inDeck = t === document.body || (t instanceof Node && (stage.contains(t) || !!(/** @type {Element} */ (t)).closest?.(".deck-viewer")));
    if (!inDeck || dialog?.open) return;
    const keys = /** @type {Record<string, () => void>} */ ({
      ArrowRight: () => go(current + 1, true), PageDown: () => go(current + 1, true), " ": () => go(current + 1, true),
      ArrowLeft: () => go(current - 1, true), PageUp: () => go(current - 1, true),
      Home: () => go(0, true), End: () => go(slides.length - 1, true), f: fullscreen
    });
    if (keys[e.key]) { e.preventDefault(); keys[e.key](); }
  });
  let startX = 0;
  stage.addEventListener("touchstart", (e) => { startX = e.touches[0].clientX; }, { passive: true });
  stage.addEventListener("touchend", (e) => {
    const dx = e.changedTouches[0].clientX - startX;
    if (Math.abs(dx) > 40) go(current + (dx < 0 ? 1 : -1));
  });
}
