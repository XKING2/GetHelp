import { test, expect } from '@playwright/test';

test('home page responds and renders', async ({ page }) => {
  const response = await page.goto('/');
  expect(response?.ok()).toBeTruthy();
  await expect(page.locator('body')).toBeVisible();
});

test('API database health responds', async ({ request }) => {
  const response = await request.get('http://127.0.0.1:8000/health/db');
  expect(response.status()).toBe(200);
  expect(await response.json()).toEqual({ status: 'ok', database: 'ok' });
});
