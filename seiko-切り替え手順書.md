# SEIKO不動産 新ホームページ 切り替え手順書（seiko-fudousan.jp）

作成：2026-12-15 合同会社turtle ad（仕組み担当）
対象：株式会社SEIKO（SEIKO不動産）の新ホームページを seiko-fudousan.jp で公開し、メールを info@seiko-fudousan.jp（さくらのメールボックス）に切り替える。

> パスワード・認証コード（AuthCode）はこのファイルに書かない。

---

## 0. 今の状態（2026-12-15）

| 項目 | 状態 |
|---|---|
| ドメイン | さくらへ転入（移転）を申込済み。今の管理会社の承認待ち（数日〜1週間）。今のDNSは KAGOYA（ns0/ns1.kagoya.net）。期限 2027-02-28 |
| メール | さくらのメールボックスに info@seiko-fudousan.jp 作成済み（初期ドメイン seikofudousan.sakura.ne.jp／ホスト www3383.sakura.ne.jp）。まだ届くのは KAGOYA |
| サイトのファイル | `seiko-demo-20261211/`（本番用に直し済み：noindex外し・canonical/OGP/sitemap/robots を https://seiko-fudousan.jp/ に・見本表示を削除・フォームを n8n に接続・OGP画像追加・GA4はWorkerが自動で入れる） |
| 置き場所 | Cloudflare Worker `seiko-fudousan-site`（＋写真用 `seiko-fudousan-img1〜3`）を配置済み。確認用URL：https://seiko-fudousan-site.hp-rise.workers.dev/ （検索には出ない設定）。**seiko-fudousan.jp にはまだ向けていない** |
| お知らせ・ブログ | 旧ブログ48件（写真・PDFも）を新サイトに移し済み：一覧 `/news/`・記事 `/news/番号/`。社長はスマホの専用画面 `/kanri/` から投稿・直す・消す（下の 6）。旧URLは301で転送 |
| フォーム | n8n「SEIKO HP問い合わせ・来店予約受付」（未公開・テストモード）。表「SEIKO HP問い合わせ」。今あるturtle ad用の「HP問い合わせフォーム受付」は触っていない |
| Cloudflareのゾーン | seiko-fudousan.jp はまだ無い。今のトークンには「ゾーン追加」「DNS編集」の権限がない（読み取りのみ）→ 下の 1-A を代表が行う |

Worker の作り直し方：`seiko-site-worker/` で `node build.mjs` → `dist/img1〜3` と `dist/site` で `CLOUDFLARE_API_TOKEN=proxy-injected npx wrangler@3 deploy`（写真のWorkerを先に）。お知らせの記事・写真は KV に入っているので、作り直しても消えない。

---

## 1. 今のうちにやること（移管の完了を待たずにできる・今の公開サイトとメールには影響なし）

### 1-A. Cloudflare に seiko-fudousan.jp を追加する（代表・約5分）
ゾーンを追加しても、ネームサーバーを変えるまでは何も切り替わりません（今のサイト・メールはそのまま）。

1. https://dash.cloudflare.com/ を開く（Googleでログイン）
2. 左上「アカウントホーム」→ 右上の「＋ 追加」→「既存のドメインを接続」（「ドメインを追加」と表示される場合もあり）
3. ドメインに `seiko-fudousan.jp` と入れる →「DNSレコードを自動でスキャン」を選んで「続行」
4. プランは一番下の **Free（$0）** を選ぶ →「続行」（有料プランは選ばない）
5. DNSレコードの確認画面が出たら、何も変えずに「アクティベーションに進む」→ ネームサーバー2つ（○○.ns.cloudflare.com）が表示される。**ここで止めてよい**（さくら側の変更は切り替え当日）
6. 表示された2つのネームサーバー名を控える（リーダーに伝えるだけでよい）
7. 注意：「保留中」のまま長く（目安4週間）たつと Cloudflare がゾーンを自動で消すことがある。消えたら同じ手順でもう一度追加すればよい

### 1-B. Cloudflare のトークンに seiko-fudousan.jp を足す（代表・約3分）
これをすると、DNSの入力とサイトの割り当てをクラウドのClaudeが代わりにできます（代表の手作業が減ります）。

1. https://dash.cloudflare.com/profile/api-tokens を開く
2. 「クラウド公開用」の右の「…」→「編集」
3. 「権限」に次の3行があるか見て、無ければ「＋ さらに追加」で足す
   - ゾーン ／ DNS ／ 編集
   - ゾーン ／ Workers ルート ／ 編集
   - ゾーン ／ ゾーン ／ 読み取り
