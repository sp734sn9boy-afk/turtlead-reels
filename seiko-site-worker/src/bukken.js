// SEIKO不動産：他社の転載可物件（ATBB）の受け取り口と、本番の物件一覧・詳細（2026-12-18 合同会社turtle ad）
// - 代表のパソコンが毎朝 ATBB を読み取り、その結果（JSON）を POST /api/atbb-import に送る（鍵は Worker の秘密 IMPORT_KEY）
// - 受け取ったデータは KV（NEWS と同じ置き場所）の bk:data に入れる。サイトは毎回ここから組み立てる
// - /bukken/ ＝ 一覧（見本 mihon-bukken.html と同じ画面）、/bukken/100-xxxx ＝ 詳細、/bukken/img?u= ＝ 写真の中継
// - 転載不可・載せない会社・状態「載せない」は受け取り時に外す。他社名はどこにも出さない
// - 公開前は noindex（env.BUKKEN_PUBLIC が "1" になったら検索に出す）
import FILES from './files.js';
import { SHEET_CSS, sheetHtml, sheetPage } from './infosheet.js';

const KV_DATA = 'bk:data', KV_EXCLUDE = 'bk:exclude', KV_LOG = 'bk:log';
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json; charset=utf-8' } });
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const num = v => { if (v == null || v === '') return 0; const n = parseFloat(String(v).replace(/[^0-9.]/g, '')); return isNaN(n) ? 0 : n; };
const yen = n => (n / 10000).toFixed(n % 1000 ? 2 : 1).replace(/\.?0+$/, '') + '万円';
function timingSafeEq(a, b) { if (!a || !b || a.length !== b.length) return false; let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i); return r === 0; }

// こだわり条件（サイトの絞り込みと同じ名前）。ATBB の設備の文字に含まれる言葉で判定
const EQ = {
  'バス・トイレ別': ['バス・トイレ別', 'バストイレ別'], '追焚き機能': ['追焚', '追い焚', '追炊'], '浴室乾燥機': ['浴室乾燥'], '浴室暖房': ['浴室暖房'],
  '洗面所独立': ['洗面所独立', '独立洗面'], '温水洗浄便座': ['温水洗浄', 'ウォシュレット', 'シャワートイレ'], 'IHクッキングヒーター': ['IH'],
  'ガスコンロ使用可': ['ガスコンロ'], '食器(洗浄)乾燥機': ['食器洗', '食洗'], 'オートロック': ['オートロック'], 'モニタ付インターホン': ['モニタ付', 'TVモニタ', 'モニター付'],
  '宅配ボックス': ['宅配ボックス', '宅配BOX'], '防犯カメラ': ['防犯カメラ'], 'フローリング': ['フローリング'], '室内洗濯機置き場': ['室内洗濯機', '室内洗濯'],
  '洗濯・衣類乾燥機': ['衣類乾燥', '洗濯乾燥'], 'エアコン': ['エアコン', '冷暖房'], 'インターネット無料': ['インターネット無料', 'ネット無料'], 'オール電化': ['オール電化'],
  '即入居可': ['即入居', '即時'], '保証人不要': ['保証人不要'], 'エレベーター': ['エレベーター', 'エレベータ'], 'バルコニー': ['バルコニー', 'ベランダ'],
  '駐車場(近隣含む)': ['駐車場'], '駐車場2台分': ['2台'], '駐輪場': ['駐輪'], 'バイク置き場': ['バイク']
};

