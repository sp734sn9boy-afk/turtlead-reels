const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  for (const n of ['案A', '案B', '案C']) {
    await p.goto('file://' + path.join(__dirname, n + '.html'));
    await p.waitForFunction(() => document.body.dataset.ready === '1');
    await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(__dirname, n + '.png') });
  }
  await b.close();
})();
