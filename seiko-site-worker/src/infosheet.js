// SEIKO不動産：物件ごとの「物件資料（インフォシート）」（2026-12-18 合同会社turtle ad）
// 見本 images/mihon-infosheet.jpg（1600×1131・A4横）と同じ形を、物件のデータから毎回つくる
// 大きさは横幅に合わせて全部いっしょに縮む（1600の設計を --u で割って使う）。印刷は /bukken/100-xxxx/sheet
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const yenNum = n => (n / 10000).toFixed(n % 1000 ? 2 : 1).replace(/\.?0+$/, '');
const imgUrl = u => u ? '/bukken/img?u=' + encodeURIComponent(u) : '';
const ym = c => { const m = String(c || '').match(/(\d{4})\D+(\d{1,2})/); return m ? `${m[1]}年${+m[2]}月` : esc(c); };
const zero = v => (v == null || v === '' || v === '0') ? '0円' : String(v);

export const SHEET_CSS = `
.is-box{container-type:inline-size;width:100%;max-width:1100px;margin:0 auto 10px}
.is{--u:calc(100cqw / 1600);position:relative;aspect-ratio:1600/1131;background:#fff;border:1px solid #d6dbe6;border-radius:calc(var(--u)*18);overflow:hidden;font-family:"Zen Kaku Gothic New",sans-serif;color:#1d2433;box-shadow:0 2px 10px rgba(15,35,80,.08);letter-spacing:0;text-align:left}
.is *{box-sizing:border-box}
.is-hd{position:absolute;left:0;top:0;width:100%;height:calc(var(--u)*150);display:flex;border-bottom:calc(var(--u)*4) solid #1f7ae0}
.is-type{width:calc(var(--u)*230);background:#1f7ae0;color:#fff;font-weight:900;font-size:calc(var(--u)*33);line-height:1.45;letter-spacing:.12em;padding:calc(var(--u)*28) calc(var(--u)*22);display:flex;flex-direction:column;justify-content:center}
.is-ttl{flex:1;min-width:0;padding:calc(var(--u)*30) calc(var(--u)*32) 0}
.is-ttl b{display:block;font-weight:900;font-size:calc(var(--u)*50);line-height:1.2;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.is-ttl span{display:block;margin-top:calc(var(--u)*12);font-size:calc(var(--u)*23);color:#333;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.is-pr{width:calc(var(--u)*300);border-left:1px solid #d6dbe6;text-align:right;padding:calc(var(--u)*20) calc(var(--u)*36) 0 0}
.is-pr small{display:block;font-size:calc(var(--u)*20);color:#333}
.is-pr b{display:block;color:#d61f3a;font-family:Outfit,sans-serif;font-weight:700;font-size:calc(var(--u)*76);line-height:1.1;margin-top:calc(var(--u)*6)}
.is-pr b i{font-style:normal;font-family:"Zen Kaku Gothic New",sans-serif;font-weight:900;font-size:calc(var(--u)*36)}
.is-ph{position:absolute;left:calc(var(--u)*30);width:calc(var(--u)*520);height:calc(var(--u)*352);background:#eef1f6;border:1px solid #d6dbe6;overflow:hidden}
.is-ph img{width:100%;height:100%;object-fit:cover;display:block}
.is-ph em{position:absolute;left:0;bottom:0;background:rgba(0,0,0,.55);color:#fff;font-style:normal;font-size:calc(var(--u)*17);padding:calc(var(--u)*4) calc(var(--u)*12)}
.is-ph--none{display:flex;align-items:center;justify-content:center;color:#8a93a6;font-size:calc(var(--u)*22)}
.is-plan{position:absolute;left:calc(var(--u)*576);top:calc(var(--u)*176);width:calc(var(--u)*540);height:calc(var(--u)*718);border:1px solid #d6dbe6;background:#fff}
.is-plan__m{position:absolute;left:calc(var(--u)*16);top:calc(var(--u)*22);color:#1f7ae0;font-family:Outfit,"Zen Kaku Gothic New",sans-serif;font-weight:700;font-size:calc(var(--u)*44);line-height:1}
.is-plan__a{position:absolute;right:calc(var(--u)*20);top:calc(var(--u)*32);font-weight:700;font-size:calc(var(--u)*22)}
.is-plan img{position:absolute;left:calc(var(--u)*20);top:calc(var(--u)*90);width:calc(100% - var(--u)*40);height:calc(100% - var(--u)*110);object-fit:contain}
.is-plan__none{position:absolute;inset:calc(var(--u)*90) calc(var(--u)*20) calc(var(--u)*20);display:flex;align-items:center;justify-content:center;color:#8a93a6;font-size:calc(var(--u)*22);background:#f5f7fa}
.is-tb{position:absolute;left:calc(var(--u)*1142);top:calc(var(--u)*176);width:calc(var(--u)*428);border-collapse:collapse;font-size:calc(var(--u)*20)}
.is-tb th,.is-tb td{border:1px solid #d6dbe6;padding:calc(var(--u)*11) calc(var(--u)*12);text-align:left;vertical-align:middle;line-height:1.45}
.is-tb th{width:calc(var(--u)*150);background:#eaf1fb;font-weight:700;white-space:nowrap}
.is-tags{position:absolute;left:calc(var(--u)*1142);width:calc(var(--u)*430);display:flex;flex-wrap:wrap;gap:calc(var(--u)*8)}
.is-tags span{background:#f6c21c;color:#1d2433;font-weight:900;font-size:calc(var(--u)*19);letter-spacing:.06em;padding:calc(var(--u)*6) calc(var(--u)*12);border-radius:calc(var(--u)*3)}
.is-deal{position:absolute;z-index:2;left:calc(var(--u)*40);top:calc(var(--u)*900);display:flex;gap:calc(var(--u)*10);align-items:flex-end}
.is-deal span{background:#f6c21c;font-weight:900;font-size:calc(var(--u)*20);padding:calc(var(--u)*6) calc(var(--u)*16)}
.is-deal span+span{background:#fff;border:1px solid #1d2433;font-weight:700}
.is-ft{position:absolute;left:0;bottom:0;width:100%;height:calc(var(--u)*185);background:#0f2350;color:#fff;display:flex;align-items:center;padding:0 calc(var(--u)*40)}
.is-ft img{width:calc(var(--u)*390);height:auto;display:block}
.is-ft__co{margin-left:calc(var(--u)*40);font-size:calc(var(--u)*20);line-height:1.8;flex:1;min-width:0}
.is-ft__tel{text-align:right}
.is-ft__tel small{display:block;font-size:calc(var(--u)*18)}
.is-ft__tel b{display:block;color:#f6c21c;font-family:Outfit,sans-serif;font-weight:700;font-size:calc(var(--u)*58);line-height:1.15;letter-spacing:.02em}
.is-act{display:flex;justify-content:flex-end;gap:10px;margin:0 auto 26px;max-width:1100px}
.is-act a{font-size:14px;font-weight:700;color:#0f2350;border:1px solid #0f2350;border-radius:999px;padding:8px 18px;text-decoration:none;background:#fff}
`;

