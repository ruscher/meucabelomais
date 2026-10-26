import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";

const manifest = JSON.parse(readFileSync("src/data/mockups.json", "utf8"));
const routes = [["/", "Uma marca para se"], ["/apresentacao/", "do símbolo ao mundo"], ["/manual/", "Manual de aplicação da marca."], ["/aplicacoes/", "Uma identidade em escala real."], ["/decisoes/", "proposto, pendente e verificado"], ["/landing-conceito/", "Seu cabelo."]];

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
  const first = page.locator("[data-gallery]").first();
  await first.click();
  const dialog = page.getByRole("dialog");
  await expect(dialog).toBeVisible();
  await expect(dialog.locator(".counter")).toHaveText(`1 / ${manifest.itens.length}`);
  await page.keyboard.press("ArrowRight");
  await expect(dialog.locator(".counter")).toHaveText(`2 / ${manifest.itens.length}`);
  await page.getByRole("button", { name: "Imagem anterior" }).click();
  await expect(dialog.locator(".counter")).toHaveText(`1 / ${manifest.itens.length}`);
  await page.keyboard.press("Escape");
  await expect(dialog).not.toBeVisible();
  await expect(first).toBeFocused();
});

test("filtros exibem exatamente a categoria do manifesto", async ({ page }) => {
  await page.goto("/aplicacoes/");
  for (const [key, label] of Object.entries(manifest.categorias)) {
    await page.getByRole("button", { name: new RegExp(`^${label}`) }).click();
    const expected = manifest.itens.filter((/** @type {{categoria:string}} */ i) => i.categoria === key).length;
    await expect(page.locator(`[data-category=${key}]:visible`)).toHaveCount(expected);
    await expect(page.locator(`[data-gallery]:not([data-category=${key}]):visible`)).toHaveCount(0);
  }
});

test("abas das atmosferas respondem às setas", async ({ page }) => {
  await page.goto("/");
  const first = page.getByRole("tab", { name: "Editorial Silver" });
  await first.focus();
  await page.keyboard.press("ArrowRight");
  await expect(page.getByRole("tab", { name: "Deep Signature" })).toHaveAttribute("aria-selected", "true");
  await expect(page.locator("#painel-deep-signature")).toBeVisible();
  await expect(page.locator("#painel-editorial-silver")).toBeHidden();
});

test("apresentação navega por teclado e miniaturas", async ({ page }) => {
  await page.goto("/apresentacao/");
  const counter = page.locator("[data-deck-counter]");
  const total = await page.locator(".deck-stage .slide").count();
  await expect(counter).toHaveText(`1 / ${total}`);
  await page.locator("[data-deck]").focus();
  await page.keyboard.press("ArrowRight");
  await expect(counter).toHaveText(`2 / ${total}`);
  await page.keyboard.press("End");
  await expect(counter).toHaveText(`${total} / ${total}`);
  await page.locator("[data-goto='2']").click();
  await expect(counter).toHaveText(`3 / ${total}`);
});

test("downloads e arquivos públicos respondem", async ({ request }) => {
  for (const path of ["/downloads/manual-meu-cabelo-mais.pdf", "/downloads/manual-meu-cabelo-mais-leve.pdf", "/downloads/apresentacao-meu-cabelo-mais.pdf", "/downloads/kit-identidade-meu-cabelo-mais.zip", "/brand/open-graph.jpg", "/site.webmanifest"]) {
    const response = await request.get(path);
    expect(response.status(), path).toBe(200);
  }
  expect(await (await request.get("/robots.txt")).text()).toContain("Disallow: /");
});

test("landing conceito não oferece ação enganosa nem coleta dados", async ({ page }) => {
  await page.goto("/landing-conceito/");
  await expect(page.locator("form")).toHaveCount(0);
  await expect(page.getByText("Protótipo de landing comercial")).toBeVisible();
  await expect(page.locator('[aria-disabled="true"]')).toContainText("em definição");
});
