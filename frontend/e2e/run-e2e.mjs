import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { chromium } from '/home/zoro/Roger/Projects/All-Stack/Urban/civicos/frontend/node_modules/playwright/index.mjs';

const BASE_URL = process.env.E2E_WEB_URL || 'http://127.0.0.1:13102';
const OUT_DIR = path.resolve(process.cwd(), '../test-results');
fs.mkdirSync(OUT_DIR, { recursive: true });

const imgPath = path.join(OUT_DIR, 'e2e-pothole.jpg');
if (!fs.existsSync(imgPath)) {
  throw new Error(`Missing test image at ${imgPath}`);
}

const browser = await chromium.launch({
  executablePath: '/home/zoro/.cache/ms-playwright/chromium-1243/chrome-linux64/chrome',
  args: ['--no-sandbox', '--disable-gpu'],
});

const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
const consoleErrors = [];
const pageErrors = [];
page.on('console', (m) => {
  if (m.type() === 'error') consoleErrors.push(m.text());
});
page.on('pageerror', (e) => pageErrors.push(e.message));

try {
  // 1. Heatmap page
  await page.goto(BASE_URL, { waitUntil: 'networkidle' });
  await page.getByRole('heading', { name: /RoadWatch GIS Defect Intelligence/i }).waitFor();
  await page.locator('text=RW-2026-0001').first().waitFor();

  // 2. Submit defect photo -> OpenCV/PyTorch detection
  await page.getByRole('link', { name: 'Report Defect' }).click();
  await page.locator('#rw-title').fill(`E2E Pothole ${Date.now().toString().slice(-4)}`);
  await page.locator('#rw-road').fill('Market St & 5th');
  await page.locator('#rw-desc').fill('Automated E2E pavement cavity check.');
  await page.locator('#rw-file').setInputFiles(imgPath);
  await page.getByRole('button', { name: 'Submit & Analyze Defect' }).click();
  await page.getByRole('heading', { name: /Defect Detected:/i }).waitFor({ timeout: 20000 });

  // 3. Sign in as Inspector & view Work Orders
  await page.getByRole('link', { name: 'Staff Sign In' }).click();
  await page.getByRole('button', { name: /Lead Inspector/i }).click();
  await page.getByRole('heading', { name: /Repair Work Orders/i }).waitFor();

  // 4. Contractors scorecard
  await page.getByRole('link', { name: 'Contractors' }).click();
  await page.getByRole('heading', { name: /Contractor Performance/i }).waitFor();
  await page.locator('text=MetroPave Civil').waitFor();

  // 5. Responsive checks
  await page.goto(BASE_URL, { waitUntil: 'networkidle' });
  for (const vp of [
    { name: 'desktop', width: 1280, height: 800 },
    { name: 'tablet', width: 768, height: 1024 },
    { name: 'mobile', width: 375, height: 812 },
  ]) {
    await page.setViewportSize({ width: vp.width, height: vp.height });
    await page.waitForTimeout(150);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth);
    assert.equal(overflow, false, `Horizontal overflow detected at ${vp.name} (${vp.width}px)`);
    await page.screenshot({ path: path.join(OUT_DIR, `roadwatch-${vp.name}.png`), fullPage: true });
  }

  assert.deepEqual(consoleErrors, [], `Console errors: ${consoleErrors.join('; ')}`);
  assert.deepEqual(pageErrors, [], `Page errors: ${pageErrors.join('; ')}`);
  console.log('ROADWATCH E2E PASSED (desktop, tablet, mobile, CV upload, RBAC, contractors, zero console errors)');
} finally {
  await browser.close();
}
