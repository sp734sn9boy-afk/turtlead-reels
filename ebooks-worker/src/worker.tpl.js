// turtle-ad-ebooks: 新しい号の電子ブックだけを配るWorker（本体 turtle-ad-site は触らない）
// build.py が __DATA__ を埋めて dist/worker.js を作る
const DATA = __DATA__;

const LONG = 'public, max-age=31536000, immutable';
const SHORT = 'public, max-age=300';

function html(body) {
  return new Response(body, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': SHORT } });
}

async function fromKV(key, request, ctx, env) {
  const cache = caches.default;
  const hit = await cache.match(request);
  if (hit) return hit;
  const buf = await env.KV.get(key, 'arrayBuffer');
  if (!buf) return new Response('Not found', { status: 404 });
  const type = key.endsWith('.webp') ? 'image/webp' : key.endsWith('.jpg') ? 'image/jpeg' : 'application/octet-stream';
  const res = new Response(buf, { headers: { 'content-type': type, 'cache-control': LONG } });
  ctx.waitUntil(cache.put(request, res.clone()));
  return res;
}

async function rewriteList(request, env, rules) {
  const res = await env.SITE.fetch(request);
  if (!res.ok || !(res.headers.get('content-type') || '').includes('text/html')) return res;
  let text = await res.text();
  for (const [from, to] of rules) {
    if (text.includes(from)) text = text.replace(from, to);
  }
  const h = new Headers(res.headers);
  h.set('cache-control', SHORT);
  h.delete('content-length');
  return new Response(text, { status: res.status, headers: h });
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const p = url.pathname;

    if (p === '/myhome-ebooks/' || p === '/myhome-ebooks/index.html') return rewriteList(request, env, DATA.myhomeRules);
    if (p === '/mytown-ebooks/' || p === '/mytown-ebooks/index.html') return rewriteList(request, env, DATA.mytownRules);

    for (const b of DATA.books) {
      if (p === b.page || (b.pageAlt && p === b.pageAlt)) return html(b.html);
      if (b.pageNoSlash && p === b.pageNoSlash) return Response.redirect(url.origin + b.page, 301);
      if (p.startsWith(b.assets)) {
        const name = p.slice(b.assets.length);
        if (DATA.static[name]) {
          const [type, body] = DATA.static[name];
          return new Response(body, { headers: { 'content-type': type, 'cache-control': SHORT } });
        }
        if (/^[a-z0-9-]+\.(webp|jpg)$/.test(name)) return fromKV(b.key + '/' + name, request, ctx, env);
      }
    }
    return env.SITE.fetch(request);
  },
};
