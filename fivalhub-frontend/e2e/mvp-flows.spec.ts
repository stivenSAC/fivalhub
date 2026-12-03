import { expect, test } from "@playwright/test";

test.describe("FivalHub v1.0 MVP E2E Flows", () => {
  test("home loads in Spanish, switches to English and Dark mode", async ({ page }) => {
    await page.goto("/es");
    await expect(page.getByRole("heading", { level: 1 })).toContainText("Panel de Fundación");

    // Toggle theme to Dark
    await page.getByRole("button", { name: /Tema:/i }).click();
    await expect(page.locator("html")).toHaveClass(/dark/);

    // Switch language ES -> EN
    await page.getByRole("button", { name: /Idioma/i }).click();
    await expect(page).toHaveURL(/\/en/);
    await expect(page.getByRole("heading", { level: 1 })).toContainText("Foundation Workspace");
  });

  test("markets lists seeded instruments, toggles Pro density, and opens instrument detail", async ({
    page,
  }) => {
    await page.goto("/es/markets");
    await expect(page.getByText("AAPL")).toBeVisible();

    // Switch Essential -> Pro
    await page.getByRole("button", { name: "Pro" }).click();
    await expect(page.getByText("XNAS")).toBeVisible();

    // Navigate to AAPL detail
    await page.getByRole("link", { name: /AAPL/ }).first().click();
    await expect(page).toHaveURL(/\/es\/instruments\/apple-inc/);
    await expect(page.getByRole("heading", { level: 1 })).toContainText("Apple Inc.");
  });

  test("calculators computes deterministic compound interest", async ({ page }) => {
    await page.goto("/es/calculators");
    await page.getByRole("button", { name: "Calcular" }).click();
    await expect(page.getByText("Saldo final")).toBeVisible();
  });

  test("comparator compares two instruments and flags mixed currencies", async ({ page }) => {
    await page.goto("/es/compare");
    const input = page.getByPlaceholder(/Slug o UUID/i);

    await input.fill("apple-inc");
    await page.getByRole("button", { name: "Agregar" }).click();
    await input.fill("sap-se");
    await page.getByRole("button", { name: "Agregar" }).click();

    await page.getByRole("button", { name: "Comparar" }).click();
    await expect(page.getByText(/EUR \/ USD/)).toBeVisible();
  });
});
