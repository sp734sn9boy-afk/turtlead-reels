// SEIKO不動産 本番サイト Worker（2026-12-15 合同会社turtle ad）
// - 本番の住所は https://seiko-fudousan.jp/（www は本番へ転送）
// - 本番以外（workers.dev の確認用URL）は検索に出さない
// - GA_ID（wrangler.toml の vars）が入っていれば、全ページにGA4のタグを自動で入れる
import FILES, { IMG_MAP } from './files.js';
const PROD = 'seiko-fudousan.jp';
const TYPES = { html: 'text/html; charset=utf-8', css: 'text/css; charset=utf-8', js: 'application/javascript; charset=utf-8', xml: 'application/xml; charset=utf-8', txt: 'text/plain; charset=utf-8', jpg: 'image/jpeg', png: 'image/png', ico: 'image/x-icon' };
// 旧WordPressのURL → 新しいページ（検索や名刺・チラシから来た人が迷わないように）
const OLD = {
  '/company/': '/company.html', '/satei/': '/satei.html', '/satei-thanks/': '/satei.html',
  '/contact/': '/contact.html', '/contact-check/': '/contact.html', '/contact-thanks/': '/contact.html', '/seiko-property-inquiry/': '/contact.html',
  '/yoyaku/': '/yoyaku.html', '/yoyaku-check/': '/yoyaku.html', '/yoyaku-thanks/': '/yoyaku.html',
  '/seiko-sale-preview/': '/baibai.html', '/sample-page/': '/'
};
const SEC = { 'x-content-type-options': 'nosniff', 'referrer-policy': 'strict-origin-when-cross-origin', 'x-frame-options': 'SAMEORIGIN' };
function gaTag(id) {
  return `<script async src="https://www.googletagmanager.com/gtag/js?id=${id}"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','${id}');</script>`;
}
export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const host = url.hostname;
    const isProd = host === PROD;
    if (host === 'www.' + PROD || (isProd && url.protocol === 'http:')) {
      return Response.redirect(`https://${PROD}${url.pathname}${url.search}`, 301);
    }
    let p = decodeURIComponent(url.pathname);
    if (p === '/' || p === '/index.html') p = '/index.html';
    const key = p.replace(/\/?$/, '/');
    if (OLD[key]) return Response.redirect(new URL(OLD[key], url).toString(), 301);
    // 旧ブログ（/news/...）は切り替え後の扱いが未決定。決まるまでは「お役立ち」へ一時転送
    if (p === '/news' || p.startsWith('/news/')) return Response.redirect(new URL(env.NEWS_REDIRECT || '/guide.html', url).toString(), 302);
    if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('Method Not Allowed', { status: 405, headers: { allow: 'GET, HEAD' } });
    const ext = p.split('.').pop().toLowerCase();
    let res;
    if (FILES[p] !== undefined) {
      res = new Response(FILES[p], { headers: { 'content-type': TYPES[ext] || 'application/octet-stream' } });
    } else if (IMG_MAP[p] && env[IMG_MAP[p]]) {
      const r = await env[IMG_MAP[p]].fetch(new Request('https://img' + p));
      res = new Response(r.body, r);
    } else {
      res = new Response(FILES['/404.html'] || '<!doctype html><meta charset="utf-8"><title>ページが見つかりません｜SEIKO不動産</title><meta name="robots" content="noindex"><p style="font-family:sans-serif;padding:40px">お探しのページが見つかりませんでした。<a href="/">SEIKO不動産のトップページへ</a></p>', { status: 404, headers: { 'content-type': TYPES.html } });
    }
    const h = new Headers(res.headers);
    for (const [k, v] of Object.entries(SEC)) h.set(k, v);
    if (res.status === 200) h.set('cache-control', ext === 'html' || p === '/index.html' ? 'public, max-age=300' : /^(jpg|png|ico)$/.test(ext) ? 'public, max-age=604800' : 'public, max-age=86400');
    if (!isProd) h.set('x-robots-tag', 'noindex, nofollow');
    res = new Response(res.body, { status: res.status, headers: h });
    if (ext === 'html' && isProd && env.GA_ID && /^G-[A-Z0-9]+$/.test(env.GA_ID)) {
      res = new HTMLRewriter().on('head', { element(e) { e.prepend(gaTag(env.GA_ID), { html: true }); } }).transform(res);
    }
    return res;
  }
};
