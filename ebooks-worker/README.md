# 電子ブック（マイタウンガイド・マイホームガイド）の自動公開

新しい号ができたら、turtle-ad.com で読めるようにする仕組み。
サイト本体（Worker `turtle-ad-site`、中身はパソコン側）には手を加えず、別Worker `turtle-ad-ebooks` で新しい号だけを足す。

## 仕組み
- ページ画像は Cloudflare KV（`turtle-ad-ebooks`）に置く。WorkerのコードにはHTMLとビューアだけ入れる。
- 一覧ページ（/mytown-ebooks/ と /myhome-ebooks/）は、本体から取ってきたHTMLに新しい号のカードを差し込んで返す（`books.json` の rules）。
- 公開済みの号は `books.json` に書いてある。ここにない号が「新しい号」。

## 新しい号を見つける場所（OneDrive）
- マイタウンガイド：`Desktop/<年><市町村名>マイタウンガイド/<年><市町村名>マイタウンガイド最終/`
- マイホームガイド：`Desktop/マイホームガイドvol<番号>/VOL.<番号>マイホームガイド最終/`
- 「最終」フォルダの中の ①②③… の番号つきPDFが、ページ順。`コピー` フォルダと `入稿用_…` は使わない。
- 「最終」フォルダの中身が最後に変わってから3日たっていない号は、まだ作業中かもしれないので次の週に回す。

## 手順
1. OneDrive（Microsoft 365 の sharepoint_folder_search で「マイタウンガイド最終」「マイホームガイド最終」）で最終フォルダを探し、`books.json` にない号を選ぶ。
2. 各PDFを取り出す：n8n「【Claude用】OneDriveのファイルを取り出す(読み取りのみ)」(ID QOOCPA77Hmr0CNmd) を manual・トリガー「Claudeからの取り出し依頼」・query.id=ファイルID で実行 → 実行結果の `@microsoft.graph.downloadUrl` を curl で取る。
3. `pdftoppm -r 200 -png <file>.pdf <作業フォルダ>/<号>/pNN` で画像にする（PDFは消してよい）。
4. `books.json` に号を足す（キー例 `ibusuki-2026`・`myhome-vol6`。同じエリアの古い号のカードを新しい号に置き換える rule を書く）。
5. `python3 build.py <作業フォルダ>` → `preview/` の画像で、ページの順番・切れ・白紙がないかを見る。
6. 新しいパスを使うときは wrangler.toml の routes に足す。
7. `CLOUDFLARE_API_TOKEN=proxy-injected npx wrangler deploy` で公開。
8. スマホ幅で開いて表示を確かめ、URLを代表に知らせる。`books.json` をコミットして push。

## 注意
- 同じエリア・同じ年の号がすでにある（例：南九州 2026）ときは、勝手に上書きしない。表紙を見比べ、違う号なら代表に一言確かめる。
- wrangler の assets アップロードはプロキシで401になるので使わない（画像はKVへ）。
- KVの無料枠：書き込み1日1000回。1冊（16ページ）で約50回。

## 一本化（2026-12-21 代表了承）
- 以前からあった n8n「マイタウン 電子ブック週次自動更新」(UQg9nS6lJWg1S7MS) は止めた（消していない）。電子ブックの自動公開はこの仕組みだけにする。
- OneDriveのガイドのフォルダは `マイタウンガイド/<年>/<年><市町村名>マイタウンガイド/…最終/` にある。sharepoint_folder_search では「最終」フォルダが見つからないことがあるので、`file:///5B21D68D798ED136/マイタウンガイド/<年>` を read_resource で一覧する。