// パソコンからのデータ1件 → 部屋（中身の名前はパソコン側の 最新.json に合わせ、足りない項目は空でよい）
function toRoom(x, today, newSet) {
  const setsubi = [].concat(x.setsubi || [], x.joken || [], x.comment || []).join(' ');
  const eq = Object.keys(EQ).filter(k => EQ[k].some(w => setsubi.includes(w)));
  if (num(x.chushajo) > 0 || /駐車場あり|駐車場空/.test(setsubi)) if (!eq.includes('駐車場(近隣含む)')) eq.push('駐車場(近隣含む)');
  const upd = String(x.koushinbi || '').slice(0, 10);
  const isNew = newSet.has(x.bukkenNo) || (upd && (Date.parse(today) - Date.parse(upd)) / 864e5 <= 7);
  const zero = v => (v == null || v === '' || /^(0|0円|なし|無)$/.test(String(v).trim())) ? '0' : String(v);
  return {
    no: x.bukkenNo, f: x.floor ? String(x.floor).replace(/階?$/, '階') : '', room: x.room || '',
    r: num(x.price), k: num(x.kanri), s: zero(x.shikikin), re: zero(x.reikin), m: String(x.madori || '').replace(/ＬＤＫ/g, 'LDK'),
    ar: num(x.menseki), pet: /ペット/.test(setsubi) && !/ペット不可/.test(setsubi) ? 1 : 0, new: isNew ? 1 : 0, eq,
    photos: (x.photos || []).filter(u => /^https:\/\/img\d*\.athome\.jp\//.test(u)).slice(0, 20),
    upd, nyukyo: x.nyukyo || '', kozo: x.kozo || '', setsubiText: [].concat(x.setsubi || []).join('、'),
    hoken: x.hoken || '', keiyaku: x.keiyaku || '', koshin: x.koshinryo || '', hosho: x.hoshokin || '', pk: num(x.chushajo)
  };
}
function townOf(addr) { const m = String(addr || '').replace(/^鹿児島県/, '').match(/^[^市郡]*[市郡](.+?)(?:[0-9０-９一二三四五六七八九十〇]|丁目|番|$)/); return m ? m[1].replace(/町$/, '町') : ''; }
function ageOf(c) { const m = String(c || '').match(/(\d{4})\D+(\d{1,2})?/); if (!m) return ''; const y = new Date().getFullYear() - +m[1]; return y <= 1 ? '新築' : '築' + y + '年'; }
function walkOf(tr) { const ns = [].concat(tr || []).map(t => (String(t).match(/徒歩\s*(\d+)\s*分/) || [])[1]).filter(Boolean).map(Number); return ns.length ? Math.min(...ns) : 99; }
function shumoku(x) { const s = String(x.shubetsu || x.shumoku || ''); return /一戸建|貸家/.test(s) ? '賃貸一戸建て' : /アパート/.test(s) ? '賃貸アパート' : /マンション/.test(s) ? '賃貸マンション' : '賃貸' + (s.replace(/^貸/, '') || '物件'); }

// 国土地理院の住所検索で、地図のピンの位置を出す。覚えた住所は1つの箱（geo:all）にまとめる
// 1回の受け取りで新しく調べるのは40件まで（Cloudflare無料の上限のため）。残りは次の日に続きを調べる
const GEO_MAX = 40;
async function geocodeAll(env, B) {
  const cache = (await env.NEWS.get('geo:all', 'json')) || {};
  let asked = 0, changed = false, left = 0;
  for (const b of B) {
    if (b.ll) continue;
    const addr = '鹿児島県' + b.a;
    if (addr in cache) { b.ll = cache[addr]; continue; }
    if (asked >= GEO_MAX) { left++; continue; }
    asked++;
    let ll = null;
    try {
      const r = await fetch('https://msearch.gsi.go.jp/address-search/AddressSearch?q=' + encodeURIComponent(addr.replace(/[〇○].*$/, '')));
      const a = await r.json();
      if (a && a[0] && a[0].geometry) ll = [a[0].geometry.coordinates[1], a[0].geometry.coordinates[0]];
    } catch (e) { continue; } // 取れなければ次の日にもう一度
    cache[addr] = ll; b.ll = ll; changed = true;
  }
  if (changed) await env.NEWS.put('geo:all', JSON.stringify(cache));
  return { asked, left };
}

async function importData(req, env) {
  if (!timingSafeEq(req.headers.get('x-import-key') || '', env.IMPORT_KEY || '')) return J({ ok: false, error: '鍵が違います' }, 401);
  let d; try { d = await req.json(); } catch (e) { return J({ ok: false, error: 'JSONが読めません' }, 400); }
  const list = Array.isArray(d.bukken) ? d.bukken : [];
  const ex = (await env.NEWS.get(KV_EXCLUDE, 'json')) || { companies: [], numbers: [] };
  if (Array.isArray(d.exclude?.companies)) ex.companies = d.exclude.companies;
  if (Array.isArray(d.exclude?.numbers)) ex.numbers = d.exclude.numbers;
  await env.NEWS.put(KV_EXCLUDE, JSON.stringify(ex));
  const today = (d.date || new Date().toISOString()).slice(0, 10);
  const newSet = new Set((d.sabun?.shinchaku || []).map(x => typeof x === 'string' ? x : x.bukkenNo));
  const skip = { tensai: 0, company: 0, number: 0, nodata: 0 };
  const bld = new Map();
  for (const x of list) {
    if (!x || !x.bukkenNo || !/^\d{3}-\d{3,6}$/.test(x.bukkenNo) || !num(x.price)) { skip.nodata++; continue; }
    if (x.tensai === false || /不可|要相談|要確認/.test(String(x.tensai ?? ''))) { skip.tensai++; continue; }
    if ((ex.companies || []).some(c => c && String(x.motozuke || '').includes(c))) { skip.company++; continue; }
    if ((ex.numbers || []).includes(x.bukkenNo) || x.status === '載せない') { skip.number++; continue; }
    if (!String(x.bukkenNo).startsWith('100-')) { skip.nodata++; continue; } // 売買・土地は次の段階
    const k = (x.address || '') + '|' + (x.name || '');
    if (!bld.has(k)) bld.set(k, {
      n: x.name || '（建物名なし）', t: shumoku(x), a: String(x.address || '').replace(/^鹿児島県/, ''), tr: [].concat(x.kotsu || []).slice(0, 3),
      age: ageOf(x.chiku), chiku: x.chiku || '', fl: x.kaisu ? String(x.kaisu).replace(/階建?$/, '') + '階建' : '', town: townOf(x.address),
      walk: walkOf(x.kotsu), pk: num(x.chushajo), ci: /初期費用.*カード|カード決済/.test(String(x.setsubi || '')) ? 1 : 0, cr: /家賃.*カード/.test(String(x.setsubi || '')) ? 1 : 0,
      ll: (x.lat && x.lng) ? [+x.lat, +x.lng] : null, rooms: [], eq: []
    });
    const b = bld.get(k), r = toRoom(x, today, newSet);
    b.rooms.push(r);
    b.eq = [...new Set([...b.eq, ...r.eq])];
  }
  const B = [...bld.values()];
  const geo = await geocodeAll(env, B);
  for (const b of B) {
    b.img = b.rooms.find(r => r.photos.length)?.photos[0] || '';
    b.rooms.sort((a, c) => a.r - c.r);
  }
  const rooms = B.reduce((n, b) => n + b.rooms.length, 0);
  // 安全装置：前の日より大きく減っていたら（読み取りの失敗かもしれないので）入れ替えない
  const prev = await env.NEWS.get(KV_DATA, 'json');
  const prevRooms = prev ? prev.B.reduce((n, b) => n + b.rooms.length, 0) : 0;
  if (prevRooms >= 10 && rooms < prevRooms / 2 && !d.force) return J({ ok: false, error: `前回${prevRooms}件→今回${rooms}件と半分以下のため、入れ替えませんでした（force:true で強制）`, rooms, prevRooms, skip }, 409);
  const out = { updated: new Date().toISOString(), date: today, B };
  await env.NEWS.put(KV_DATA, JSON.stringify(out));
  const log = ((await env.NEWS.get(KV_LOG, 'json')) || []).slice(-59);
  log.push({ at: out.updated, rooms, buildings: B.length, skip, geo, sabun: { shinchaku: newSet.size, henkou: (d.sabun?.henkou || []).length, shuryo: (d.sabun?.shuryo || []).length } });
  await env.NEWS.put(KV_LOG, JSON.stringify(log));
  return J({ ok: true, rooms, buildings: B.length, skip, geo, url: 'https://seiko-fudousan.jp/bukken/' });
}

// 見出しの下の帯（公開前は「準備中」の帯、公開後はヘッダーの高さ分の空きだけ）
const BANNER = pub => pub ? '<div class="mh-banner" style="background:none;padding:0;height:0"></div>\n' : '<div class="mh-banner" style="background:#0f2350">公開準備中のページです（検索には出ません）</div>\n';
function headFix(html, env, title, canon) {
  const pub = env.BUKKEN_PUBLIC === '1';
  html = html.replace('<head>', '<head>\n<base href="/">');
  html = html.replace(/<meta name="robots" content="[^"]*">/, `<meta name="robots" content="${pub ? 'index, follow' : 'noindex, nofollow'}">`);
  html = html.replace(/<title>[^<]*<\/title>/, `<title>${esc(title)}｜SEIKO不動産</title>`);
  html = html.replace(/(<meta property="og:title" content=")[^"]*/, `$1${esc(title)}｜SEIKO不動産`);
  html = html.replace(/(<link rel="canonical" href=")[^"]*/, `$1https://seiko-fudousan.jp${canon}`).replace(/(<meta property="og:url" content=")[^"]*/, `$1https://seiko-fudousan.jp${canon}`);
  html = html.replace(/<div class="mh-banner">[\s\S]*?<\/div>\n/, BANNER(pub));
  return html;
}
const imgUrl = u => u ? '/bukken/img?u=' + encodeURIComponent(u) : '';

// 他社のデータに < > などが入っていてもページが壊れないように
const clean = v => typeof v === 'string' ? esc(v) : Array.isArray(v) ? v.map(clean) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, clean(x)])) : v;
// 一覧の一番上の「種類」ボタン（2026-12-18 代表の要望）。売買は読み取りを作ったら足す
const CATS = [['', 'すべて'], ['sumai', '住まい'], ['jimusho', '事務所・店舗'], ['chusha', '駐車場'], ['tochi', '土地']];
const catOf = t => /駐車場/.test(t) ? 'chusha' : /土地/.test(t) ? 'tochi' : /事務所|店舗|倉庫/.test(t) ? 'jimusho' : 'sumai';
const CAT_CSS = '<style>.ah-cat{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}.ah-cat button,.ah-cat a{font:inherit;font-size:15px;font-weight:700;border:2px solid #0f2350;background:#fff;color:#0f2350;border-radius:999px;padding:9px 18px;cursor:pointer;text-decoration:none;line-height:1.2}.ah-cat button small{font-size:12px;font-weight:500;margin-left:4px}.ah-cat button.is-on{background:#0f2350;color:#fff}.ah-cat a{border-style:dashed}@media(max-width:600px){.ah-cat{gap:6px}.ah-cat button,.ah-cat a{font-size:14px;padding:8px 13px}}</style>';
async function listPage(env) {
  const d = await env.NEWS.get(KV_DATA, 'json');
  const B = (d?.B || []).map(b0 => ({ b0, b: clean(b0) })).map(({ b0, b }) => ({ ...b, img: imgUrl(b0.img) || 'images/stock-apart.jpg', ll: b.ll || [31.5966, 130.5571], c: catOf(b.t), rooms: b.rooms.map(r => ({ f: r.f, r: r.r, k: r.k, s: r.s, re: r.re, m: r.m, ar: r.ar, pet: r.pet, new: r.new, no: r.no })) }));
  let html = FILES['/mihon-bukken.html'];
  html = headFix(html, env, '鹿児島市の賃貸物件', '/bukken/');
  html = html.replace(/var B=window\.__ahB=\[[\s\S]*?\];\n/, () => 'var B=window.__ahB=' + JSON.stringify(B).replace(/</g, '\\u003c') + ';\n');
  html = html.split('mihon-bukken-detail.html?no=').join('bukken/');
  // 件数が多いので、一覧は30棟ずつ表示して「もっと見る」で続きを出す
  html = html.replace('list.innerHTML=out.map(', 'if(!window.__ahMore)window.__ahN=30;window.__ahMore=0;list.innerHTML=out.slice(0,window.__ahN).map(');
  html = html.replace("document.getElementById('ahCount').textContent=cnt;", "if(out.length>window.__ahN)list.insertAdjacentHTML('beforeend','<p style=\"text-align:center;margin:20px 0\"><button type=\"button\" class=\"btn\" onclick=\"window.__ahMore=1;window.__ahN+=30;window.__ahDraw()\"><span>もっと見る（残り'+(out.length-window.__ahN)+'棟）</span></button></p>');document.getElementById('ahCount').textContent=cnt;");
  html = html.replace('鹿児島市の賃貸物件（見本）', '鹿児島市の賃貸物件');
  html = html.replace('<span>※写真はイメージ</span>', '');
  html = html.replace('if(tps.length&&!tps', 'if(window.__ahCat&&b.c!==window.__ahCat)return;if(tps.length&&!tps');
  const cnt = k => B.reduce((n, b) => n + (!k || b.c === k ? b.rooms.length : 0), 0);
  const catBar = '<div class="ah-cat" role="tablist" aria-label="物件の種類">' + CATS.filter(([k]) => !k || cnt(k)).map(([k, n]) => `<button type="button" role="tab" data-c="${k}"${k ? '' : ' class="is-on" aria-selected="true"'}>${n}<small>${cnt(k)}件</small></button>`).join('') + '<a href="baibai.html">売り物件を探す →</a></div>'
    + '<script>(function(){var bar=document.currentScript.previousElementSibling;function go(c){window.__ahCat=c;bar.querySelectorAll("button").forEach(function(x){var on=x.dataset.c===c;x.classList.toggle("is-on",on);x.setAttribute("aria-selected",on)});var f=document.getElementById("ahForm");if(f)f.dispatchEvent(new Event("change"));try{history.replaceState(null,"",location.pathname+(c?"?c="+c:""))}catch(e){}}bar.addEventListener("click",function(e){var b=e.target.closest("button");if(b)go(b.dataset.c)});var q=new URLSearchParams(location.search).get("c");if(q)addEventListener("DOMContentLoaded",function(){go(q)})})();<\/script>';
  html = html.replace('</head>', () => CAT_CSS + '\n</head>');
  // 町名：今ある物件の町名だけを五十音のタブに（読みが分からない町名は「他」）
  const towns = [...new Set(B.map(b => b.town).filter(Boolean))];
  html = html.replace(/var T=\[[\s\S]*?\],sel=\[\]/, m => {
    const T = JSON.parse(m.slice(6, m.lastIndexOf(',sel=[]')));
    const known = new Set(T.flatMap(g => g[1]));
    const G = T.map(g => [g[0], g[1].filter(t => towns.includes(t))]);
    const other = towns.filter(t => !known.has(t)).sort();
    if (other.length) G.push(['他', other]);
    return 'var T=' + JSON.stringify(G) + ',sel=[]';
  });
  html = html.replace('<div class="ah-top">', () => (d?.updated ? `<p style="font-size:12px;color:#666;margin:0 0 6px">情報更新：${esc(d.date)}（毎朝更新）</p>` : '') + catBar + '<div class="ah-top">');
  return new Response(html, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'public, max-age=300' } });
}

