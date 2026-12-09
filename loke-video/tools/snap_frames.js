// Screenshot each <section class="f"> of boards/frames.html to boards/stills/frame-NN.png (1080x1920).
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto('file://' + path.resolve(__dirname, '../boards/frames.html'));
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(300);
  const els = await p.$$('section.f');
  for (let i = 0; i < els.length; i++)
    await els[i].screenshot({ path: path.resolve(__dirname, `../boards/stills/frame-${String(i + 1).padStart(2, '0')}.png`) });
  console.log(els.length, 'frames');
  await b.close();
})();
