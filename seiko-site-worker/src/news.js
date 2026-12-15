// SEIKO不動産 お知らせ・ブログ（2026-12-15 合同会社turtle ad）
// - 記事と写真は Cloudflare KV（無料）に入れる。サイトは KV から毎回組み立てるので、出した記事は数分以内に一覧・sitemap に出る
// - 社長はスマホで /kanri/ を開いて書く（社長専用リンクの鍵＝Worker の秘密 ADMIN_KEY。鍵はファイルに書かない）
// - 旧WordPress（/news/〇〇/・/?p=・写真のURL）からは 301 で新しい記事へ転送
// KV のキー： idx＝一覧（新しい順）／p:<id>＝記事／img:<名前>＝写真・PDF／trash＝消した記事／seq＝次の番号
import TPL from './tpl.js';
import ADMIN_HTML from './admin.html.txt';
import { SLUGS, UPLOADS } from './oldnews.js';

const ORIGIN = 'https://seiko-fudousan.jp';
const PER_PAGE = 12;
const MAX_PHOTOS = 10;
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const html = (body, status = 200, extra = {}) => new Response(body, { status, headers: { 'content-type': 'text/html; charset=utf-8', ...extra } });
const json = (obj, status = 200) => new Response(JSON.stringify(obj), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const redirect = (to, base, code = 301) => Response.redirect(new URL(to, base).toString(), code);
const fmtDate = d => (d || '').slice(0, 10).replace(/-/g, '.');
const nowJst = () => new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 16);

async function getIdx(env) { return (await env.NEWS.get('idx', 'json')) || []; }
async function getPost(env, id) { return env.NEWS.get('p:' + id, 'json'); }

