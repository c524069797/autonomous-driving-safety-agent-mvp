const { test, expect } = require("@playwright/test");
test("safety operator can run a road event", async ({ page }) => { await page.goto("/"); await page.getByRole("button", { name: "开始模拟" }).click(); await expect(page.getByText("逐帧状态")).toBeVisible(); await expect(page.locator(".timeline-table tbody tr")).toHaveCount(8); });
