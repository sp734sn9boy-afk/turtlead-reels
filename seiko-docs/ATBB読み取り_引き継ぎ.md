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

## クラウド側で今日（12/18）作ったもの・決まったこと（全部ここを読めば分かるように）
### 公開中の見本（すべて架空物件・noindex・どこからもリンクなし）
- **物件一覧** https://seiko-fudousan.jp/mihon-bukken.html （ファイル seiko-demo-20261211/mihon-bukken.html・css/mihon.css）
  - 建物ごと＋部屋の表（アットホーム風）。各部屋に「No.100-5856」と「詳細を見る」
  - 件数「N件（N棟）」、並べ替え（新着・安い・高い・広い）
  - 絞り込み（スマホは「条件で絞り込む」で開く・下に「該当物件N件／検索結果を見る」が常に出る）：
    エリア（町名をあ〜わのタブで選ぶ画面）／賃料（指で動かす2つのつまみ）＋費用の条件（管理費込み・駐車場込み・礼金なし・敷金なし・初期費用カード・家賃カード）／
    間取り（一人暮らし・二人暮らし・ファミリーで一括選択＋1R〜4LDK以上）／駅から徒歩／物件種目（アパート・マンション・一戸建て）／築年数（指定なし〜40年以内のつまみ）／
    こだわり条件（バス・トイレ、キッチン、セキュリティ、設備・機能、条件、共用施設・その他。代表がチェックした項目のみ）
  - 「リストで見る／地図で見る」：地図に家賃のピン（複数部屋は「〜」）、押すと写真と部屋→詳細へ。今は国土地理院の地図＋Leaflet。**本番はGoogleマップ**（SEIKO名義・カードで登録、APIキー待ち。seiko-fudousan.jpに制限・1日300回上限・予算アラート1,000円）
- **物件詳細** https://seiko-fudousan.jp/mihon-bukken-detail.html?no=100-5856
  - 上に物件資料（インフォシート）の画像（押すと大きく）、下に詳しい情報の表（物件番号・取引態様：仲介を含む）
  - 他社名は出さない。インフォシートの帯はSEIKO不動産（ロゴ・免許・住所・TEL 099-298-1345・取引態様：仲介）
  - ボタン：電話／メールで問い合わせ（contact.html?type=rent&no=番号 → 問い合わせ欄に「物件番号 〇〇 について問い合わせます。」が自動で入る）／来店予約
- **LINEの条件登録** https://seiko-fudousan.jp/kibou.html
  - LINEログインで名前が自動で入る。上に黄色い「いま登録中の条件」。条件は一覧と同じ項目＋入居時期・人数・ひとこと。個人情報の同意 → 「この条件で登録する」
  - 登録するとLINEの画面の見本：「条件を変更しました」＋条件一覧、「新しい条件で〇件見つかりました」＋物件カード、「前にお知らせした物件は二度送らない」、下にメニュー4つ（今の条件を見る／条件を変更する／物件番号で問い合わせ／電話する）
- **個人情報の取り扱い** https://seiko-fudousan.jp/privacy.html（本番ページ。全ページのフッター・フォームからリンク）
### LINEの仕組み（決定）
- 既存の「物件探しLINE」(@213juowk)を使う。代表を管理者に招待してもらう→Messaging APIをオン
- 友だち登録→あいさつ＋条件登録URL→登録→今ある物件と照合してLINEで送る→毎日新着と照合→合う人にだけ送る（送信済みは二度送らない）
- 条件変更は上書き（条件は1人1つ）。変更時は確認メッセージ＋新条件で照合
- お客さまの条件は仕組みのデータベースが元。毎日OneDriveのExcel「お客さまの条件一覧」に自動で書き出し（担当者・来店済み・メモは社員さんが書ける）。共有は社員さんのメールを1人ずつ指定
- 動かす場所はCloudflare（n8nは使わない）。LINE無料は月200通まで
### 物件の決まり
- 物件番号 100-＝賃貸／200-＝売買／300-＝土地。Excel管理表の見本 seiko-docs/SEIKO_掲載物件管理表_見本.xlsx（元付会社・電話・元付番号・転載区分は社内用の列）
- 転載不可は載せない。特定の元付会社は「載せない会社」シート、特定物件は状態「載せない」で外す（戻ってきても載せ直さない）
- 同じ物件：住所・階・部屋番号が同じなら1件（更新日が新しい情報を表示、Excelには全社を残す、1社が止めても他社が出していれば残す）。迷うものは社員さんに確認
### 見積もり
- 20261218-01：初期25万（税別）＋保守月1万（税別）、LP2本（借りたい方・買いたい方）サービス。OneDrive「turtle ad/SEIKO様_AI顧問_20261208」11番。流れ図は12番
### つなぎ方（予定）
- パソコン側は読み取り結果（出力\最新.json）を、クラウド側で作る受け取り口（seiko-fudousan.jp の専用アドレス・鍵つき）に毎朝送る → HPの本番の一覧・詳細・地図が自動で更新。Excelはパソコン側でOneDriveのフォルダーに直接書くのが簡単

