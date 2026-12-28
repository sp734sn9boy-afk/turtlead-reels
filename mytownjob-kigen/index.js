// 一栄工務店「型枠大工」を、紹介期限（2026-12-31）を過ぎても載せ続けるための手当て（2026-12-28 代表の指示）。
// 本体 mytownjob-site（SITE）の表示から、この求人の期限だけを外す。元データの「期限」が空に直れば何もしない。
const PAGE = "/株式会社一栄工務店/";
const UNTIL = "2026-12-31";
export function fixList(t) {
  return t.replace(/<a class="mtj-job-list-card"[^>]*>/g, (a) =>
    a.includes("#job-3") && /%e4%b8%80%e6%a0%84/i.test(a) ? a.replace(` data-until="${UNTIL}"`, "") : a);
}
export function fixPage(t) {
  return t.replace(new RegExp(`<p class="mtj-late" data-until="${UNTIL}"[^>]*>[^<]*</p>\\s*`), "")
    .replace(/<p><strong>紹介期限<\/strong>\s*(?:<br\s*\/?>)?\s*2026年12月31日<\/p>\s*/, "");
}
export default {
  async fetch(request, env) {
    let p = "";
    try { p = decodeURIComponent(new URL(request.url).pathname); } catch (e) {}
    const fix = p === "/jobs/" ? fixList : p === PAGE ? fixPage : null;
    if (!fix || request.method !== "GET") return env.SITE.fetch(request);
    const req = new Request(request);
    req.headers.delete("If-None-Match");
    req.headers.delete("If-Modified-Since");
    const res = await env.SITE.fetch(req);
    if (res.status !== 200 || !(res.headers.get("Content-Type") || "").includes("text/html")) return res;
    const h = new Headers(res.headers);
    h.delete("ETag"); h.delete("Content-Length");
    return new Response(fix(await res.text()), { status: 200, headers: h });
  },
};
