import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";

const manifest = JSON.parse(readFileSync("src/data/mockups.json", "utf8"));
const routes = [["/", "Uma marca."], ["/apresentacao/", "A nova era de MeuCabeloMais."], ["/manual/", "Manual da nova identidade."], ["/aplicacoes/", "A marca em escala real."], ["/decisoes/", "aprovado, proposto, pendente e verificado"], ["/landing-conceito/", "Cuidar do cabelo"]];

for (const [path, heading] of routes) {
  test(`${path} abre sem erros, sem rolagem lateral e sem indexação`, async ({ page }) => {
    const errors = [];
    page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
    page.on("response", (r) => { if (r.status() >= 400) errors.push(`${r.status()} ${r.url()}`); });
    await page.goto(path);
    await expect(page.getByRole("heading", { level: 1 })).toContainText(heading);
    await expect(page.locator('meta[name="robots"]')).toHaveAttribute("content", /noindex/);
    expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)).toBeLessThanOrEqual(0);
    expect(errors).toEqual([]);
  });
}

test("seletor de universo troca tokens, anuncia e lembra a escolha", async ({ page }) => {
  await page.goto("/");
  const html = page.locator("html");
  const claro = page.locator(".universe-switch [data-set-universo='claro']");
  await claro.click();
  await expect(html).toHaveAttribute("data-universo", "claro");
  await expect(claro).toHaveAttribute("aria-pressed", "true");
  const fundoClaro = await page.evaluate(() => getComputedStyle(document.body).backgroundColor);
  await page.reload();
  await expect(html).toHaveAttribute("data-universo", "claro");
  await page.locator(".universe-switch [data-set-universo='azul']").click();
  await expect(html).toHaveAttribute("data-universo", "azul");
  expect(await page.evaluate(() => getComputedStyle(document.body).backgroundColor)).not.toBe(fundoClaro);
  // O logo do cabeçalho acompanha o universo.
  await expect(page.locator(".brand-link img.so-azul")).toBeVisible();
  await expect(page.locator(".brand-link img.so-claro")).toBeHidden();
});

test("menu móvel abre, fecha com Escape e devolve o foco", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  const toggle = page.getByRole("button", { name: "Abrir menu" });
  await toggle.click();
  await expect(page.getByRole("navigation", { name: "Navegação principal" })).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(toggle).toHaveAttribute("aria-expanded", "false");
  await expect(toggle).toBeFocused();
});

test("galeria: lightbox navega por teclado e fecha devolvendo o foco", async ({ page }) => {
  await page.goto("/aplicacoes/");
  const total = manifest.itens.length;
  const first = page.locator("[data-gallery]").first();
  await first.click();
  const dialog = page.getByRole("dialog");
  await expect(dialog).toBeVisible();
  await expect(dialog.locator(".counter")).toHaveText(`1 / ${total}`);
  await page.keyboard.press("ArrowRight");
  await expect(dialog.locator(".counter")).toHaveText(`2 / ${total}`);
  await page.getByRole("button", { name: "Imagem anterior" }).click();
  await expect(dialog.locator(".counter")).toHaveText(`1 / ${total}`);
  await page.keyboard.press("Escape");
  await expect(dialog).not.toBeVisible();
  await expect(first).toBeFocused();
});

test("filtros combinam universo e suporte", async ({ page }) => {
  await page.goto("/aplicacoes/");
  for (const u of ["feminino-claro", "masculino-azul", "institucional"]) {
    await page.locator(`[data-filter-kind="universo"][data-filter="${u}"]`).click();
    await expect(page.locator(`[data-gallery][data-universo="${u}"]:visible`)).toHaveCount(manifest.itens.filter((/** @type {{universo:string}} */ i) => i.universo === u).length);
    await expect(page.locator(`[data-gallery]:not([data-universo="${u}"]):visible`)).toHaveCount(0);
  }
  await page.locator('[data-filter-kind="universo"][data-filter="masculino-azul"]').click();
  await page.locator('[data-filter-kind="categoria"][data-filter="papelaria"]').click();
  const esperado = manifest.itens.filter((/** @type {{universo:string,categoria:string}} */ i) => i.universo === "masculino-azul" && i.categoria === "papelaria").length;
  await expect(page.locator("[data-gallery]:visible")).toHaveCount(esperado);
});

test("apresentação navega por teclado e miniaturas", async ({ page }) => {
  await page.goto("/apresentacao/");
  const counter = page.locator("[data-deck-counter]");
  const total = await page.locator(".deck-stage .slide").count();
  expect(total).toBeGreaterThanOrEqual(24);
  await expect(counter).toHaveText(`1 / ${total}`);
  await page.locator("[data-deck]").focus();
  await page.keyboard.press("ArrowRight");
  await expect(counter).toHaveText(`2 / ${total}`);
  await page.keyboard.press("End");
  await expect(counter).toHaveText(`${total} / ${total}`);
  await page.locator("[data-goto='2']").click();
  await expect(counter).toHaveText(`3 / ${total}`);
});

test("manual tem sumário navegável com 30+ capítulos", async ({ page }) => {
  await page.goto("/manual/");
  const links = page.locator(".toc a");
  expect(await links.count()).toBeGreaterThanOrEqual(30);
  await links.nth(12).click();
  await expect(page.locator(".mpage").nth(12)).toBeInViewport();
});

test("downloads e arquivos públicos respondem", async ({ request }) => {
  for (const path of ["/downloads/manual-meu-cabelo-mais.pdf", "/downloads/apresentacao-meu-cabelo-mais.pdf", "/downloads/kit-institucional-meu-cabelo-mais.zip", "/downloads/kit-feminino-claro-meu-cabelo-mais.zip", "/downloads/kit-masculino-azul-meu-cabelo-mais.zip", "/downloads/apresentacao-cliente-meu-cabelo-mais.zip", "/brand/open-graph.jpg", "/brand/mcm-masculino-azul.svg", "/brand/favicon.ico", "/tokens.css", "/site.webmanifest"]) {
    const response = await request.get(path);
    expect(response.status(), path).toBe(200);
  }
  expect(await (await request.get("/robots.txt")).text()).toContain("Disallow: /");
});

test("landing conceito: dois universos, nada enganoso, sem coleta de dados", async ({ page }) => {
  await page.goto("/landing-conceito/");
  await expect(page.locator("form")).toHaveCount(0);
  await expect(page.getByText("Protótipo de landing comercial")).toBeVisible();
  await expect(page.locator(".lc-side")).toHaveCount(2);
  await expect(page.locator('[aria-disabled="true"]').first()).toContainText("em definição");
  await expect(page.locator(".demo-tag").first()).toBeVisible();
  await expect(page.getByText("[a definir]").first()).toBeVisible();
});
