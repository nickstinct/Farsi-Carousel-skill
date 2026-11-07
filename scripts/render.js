#!/usr/bin/env node
/**
 * Tabaghe Instagram Carousel Renderer (Playwright)
 * ------------------------------------------------
 * Renders 1080x1350 Instagram portrait slides to ultra-sharp PNGs.
 * Uses system Chromium via Playwright, waits for all Persian fonts and assets,
 * and exports both individual slides and stitched swipe preview strips.
 */

const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

async function renderSlides(options) {
  const {
    inputHtmlPath,
    outputDir,
    scale = 2, // 2x gives 2160x2700 ultra-crisp output; 1x gives 1080x1350
    generatePreviewStrip = true,
    quality = 95
  } = options;

  if (!fs.existsSync(inputHtmlPath)) {
    throw new Error(`Input HTML file not found: ${inputHtmlPath}`);
  }

  fs.mkdirSync(outputDir, { recursive: true });

  console.log(`[رندر طبقه] راه‌اندازی مرورگر Chromium...`);
  const browser = await chromium.launch({
    headless: true,
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-gpu',
      '--font-render-hinting=medium',
      '--enable-font-antialiasing'
    ]
  });

  const context = await browser.newContext({
    viewport: { width: 1080, height: 1350 },
    deviceScaleFactor: scale
  });

  const page = await context.newPage();
  const fileUrl = 'file://' + path.resolve(inputHtmlPath);
  console.log(`[رندر طبقه] بارگذاری اسلایدها از: ${fileUrl}`);

  await page.goto(fileUrl, { waitUntil: 'networkidle' });

  // Ensure fonts and images are fully rendered
  await page.evaluate(async () => {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
  });

  // Query all slide elements (.carousel-slide or #slide-*)
  const slideLocators = await page.locator('.carousel-slide').all();
  const slideCount = slideLocators.length;

  if (slideCount === 0) {
    // If no .carousel-slide class is found, take full page screenshot as single slide
    console.log(`[رندر طبقه] کلاسی برای اسلایدهای مجزا یافت نشد. رندر کل صفحه انجام می‌شود.`);
    const singleOut = path.join(outputDir, 'slide-01.png');
    await page.screenshot({ path: singleOut, type: 'png' });
    console.log(`✓ اسلاید ۱ ذخیره شد: ${singleOut}`);
  } else {
    console.log(`[رندر طبقه] تعداد ${slideCount} اسلاید شناسایی شد. شروع رندر...`);
    const exportedPaths = [];

    for (let i = 0; i < slideCount; i++) {
      const slideNum = String(i + 1).padStart(2, '0');
      const outPath = path.join(outputDir, `slide-${slideNum}.png`);
      const slide = slideLocators[i];

      // Scroll into view if needed
      await slide.scrollIntoViewIfNeeded();
      await slide.screenshot({ path: outPath, type: 'png' });
      exportedPaths.push(outPath);
      console.log(`  ✓ اسلاید ${slideNum}/${slideCount} با موفقیت رندر شد -> ${path.basename(outPath)}`);
    }

    // Generate swipe strip preview if requested
    if (generatePreviewStrip && slideCount > 1) {
      console.log(`[رندر طبقه] ساخت تصویر پیش‌نمایش نواری کاروسل (Preview Strip)...`);
      await generateStrip(page, outputDir);
    }
  }

  await browser.close();
  console.log(`[رندر طبقه] عملیات رندر با موفقیت به پایان رسید! مسیر خروجی: ${outputDir}`);
}

async function generateStrip(page, outputDir) {
  try {
    // Modify container styles temporarily to lay slides out horizontally in a single row
    await page.evaluate(() => {
      const container = document.querySelector('.carousel-container') || document.body;
      container.style.display = 'flex';
      container.style.flexDirection = 'row';
      container.style.gap = '24px';
      container.style.padding = '32px';
      container.style.background = '#0a0a0c';
      container.style.width = 'max-content';
    });

    const bodyHandle = await page.$('body');
    const stripPath = path.join(outputDir, 'carousel-preview-strip.png');
    await bodyHandle.screenshot({ path: stripPath });
    console.log(`  ✓ نوار پیش‌نمایش ذخیره شد: ${path.basename(stripPath)}`);
  } catch (err) {
    console.warn(`[هشدار] ایجاد نوار پیش‌نمایش با خطا مواجه شد: ${err.message}`);
  }
}

// CLI entry point
if (require.main === module) {
  const args = process.argv.slice(2);
  if (args.length < 2) {
    console.log(`
استفاده از ابزار رندر کاروسل طبقه:
  node render.js <input.html> <output-directory> [--scale=1|2]

نمونه:
  node render.js ./examples/sample.html ./dist/sample --scale=2
`);
    process.exit(1);
  }

  const inputHtml = args[0];
  const outputDir = args[1];
  let scale = 2;

  for (const a of args) {
    if (a.startsWith('--scale=')) {
      scale = parseInt(a.split('=')[1], 10) || 2;
    }
  }

  renderSlides({ inputHtmlPath: inputHtml, outputDir, scale })
    .then(() => process.exit(0))
    .catch(err => {
      console.error('[خطا در رندر]:', err);
      process.exit(1);
    });
}

module.exports = { renderSlides };
