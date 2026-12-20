import { expect, test } from '@playwright/test';

test('RoadWatch heatmap loads defects and contractor scorecard', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('heading', { name: /RoadWatch GIS Defect Intelligence/i })).toBeVisible();
  await expect(page.getByText('RW-2026-0001')).toBeVisible();

  await page.getByRole('link', { name: 'Contractors' }).click();
  await expect(page.getByRole('heading', { name: /Contractor Performance/i })).toBeVisible();
  await expect(page.getByText('MetroPave Civil')).toBeVisible();
});
