# イサムカーショップ見本 /demo/isamu/ 重留展示場の写真差し替え（2026-12-16）

- 代表が撮った重留展示場の実写に差し替え（空を青く・明るく補正）。
  - 大きい写真 r-tenjijo-new.jpg（看板合成イメージ → 実写）
  - 小さい写真1 r-tenji-cars.jpg（新規・キャプション「展示中のお車」。旧「看板のデザイン」r-kanban.jpg は使わなくなった）
  - 小さい写真2 r-kanban-road.jpg（デザイン画 → 道路沿いの黄色い看板の実写）
- 本体 turtle-ad-site は触らず、別Worker「turtle-ad-demo-isamu-photos」で上書き（ルート /demo/isamu/shop* と上の画像3つ）。
- 注意：パソコン側（C:/AI/hp-demo-isamu）で shop.html を直して公開し直しても、このWorkerの shop.html が優先される。
  パソコン側を直すときは、img/ の3枚と shop.html の変更を元のファイルにも入れてから、このWorkerのルートを消すこと。
- 公開：index.js は画像を埋め込んで作る（作業時はスクラッチで生成）。CLOUDFLARE_API_TOKEN=proxy-injected npx wrangler deploy
- sky.py：空の置き換え＋明るさ補正の処理。