async function detailPage(env, no, sheetOnly) {
  const d = await env.NEWS.get(KV_DATA, 'json');
  let b, r;
  for (const x of d?.B || []) { const y = x.rooms.find(z => z.no === no); if (y) { b = x; r = y; break; } }
  if (!r) return null;
  const title = `${b.n}${r.room && !/^[-－ー\s]+$/.test(r.room) ? ' ' + r.room + (/^[0-9０-９A-Za-zＡ-Ｚａ-ｚ\-－]+$/.test(r.room) ? '号室' : '') : ''}`; // 「3階」「2番区画」には号室を付けない
  if (sheetOnly) return new Response(sheetPage(b, r, no, title), { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'public, max-age=300' } });
  let html = FILES['/mihon-bukken-detail.html'];
  html = headFix(html, env, title, '/bukken/' + no);
  html = html.replace('</head>', () => `<style>${SHEET_CSS}</style>\n</head>`);
  const rows = [['物件番号', `<b>${esc(no)}</b>`], ['賃料', yen(r.r)], ['管理費・共益費', r.k ? r.k.toLocaleString() + '円' : 'なし'],
    ['敷金／礼金', `${r.s === '0' ? 'なし' : esc(r.s)}／${r.re === '0' ? 'なし' : esc(r.re)}`], ['保証金', esc(r.hosho) || 'なし'], ['所在地', esc(b.a)],
    ['交通', b.tr.map(esc).join('<br>')], ['間取り', esc(r.m)], ['専有面積', r.ar ? r.ar.toFixed(2) + '㎡' : ''], ['建物構造', esc(r.kozo)],
    ['階建／所在階', `${esc(b.fl)}／${esc(r.f)}`], ['築年月', esc(b.chiku)], ['駐車場', r.pk ? r.pk.toLocaleString() + '円／月' : ''], ['入居時期', esc(r.nyukyo)],
    ['契約期間', esc(r.keiyaku)], ['更新料', esc(r.koshin)], ['保険等', esc(r.hoken)], ['設備・条件', esc(r.setsubiText) || r.eq.map(esc).join('、')],
    ['取引態様', '仲介'], ['情報更新日', esc(r.upd)]].filter(x => x[1]);
  const gal = r.photos.length ? `<h2 class="mh-h">写真</h2><div class="mh-gal">${r.photos.map((u, i) => `<a href="${imgUrl(u)}" target="_blank" rel="noopener"><img src="${imgUrl(u)}" alt="${esc(title)}の写真${i + 1}" loading="${i ? 'lazy' : 'eager'}"></a>`).join('')}</div>` : '';
  const main = `<main id="main">
${BANNER(env.BUKKEN_PUBLIC === '1')}<section class="sec bg-w mh">
  <div class="wrap">
    <p class="crumb"><a href="index.html">トップ</a><a href="bukken/">物件一覧</a>${esc(title)}</p>
    ${sheetHtml(b, r, no, title)}
    <div class="is-act"><a href="bukken/${esc(no)}/sheet" target="_blank" rel="noopener">大きく見る・印刷する</a></div>
    <div class="mh-head"><span class="mh-head__type">${esc(b.t)}</span><span class="mh-no">物件番号 <b>${esc(no)}</b></span><h1>${esc(title)}</h1><p class="mh-head__price">${yen(r.r).replace('万円', '')}<small>万円</small><span>管理費 ${r.k ? r.k.toLocaleString() + '円' : 'なし'}／${esc(r.m)}／${r.ar ? r.ar.toFixed(2) + '㎡' : ''}</span></p></div>
    ${gal}
    <h2 class="mh-h">詳しい情報</h2>
    <table class="mh-tbl">${rows.map(x => `<tr><th>${x[0]}</th><td>${x[1]}</td></tr>`).join('')}</table>
    <div class="mh-cta">
      <p><b>この物件について問い合わせる</b>お電話のときは「<b class="mh-noin">物件番号 ${esc(no)}</b>」とお伝えください。</p>
      <div class="btns"><a class="btn btn--y" href="tel:0992981345"><span>電話する 099-298-1345</span><i aria-hidden="true"></i></a><a class="btn" href="contact.html?type=rent&amp;no=${esc(no)}#form"><span>メールで問い合わせる</span><i aria-hidden="true"></i></a><a class="btn" href="yoyaku.html"><span>来店を予約する</span><i aria-hidden="true"></i></a></div>
      <p class="mh-co">取扱い：株式会社SEIKO（SEIKO不動産）／鹿児島県知事（2）第6333号／取引態様：仲介</p>
    </div>
    <p class="mh-back"><a href="bukken/">← 物件一覧にもどる</a></p>
  </div>
</section>
</main>`;
  html = html.replace(/<main id="main">[\s\S]*<\/main>/, () => main);
  return new Response(html, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'public, max-age=300' } });
}