// b＝建物、r＝部屋、no＝物件番号、title＝見出し
export function sheetHtml(b, r, no, title) {
  title = String(title).normalize('NFKC').replace(/\s+/g, ' ');
  const addr = String(b.a || '').normalize('NFKC'), tr0 = String(b.tr[0] || '').normalize('NFKC');
  const t = String(b.t || '賃貸物件');
  const t1 = t.startsWith('賃貸') ? '賃貸' : t.slice(0, 2), t2 = t.slice(2).replace(/[（(].*$/, '').replace(/・/g, '・\u200b');
  const plan = r.photos[0], p1 = r.photos[1], p2 = r.photos[2];
  const hasMadori = r.m && r.m !== '--';
  const ph = (u, top, cap) => u
    ? `<div class="is-ph" style="top:calc(var(--u)*${top})"><img src="${imgUrl(u)}" alt="${esc(title)}の写真" loading="lazy"></div>`
    : `<div class="is-ph is-ph--none" style="top:calc(var(--u)*${top})">写真は準備中です</div>`;
  const ok = v => v && !/^[-－\s]*$/.test(String(v)) && !/^0階/.test(String(v));
  const kozo = [String(r.kozo || '').normalize('NFKC'), ok(b.fl) ? b.fl + (ok(r.f) ? 'の' + r.f : '') : (ok(r.f) ? r.f : '')].filter(ok).join(' ');
  const rows = [
    ['敷金／礼金', `${esc(zero(r.s))}／${esc(zero(r.re))}`], ['構造', esc(kozo)], ['築年月', ok(b.chiku) ? ym(b.chiku) : ''],
    ['駐車場', r.pk ? `あり ${r.pk.toLocaleString()}円／月` : ''], ['入居', esc(r.nyukyo)], ['契約期間', esc(r.keiyaku)],
    ['保険等', esc(r.hoken)], ['保証金', r.hosho && r.hosho !== 'なし' ? esc(r.hosho) : '']
  ].filter(x => ok(x[1])).slice(0, 7);
  const tags = [...(r.pet ? ['ペット相談'] : []), ...r.eq.filter(e => e !== '即入居可')].slice(0, 8);
  const tagTop = 176 + 4 + rows.reduce((n, x) => n + (String(x[1]).length > 16 ? 79 : 49), 0) + 16;
  return `<div class="is-box"><div class="is" role="img" aria-label="${esc(title)}の物件資料">
  <div class="is-hd"><div class="is-type"><span>${esc(t1)}</span><span>${esc(t2)}</span></div>
    <div class="is-ttl"><b>${esc(title)}</b><span>${esc(addr)}${tr0 ? '／' + esc(tr0) : ''}</span></div>
    <div class="is-pr"><small>賃料（管理費 ${r.k ? r.k.toLocaleString() + '円' : 'なし'}）</small><b>${yenNum(r.r)}<i>万円</i></b></div></div>
  ${ph(p1, 176, '室内・設備')}${ph(p2, 542, '写真')}
  <div class="is-plan"><span class="is-plan__m">${esc(hasMadori ? r.m : '図面')}</span><span class="is-plan__a">${r.ar ? '専有 ' + r.ar.toFixed(2) + '㎡' : ''}</span>
    ${plan ? `<img src="${imgUrl(plan)}" alt="${esc(title)}の${hasMadori ? '間取り図' : '図面'}">` : '<div class="is-plan__none">図面は準備中です</div>'}</div>
  <table class="is-tb">${rows.map(x => `<tr><th>${x[0]}</th><td>${x[1]}</td></tr>`).join('')}</table>
  ${tags.length ? `<div class="is-tags" style="top:calc(var(--u)*${tagTop})">${tags.map(e => `<span>${esc(e)}</span>`).join('')}</div>` : ''}
  <div class="is-deal"><span>取引態様：仲介</span><span>物件番号 ${esc(no)}</span></div>
  <div class="is-ft"><img src="images/logo-w.png" alt="SEIKO不動産"><div class="is-ft__co">株式会社SEIKO　鹿児島県知事（2）第6333号<br>鹿児島市小松原1-12-3 SEIKO BLD 5F　営業 10:00〜18:00（水曜定休）</div>
    <div class="is-ft__tel"><small>お問い合わせはお気軽に</small><b>099-298-1345</b></div></div>
</div></div>`;
}

// 印刷・大きく見る用のページ（A4横1枚）
export function sheetPage(b, r, no, title) {
  return `<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><base href="/"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex, nofollow">
<title>${esc(title)}の物件資料｜SEIKO不動産</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;700&family=Zen+Kaku+Gothic+New:wght@400;500;700;900&display=swap" rel="stylesheet">
<style>body{margin:0;background:#e9edf3;padding:16px}${SHEET_CSS}.is-box{max-width:1600px}
@page{size:A4 landscape;margin:8mm}@media print{body{background:#fff;padding:0}.is-act{display:none}.is{box-shadow:none;border:0;border-radius:0}.is-box{max-width:none}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}}</style></head>
<body><div class="is-act" style="max-width:1600px"><a href="bukken/${esc(no)}">← 物件のページにもどる</a><a href="javascript:print()">印刷する</a></div>
${sheetHtml(b, r, no, title)}</body></html>`;
}
