# SEIKO不動産：ATBB読み取りの仕組み（パソコン側Claudeへの引き継ぎ）

2026-12-18 クラウドのセッションから引き継ぎ。代表はこの作業で手を動かさない前提。

## 決まっていること
- アットホームから「AIでATBBを読み取ってSEIKOのHPに載せる」OKをもらい済み（代表）。
- 代表のパソコンの **Edge** で、社長がATBB（at home 加盟店専用サイト）にログイン済み・パスワード保存済み。ログアウトしないこと。
- 読み取るのは **ATBBだけ**。レインズは規程（ID貸与禁止・プログラムでのアクセス）のため自動にしない。
- 載せるのは **転載可の物件だけ**。転載不可（実際はポータルのみ不可）も載せない。特定の元付会社は除外リストで外す（後日1社指定あり）。
- 同じ物件のまとめ：住所・階・部屋番号が同じなら1件。表示は更新日が新しい情報。迷うものは社員さんに確認。
- 毎朝 8:30 に自動実行（代表のパソコンの電源ON・スリープしない設定）。前日と比べて 新着／変更／終了 を判定。
- 物件番号：100-＝賃貸、200-＝売買、300-＝土地。Excel（OneDrive）の物件管理表に番号つきで反映。元付会社などは社内用の列。
- HPには他社名を出さない（SEIKO不動産・取引態様：仲介）。
- 毎朝、代表に「新着〇件・変更〇件・終了〇件」を報告。代表への質問は最小限。

## パソコン側でやること
1. Edgeのログイン済みの状態を使って、ATBBの画面を自分で見て調べる
   （トップ → 賃貸「TOPへ移動」／他社物件BOX／広告する、上メニュー「物件・会社検索」、一覧、詳細、転載区分の表示、写真・図面のダウンロード）。
2. 調べた結果（転載可の見分け方、取れる項目、写真の取り方）をこのファイルの下に書き足し、ブランチ claude/clever-fermat-aj7kpg に push。
3. 読み取りスクリプトと毎朝8:30のタスク（Windowsのタスクスケジューラ）を作る。読み取った結果は JSON で出す。
   受け取る側（Cloudflare の seiko-fudousan-site、物件ページ・Excel反映）はクラウド側で作る。

## 見本
- 一覧 https://seiko-fudousan.jp/mihon-bukken.html ／ 詳細 mihon-bukken-detail.html ／ 条件登録 kibou.html
- 管理表見本 seiko-docs/SEIKO_掲載物件管理表_見本.xlsx

## パソコン側の進み具合（2026-12-18 21:15）
- 作業フォルダ：代表のパソコン `C:\AI\seiko-atbb`（本体 `atbb読み取り.mjs`、説明 `はじめに読む.md`）
- 方法：ふだんのEdgeとは別の「作業用Edge」（`edge-profile`）を Playwright で動かす。ふだんのEdgeは開いたままでよい
- 分かったこと：ログイン済みのトップは `https://members.athome.jp/portal`。ログインが切れていると `https://atbb.athome.jp/`（ID・パスワードの画面）に戻される → これでログイン切れを判定
- できた：ログイン切れの判定、同じ部屋のまとめ（住所・階・部屋番号／更新日が新しい方）、物件番号（100-/200-/300-、台帳で固定）、前日との比べ合わせ（新着・変更・終了）、件数が半分以下なら止める安全装置、報告文「新着〇件・変更〇件・終了〇件」
- 出力（予定の形）：`出力\最新.json` = `{date, bukken:[{bukkenNo, atbbId, shubetsu, tensai, motozuke, name, address, floor, room, price, madori, menseki, koushinbi, photos, zumen}], sabun:{shinchaku, henkou:[{before,after}], shuryo}, mayou}`
- まだ：ATBBのログイン後の画面（一覧・詳細・転載区分・写真）を見ていない。ふだんのEdgeのログイン情報を作業用に写す操作が、パソコン側の安全確認で止まったため。代表の許可（1回）か、作業用Edgeで1回ログインしてもらえば続けられる
- 毎朝8:30のタスクは `毎朝のタスクを登録.ps1` を用意済み。読み取りが完成してから登録する

## 調べた結果（2026-12-18 22時ごろ・作業用Edgeでログインして確認）
- ログインは「窓を閉じると消える」Cookie（members / connect.sid）。窓を閉じたらログインし直しが要る → 毎朝の自動実行はスクリプトが自分でログインする必要あり（ID・パスワードの置き場所は代表に確認中）
- 賃貸は `https://atbb-r.athome.jp/`（Vueの画面）。中身は JSON の API から来ている：
  - 他社物件BOX：`POST https://api.atbb-r.athome.jp/api/bukken-list/sakimono-heya-list`（50件ずつ・`PaginationMetaData.TotalItems`）。12/18時点 44件（貸マンション32・貸アパート12）
  - 1件は `{Tateya:{Name, Address, Kotsu[], TatemonoKozo, ChikuNengetsu, ShukkoSeigenXxx…}, Heya:{HeyaId, HeyaNo, HeyaShubetsu, Chinryo, KyoekihiKanrihiZappi, Shikikin, Reikin, Madori, SenyuMenseki, Shozaikai, NyukyoKanobi, ChukaiMotozukeName/Tel, TorihikiTaiyoName, HeyaImagePath, SonotaImagePath[], TotalImageCount, BoshuComment[], UpdatedAt, RyutsuDate…}}`
  - 転載の制限は建物ごとの `ShukkoSeigenHpService`（自社HP）・`ShukkoSeigenOtherPortal` などの true/false。44件とも制限なし（false）
  - 写真は img4.athome.jp の画像URLで取れる
- 物件検索（`/bukken-search/heya-list`）には「転載可物件のみ」の絞り込みがある（ATBB全体から探す画面）
- 売買（200-/300-）の画面はまだ見ていない
- 未決定：HPに載せる範囲を「他社物件BOX（SEIKOが取り込んだもの）」にするか「物件検索で出る転載可を全部」にするか（代表に確認中）