// ---- 本文（文字）→ HTML ----
// ・空行で段落、改行はそのまま
// ・[写真2] の行 → その場所に写真2
// ・■ で始まる行 → 小見出し
// ・[文字](https://…) と、そのままの URL → リンク
function inline(s) {
  const re = /\[([^\]\n]{1,80})\]\(((?:https?:\/\/|\/)[^\s)]+)\)|(https?:\/\/[^\s<>"'「」（）、。]+)/g;
  let out = '', last = 0, m;
  while ((m = re.exec(s))) {
    out += esc(s.slice(last, m.index));
    const url = m[2] || m[3], label = m[1] || m[3];
    const ext = /^https?:/.test(url) && !url.startsWith(ORIGIN);
    out += `<a href="${esc(url)}"${ext ? ' target="_blank" rel="noopener"' : ''}>${esc(label)}</a>`;
    last = re.lastIndex;
  }
  return out + esc(s.slice(last));
}
function photoTag(p, name, i, cls = '') {
  const d = (p.dims || {})[name];
  const wh = d ? ` width="${d[0]}" height="${d[1]}"` : '';
  return `<figure class="nw-fig${cls}"><img src="/news/img/${esc(name)}" alt="${esc(p.title)}の写真${i + 1}"${wh} loading="${i === 0 ? 'eager' : 'lazy'}" decoding="async"></figure>`;
}
export function renderBody(p) {
  const photos = p.photos || [];
  const used = new Set();
  const blocks = [];
  let para = [];
  const flush = () => { if (para.length) blocks.push(`<p>${para.map(inline).join('<br>')}</p>`); para = []; };
  for (const raw of String(p.text || '').replace(/\r/g, '').split('\n')) {
    const line = raw.trim();
    const ph = line.match(/^\[写真(\d{1,2})\]$/);
    if (ph) { flush(); const i = +ph[1] - 1; if (photos[i]) { used.add(i); blocks.push(photoTag(p, photos[i], i)); } continue; }
    if (!line) { flush(); continue; }
    if (/^■/.test(line)) { flush(); blocks.push(`<h2 class="nw-h">${inline(line.replace(/^■\s*/, ''))}</h2>`); continue; }
    para.push(line);
  }
  flush();
  // 本文で使っていない写真：1枚目は上、残りは下に並べる
  const rest = photos.map((n, i) => [n, i]).filter(([, i]) => !used.has(i));
  let top = '', bottom = '';
  if (rest.length) {
    const [n, i] = rest.shift();
    top = photoTag(p, n, i, ' nw-fig--top');
  }
  if (rest.length) bottom = `<div class="nw-gal">${rest.map(([n, i]) => photoTag(p, n, i)).join('')}</div>`;
  return top + blocks.join('\n') + bottom;
}
function plain(text, n = 90) {
  const t = String(text || '').replace(/\[写真\d+\]/g, '').replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').replace(/https?:\/\/\S+/g, '').replace(/^■\s*/gm, '').replace(/\s+/g, ' ').trim();
  return t.length > n ? t.slice(0, n) + '…' : t;
}

function page({ title, desc, canon, main, ogType = 'website', ogImg = ORIGIN + '/images/ogp.jpg', head = '' }) {
  const fill = { TITLE: esc(title), DESC: esc(desc), CANON: esc(canon), MAIN: main, OGTYPE: ogType, OGIMG: esc(ogImg), HEADEXTRA: head };
  return TPL.replace(/\{\{(\w+)\}\}/g, (_, k) => fill[k] ?? '');
}
const hero = (crumb, h1, sub) => `<section class="phero nw-hero" aria-labelledby="ph">
  <p class="phero__big" aria-hidden="true">NEWS</p>
  <div class="wrap">
    <p class="crumb">${crumb}</p>
    <p class="kicker">NEWS &amp; BLOG</p>
    <h1 class="nw-ttl" id="ph">${h1}</h1>
    ${sub}
  </div>
</section>`;
const cta = `<section class="sec" style="padding-top:0"><div class="wrap"><div class="band band--navy" data-up><span class="band__deco" aria-hidden="true"></span><div><h2>気になる物件・ご相談は、お気軽に</h2><p>営業 10:00〜18:00／水曜定休　TEL 099-298-1345</p></div><div class="btns" style="margin-top:0"><a class="btn btn--y" href="/contact.html"><span>問い合わせる</span><i aria-hidden="true"></i></a><a class="btn btn--w" href="/yoyaku.html"><span>来店を予約する</span><i aria-hidden="true"></i></a></div></div></div></section>`;

async function listPage(env, url) {
  const idx = await getIdx(env);
  const pages = Math.max(1, Math.ceil(idx.length / PER_PAGE));
  const n = Math.min(pages, Math.max(1, parseInt(url.searchParams.get('page') || '1', 10) || 1));
  const items = idx.slice((n - 1) * PER_PAGE, n * PER_PAGE);
  const cards = items.map(it => `<li class="nw-card" data-up><a href="/news/${it.id}/">
    <div class="nw-card__pic">${it.thumb ? `<img src="/news/img/${esc(it.thumb)}" alt="" loading="lazy" decoding="async">` : `<span class="nw-card__noimg" aria-hidden="true">SEIKO</span>`}</div>
    <div class="nw-card__txt"><p class="nw-meta"><time datetime="${esc(it.date)}">${fmtDate(it.date)}</time>${it.tag ? `<span class="nw-tag">${esc(it.tag)}</span>` : ''}</p><h2>${esc(it.title)}</h2><p class="nw-ex">${esc(it.excerpt)}</p></div></a></li>`).join('\n');
  const pager = pages > 1 ? `<nav class="nw-pager" aria-label="ページ">${Array.from({ length: pages }, (_, i) => i + 1).map(i => i === n ? `<span aria-current="page">${i}</span>` : `<a href="/news/${i > 1 ? '?page=' + i : ''}">${i}</a>`).join('')}</nav>` : '';
  const main = hero('<a href="/">トップ</a>お知らせ・ブログ', 'お知らせ・ブログ', '<p class="phero__txt">新しい物件のお知らせ、キャンペーン、鹿児島の街やお店のこと、看板犬の小春のことなど。SEIKO不動産から、そのままお届けします。</p>')
    + `<section class="sec nw-sec"><div class="wrap">${items.length ? `<ul class="nw-list">${cards}</ul>` : '<p>まだお知らせはありません。</p>'}${pager}</div></section>` + cta;
  const canon = ORIGIN + '/news/' + (n > 1 ? '?page=' + n : '');
  return html(page({ title: (n > 1 ? `お知らせ・ブログ（${n}ページ目）` : 'お知らせ・ブログ') + '｜SEIKO不動産', desc: 'SEIKO不動産（鹿児島市）のお知らせ・ブログ。新着物件、キャンペーン、鹿児島の街やお店のことをお届けします。', canon, main }), 200, { 'cache-control': 'public, max-age=60' });
}

async function postPage(env, id) {
  const p = await getPost(env, id);
  if (!p || p.deleted) return null;
  const idx = await getIdx(env);
  const at = idx.findIndex(x => String(x.id) === String(id));
  const newer = at > 0 ? idx[at - 1] : null, older = at >= 0 && at < idx.length - 1 ? idx[at + 1] : null;
  const canon = `${ORIGIN}/news/${p.id}/`;
  const img = (p.photos || [])[0];
  const desc = plain(p.text, 110) || p.title;
  const ld = { '@context': 'https://schema.org', '@type': 'BlogPosting', headline: p.title, datePublished: p.date + ':00+09:00', dateModified: (p.updated || p.date) + ':00+09:00', mainEntityOfPage: canon, image: img ? [`${ORIGIN}/news/img/${img}`] : undefined, author: { '@type': 'Organization', name: 'SEIKO不動産（株式会社SEIKO）' }, publisher: { '@type': 'Organization', name: 'SEIKO不動産（株式会社SEIKO）', logo: { '@type': 'ImageObject', url: ORIGIN + '/images/logo-c.png' } } };
  const pn = `<nav class="nw-pn" aria-label="前後の記事">
    ${older ? `<a class="nw-pn__a" href="/news/${older.id}/"><small>前の記事</small>${esc(older.title)}</a>` : '<span></span>'}
    <a class="btn btn--line nw-pn__list" href="/news/"><span>一覧へ</span><i aria-hidden="true"></i></a>
    ${newer ? `<a class="nw-pn__a nw-pn__a--r" href="/news/${newer.id}/"><small>次の記事</small>${esc(newer.title)}</a>` : '<span></span>'}
  </nav>`;
  const main = hero(`<a href="/">トップ</a><a href="/news/">お知らせ・ブログ</a>${esc(p.title.length > 24 ? p.title.slice(0, 24) + '…' : p.title)}`, esc(p.title), `<p class="nw-meta nw-meta--hero"><time datetime="${esc(p.date)}">${fmtDate(p.date)}</time>${p.tag ? `<span class="nw-tag">${esc(p.tag)}</span>` : ''}</p>`)
    + `<section class="sec nw-sec"><div class="wrap nw-wrap"><article class="nw-body">${renderBody(p)}</article>${pn}</div></section>` + cta;
  return html(page({ title: `${p.title}｜SEIKO不動産`, desc, canon, main, ogType: 'article', ogImg: img ? `${ORIGIN}/news/img/${img}` : undefined, head: `<script type="application/ld+json">${JSON.stringify(ld).replace(/</g, '\\u003c')}</script>` }), 200, { 'cache-control': 'public, max-age=60' });
}

async function feed(env) {
  const idx = (await getIdx(env)).slice(0, 20);
  const items = await Promise.all(idx.map(async it => {
    const p = await getPost(env, it.id);
    return { id: String(it.id), url: `${ORIGIN}/news/${it.id}/`, title: it.title, content_text: String(p?.text || '').replace(/\[写真\d+\]\n?/g, ''), date_published: it.date + ':00+09:00', date_modified: (p?.updated || it.date) + ':00+09:00', tags: it.tag ? [it.tag] : [], image: it.thumb ? `${ORIGIN}/news/img/${it.thumb}` : undefined, _photos: (p?.photos || []).map(n => `${ORIGIN}/news/img/${n}`) };
  }));
  return new Response(JSON.stringify({ version: 'https://jsonfeed.org/version/1.1', title: 'SEIKO不動産 お知らせ・ブログ', home_page_url: ORIGIN + '/news/', feed_url: ORIGIN + '/news/feed.json', language: 'ja', items }), { headers: { 'content-type': 'application/feed+json; charset=utf-8', 'cache-control': 'public, max-age=300' } });
}

export async function newsSitemapUrls(env) {
  const idx = await getIdx(env);
  const latest = idx[0] ? idx[0].date.slice(0, 10) : '';
  return `  <url><loc>${ORIGIN}/news/</loc>${latest ? `<lastmod>${latest}</lastmod>` : ''}</url>\n` + idx.map(it => `  <url><loc>${ORIGIN}/news/${it.id}/</loc><lastmod>${(it.updated || it.date).slice(0, 10)}</lastmod></url>`).join('\n') + '\n';
}

// ---- 旧WordPress からの転送 ----
export function oldWpRedirect(url) {
  const p = url.pathname;
  if (p === '/' && url.searchParams.get('p')) {
    const id = url.searchParams.get('p');
    return redirect(Object.values(SLUGS).includes(+id) ? `/news/${id}/` : '/news/', url);
  }
  let dec; try { dec = decodeURIComponent(p); } catch { dec = p; }
  if (dec.startsWith('/seiko/wp-content/uploads/')) {
    const key = dec.replace(/-\d{2,4}x\d{2,4}(?=\.\w+$)/, '').replace(/-scaled(?=\.\w+$)/, '');
    const hit = UPLOADS[key] || UPLOADS[dec];
    return hit ? redirect('/news/img/' + hit, url) : null;
  }
  if (/^\/(blog_tag|blog_author)(\/|$)/.test(dec) || dec === '/feed/' || dec === '/news/feed/') return redirect('/news/', url);
  if (/^\/seiko-property\/seiko_land\//.test(dec)) return redirect('/tochi.html', url);
  if (/^\/seiko-property\//.test(dec)) return redirect('/baibai.html', url);
  if (/^\/\d{4}\/\d{2}\/\d{2}\//.test(dec)) return redirect('/', url);
  return null;
}

// ---- 管理（社長の投稿画面と API） ----
async function sha(s) { return new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s))); }
async function authed(req, env) {
  if (!env.ADMIN_KEY || env.ADMIN_KEY.length < 24) return false;
  const h = req.headers.get('authorization') || '';
  const got = h.startsWith('Bearer ') ? h.slice(7) : '';
  if (!got) return false;
  const [a, b] = await Promise.all([sha(got), sha(env.ADMIN_KEY)]);
  return crypto.subtle.timingSafeEqual(a, b);
}
function idxEntry(p) {
  return { id: p.id, date: p.date, updated: p.updated || p.date, title: p.title, tag: p.tag || '', thumb: (p.photos || [])[0] || '', excerpt: plain(p.text) };
}
function sortIdx(idx) { return idx.sort((a, b) => (b.date || '').localeCompare(a.date || '') || (+b.id) - (+a.id)); }
async function saveIdx(env, idx) { await env.NEWS.put('idx', JSON.stringify(sortIdx(idx))); }

async function adminApi(req, env, url) {
  const sameOrigin = !req.headers.get('origin') || req.headers.get('origin') === url.origin;
  if (!sameOrigin) return json({ error: 'origin' }, 403);
  if (!(await authed(req, env))) return json({ error: 'リンクが正しくありません。turtle adから届いたリンクを開き直してください。' }, 401);
  const r = url.pathname.replace(/^\/kanri\/api\//, '');
  if (r === 'check') return json({ ok: true });
  if (r === 'list' && req.method === 'GET') {
    return json({ posts: await getIdx(env), trash: (await env.NEWS.get('trash', 'json')) || [] });
  }
  let m;
  if ((m = r.match(/^post\/(\d+)$/)) && req.method === 'GET') {
    const p = await getPost(env, m[1]);
    return p ? json(p) : json({ error: 'not found' }, 404);
  }
  if (r === 'photo' && req.method === 'PUT') {
    const ct = req.headers.get('content-type') || '';
    if (ct !== 'image/jpeg') return json({ error: '写真の形式が違います' }, 400);
    const buf = await req.arrayBuffer();
    const b = new Uint8Array(buf, 0, Math.min(3, buf.byteLength));
    if (buf.byteLength < 100 || buf.byteLength > 6_000_000 || b[0] !== 0xff || b[1] !== 0xd8) return json({ error: '写真が読めませんでした' }, 400);
    const name = `n${Date.now().toString(36)}-${crypto.randomUUID().slice(0, 6)}.jpg`;
    await env.NEWS.put('img:' + name, buf, { metadata: { ct: 'image/jpeg' } });
    return json({ name });
  }
  if (r === 'post' && req.method === 'POST') {
    let d; try { d = await req.json(); } catch { return json({ error: 'データが読めませんでした' }, 400); }
    const title = String(d.title || '').trim().slice(0, 120);
    const text = String(d.text || '').replace(/\r/g, '').trim().slice(0, 30000);
    const photos = (Array.isArray(d.photos) ? d.photos : []).filter(n => /^[a-z0-9-]+\.jpg$/.test(n)).slice(0, MAX_PHOTOS);
    const dims = {}; for (const n of photos) { const x = d.dims && d.dims[n]; if (Array.isArray(x) && x.length === 2) dims[n] = [x[0] | 0, x[1] | 0]; }
    if (!title) return json({ error: '題名を入れてください' }, 400);
    if (!text && !photos.length) return json({ error: '本文か写真を入れてください' }, 400);
    const now = nowJst();
    let date = now;
    if (/^\d{4}-\d{2}-\d{2}$/.test(d.date || '')) date = d.date + (d.date === now.slice(0, 10) ? now.slice(10) : 'T09:00');
    let p;
    if (d.id) {
      p = await getPost(env, d.id);
      if (!p) return json({ error: 'その記事が見つかりません' }, 404);
      if (/^\d{4}-\d{2}-\d{2}$/.test(d.date || '') && d.date === (p.date || '').slice(0, 10)) date = p.date; // 日付を変えていなければ時刻もそのまま
      p = { ...p, title, text, photos, dims: { ...(p.dims || {}), ...dims }, date, updated: now };
    } else {
      const seq = parseInt(await env.NEWS.get('seq') || '1000', 10) + 1;
      await env.NEWS.put('seq', String(seq));
      p = { id: seq, title, text, photos, dims, date, created: now, updated: now, tag: '' };
    }
    delete p.deleted;
    await env.NEWS.put('p:' + p.id, JSON.stringify(p));
    const idx = (await getIdx(env)).filter(x => String(x.id) !== String(p.id));
    idx.push(idxEntry(p));
    await saveIdx(env, idx);
    return json({ ok: true, id: p.id, url: `/news/${p.id}/` });
  }
  if ((r === 'delete' || r === 'restore') && req.method === 'POST') {
    let d; try { d = await req.json(); } catch { return json({ error: 'bad' }, 400); }
    const p = await getPost(env, d.id);
    if (!p) return json({ error: 'その記事が見つかりません' }, 404);
    let idx = (await getIdx(env)).filter(x => String(x.id) !== String(p.id));
    let trash = ((await env.NEWS.get('trash', 'json')) || []).filter(x => String(x.id) !== String(p.id));
    if (r === 'delete') { p.deleted = nowJst(); trash.unshift({ id: p.id, title: p.title, date: p.date, deleted: p.deleted }); }
    else { delete p.deleted; idx.push(idxEntry(p)); }
    await env.NEWS.put('p:' + p.id, JSON.stringify(p));
    await saveIdx(env, idx);
    await env.NEWS.put('trash', JSON.stringify(trash.slice(0, 100)));
    return json({ ok: true });
  }
  return json({ error: 'not found' }, 404);
}

// ---- 入口：/news/・/kanri/ を受け持つ。受け持たないときは null ----
export async function handleNews(req, env, url) {
  const p = url.pathname;
  if (p === '/kanri' || p === '/kanri/') {
    if (p === '/kanri') return redirect('/kanri/', url);
    return html(ADMIN_HTML, 200, { 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow', 'referrer-policy': 'no-referrer' });
  }
  if (p.startsWith('/kanri/api/')) return adminApi(req, env, url);
  if (!(p === '/news' || p.startsWith('/news/'))) return null;
  if (!env.NEWS) return new Response('KV not bound', { status: 500 });
  if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('Method Not Allowed', { status: 405 });
  if (p === '/news') return redirect('/news/', url);
  if (p === '/news/') return listPage(env, url);
  if (p === '/news/feed.json') return feed(env);
  let m;
  if ((m = p.match(/^\/news\/img\/([a-z0-9-]+\.(jpg|pdf))$/))) {
    const { value, metadata } = await env.NEWS.getWithMetadata('img:' + m[1], { type: 'arrayBuffer', cacheTtl: 86400 });
    if (!value) return null;
    return new Response(value, { headers: { 'content-type': m[2] === 'pdf' ? 'application/pdf' : (metadata?.ct || 'image/jpeg'), 'cache-control': 'public, max-age=31536000, immutable' } });
  }
  if ((m = p.match(/^\/news\/(\d+)\/?$/))) {
    if (!p.endsWith('/')) return redirect(p + '/', url);
    return postPage(env, m[1]);
  }
  if ((m = p.match(/^\/news\/page\/(\d+)\/?$/))) return redirect(`/news/${+m[1] > 1 ? '?page=' + m[1] : ''}`, url);
  // 旧WordPress の記事URL（/news/日本語の題名/）
  let dec; try { dec = decodeURIComponent(p); } catch { dec = p; }
  const slug = dec.replace(/^\/news\//, '').replace(/\/$/, '').normalize('NFC');
  if (SLUGS[slug]) return redirect(`/news/${SLUGS[slug]}/`, url);
  return null;
}
