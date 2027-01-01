// Turns a carousel HTML file into one PNG per slide, at Instagram's 1080x1350.
// Usage: node big-chocolate-papi/brand/render-carousel.js <deck.html> <output folder>
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

(async () => {
  const [deck, out] = process.argv.slice(2);
  if (!deck || !out) {
    console.error('Usage: node render-carousel.js <deck.html> <output folder>');
    process.exit(1);
  }
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1350 } });
  await page.goto('file://' + path.resolve(deck));
  await page.evaluate(() => document.fonts.ready);
  const slides = await page.$$('section.slide');
  for (const [i, s] of slides.entries()) {
    const file = path.join(out, `slide-${String(i + 1).padStart(2, '0')}.png`);
    await s.screenshot({ path: file });
    console.log(file);
  }
  await browser.close();
})();