4. 「ゾーン リソース」で、含める → 特定のゾーン → `seiko-fudousan.jp` を足す（今の turtle-ad.com などは消さない）
5. 「概要に進む」→「トークンを更新」（トークンの文字列は変わらないので、どこにも貼らなくてよい）

### 1-C. GA4 とサーチコンソールの準備（代表・約10分／Googleアカウントでのログインが要るため）
- GA4：https://analytics.google.com/ →「管理」→「＋作成」→「プロパティ」→ 名前「SEIKO不動産」・タイムゾーン日本・通貨円 → データストリーム「ウェブ」→ URL `https://seiko-fudousan.jp` → 出てきた **測定ID（G-から始まる）** をリーダーに伝える
  - 入れる場所は `seiko-site-worker/wrangler.site.toml` の `GA_ID = ""`。入れると全ページに自動でタグが入り、フォーム送信（generate_lead）・電話タップ（click_tel）・Instagram（click_instagram）も数える
  - どのGoogleアカウント名義で作るか（SEIKO名義にして当社を管理者に招待してもらうか、当社で作るか）は代表の判断
- サーチコンソールは、ゾーンが Cloudflare で動き始めてから（3-E）

---

## 2. 切り替えの当日の前に確かめること（チェックリスト）

- [ ] さくらの転入が完了した（さくらから完了メール／会員メニューのドメイン一覧に seiko-fudousan.jp が出る）
- [ ] 1-A・1-B が終わっている
- [x] 旧ブログ（/news/ の記事 48件）→ 新サイトに移し済み（12/15 代表決定A）。**切り替えの直前に、旧ブログに新しい記事が増えていないか確かめる**（増えていたら 6-D で足す）
- [ ] 社長に「お知らせ用リンク」と出し方（6-B）を渡してある（代表）。旧WordPressには切り替え後は書けなくなることも伝える
- [ ] SEIKOさんのメールソフトの設定を、当日さくらに変えられる段取り（だれが・いつ）。今は KAGOYA で POP受信の 1アカウント
- [ ] ネットウェーブさんに「切り替え確認が終わるまで KAGOYA（サイト・メール・DNS）を止めない」ことを伝えてある（12/15 代表が依頼済み）
- [ ] 切り替えは、水曜（定休日）か営業時間外が安全

---

## 3. 切り替え当日の手順

### 3-A. Cloudflare の DNS を整える（Claude：トークンに権限があれば自動／無ければ代表・約10分）
ゾーンを追加したときに、今の KAGOYA の設定が自動で読み込まれています。次の状態にします。

**入れるレコード（最終形）**

| 種類 | 名前 | 内容 | 優先度 | プロキシ |
|---|---|---|---|---|
| MX | `@`（seiko-fudousan.jp） | `seikofudousan.sakura.ne.jp` | 10 | ー（DNSのみ） |
| TXT | `@` | `v=spf1 a:www3383.sakura.ne.jp ~all` | ー | ー |
| TXT | `_dmarc` | `v=DMARC1; p=none` | ー | ー |
| TXT | `@` | `google-site-verification=…`（3-E で追加） | ー | ー |
| （自動） | `@` と `www` | Worker のカスタムドメインが自動で作る（3-B） | ー | オレンジ雲 |

**消す・直すレコード**
- KAGOYA のメール用の MX（例：`mail.seiko-fudousan.jp` などに向いているもの）→ 上の MX 1つにする
- KAGOYA の SPF（`include:` に kagoya が入っている TXT）→ 上の SPF 1つにする（SPFは1つだけ。2つあると失敗する）
- `@` と `www` の A／AAAA／CNAME（今の KAGOYA のサイト）→ **最初は残す**（ネームサーバーを変えた直後も今のサイトが表示され続ける）。3-C でWorkerに切り替えるときに消す。消す前に、`@` の A レコードのIPアドレスを控えておく（戻すときに使う）
- それ以外（`mail`・`ftp`・`autodiscover` など）→ SEIKOさんがメールソフトで `mail.seiko-fudousan.jp` を使っていないか確かめてから消す（使っているなら、メールソフト側をさくらに変えたあとで消す）

あとで（任意）：さくらのコントロールパネルで DKIM を作ると、`○○._domainkey` の TXT を足せる（迷惑メール扱いされにくくなる）。

Cloudflare 側の設定：SSL/TLS →「エッジ証明書」→「常に HTTPS を使用」をオン。