async function imgProxy(url) {
  const u = url.searchParams.get('u') || '';
  if (!/^https:\/\/img\d*\.athome\.jp\/[^\s]+$/.test(u)) return new Response('Not Found', { status: 404 });
  const r = await fetch(u, { cf: { cacheTtl: 86400 * 7, cacheEverything: true } });
  if (!r.ok || !/^image\//.test(r.headers.get('content-type') || '')) return new Response('Not Found', { status: 404 });
  return new Response(r.body, { headers: { 'content-type': r.headers.get('content-type'), 'cache-control': 'public, max-age=604800' } });
}

// 入口：受け持たないときは null
export async function handleBukken(req, env, url) {
  const p = url.pathname;
  if (p === '/api/atbb-import') return req.method === 'POST' ? importData(req, env) : J({ ok: false }, 405);
  if (p === '/api/atbb-status') {
    if (!timingSafeEq(req.headers.get('x-import-key') || '', env.IMPORT_KEY || '')) return J({ ok: false }, 401);
    return J({ ok: true, log: (await env.NEWS.get(KV_LOG, 'json')) || [], exclude: (await env.NEWS.get(KV_EXCLUDE, 'json')) || {} });
  }
  if (p === '/bukken') return Response.redirect(new URL('/bukken/', url).toString(), 301);
  if (p === '/bukken/img') return imgProxy(url);
  if (p === '/bukken/') return listPage(env);
  const m = p.match(/^\/bukken\/(\d{3}-\d{3,6})(\/sheet)?\/?$/);
  if (m) return detailPage(env, m[1], !!m[2]);
  return null;
}