---

## クラウド側の受け取り口ができました（12/18 夜・クラウドのリーダーより）

読み取りが終わったら、毎朝 `出力\最新.json` を下の住所へ送ってください。送るだけで、ホームページの一覧・詳細・地図が自動で新しくなります。

- 送り先：`POST https://seiko-fudousan.jp/api/atbb-import`
- 見出し：`content-type: application/json` と `x-import-key: （鍵）`
- 鍵：OneDrive の SEIKO フォルダの「14_受け取り口の鍵_他人に見せない.txt」。**パソコンの Windows 資格情報マネージャーに保存したら、OneDrive のこのファイルは消してください**（チャットやログに鍵を書かない）。
- 中身：今の `最新.json` の形のままでOK（`date`, `bukken[]`, `sabun`）。
- `bukken[]` の1件で使う項目：
  - 必須：`bukkenNo`（100-で始まる賃貸のみ。200-/300- は後で）、`price`、`name`、`address`、`tensai`
  - あれば使う：`shubetsu`、`motozuke`、`floor`、`room`、`kanri`、`shikikin`、`reikin`、`hoshokin`、`madori`、`menseki`、`koushinbi`、`photos[]`（img4.athome.jp の写真URL）、`kotsu[]`（「JR○○線 ○○駅 徒歩5分」の形）、`chiku`（築年月）、`kaisu`（○階建）、`kozo`、`setsubi`（設備の文章。こだわり条件の絞り込みに使います）、`nyukyo`、`chushajo`、`keiyaku`、`koshinryo`、`hoken`、`joken`、`comment`、`status`（「載せない」で除外）、`lat`/`lng`（なければ住所から自動で地図の位置を出します）
- 任意で `exclude: {companies:[会社名], numbers:[物件番号]}` を付けると「載せない会社・物件」を上書きできます（Excel の「載せない会社」シートの中身を入れてください）。
- クラウド側でも次は必ず外します：`tensai` が false／「不可」「要相談」「要確認」、載せない会社・番号、`status`「載せない」。元付会社の名前はページのどこにも出しません。
- 安全装置：前回10件以上あったのに半分未満になったら、取り違え防止で受け付けず（409）、前のデータのまま残ります。本当に減ったときは `"force": true` を付けて送り直してください。
- 返事：`{"ok":true,"rooms":件数,"buildings":棟数,"skip":{...}}`。`ok:false` のときは、オーナーにLINE通知などで知らせてください。
- 確認用：`GET https://seiko-fudousan.jp/api/atbb-status`（同じ鍵の見出し）で、受け取りの記録（最新60回）が見られます。
- ページ：一覧 https://seiko-fudousan.jp/bukken/ ／詳細 https://seiko-fudousan.jp/bukken/100-xxxx 。今は「公開準備中」の帯つき・検索に出ない設定です。公開はオーナーの OK のあとクラウド側で切り替えます。
- 送り方の例（PowerShell）：
  `Invoke-RestMethod -Method Post -Uri https://seiko-fudousan.jp/api/atbb-import -Headers @{'x-import-key'=$key} -ContentType 'application/json; charset=utf-8' -Body ([IO.File]::ReadAllBytes('出力\最新.json'))`
