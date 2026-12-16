# 自動で作るページの作り方（施工事例・お客様の声・価格表・ブログ・チラシ・イベント）

## 毎月のチラシ更新（これだけでOK）
1. `_data/chirashi.json` の `"items": [` のすぐ下（いちばん上）に1件足す。例：
```json
{"id": "2027-01", "year": 2027, "month": 1, "title": "2027年1月 最新リフォームチラシ",
 "sheets": [
  {"side": "表", "label": "2027年1月 最新リフォームチラシ（表）", "image": "https://～/202701_omote.png", "heading": "見出し", "text": "説明文"},
  {"side": "裏", "label": "2027年1月 最新リフォームチラシ（裏）", "image": "https://～/202701_ura.png", "heading": "", "text": ""}
 ]},
```
2. `python3 _build/build.py` を流す。
→ `chirashi/index.html` と、トップ `index.html` の `<!--LATEST_CHIRASHI-->`〜`<!--/LATEST_CHIRASHI-->` の間が新しいチラシになる。前月分は自動で「過去のチラシ」へ。

## イベント
`_data/events.json` に足して build.py。`end`（終わる日 例 2027-03-29）を過ぎると、流し直したときに「終了しました」に変わる。

## 今のサイトから取り直すとき
`python3 _build/extract.py`（今のサイトの保存HTMLから _data/*.json を作り直す。手で足したチラシ・イベントは上書きされるので注意）

## メモ
- ヘッダー・フッターは `_parts/` を毎回読み込む。_parts を直したら build.py を流し直す。
- 画像は今のサイトの画像URLをそのまま使っている（ダウンロードしない）。
- 見た目の追加分は `css/list.css`。