### 3-B. さくらでネームサーバーを Cloudflare に変える（代表・約5分）※ここで切り替わる
1. https://secure.sakura.ad.jp/menu/ （さくらの会員メニュー）にログイン
2. 「契約情報」→「契約中のドメイン一覧」（または https://secure.sakura.ad.jp/domain/ の「ドメインメニュー」）
3. seiko-fudousan.jp の行の「ネームサーバ」または「WHOIS／ネームサーバ設定」を押す
4. 「他社のネームサーバを使う」（「ネームサーバ1・2を直接入力」）を選ぶ
5. 1-A で控えた Cloudflare の2つ（○○.ns.cloudflare.com）を、ネームサーバ1・2に入れる（3つ目以降は空）→「送信」／「変更」
6. 反映まで数分〜最大24時間（.jp は早いことが多い）。Cloudflare のゾーン画面が「アクティブ」になれば完了（メールが届く）

※ 画面の名前は、さくらの会員メニューの作りで少し違うことがあります（未確認）。見つからないときは、会員メニュー上の検索で「ネームサーバ」。

### 3-C. ホームページを seiko-fudousan.jp に向ける（Claude・約10分）
Cloudflare のゾーンが「アクティブ」になってから行う。
1. `@` と `www` の古い A／AAAA／CNAME を消す（IPは控えてある）
2. `seiko-site-worker/wrangler.site.toml` の `routes` の `#` を外す（`seiko-fudousan.jp` と `www.seiko-fudousan.jp` をカスタムドメインにする）。GA4の測定IDがあれば `GA_ID` に入れる
3. `node build.mjs` → `dist/site` で deploy（写真のWorkerは変更がなければそのまま）
4. 確認：https://seiko-fudousan.jp/ が開く・全9ページ・写真・スマホ表示・`www` 付きが本番に転送される・`/company/` など旧URLが新ページに転送される・旧ブログの記事URL（例：Googleで出てくる /news/〇〇/）が新しい記事に転送される・/news/ の一覧と記事・ソースに noindex が無い・GA4のリアルタイムに自分が出る

### 3-D. フォームを本番にする（Claude・約5分）
1. n8n「SEIKO HP問い合わせ・来店予約受付」https://turtlead.app.n8n.cloud/workflow/UahmKbABlUU7SOVJ を開く
2. ノード「入力チェックとメール作成」の `const TEST_MODE = true;` を `false` にする（送り先が info@seiko-fudousan.jp になる）
3. ワークフローを「公開（有効化）」する
4. https://seiko-fudousan.jp/contact.html と /yoyaku.html から「テスト（turtle ad）」で1件ずつ送る → info@seiko-fudousan.jp（さくら）に届くか、さくらのウェブメールで確かめる → 表「SEIKO HP問い合わせ」に入っているか確かめる
5. 確かめたテストの行は、表の status を「テスト」にしておく

メールの差出人は「SEIKO不動産 ホームページ」（中身は当社のGmailから送信）。返信ボタンでお客さまに返信できる。

### 3-E. サーチコンソール・Bing（Claude と代表・約10分）
1. https://search.google.com/search-console →「プロパティを追加」→ 左の「ドメイン」に `seiko-fudousan.jp` → 出てきた TXT（google-site-verification=…）を Cloudflare の DNS に足す（3-A の表）→「確認」
2. 「サイトマップ」に `https://seiko-fudousan.jp/sitemap.xml` を送信
3. https://www.bing.com/webmasters →「Google Search Console からインポート」（レポートを見るため。ログインが要るので後日でよい）
4. **12/16 済**：IndexNow で Bing（と Yandex など）に全58ページを通知済み（ログイン不要）。キーのファイルは `seiko-demo-20261211/a1d5dee5865f4fc86039d10f252aac24.txt`（消さない）。ページを増やしたら同じキーで https://api.indexnow.org/indexnow に URL を POST すればよい

### 3-F. メールの受け取りを確かめる（代表・SEIKOさん・約15分）
1. 自分のメールから info@seiko-fudousan.jp に送る → さくらのウェブメールに届く
2. info@ から外（Gmailなど）に送る → 迷惑メールに入らない
3. SEIKOさんのメールソフトを、受信 POP `seikofudousan.sakura.ne.jp`（995・SSL）、送信 SMTP 同（587）、ユーザー名 `info@seiko-fudousan.jp` に変える。**サーバーにメールを残す日数は14日**（12/14 決定）
4. 切り替え前後の数時間は KAGOYA にも届くことがあるので、翌日まで KAGOYA 側も1回受信してもらう

### 3-G. 後片付け（切り替えから数日後）
- さくらの会員メニューで、ドメインの登録者を「株式会社SEIKO」に変える（転入は今の登録者名のまま申し込んだため）
- ネットウェーブさんに「切り替え完了。KAGOYA を止めてよい」と連絡（代表）※旧ブログの記事・写真は新サイトに移し済み（`seiko-site-worker/news-import/` にも控えあり）
- サーチコンソールで「インデックス登録」が進んでいるか、1週間後に確認

