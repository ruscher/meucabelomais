import { test, expect } from "@playwright/test";

for (const [path, heading] of [["/", "Seu cabelo."], ["/apresentacao/", "Meu Cabelo Mais, como um sistema vivo."], ["/manual/", "Manual de aplicação da marca."], ["/aplicacoes/", "Uma identidade em escala real."]]) {
  test(`${path} abre e apresenta conteúdo`, async ({ page }) => {
    const errors = [];
    page.on("console", (message) => { if (message.type() === "error") errors.push(message.text()); });
    await page.goto(path);
    await expect(page.getByRole("heading", { level: 1 })).toContainText(heading);
    await expect(page.locator("body")).not.toHaveCSS("overflow-x", "scroll");
    expect(errors).toEqual([]);
  });
}

test("menu mobile e galeria são operáveis", async ({ page }) => {
  await page.goto("/aplicacoes/");
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("button", { name: "Abrir menu" }).click();
  await expect(page.getByRole("navigation", { name: "Navegação principal" })).toBeVisible();
  await page.getByRole("button", { name: /Mockup conceitual: Fachada frontal diurna/ }).click();
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.getByRole("button", { name: "Fechar imagem" }).click();
  await expect(page.getByRole("dialog")).not.toBeVisible();
});

test("filtros exibem apenas a categoria escolhida", async ({ page }) => {
  await page.goto("/aplicacoes/");
  await page.getByRole("button", { name: "Digital", exact: true }).click();
  await expect(page.locator("[data-category=digital]:visible")).toHaveCount(4);
  await expect(page.locator("[data-category=papelaria]:visible")).toHaveCount(0);
});
