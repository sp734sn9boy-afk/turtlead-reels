// マイタウンジョブの各社ページに、VOL.1の誌面（原稿の画像）を差し込む。
// 本体 mytownjob-site には触らない（SITE = 本体への service binding）。
import { IMAGES } from "./images.js";

export const ADS = {
  "ルミエール伊佐忠元": ["lumiere", 1500, 1453],
  "株式会社正徳林業": ["shotoku", 1500, 721],
  "ATUCHIグループ": ["atuchi", 1500, 1455],
  "株式会社イサムカーショップ": ["isamu", 1500, 721],
  "ミネサキ": ["minesaki", 1500, 1455],
  "株式会社一栄工務店": ["ichiei", 1500, 721],
  "有限会社大蔵堂": ["ozodo", 1130, 1109],
  "有限会社和田水道": ["wadasuido", 1130, 1109],
  "敷根わらべ保育園": ["shikine", 1130, 1109],
  "ヘンタ製茶有限会社": ["henta", 1130, 1109],
  "クレインハート株式会社": ["crane", 1130, 1109],
  "神田葬祭": ["kanda", 1130, 544],
  "ほっかほっか弁当": ["hokka", 1130, 541],
  "株式会社アンビシャス": ["ambitious", 1500, 2141],
};

const block = (name, [file, w, h]) => {
  const src = `/genko/vol1/${file}.webp`;
  return `<figure class="mtj-genko" style="margin:0 0 24px;text-align:center;">` +
    `<a href="${src}" target="_blank" rel="noopener" style="display:block;">` +
    `<img src="${src}" width="${w}" height="${h}" alt="${name}の求人広告（マイタウンジョブVOL.1の誌面）" style="display:block;width:100%;max-width:${w > 1200 ? 800 : 565}px;height:auto;margin:0 auto;"></a>` +
    `<figcaption style="font-size:14px;line-height:1.6;margin-top:8px;">マイタウンジョブVOL.1の誌面です（2026年12月25日時点）。画像を押すと大きく見られます。</figcaption></figure>`;
};

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const m = url.pathname.match(/^\/genko\/vol1\/([a-z]+)\.webp$/);
    if (m) {
      if (!Object.hasOwn(IMAGES, m[1])) return new Response("Not found", { status: 404 });
      return new Response(IMAGES[m[1]], { headers: { "Content-Type": "image/webp", "Cache-Control": "public, max-age=86400" } });
    }
    let name = "";
    try { name = decodeURIComponent(url.pathname).replace(/^\/|\/$/g, "").normalize("NFC"); } catch (e) {}
    if (!Object.hasOwn(ADS, name)) return env.SITE.fetch(request);
    const req = new Request(request);
    req.headers.delete("If-None-Match");
    req.headers.delete("If-Modified-Since");
    const res = await env.SITE.fetch(req);
    if (res.status !== 200 || !(res.headers.get("Content-Type") || "").includes("text/html")) return res;
    const out = new Response(res.body, res);
    out.headers.delete("ETag");
    let done = false;
    return new HTMLRewriter().on("div.mtj-job", {
      element(el) { if (!done) { done = true; el.prepend(block(name, ADS[name]), { html: true }); } },
    }).transform(out);
  },
};