---

## 4. うまくいかないときに戻す方法

- サイトがおかしい：Cloudflare の DNS で `@`・`www` を控えておいた KAGOYA のIPに戻す（KAGOYA が動いている間だけ使える）
- メールが届かない：Cloudflare の MX を一時的に KAGOYA の元の値に戻す（同上）
- 全部戻す：さくらでネームサーバーを `ns0.kagoya.net`・`ns1.kagoya.net` に戻す

---

## 5. 残っている決めごと（切り替え前に必要）

1. ~~旧ブログの扱い~~ → 12/15 代表決定（A）：全部移す＋社長がスマホで出せる仕組み。済み（下の 6）
2. GA4 を誰の名義のGoogleアカウントで作るか
3. 旧サイトの無料査定ページ（/satei/）はWordPressのフォームだった → 新サイトでは「お問い合わせ（売却・買取りの相談）」に変えた（査定専用フォームが要るなら追加）

---

## 6. お知らせ・ブログの仕組み（2026-12-15 作成）

### 6-A. しくみ（費用0円：Cloudflare 無料プランだけ）
- 記事と写真は Cloudflare の KV（無料の置き場所）`seiko-fudousan-news` に入れている。サイトの Worker が毎回そこから組み立てるので、**出した記事は数分以内に一覧・記事ページ・sitemap.xml に出る**（作り直しや手作業は要らない）
- 社長の投稿画面：`/kanri/`（検索に出さない）。**社長専用リンク**（`/kanri/#k=…`）で開いたときだけ使える。鍵は Worker の「秘密」`ADMIN_KEY` に入れてあり、**このファイル・メモ・リポジトリには書いていない**（リンクは代表にだけ渡した）
- 写真はスマホの中で長い辺1600pxに縮めてから送る（位置情報などは消える）。1記事10枚まで
- 消した記事は「消したお知らせ」に残り、**元に戻せる**
- 旧WordPressのURL → 新しいURLへ 301：`/news/日本語の題名/`→`/news/番号/`、`/?p=番号`、`/news/page/2/`、`/blog_tag/…`・`/blog_author/…`→`/news/`、旧写真 `/seiko/wp-content/uploads/…`→新しい写真、`/seiko-property/…`→土地・買うのページ
- 取り込み元の控え：`seiko-site-worker/news-import/`（記事 posts.json・写真とPDF img/・転送表 redirects.json）。KV に入れ直す道具 `upload-news.py`（最初の1回だけ使う）
- Instagram などにつなぐとき：`/news/feed.json`（新しい20件・題名・本文・写真のURL）を n8n で読めばよい（今回は作っていない）
- 無料の範囲：KV の書き込みは1日1,000回まで（1記事で数回。ふつうの使い方なら余裕）

### 6-B. 社長に渡す「お知らせの出し方」
1. turtle ad から届いた「お知らせ用リンク」を押す（社長専用です。人に送らないでください。毎回このリンクから開けばOK）
2. 「＋ お知らせを書く」を押して、題名と本文を入れ、「写真を選ぶ」で写真を選ぶ（10枚まで。1枚目が一番上に出ます）
3. 「この内容で出す」を押す。数分でホームページに出ます
- 直す・消すとき：同じ画面の一覧で「直す」「消す」を押す。消してしまっても「消したお知らせ」から元に戻せます

### 6-C. リンクが人に知られたとき・スマホを替えたとき（Claude・約3分）
- 新しい鍵を作って Worker の秘密 `ADMIN_KEY` を入れ替える（Cloudflare API：`PUT /accounts/<アカウントID>/workers/scripts/seiko-fudousan-site/secrets`）。古いリンクはすぐ使えなくなる。新しいリンク `https://seiko-fudousan.jp/kanri/#k=<新しい鍵>` を代表に渡す（鍵はどこにも書かない）
- 代表が自分でやる場合：https://dash.cloudflare.com/ →「Workers & Pages」→ `seiko-fudousan-site` →「設定」→「変数とシークレット」→ `ADMIN_KEY` の「編集」→ 長い文字（英数字24文字以上）を入れて保存

### 6-D. 切り替えまでに旧ブログに記事が増えたら
- `seiko-site-worker/news-import/` の作り方（旧サイトの `/wp-json/wp/v2/news` から読む）で足すか、社長に新しい画面で同じ内容を出してもらう。切り替えの前日に1回確かめる
