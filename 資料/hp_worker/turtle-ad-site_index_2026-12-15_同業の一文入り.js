// src/index.js
var TO_ORIGIN = ["/kazoku-14da1f79", "/diet-ec5269f1", "/.well-known/"];
// 2026-12-15 オーナー承認：/hp/ に「同業の方はご遠慮ください」の一文を入れる（クラウドのリーダーが追加）
var NOTE_CSS = "<style>.only-biz{display:inline-block;margin:10px 0 2px;padding:6px 12px;border-radius:8px;background:#fff3c4;color:#5a3a00;font-weight:700;font-size:14px;line-height:1.5}.only-biz-c{margin:10px 0 0;font-size:14px;font-weight:700;color:#ffd75a}</style>";
var NOTE_TOP = '<p class="only-biz">お店・会社の方への無料特典です（同業の制作会社さまはご遠慮ください）</p>';
var NOTE_FORM = '<p class="only-biz-c">※同業（ホームページ制作会社さま）からの見本のご依頼は、お受けしておりません。</p>';
function addNotes(res) {
  let formDone = false;
  return new HTMLRewriter()
    .on("head", { element(e) { e.append(NOTE_CSS, { html: true }); } })
    .on("p.hero-badge", { element(e) { e.after(NOTE_TOP, { html: true }); } })
    .on("#contact h2", { element(e) { if (!formDone) { formDone = true; e.after(NOTE_FORM, { html: true }); } } })
    .transform(res);
}
var index_default = {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === "turtle-ad.com" || url.hostname === "www.turtle-ad.com" && url.protocol === "http:") {
      url.hostname = "www.turtle-ad.com";
      url.protocol = "https:";
      return Response.redirect(url.toString(), 301);
    }
    if (url.hostname === "www.turtle-ad.com" && TO_ORIGIN.some((p) => url.pathname.startsWith(p))) {
      return fetch(request);
    }
    const res = await env.ASSETS.fetch(request);
    if ((url.pathname === "/hp/" || url.pathname === "/hp/index.html") && (res.headers.get("content-type") || "").includes("text/html")) {
      return addNotes(res);
    }
    return res;
  }
};
export {
  index_default as default
};
