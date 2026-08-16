/**
 * Screenshot local preview pages at mobile and desktop widths so you can
 * actually look at the theme before shipping it.
 *
 * Usage:
 *   npm install playwright
 *   node qa_screenshots.mjs <preview-dir> <out-dir> [page1.html page2.html ...]
 *
 * Defaults to every .html file in <preview-dir> if none are named.
 *
 * Why: Theme Check validates Liquid, not layout. Full-height heroes collapsing
 * to nothing, tables overflowing, and cramped mobile type are all invisible in
 * code review and obvious in a screenshot. Read the images afterwards — taking
 * them without looking defeats the purpose.
 *
 * Note: full-page screenshots of long pages can exceed upload limits. This
 * splits anything taller than SPLIT_ABOVE into halves and writes JPEGs.
 */

import { chromium } from 'playwright';
import { readdirSync, mkdirSync, existsSync } from 'fs';
import { join, basename, extname } from 'path';

const VIEWPORTS = [
  { name: 'mobile', width: 390, height: 844 },
  { name: 'desktop', width: 1440, height: 900 },
];
const SPLIT_ABOVE = 4000; // px tall

const [previewDir, outDir, ...named] = process.argv.slice(2);
if (!previewDir || !outDir) {
  console.error('Usage: node qa_screenshots.mjs <preview-dir> <out-dir> [pages...]');
  process.exit(1);
}
if (!existsSync(outDir)) mkdirSync(outDir, { recursive: true });

const pages = named.length
  ? named
  : readdirSync(previewDir).filter((f) => extname(f) === '.html');

if (!pages.length) {
  console.error(`No .html files in ${previewDir}`);
  process.exit(1);
}

// PLAYWRIGHT_BROWSERS_PATH is commonly preset in sandboxes; fall back gracefully.
const browser = await chromium
  .launch({ executablePath: '/opt/pw-browsers/chromium' })
  .catch(() => chromium.launch());

for (const file of pages) {
  const stem = basename(file, '.html');
  for (const vp of VIEWPORTS) {
    const page = await browser.newPage({
      viewport: { width: vp.width, height: vp.height },
    });
    await page.goto('file://' + join(process.cwd(), previewDir, file));
    await page.waitForTimeout(700); // let webfonts and lazy images settle

    const out = join(outDir, `${stem}-${vp.name}.jpg`);
    await page.screenshot({ path: out, fullPage: true, type: 'jpeg', quality: 82 });

    const { height } = await page.evaluate(() => ({
      height: document.documentElement.scrollHeight,
    }));

    if (height > SPLIT_ABOVE) {
      const halves = 2;
      const slice = Math.ceil(height / halves);
      for (let i = 0; i < halves; i++) {
        await page.screenshot({
          path: join(outDir, `${stem}-${vp.name}-${i + 1}.jpg`),
          type: 'jpeg',
          quality: 80,
          clip: { x: 0, y: i * slice, width: vp.width, height: Math.min(slice, height - i * slice) },
        });
      }
      console.log(`${stem} ${vp.name}: ${height}px — also wrote ${halves} slices`);
    } else {
      console.log(`${stem} ${vp.name}: ${height}px`);
    }

    await page.close();
  }
}

await browser.close();
console.log(`\nScreenshots in ${outDir} — now open them and look.`);
