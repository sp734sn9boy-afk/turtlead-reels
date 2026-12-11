// D案: 絵を400dpiで書き出し → 広告HTMLをPDFに（使い方: node render_D.js）
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = '/home/user/turtlead-reels/hokamoku_ad2026';
const W = '/tmp/claude-0/s/179607190409/scratchpad/adD';
const types = { '.html': 'text/html; charset=utf-8', '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); return; } r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(8768);
(async () => {
  const b = await chromium.launch();
  const c1 = await b.newContext({ deviceScaleFactor: 400 / 96, viewport: { width: 760, height: 300 } });
  const p1 = await c1.newPage();
  await p1.goto('http://localhost:8768/vis_D.html'); await p1.waitForLoadState('networkidle');
  await p1.locator('#vis').screenshot({ path: `${ROOT}/img/vis_D.png` });
  const c2 = await b.newContext({ deviceScaleFactor: 350 / 96, viewport: { width: 711, height: 242 } });
  const p2 = await c2.newPage();
  await p2.goto('http://localhost:8768/ad_D.html'); await p2.waitForLoadState('networkidle');
  await p2.waitForSelector('body[data-fit]');
  console.log(await p2.evaluate(() => [...document.fonts].map(f => f.family + ':' + f.status).join(' ')));
  console.log('fit', await p2.evaluate(() => [...document.querySelectorAll('[data-w]')].map(e => e.textContent + '=' + e.dataset.fs + 'mm').join(' | ')));
  const bad = await p2.evaluate(() => { const k = 96 / 25.4, out = [];
    document.querySelectorAll('.a').forEach(e => { const r = e.getBoundingClientRect();
      const L = r.left / k - 4, R = r.right / k - 4, T = r.top / k - 4, B = r.bottom / k - 4;
      if (L < 2.9 || R > 177.1 || T < 2.9 || B > 53.1) out.push(e.textContent.slice(0, 14) + ` [${L.toFixed(1)},${T.toFixed(1)}]-[${R.toFixed(1)},${B.toFixed(1)}]`); });
    return out; });
  console.log('安全域外:', bad.length ? bad.join(' | ') : 'なし');
  await p2.screenshot({ path: `${W}/ad_D_full.png`, clip: { x: 96 / 25.4, y: 96 / 25.4, width: 186 * 96 / 25.4, height: 62 * 96 / 25.4 } });
  await p2.pdf({ path: `${W}/ad_D_rgb.pdf`, width: '188mm', height: '64mm', printBackground: true, pageRanges: '1' });
  await b.close(); srv.close();
})();
