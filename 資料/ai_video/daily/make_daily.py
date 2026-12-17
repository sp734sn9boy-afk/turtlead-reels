# -*- coding: utf-8 -*-
"""AI動画編集部・毎日のショート動画を、台本.json 1つから作る（HyperFrames版の型）。

使い方（リポジトリの一番上で）:
  python3 資料/ai_video/daily/make_daily.py 資料/ai_video/daily/2026-11-21/台本.json
  オプション:
    --no-render   声づくり・場面組み立て・チェックまで（書き出ししない）
    --draft       書き出しを下書き画質で（速い・確認用）
    --force       チェックでエラーが出ても書き出す
    --only=youtube（または insta_tiktok / x。カンマ区切り可）  その場所の版だけ作る
                  ※2026-12-04 オーナー決定で TikTok・X への投稿はやめた。何も付けないと YouTube版と Instagram版の2本だけ作る
                    （X版と キャプション_tiktok.txt・投稿_x.txt は --only=x などで x を名指ししたときだけ作る）
    --full-each   場所ごとの版を、つながず1本ずつ最初から書き出す（遅い。つなぎ目に問題が出たとき用）

流れ: ①声づくり（VOICEVOX:猫使ビィ）→ ②HyperFramesの場面組み立て（場所ごとの版）→ ③チェック（hyperframes check・字幕のはみ出し・秒数）
      → ④書き出し（本編は1回だけ書き出し、最後の問い合わせ案内〜しめだけ場所ごとに書き出して ffmpeg でつなぐ）
      → ⑤確認（長さの照合・確認コマの画像・コンタクトシート）
出力（台本.json と同じフォルダ）:
  turtle_ai_<日付>_youtube.mp4 / _insta_tiktok.mp4（x を名指ししたときだけ _x.mp4）
  概要欄_youtube.txt（＝概要欄.txt）/ キャプション_instagram.txt / 送るもの一覧.txt（x を名指ししたときだけ キャプション_tiktok.txt / 投稿_x.txt）
  確認コマ/ / 秒数表.md / チェック結果.txt / project/・project_<場所>/（HyperFramesの中身） / voice/（声のキャッシュ） / cache/（つなぐ前の部品）
前提: VOICEVOX ENGINE が 127.0.0.1:50021 で動いていること（手順は 毎日の手順.md）。
公開・投稿はしない（作るだけ）。
"""
import hashlib, json, math, os, re, shutil, subprocess, sys, time, urllib.parse, urllib.request, wave, datetime
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
AV = os.path.abspath(os.path.join(HERE, ".."))
TEMPLATE = os.path.join(HERE, "template")
FONT_DIR = os.path.join(AV, "fonts")
VV = os.environ.get("VOICEVOX_URL", "http://127.0.0.1:50021")
HF_CLI = os.environ.get("HF_CLI", os.path.expanduser("~/.claude/skills/hyperframes/scripts/plugin-cli.mjs"))
TELEMETRY_OFF = {"HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1", "DISABLE_TELEMETRY": "1"}
os.environ.update(TELEMETRY_OFF)

W, H, FPS, SR = 1080, 1920, 30, 48000
LINE_ID = "@486zunqz"
SITE = "turtle-ad.com"
DISCLOSURE = "この動画は、タートルアドのAIチームが<br/>情報収集から台本・音声・映像まで作っています"
# 標準の声（2026-11-20 オーナー決定：猫使ビィ。マスコット声の聞き比べ3番の調整値）。台本の "voice" で変えられる
DEFAULT_VOICE = {"name": "猫使ビィ", "style": "ノーマル", "intonation": 1.35, "pitch": 0.0}
DEFAULT_SPEED = 1.15   # 猫使ビィは聞き取りやすさ優先で 1.15（1.1〜1.2）
CREDIT = "VOICEVOX:猫使ビィ"   # main() で声の名前から自動で決め直す
WEEK = "月火水木金土日"
# 概要欄の「お問い合わせ・ご相談」ブロック（2026-11-21 オーナー指示。タイトルのすぐ下に自動で入る。動画の「概要欄のリンクから」と対応）
CONTACT_BLOCK = """▼ お問い合わせ・ご相談はこちら
LINE公式：https://line.me/R/ti/p/@486zunqz
お問い合わせフォーム：https://www.turtle-ad.com/contact/
ホームページ：https://www.turtle-ad.com/
キャラクターAI動画・リール動画：https://www.turtle-ad.com/reel/
AI活用サポート・AI顧問：https://www.turtle-ad.com/ai/
ホームページ制作：https://www.turtle-ad.com/hp/
電話：099-210-3511（受付 9:00〜18:00、土日祝休み）"""

TYPES = {
    # min/max は本編（宣伝カードの前まで）の秒数。最後の部分（宣伝・問い合わせ・しめ 約12〜14秒）は別
    "weekday":  {"program": "今日のAIニュース",          "icon": "AI", "min": 15, "max": 25},   # 2026-12-18 オーナー「伸びない対策」：掛け合い（約25秒・約10倍見られる）に合わせて短く（前は30〜45）
    "saturday": {"program": "AIで仕事が楽になった実例",  "icon": "例", "min": 30, "max": 45},
    "sunday":   {"program": "今週のまとめ",              "icon": "週", "min": 30, "max": 90},
    "greeting": {"program": "チャンネル開設のごあいさつ", "icon": "初", "min": 30, "max": 45},  # 全体の長さ
    "staff":    {"program": "AI社員紹介",                "icon": "社", "min": 30, "max": 50},  # 土曜（2026-11-21 オーナー決定）
}
# AI社員（仲間）の絵と声（2026-11-21 オーナー決定「キャラクターごとに声を変える」）。割り当ての理由・規約は 資料/ai_video/AI社員の声.md
# 声はどれも VOICEVOX エンジンの規約（/speaker_info の policy）で「クレジットを書けば商用・非商用で利用可」、法人の条件なし、と確かめたもの
STAFF = {
    "design":     {"name": "デザイン主任",   "read": "デザインしゅにん", "img": "資料/ai_office/characters/single/design.png", "color": "#ff8fd0",
                   "voice": {"name": "冥鳴ひまり", "style": "ノーマル", "intonation": 1.25, "pitch": 0.0}, "speed": 1.12, "name_speed": 0.98,
                   "job": "画像やキャラクターを作っています。", "job_read": "画像や、キャラクターを作っています。"},
    "sales":      {"name": "営業担当",       "read": "えいぎょうたんとう", "img": "資料/ai_office/characters/single/sales.png", "color": "#ff5a6e",
                   "voice": {"name": "玄野武宏", "style": "ノーマル", "intonation": 1.25, "pitch": 0.0}, "speed": 1.15, "name_speed": 1.0,
                   "job": "お仕事さがしと、見積もりの下書きをしています。", "job_read": "おしごとさがしと、みつもりの下書きをしています。"},
    "listing":    {"name": "出品・発信担当", "read": "しゅっぴん、はっしんたんとう", "img": "資料/ai_office/characters/single/listing.png", "color": "#5ee38f",
                   "voice": {"name": "四国めたん", "style": "ノーマル", "intonation": 1.3, "pitch": 0.0}, "speed": 1.15, "name_speed": 1.0,
                   "job": "出品の文章と、SNSの投稿づくりをしています。", "job_read": "しゅっぴんの文章と、エスエヌエスの投稿づくりをしています。"},
    "automation": {"name": "仕組み担当",     "read": "しくみたんとう", "img": "資料/ai_office/characters/single/automation.png", "color": "#ff9a3c",
                   "voice": {"name": "白上虎太郎", "style": "ふつう", "intonation": 1.3, "pitch": 0.0}, "speed": 1.15, "name_speed": 1.0,
                   "job": "自動投稿や、動画づくりの仕組みを作っています。", "job_read": "じどう投稿や、動画づくりのしくみを作っています。"},
    "research":   {"name": "調べもの担当",   "read": "しらべものたんとう", "img": "資料/ai_office/characters/single/research.png", "color": "#b9a3ff",
                   "voice": {"name": "雀松朱司", "style": "ノーマル", "intonation": 1.2, "pitch": 0.0}, "speed": 1.12, "name_speed": 0.98,
                   "job": "ニュース集めと、事実の確かめをしています。", "job_read": "ニュース集めと、じじつの確かめをしています。"},
}
LEADER = ("leader", "turtle", "タートル", None)

def staff_faces(src, out_dir, prefix):
    """AI社員の絵（512px・7pxドット）から、口（0=とじ 1=小さく 2=大きく）×まばたき（0/1）の6枚を作る。全員同じ顔の形。"""
    base = np.array(Image.open(src).convert("RGBA"))
    SCR, CY, PK = (8, 16, 36, 255), (60, 214, 240, 255), (255, 120, 160, 255)
    def is_face(px): return (px[..., 2] > 200) & (px[..., 1] > 180) & (px[..., 0] < 120) | ((px[..., 0] > 240) & (px[..., 1] > 240) & (px[..., 2] > 240))
    def clear(a, x0, x1, y0, y1):
        reg = a[y0:y1 + 1, x0:x1 + 1]; reg[is_face(reg)] = SCR
    out = []
    for m in (0, 1, 2):
        for b in (0, 1):
            a = base.copy()
            if m:
                clear(a, 256, 297, 180, 212)
                if m == 1:
                    a[186:200, 270:284] = CY
                else:
                    a[186:207, 263:291] = CY
                    for (x0, y0) in ((263, 186), (284, 186), (263, 200), (284, 200)): a[y0:y0 + 7, x0:x0 + 7] = SCR
                    a[200:207, 270:284] = PK
            if b:
                for x0, x1 in ((228, 248), (291, 311)):
                    clear(a, x0, x1, 144, 178); a[165:172, x0:x1 + 1] = CY
            p = os.path.join(out_dir, f"{prefix}_m{m}_b{b}.png"); Image.fromarray(a).save(p); out.append(p)
    return out

# 2026-12-09 オーナー要望：つかみ（表紙）のタートルは、顔だけを右下にドーンと大きく、言葉に合わせて大げさな表情（びっくり・ガーン・笑い・怒り・泣き・ハート）
# タートルの顔はドット（7px）の画面なので、画面の中に表情を描き直して、頭だけを切り出す
REACTIONS = ("surprise", "shock", "laugh", "angry", "cry", "love")
def reaction_head(src, face, out):
    a = np.array(Image.open(src).convert("RGBA"))
    SCR, CY, WH, PK = (8, 16, 36, 255), (60, 214, 240, 255), (255, 255, 255, 255), (255, 120, 160, 255)
    RED, BL, TEAR = (255, 70, 70, 255), (90, 130, 255, 255), (130, 220, 255, 255)
    X0, Y0, COLS, ROWS = 186, 123, 22, 15          # 画面の中（ドット 22×15）
    for j in range(ROWS):                            # 画面の中を、ふちを残して消す
        for i in range(1, COLS - 1):
            y, x = Y0 + 7 * j, X0 + 7 * i
            px = a[y + 3, x + 3]
            if px[3] > 0 and not (px[2] > 120 and px[0] < 60 and px[1] < 90 and (i in (0, COLS - 1))): a[y:y + 7, x:x + 7] = SCR
    def dot(r, c, col):
        if 0 <= r < ROWS and 1 <= c < COLS - 1: a[Y0 + 7 * r:Y0 + 7 * r + 7, X0 + 7 * c:X0 + 7 * c + 7] = col
    def ring(r0, c0, h, w, col):
        for r in range(h):
            for c in range(w):
                edge = r in (0, h - 1) or c in (0, w - 1)
                corner = (r in (0, h - 1)) and (c in (0, w - 1))
                if edge and not corner: dot(r0 + r, c0 + c, col)
    def fill(r0, c0, h, w, col):
        for r in range(h):
            for c in range(w): dot(r0 + r, c0 + c, col)
    if face == "surprise":       # 目がまんまる・口が「お」
        for c0 in (2, 13):
            ring(1, c0, 7, 7, CY); fill(3, c0 + 2, 3, 3, WH); dot(3, c0 + 2, SCR)
        ring(9, 9, 4, 4, CY); dot(9, 2, PK); dot(9, 3, PK); dot(9, 18, PK); dot(9, 19, PK)
    elif face == "shock":        # ガーン：白目・青い縦線・波の口
        for c in range(2, 20, 2):
            for r in range(0, 3 + (c % 4 == 0)): dot(r, c, BL)
        for c0 in (4, 14):
            ring(4, c0, 5, 5, WH); dot(6, c0 + 2, CY)
        for k, c in enumerate(range(6, 16)): dot(11 if k % 2 else 12, c, CY)
    elif face == "laugh":        # 笑い：^ ^ の目・大きく開けた口
        for cc in (5, 16):
            dot(4, cc, CY); dot(5, cc - 1, CY); dot(5, cc + 1, CY); dot(6, cc - 2, CY); dot(6, cc + 2, CY)
        fill(9, 7, 1, 8, CY); fill(10, 7, 2, 1, CY); fill(10, 14, 2, 1, CY); fill(10, 8, 2, 6, SCR); fill(11, 9, 1, 4, PK); fill(12, 8, 1, 6, CY)
        dot(8, 2, PK); dot(8, 3, PK); dot(8, 18, PK); dot(8, 19, PK)
    elif face == "angry":        # 怒り：赤いまゆ・細い目・への字口
        for k in range(4): dot(1 + k, 3 + k, RED); dot(1 + k, 18 - k, RED)
        fill(6, 4, 2, 3, CY); fill(6, 15, 2, 3, CY)
        fill(11, 8, 1, 6, CY); dot(12, 7, CY); dot(12, 14, CY)
        for (r, c) in ((0, 16), (0, 18), (1, 17), (2, 16), (2, 18)): dot(r, c, RED)
    elif face == "cry":          # 泣き：> < の目・涙・波の口
        for k, (r, c) in enumerate(((3, 3), (4, 4), (5, 5), (6, 4), (7, 3))): dot(r, c + 1, CY)
        for k, (r, c) in enumerate(((3, 18), (4, 17), (5, 16), (6, 17), (7, 18))): dot(r, c - 1, CY)
        for r in range(8, 15): dot(r, 4, TEAR); dot(r, 5, TEAR); dot(r, 16, TEAR); dot(r, 17, TEAR)
        for k, c in enumerate(range(8, 14)): dot(11 if k % 2 else 12, c, CY)
    elif face == "love":         # ハート：ハートの目
        for c0 in (3, 13):
            for (r, c) in ((2, 1), (2, 3), (3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (4, 0), (4, 1), (4, 2), (4, 3), (4, 4), (5, 1), (5, 2), (5, 3), (6, 2)):
                dot(r, c0 + c, RED)
            dot(3, c0 + 1, WH)
        fill(10, 9, 1, 4, CY); dot(9, 8, CY); dot(9, 13, CY)
    Image.fromarray(a).crop((80, 22, 446, 236)).save(out)
    return out
ROOT = os.path.abspath(os.path.join(AV, "..", ".."))  # リポジトリの一番上
TIP_LABEL = "中小企業ならこう使える"

# 宣伝カードのあとの問い合わせ案内（2026-11-21 オーナー指示。台本の "inquiry_say" で変えられる）。少しゆっくり読む
INQUIRY_SAY = [{"sub": "くわしくは、LINEで", "read": "くわしくは、ラインで"},
               {"sub": "お問い合わせください。"},
               {"sub": "概要欄のリンクからどうぞ！", "read": "がいようらんのリンクからどうぞ！"}]
INQUIRY_SPEED_MUL = 0.9
# 場所ごとの版（2026-11-21 オーナー承認：YouTube・Instagramリール/TikTok・X に出す）。本編は同じで、問い合わせ案内の最後の一言と矢印だけ変える
LINKS_URL = "https://www.turtle-ad.com/links/"   # プロフィール・Xの投稿に入れる共通のリンク（リンク集ページ・作成中）
VARIANTS = {
    "youtube":      {"label": "YouTube", "where": "概要欄のリンクから", "dir": "down",
                     "say_last": {"sub": "概要欄のリンクからどうぞ！", "read": "がいようらんのリンクからどうぞ！"}},
    "insta_tiktok": {"label": "Instagramリール", "where": "プロフィールのリンクから", "dir": "up",
                     "say_last": {"sub": "プロフィールのリンクからどうぞ！", "read": "プロフィールのリンクからどうぞ！"}},
    "x":            {"label": "X", "where": "投稿のリンクから", "dir": "up",   # Xは投稿の文（リンク）が動画の上に出るので上向き
                     "say_last": {"sub": "投稿のリンクからどうぞ！", "read": "とうこうのリンクからどうぞ！"}},
}
def inquiry_for(sc, v):
    """問い合わせ案内のセリフ。台本の "inquiry_say_<場所>" があればそれ、YouTubeは "inquiry_say" も使える。"""
    if sc.get(f"inquiry_say_{v}"): return sc[f"inquiry_say_{v}"]
    if v == "youtube" and sc.get("inquiry_say"): return sc["inquiry_say"]
    return INQUIRY_SAY[:2] + [VARIANTS[v]["say_last"]]
# しめのあいさつ（2026-11-21 オーナー指示）：型ごとの言葉。台本の "bye_say" / "bye_text" で変えられる。少しゆっくり・手をふって終わる
BYE = {
    "weekday":  ([{"sub": "また明日ね！", "read": "またあしたね！"}], "また明日ね！"),
    "saturday": ([{"sub": "また明日ね！", "read": "またあしたね！"}], "また明日ね！"),
    "sunday":   ([{"sub": "また来週もよろしくね！", "read": "またらいしゅうも、よろしくね！"}], "また来週も/よろしくね！"),
    "greeting": ([{"sub": "明日から毎日お届けするので、", "read": "あしたから毎日おとどけするので、"},
                  {"sub": "また見てね！バイバイ！"}], "また見てね！"),
    "staff":    ([{"sub": "また明日ね！", "read": "またあしたね！"}, {"sub": "またね！", "speaker": "guest"}], "また明日ね！"),
}
BYE_SPEED_MUL = 0.92
# 本編のしめの一言（ニュースのあと、宣伝カードの前にワンクッション入れる。2026-11-23 オーナー指示）
# 本編の最後のカードの間に話す。台本の "wrap_say" で変えられる（[] で入れない）
WRAP = {
    "weekday":  [{"sub": "以上が、今日のAIニュースでした。", "read": "以上が、今日のエーアイニュースでした。"}],
    "sunday":   [{"sub": "以上が、今週のまとめでした。", "read": "以上が、今週のまとめでした。"}],
    "saturday": [{"sub": "以上が、今日の実例でした。"}],
    "staff":    [{"sub": "以上、今日の仲間の紹介でした！", "read": "以上、今日のなかまの紹介でした！", "speaker": "leader"}],
    "greeting": [],
}

# 宣伝カードのセリフ（台本の "cta_say" で変えられる）
CTA_SAY = [{"sub": "このキャラクターのようなAI動画を、", "read": "このキャラクターのようなエーアイ動画を、"},
           {"sub": "御社のロゴから作ります。", "read": "おんしゃのロゴから作ります。"}]

# 読み方の置きかえ（字幕 → 読み上げ）。長いものから置きかえる。台本の "readings" で追加できる。
READING = {
    "Claude Fable 5.2": "くろーどふぇいぶるごーてんに", "Claude": "クロード", "ChatGPT": "チャットジーピーティー",
    "Googleマップ": "グーグルマップ", "Google": "グーグル", "Gemini": "ジェミニ", "Anthropic": "アンソロピック",
    "OpenAI": "オープンエーアイ", "Microsoft": "マイクロソフト", "Copilot": "コパイロット", "Canva": "キャンバ",
    "Instagram": "インスタグラム", "YouTube": "ユーチューブ", "LINE": "ライン", "AI": "エーアイ",
    "十分": "じゅうぶん", "日本": "にほん", "御社": "おんしゃ",
}

def log(*a):
    print(*a, flush=True)

# ------------------------------------------------------------------ 台本を読む
def load_script(path):
    raw = open(path, encoding="utf-8").read()
    if "【" in raw and "】" in raw and re.search(r"【[^】]*(ここに|手順|出典|説明|困って|こう使える|前は|結果|一言|概要欄)", raw):
        sys.exit("台本にひな形の【…】が残っています。中身を書きかえてから実行してください。")
    sc = json.loads(raw)
    for k in ("date", "hook", "items"):
        if k not in sc: sys.exit(f"台本に「{k}」がありません: {path}")
    d = datetime.date.fromisoformat(sc["date"])
    if "type" not in sc:
        sc["type"] = "saturday" if d.weekday() == 5 else "sunday" if d.weekday() == 6 else "weekday"
    if sc["type"] not in TYPES: sys.exit(f"type は {' / '.join(TYPES)} のどれか: {sc['type']}")
    if sc["type"] == "staff" and sc.get("staff") not in STAFF:
        sys.exit(f"AI社員紹介（staff）は \"staff\" に主役を書く: {' / '.join(STAFF)}（今: {sc.get('staff')}）")
    if sc["type"] not in ("sunday",) and len(sc["items"]) != 1:
        log(f"注意: {sc['type']} は1本1ネタの型です（items が {len(sc['items'])} 個）。そのまま作ります。")
    sc["_date"] = d
    return sc

def norm_chunk(c):
    if isinstance(c, str): return {"sub": c, "read": None, "speed": None}
    return {"sub": c["sub"], "read": c.get("read"), "speed": c.get("speed")}

# 型のきまり：冒頭（hook）で「タートルアド」と名乗る行は、聞き取りやすいように自動でゆっくり読む
NAME_LINE_SPEED = 0.97   # 猫使ビィ用（聞き比べで「タートルアド」を約16%ゆっくりにした値）

def to_read(sub, extra):
    t = sub.replace("**", "").replace("/", "")
    table = dict(READING); table.update(extra or {})
    for k in sorted(table, key=len, reverse=True):
        t = t.replace(k, table[k])
    return t

# ------------------------------------------------------------------ ① 声づくり（VOICEVOX）
_op = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # localhost はプロキシを通さない

def vv(path, params, body=None, method="POST"):
    url = VV + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, data=body if method == "POST" else None, method=method,
                                 headers={"Content-Type": "application/json"})
    return _op.open(req, timeout=180).read()

def speaker_id(name="猫使ビィ", style="ノーマル"):
    try:
        for s in json.loads(vv("/speakers", None, method="GET")):
            if s["name"] == name:
                return next((x["id"] for x in s["styles"] if x["name"] == style), s["styles"][0]["id"])
    except Exception as e:
        sys.exit(f"VOICEVOX につながりません（{VV}）。毎日の手順.md の「VOICEVOXを起動」を先に。詳細: {e}")
    sys.exit(f"VOICEVOX に「{name}」がいません")

def read_wav(p):
    with wave.open(p) as f:
        sr = f.getframerate(); a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
        if f.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    if sr != SR:
        x = np.arange(len(a)) / sr; a = np.interp(np.arange(int(len(a) * SR / sr)) / SR, x, a).astype(np.float32)
    return a

def write_wav(p, a):
    a = np.clip(a, -1, 1)
    with wave.open(p, "w") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((a * 32767).astype(np.int16).tobytes())

def synth(text, spk, speed, cache_dir, intonation=1.15, pitch=0.0):
    key = hashlib.sha1(f"{spk}|{speed}|{intonation}|{pitch}|v3|{text}".encode()).hexdigest()[:16]
    wp, jp = os.path.join(cache_dir, key + ".wav"), os.path.join(cache_dir, key + ".json")
    if os.path.exists(wp) and os.path.exists(jp):
        return read_wav(wp), json.load(open(jp))
    q = json.loads(vv("/audio_query", {"text": text, "speaker": spk}))
    q["speedScale"] = speed; q["intonationScale"] = intonation; q["pitchScale"] = pitch; q["prePhonemeLength"] = 0.06
    q["postPhonemeLength"] = 0.06; q["pauseLengthScale"] = 0.85
    open(wp, "wb").write(vv("/synthesis", {"speaker": spk}, json.dumps(q).encode()))
    a = read_wav(wp); dur = len(a) / SR
    t = q["prePhonemeLength"] / speed; vis = []
    for ap in q["accent_phrases"]:
        for m in ap["moras"]:
            c = (m.get("consonant_length") or 0) / speed; v = m["vowel_length"] / speed
            vis.append([t + c * 0.6, t + c + v, m["vowel"]]); t += c + v
        if ap.get("pause_mora"):
            t += ap["pause_mora"]["vowel_length"] * 0.85 / speed
    k = dur / (t + q["postPhonemeLength"] / speed)
    meta = {"dur": dur, "kana": q["kana"], "vis": [[round(a_ * k, 3), round(b_ * k, 3), v] for a_, b_, v in vis]}
    json.dump(meta, open(jp, "w"), ensure_ascii=False)
    return a, meta

# ------------------------------------------------------------------ 文字の幅（はみ出し防止）
_fonts = {}
def font(kind, sz):
    if (kind, sz) not in _fonts:
        f = "NotoSansJP-Bold.ttf" if kind == "B" else "RoundedMplus1c-ExtraBold.ttf"
        _fonts[(kind, sz)] = ImageFont.truetype(os.path.join(FONT_DIR, f), sz)
    return _fonts[(kind, sz)]
def plain(s): return re.sub(r"<[^>]+>", "", s.replace("**", ""))
def width(s, sz, kind="B"): return font(kind, sz).getlength(plain(s)) * 1.03
def fit(lines, start, minimum, maxw, kind="B"):
    sz = start
    while sz > minimum and max(width(x, sz, kind) for x in lines) > maxw: sz -= 2
    return sz

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def mark(s, hl=()):
    """**強調** → 黄色。"/" → 改行。hl の言葉も黄色に。"""
    out = []
    for line in s.split("/"):
        parts = line.split("**"); h = ""
        for i, p in enumerate(parts):
            p = esc(p)
            if i % 2 == 0:
                for w in hl:
                    if w and esc(w) in p and "hl" not in p:
                        p = p.replace(esc(w), f'<span class="hl">{esc(w)}</span>', 1)
                h += p
            else:
                h += f'<span class="hl">{p}</span>'
        out.append(h)
    return "<br/>".join(out)

def wrap_sub(sub, maxw=790):
    """字幕：1行が長すぎるときは「、」か真ん中で2行にする。"""
    lines = sub.split("/")
    out = []
    for ln in lines:
        if width(ln, 44) <= maxw or len(lines) > 1:
            out.append(ln); continue
        p = plain(ln); mid = len(p) // 2
        cands = [i + 1 for i, ch in enumerate(p) if ch in "、。，" and 0 < i + 1 < len(p)]
        cut = min(cands, key=lambda i: abs(i - mid)) if cands else mid
        # ** の中で切らないよう、plain の位置を元の文字列の位置に直す
        j = 0; seen = 0
        while seen < cut and j < len(ln):
            if ln.startswith("**", j): j += 2; continue
            j += 1; seen += 1
        out += [ln[:j], ln[j:]]
    return "/".join(out)

# ------------------------------------------------------------------ 音（効果音・BGM。すべて自作の音で著作権の心配なし）
def tone(freq, dur, decay, harm=0.3):
    tt = np.arange(int(SR * dur)) / SR
    env = np.exp(-tt * decay) * np.minimum(1, tt / 0.006)
    return (np.sin(2 * np.pi * freq * tt) + harm * np.sin(2 * np.pi * freq * 2 * tt)) * env
def chime(freq=1318.5, dur=0.45):
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-t * 9) * np.minimum(1, t / 0.005)
    return (0.6 * np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 1.5 * t)) * env
def whoosh(dur=0.55):
    rng = np.random.default_rng(7); n = int(SR * dur); x = rng.standard_normal(n)
    out = np.zeros(n); acc = 0.0
    for i in range(n):
        a = 0.02 + 0.25 * math.sin(math.pi * i / n); acc += a * (x[i] - acc); out[i] = acc
    return out * np.sin(np.pi * np.arange(n) / n) ** 2 * 0.9
def bgm_track(total, N):
    def note(f): return 440 * 2 ** ((f - 69) / 12)
    CH = [[48, 55, 59, 64, 67], [45, 52, 55, 60, 64], [41, 48, 52, 57, 60], [43, 50, 55, 59, 64]]
    b = np.zeros(N, np.float32)
    for bar in range(int(total / 2.4) + 2):
        ch = CH[bar % 4]; t0 = bar * 2.4
        pad = tone(note(ch[0] - 12), 2.6, 0.6, 0.15) * 0.35; i = int(t0 * SR); b[i:i + len(pad)] += pad[:max(0, N - i)]
        for e in range(8):
            a = tone(note(ch[1 + (e * 3) % 4] + 12), 0.9, 5.5, 0.12) * (0.32 if e % 2 == 0 else 0.22)
            i = int((t0 + e * 0.3) * SR); b[i:i + len(a)] += a[:max(0, N - i)]
    # 音量そろえは最初の12秒で決める（全体の長さで変わらないように＝場所ごとの版でBGMが同じになる）
    b = b / np.abs(b[:min(N, int(12 * SR))]).max() * 0.5
    fade = np.ones(N); fo = int(1.5 * SR); e_i = int(total * SR); fade[max(0, e_i - fo):e_i] = np.linspace(1, 0, min(fo, e_i)); fade[e_i:] = 0
    fade[:int(0.3 * SR)] = np.linspace(0, 1, int(0.3 * SR))
    return b * fade

# ------------------------------------------------------------------ HTML の共通部品
FONT_CSS = """
    @font-face { font-family: "NotoJP"; src: url("assets/fonts/NotoSansJP-Bold.ttf"); font-weight: 700; }
    @font-face { font-family: "RoundM"; src: url("assets/fonts/RoundedMplus1c-ExtraBold.ttf"); font-weight: 800; }"""
COLORS = "--navy:#08101f; --cyan:#3cd6f0; --yellow:#ffcc4d; --ink:#08101f; --white:#ffffff; --dim:#b9c8e6; --card:rgba(4,7,15,0.86); --line:#06c755;"
BASE_CSS = """
    .card { position:absolute; left:100px; right:100px; background:var(--card); border:3px solid var(--cyan); border-radius:34px; }
    .center { display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; }
    .num { position:absolute; left:28px; top:22px; width:92px; height:92px; border-radius:50%; background:var(--cyan); color:var(--ink);
      font-family:"RoundM"; font-size:52px; line-height:92px; text-align:center; }
    .htitle { position:absolute; left:142px; right:20px; top:20px; line-height:1.3; white-space:nowrap; }
    .hmeta { position:absolute; left:142px; right:20px; top:76px; font-size:28px; color:var(--dim); white-space:nowrap; }
    .big { line-height:1.3; white-space:nowrap; }
    .tag { display:inline-block; background:var(--yellow); color:var(--ink); font-size:34px; padding:6px 26px; border-radius:40px; }
    .hl { color:var(--yellow); }
    .c { color:var(--cyan); }
    .row { line-height:1.25; margin:8px 0; white-space:nowrap; }
    .small { font-size:28px; color:var(--dim); }
    .mem { display:flex; flex-direction:column; align-items:center; width:200px; }
    .ntag { margin-top:-6px; padding:2px 16px; border-radius:16px; color:#08101f; font-size:28px; line-height:1.35; white-space:nowrap; }"""

def comp_file(proj, name, body, js, css=""):
    open(os.path.join(proj, "compositions", f"{name}.html"), "w").write(f"""<template>
  <style>{FONT_CSS}
    #root {{ position:absolute; inset:0; {COLORS} font-family:"NotoJP"; color:#fff; }}{BASE_CSS}
{css}
  </style>
  <div id="root" data-composition-id="{name}" data-width="1080" data-height="1920">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{name}"] = tl;
  </script>
</template>
""")

ICON = {
    "pin": '<svg width="96" height="96" viewBox="0 0 100 100"><path d="M50 6C32 6 18 20 18 38c0 24 32 56 32 56s32-32 32-56C82 20 68 6 50 6z" fill="#ff6b6b"/><circle cx="50" cy="38" r="13" fill="#fff"/></svg>',
    "phone": '<svg width="96" height="96" viewBox="0 0 100 100"><path d="M30 8c4 0 8 12 10 20 1 4-6 8-6 12 0 8 18 26 26 26 4 0 8-7 12-6 8 2 20 6 20 10 0 6-8 22-22 22C42 92 8 58 8 30 8 16 24 8 30 8z" fill="#3cd6f0"/></svg>',
    "clock": '<svg width="96" height="96" viewBox="0 0 100 100"><circle cx="50" cy="50" r="42" fill="none" stroke="#3cd6f0" stroke-width="9"/><path d="M50 24v28l18 12" fill="none" stroke="#ffcc4d" stroke-width="9" stroke-linecap="round"/></svg>',
    "check": '<svg width="56" height="56" viewBox="0 0 100 100"><circle cx="50" cy="50" r="44" fill="#3cd6f0"/><path d="M28 52l15 15 30-32" fill="none" stroke="#08101f" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}

# ------------------------------------------------------------------ メイン
def build(sc, OUT, variant, PROJ, quiet=False):
    """1つの場所の版の、声・HyperFramesのプロジェクトを作る。本編は場所が違っても同じになる。"""
    import copy
    sc = copy.deepcopy(sc)
    V = VARIANTS[variant]
    global log
    _log = log
    if quiet: log = lambda *a: None
    try:
        return _build(sc, OUT, variant, PROJ, V)
    finally:
        log = _log

def apply_overrides(node, variant):
    """台本の中の「〇〇_<場所>」（例 "sub_insta_tiktok"、"text_x"）を、その場所の版では「〇〇」の代わりに使う。使ったら True。"""
    used = False
    if isinstance(node, dict):
        suf = "_" + variant
        for k in list(node):
            if k.endswith(suf) and len(k) > len(suf):
                base = k[:-len(suf)]
                node[base] = node[k]; used = True
                if base == "sub" and f"read{suf}" not in node: node.pop("read", None)   # 字幕を変えたら読みも作り直す
        for k in list(node):
            used = apply_overrides(node[k], variant) or used
    elif isinstance(node, list):
        for x in node: used = apply_overrides(x, variant) or used
    return used

def _build(sc, OUT, variant, PROJ, V):
    times = {}
    # 本編の言葉を場所ごとに変える指定（例：「チャンネル登録」→「フォロー」）。あるとその版は本編から書き出す（つながない）
    body_custom = any([apply_overrides(sc["hook"], variant), apply_overrides(sc["items"], variant)])
    for k in ("highlight", "readings", "program"):
        if f"{k}_{variant}" in sc: sc[k] = sc[f"{k}_{variant}"]; body_custom = True
    body_key = hashlib.sha1(json.dumps([sc["hook"], sc["items"], sc.get("wrap_say"), sc.get("highlight"), sc.get("readings"), sc.get("program"), sc.get("speed"), sc.get("voice"), sc.get("staff")],
                                       ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()[:12]
    T = TYPES[sc["type"]]; d = sc["_date"]
    global CREDIT
    voice_cfg = dict(DEFAULT_VOICE, **sc.get("voice", {}))
    speed = float(sc.get("speed", DEFAULT_SPEED)); hl = sc.get("highlight", []); extra_read = sc.get("readings", {})
    # AI社員紹介（staff）：本編（items）のセリフは主役のAI社員が話す。"speaker": "leader" の行はタートル
    guest = sc.get("staff") if sc["type"] == "staff" else None
    G = STAFF[guest] if guest else None
    def who_of(c, scene_name, beat):
        w = (c.get("speaker") if isinstance(c, dict) else None) or beat.get("speaker")
        if w is None: w = guest if (guest and scene_name.startswith("item")) else "leader"
        if w in LEADER: return "leader"
        if w == "guest":
            if not guest: sys.exit("speaker \"guest\" は AI社員紹介（staff）の回だけ使えます")
            return guest
        if w not in STAFF: sys.exit(f"speaker が不明: {w}（leader / {' / '.join(STAFF)}）")
        return w
    credits = [f"VOICEVOX:{voice_cfg['name']}"]   # 使った声を全部並べる（タートルが先頭）。下で実際に使った声から作り直す
    CREDIT = credits[0]
    date_tag = f"{d.month}/{d.day}({WEEK[d.weekday()]})"
    program = sc.get("program", T["program"])
    log(f"== {sc['date']} {program}（{sc['type']}）速さ {speed} ／ 版：{V['label']}")

    # ---------------- ① 声づくり
    t0 = time.time()
    cache = os.path.join(OUT, "voice"); os.makedirs(cache, exist_ok=True)
    spk = speaker_id(voice_cfg["name"], voice_cfg["style"])
    spk_ids = {"leader": spk}
    def voice_for(w):
        if w == "leader": return spk, voice_cfg, speed, NAME_LINE_SPEED
        st = STAFF[w]
        if w not in spk_ids: spk_ids[w] = speaker_id(st["voice"]["name"], st["voice"]["style"])
        return spk_ids[w], dict(DEFAULT_VOICE, **st["voice"]), float(st["speed"]), float(st.get("name_speed", st["speed"]))
    # 場面の並び：intro → item1..N → cta。各場面は beat（カード1枚）のリスト、beat はセリフ chunk のリスト
    # 2026-12-06 オーナー要望「冒頭2〜3秒でドーンと。答えを先に言う」：hook.punch があれば、最初に大きな文字の場面（つかみ）を出す
    punch = sc["hook"].get("punch")
    intro_say = list(sc["hook"]["say"])
    if punch:
        ps = punch["say"] if isinstance(punch.get("say"), dict) else {"sub": punch.get("say") or punch["text"]}
        intro_say = [dict(ps, nocap=True, speed=ps.get("speed") or round(speed * 1.05, 3))] + intro_say
    scenes = [{"name": "intro", "beats": [{"card": None, "say": intro_say}]}]
    wrap = sc.get("wrap_say", WRAP.get(sc["type"], []))
    for i, it in enumerate(sc["items"]):
        beats = it["beats"]
        if wrap and i == len(sc["items"]) - 1 and beats:   # 最後のネタの最後のカードに「以上が…」を足す
            beats = beats[:-1] + [dict(beats[-1], say=list(beats[-1]["say"]) + list(wrap))]
        scenes.append({"name": f"item{i + 1}", "item": it, "beats": beats})
    scenes.append({"name": "cta", "beats": [{"card": None, "say": sc.get("cta_say", CTA_SAY)},
                                            {"card": None, "say": inquiry_for(sc, variant), "inq": True}]})
    bye_say, bye_text = BYE[sc["type"]]
    bye_text = sc.get("bye_text", bye_text)
    scenes.append({"name": "bye", "beats": [{"card": None, "say": sc.get("bye_say", bye_say), "bye": True}]})
    HEAD, GAP_CHUNK, GAP_BEAT, GAP_SCENE = 0.12, 0.12, 0.25, 0.42
    t = HEAD; chunks = []
    for si, s in enumerate(scenes):
        if si: t += GAP_SCENE
        for bi, b in enumerate(s["beats"]):
            if bi: t += GAP_BEAT
            b["chunks"] = []
            for ci, c in enumerate(b["say"]):
                if ci: t += GAP_CHUNK
                w = who_of(c, s["name"], b)
                c_spk, c_vc, c_speed, c_name_speed = voice_for(w)
                if chunks and chunks[-1]["who"] != w: t += 0.15   # 話す人が変わるときは少し間をあける
                nocap = isinstance(c, dict) and c.get("nocap")
                c = norm_chunk(c); c["sub"] = wrap_sub(c["sub"]); c["nocap"] = bool(nocap)
                read = c["read"] or to_read(c["sub"], extra_read)
                sp = c["speed"]
                if sp is None and "タートルアド" in c["sub"] and (s["name"] == "intro" or w != "leader"): sp = c_name_speed
                if sp is None and b.get("inq"): sp = round(speed * INQUIRY_SPEED_MUL, 3)
                if sp is None and b.get("bye"): sp = round(speed * BYE_SPEED_MUL, 3)
                sp = float(sp or c_speed); c["speed"] = sp
                a, meta = synth(read, c_spk, sp, cache, c_vc["intonation"], c_vc["pitch"])
                cr = f"VOICEVOX:{c_vc['name']}"
                if cr not in credits: credits.append(cr)
                c.update(who=w, read=read, audio=a, dur=meta["dur"], vis=meta["vis"], kana=meta["kana"], s=round(t, 3), e=round(t + meta["dur"], 3))
                b["chunks"].append(c); chunks.append(c); t = c["e"]
            b["s"], b["e"] = b["chunks"][0]["s"], b["chunks"][-1]["e"]
        s["vs"], s["ve"] = s["beats"][0]["s"], s["beats"][-1]["e"]
    cta, bye = scenes[-2], scenes[-1]
    cta_voice_end = cta["ve"]
    CREDIT = "、".join(credits)   # 例「VOICEVOX:猫使ビィ、VOICEVOX:冥鳴ひまり」
    # 宣伝カードは 4.5〜5.5 秒。声のあと少なくとも 1.3 秒残す
    for i, s in enumerate(scenes):
        s["start"] = 0.0 if i == 0 else round((scenes[i - 1]["ve"] + s["vs"]) / 2, 3)
    for i, s in enumerate(scenes[:-1]): s["end"] = scenes[i + 1]["start"]
    TOTAL = round(bye["ve"] + 1.0, 2)
    bye["end"] = TOTAL
    # つなぎ目：問い合わせ案内の声が始まる少し前（ここまでは場所が違っても同じ絵と音）。コマの切れ目にそろえる
    CUT = math.floor((cta["beats"][1]["s"] - 0.1) * FPS) / FPS
    times["voice"] = time.time() - t0
    log(f"① 声づくり {times['voice']:.1f}秒 / セリフ {len(chunks)} 個 / 全体 {TOTAL} 秒")

    # ---------------- ② 場面組み立て
    t0 = time.time()
    if os.path.isdir(os.path.join(PROJ, "compositions")): shutil.rmtree(os.path.join(PROJ, "compositions"))
    os.makedirs(os.path.join(PROJ, "compositions"), exist_ok=True)
    for sub in ("img", "vendor"):
        shutil.copytree(os.path.join(TEMPLATE, "assets", sub), os.path.join(PROJ, "assets", sub), dirs_exist_ok=True)
    os.makedirs(os.path.join(PROJ, "assets", "fonts"), exist_ok=True)
    for f in ("NotoSansJP-Bold.ttf", "RoundedMplus1c-ExtraBold.ttf", "README.txt"):
        shutil.copy(os.path.join(FONT_DIR, f), os.path.join(PROJ, "assets", "fonts", f))
    shutil.copy(os.path.join(TEMPLATE, "hyperframes.json"), PROJ)
    if not os.path.exists(os.path.join(PROJ, "meta.json")):
        json.dump({"id": f"daily-{sc['date']}", "name": f"daily-{sc['date']}"}, open(os.path.join(PROJ, "meta.json"), "w"))
    AUD = os.path.join(PROJ, "assets", "audio"); os.makedirs(AUD, exist_ok=True)

    # 音
    N = int(TOTAL * SR) + SR
    voice = np.zeros(N, np.float32)
    for c in chunks:
        i = int(c["s"] * SR); voice[i:i + len(c["audio"])] += c["audio"][:max(0, N - i)]
    write_wav(os.path.join(AUD, "voice.wav"), voice[:int(TOTAL * SR)])
    sfx = np.zeros(N, np.float32)
    def put(a, t_abs, gain):
        i = max(0, int(t_abs * SR)); sfx[i:i + len(a)] += a[:max(0, N - i)] * gain
    WH = whoosh(); POP = tone(880, 0.18, 30, 0.2)
    if punch:   # つかみの「ドン」
        put(tone(95, 0.5, 7, 0.6), 0.02, 0.55); put(tone(190, 0.25, 14, 0.3), 0.02, 0.25)
    for s in scenes[1:]:
        put(WH, s["start"] - 0.27, 0.22); put(chime(), s["vs"] - 0.02, 0.10)
    write_wav(os.path.join(AUD, "bgm.wav"), bgm_track(TOTAL, N)[:int(TOTAL * SR)])

    def loc(s, t_abs): return round(t_abs - s["start"], 3)

    # --- 字幕
    caps = []
    for c in chunks:
        if not c.get("nocap"): caps.append([c["s"], c["e"], c["sub"]])
    for i in range(len(caps)):
        s_, e_, _ = caps[i]
        caps[i][0] = round(max(0.05, s_ - 0.04), 3)
        nxt = caps[i + 1][0] - 0.04 if i + 1 < len(caps) else e_ + 0.6
        caps[i][1] = round(min(nxt, e_ + 0.3, TOTAL), 3)
    cap_html, cap_js, warn = [], [], []
    for i, (s_, e_, text) in enumerate(caps):
        lines = text.split("/")
        fs = fit(lines, 54, 40, 790)
        if max(width(x, fs) for x in lines) > 820: warn.append(f"字幕がはみ出しそう: {plain(text)}")
        if len(lines) > 2: warn.append(f"字幕が3行以上: {plain(text)}")
        cap_html.append(f'    <div id="cap{i}" class="clip cap" data-start="{s_:.3f}" data-duration="{e_ - s_:.3f}" data-track-index="0"><span class="capbox" id="capb{i}" style="font-size:{fs}px;">{mark(text, hl)}</span></div>')
        cap_js.append(f'    tl.fromTo("#capb{i}", {{opacity:0, y:26, scale:0.94}}, {{opacity:1, y:0, scale:1, duration:0.2, ease:"back.out(2)"}}, {s_:.3f});\n'
                      f'    tl.to("#capb{i}", {{opacity:0, duration:0.1, ease:"power2.in"}}, {e_ - 0.1:.3f});')
    comp_file(PROJ, "captions", "\n".join(cap_html), "\n".join(cap_js), """    .cap { position:absolute; left:0; right:0; bottom:690px; text-align:center; overflow:visible; }
    .capbox { display:inline-block; padding:20px 40px; border-radius:28px; background:rgba(4,7,15,0.82);
      border:3px solid rgba(60,214,240,0.55); color:#fff; font-family:"NotoJP"; font-weight:700;
      line-height:1.42; letter-spacing:0.02em; white-space:nowrap; }""")

    # --- intro（0秒目から番組名と今日の見出しが出ている＝つかみ）
    intro = scenes[0]; di = intro["end"]
    hook_head = sc["hook"].get("headline", "")
    tsz = fit([program], 92, 56, 840)
    hsz = fit([hook_head], 54, 34, 820) if hook_head else 0
    dots = ""
    if len(sc["items"]) > 1:
        dots = "".join(f'<div id="in-d{k + 1}" class="num" style="position:static;width:64px;height:64px;line-height:64px;font-size:40px;">{k + 1}</div>' for k in range(len(sc["items"])))
    intro_html = f"""    <div id="in-title" class="clip" data-start="0" data-duration="{di:.3f}" data-track-index="0" style="position:absolute;left:0;top:385px;width:1080px;height:300px;">
      <div id="in-title-in" class="card center" style="top:0;height:300px;">
        <div id="in-kicker" style="font-family:RoundM;font-size:34px;line-height:1.2;" class="c">AI動画編集部</div>
        <div id="in-t1" class="big" style="font-size:{tsz}px;line-height:1.15;">{mark(program, ["AI"])}</div>
        {f'<div id="in-hook" class="big hl" style="font-size:{hsz}px;line-height:1.3;">{mark(hook_head)}</div>' if hook_head else ''}
        <div style="margin-top:8px;display:flex;gap:18px;align-items:center;">
          <div id="in-date" class="tag" style="font-size:36px;">{date_tag}</div>{dots}
        </div>
      </div>
    </div>
    <div id="in-disc" class="clip" data-start="0" data-duration="{di:.3f}" data-track-index="1" style="position:absolute;left:0;top:700px;width:1080px;height:100px;">
      <div id="in-disc-in" style="position:absolute;left:110px;right:110px;top:0;padding:9px 20px;background:rgba(4,7,15,0.78);border:2px solid rgba(185,200,230,0.6);border-radius:22px;font-size:28px;line-height:1.35;text-align:center;color:#dfe8fb;">{DISCLOSURE}</div>
    </div>"""
    intro_js = [f'    tl.fromTo("#in-title-in", {{scale:1.06}}, {{scale:1, duration:0.5, ease:"expo.out"}}, 0);',
                f'    tl.fromTo("#in-date", {{scale:2.2, opacity:0, rotation:-12}}, {{scale:1, opacity:1, rotation:-4, duration:0.3, ease:"power4.in"}}, 0.3);',
                f'    tl.fromTo("#in-disc-in", {{opacity:0, y:20}}, {{opacity:1, y:0, duration:0.4, ease:"power2.out"}}, 0.1);',
                f'    tl.to("#in-title-in", {{opacity:0, scale:0.96, duration:0.2, ease:"power2.in"}}, {di - 0.22:.3f});',
                f'    tl.to("#in-disc-in", {{opacity:0, duration:0.2}}, {di - 0.22:.3f});']
    if hook_head: intro_js.insert(1, '    tl.fromTo("#in-hook", {scale:0.9}, {scale:1, duration:0.4, ease:"back.out(2)"}, 0);')
    for k in range(len(sc["items"]) if dots else 0):
        intro_js.append(f'    tl.fromTo("#in-d{k + 1}", {{scale:0}}, {{scale:1, duration:0.3, ease:"back.out(3)"}}, {0.7 + 0.18 * k:.3f});')
    comp_file(PROJ, "intro", intro_html, "\n".join(intro_js))

    # --- ニュース（1つの場面＝見出しカード＋ポイントのカード）
    BODY_TOP, BODY_H = 520, 260
    team_windows = []
    pop_times = []
    multi = len(sc["items"]) > 1
    def card_html(bid, card, nrows_out):
        ty = card.get("type", "title")
        if ty == "title":
            lines = card["text"].split("/"); sz = fit(lines, 58 if (card.get("chip") and len(lines) > 1) else 72, 40, 820)
            h = f'<div class="big" style="font-size:{sz}px;">{mark(card["text"], hl)}</div>'
            if card.get("chip"): h += f'<div id="{bid}-chip" class="tag" style="margin-top:12px;font-size:32px;">{esc(card["chip"])}</div>'
            return h, []
        if ty == "number":
            top = card.get("top", ""); val = card["value"]
            numline = f'{card.get("prefix", "")}{val}{card.get("suffix", "")}{card.get("after", "")}'
            nsz = fit([numline], 112, 64, 840)
            h = (f'<div style="font-size:40px;">{mark(top)}</div>' if top else "") + \
                f'<div style="font-size:{nsz}px;line-height:1.1;white-space:nowrap;" class="hl">{esc(card.get("prefix", ""))}<span id="{bid}-count">{val}</span>{esc(card.get("suffix", ""))}<span style="font-size:{int(nsz * 0.64)}px;color:#fff;">{esc(card.get("after", ""))}</span></div>' + \
                (f'<div class="small">{esc(card["note"])}</div>' if card.get("note") else "")
            return h, ["count"]
        if ty == "stamp":
            h = f'<div id="{bid}-stamp" style="font-family:RoundM;font-size:96px;color:#ff6b6b;border:10px solid #ff6b6b;border-radius:26px;padding:0 40px;line-height:1.3;">{esc(card["stamp"])}</div>'
            if card.get("text"): h += f'<div style="font-size:40px;margin-top:14px;">{mark(card["text"], hl)}</div>'
            return h, ["stamp"]
        if ty in ("points", "tip"):
            items = card["items"][:3]
            rows = [(x.replace("→", "<span class=\"c\">→</span>") if "<" not in x else x) for x in items]
            maxw = 760 if ty == "points" else 820
            # 見出し（title）＋3行のときは枠（高さ260）に収まるよう少し小さく始める
            start_sz = 46 if len(items) < 3 else 36 if (ty == "points" and card.get("title")) else 42
            sz = fit([plain(x) + ("　" if ty == "points" else "") for x in items], start_sz, 30, maxw)
            h = ""
            if ty == "tip": h += f'<div class="tag" style="margin-bottom:10px;font-size:32px;">{esc(card.get("label", TIP_LABEL))}</div>'
            elif card.get("title"):
                tsz_ = 30 if len(items) >= 3 else 34
                h += f'<div style="font-size:{tsz_}px;line-height:1.2;color:var(--dim);margin-bottom:6px;">{esc(card["title"])}</div>'
            for r_i, (raw, x) in enumerate(zip(items, rows)):
                html_x = mark(raw, hl).replace("→", '<span class="c">→</span>')
                chk = ICON["check"].replace('width="56" height="56"', 'width="44" height="44"') if (len(items) >= 3 and card.get("title")) else ICON["check"]
                pre = f'<span style="display:inline-block;vertical-align:middle;margin-right:14px;">{chk}</span>' if ty == "points" else ""
                h += f'<div id="{bid}-r{r_i}" class="row" style="font-size:{sz}px;">{pre}{html_x}</div>'
            nrows_out.append(len(items))
            return h, ["rows"]
        if ty == "team":
            # 仲間の紹介：キャラクター画像＋名札（3体＋2体の2段）
            mem = card["members"]; cells = []
            for k, m in enumerate(mem):
                src = os.path.join(ROOT, m["img"]); dst = f"team_{k}.png"
                shutil.copy(src, os.path.join(PROJ, "assets", "img", dst))
                col = m.get("color", "#3cd6f0")
                cells.append(f'<div id="{bid}-m{k}" class="mem"><img src="assets/img/{dst}" style="width:176px;height:176px;image-rendering:pixelated;" />'
                             f'<div class="ntag" style="background:{col};">{esc(m["name"])}</div></div>')
            top = f'<div style="font-size:36px;margin-bottom:4px;">{mark(card.get("title", "AIの仲間たち"), hl)}</div>'
            rows_ = [cells[:3], cells[3:]] if len(cells) > 3 else [cells]
            h = top + "".join(f'<div style="display:flex;gap:30px;justify-content:center;">{"".join(r)}</div>' for r in rows_)
            nrows_out.append(len(mem))
            return h, ["team"]
        if ty == "icon":
            ic = ICON.get(card.get("icon", "pin"), ICON["pin"])
            lines = card["text"].split("/"); sz = fit(lines, 50, 34, 640)
            return f'<div style="display:flex;gap:26px;align-items:center;"><span id="{bid}-ic" style="display:inline-block;">{ic}</span><div style="font-size:{sz}px;text-align:left;line-height:1.3;">{mark(card["text"], hl)}</div></div>' + \
                   (f'<div class="small" style="margin-top:10px;">{esc(card["note"])}</div>' if card.get("note") else ""), ["icon"]
        sys.exit(f"カードの type が不明: {ty}")

    for n, s in enumerate(scenes[1:-2]):
        it = s["item"]; sid = s["name"]; dur = round(s["end"] - s["start"], 3)
        num = str(n + 1) if multi else T["icon"]
        meta = "　｜　".join(x for x in (it.get("date_label", ""), it.get("source_label", "")) if x)
        htsz = fit([it["headline"]], 40, 28, 760)
        html = [f"""    <div id="{sid}-head" class="clip" data-start="0" data-duration="{dur:.3f}" data-track-index="0" style="position:absolute;left:0;top:385px;width:1080px;height:120px;">
      <div id="{sid}-headin" class="card" style="top:0;height:120px;">
        <div id="{sid}-num" class="num" style="{'font-size:44px;' if len(num) > 1 else ''}">{esc(num)}</div>
        <div id="{sid}-ht" class="htitle" style="font-size:{htsz}px;">{mark(it['headline'], [])}</div>
        <div id="{sid}-hm" class="hmeta">{esc(meta)}</div>
      </div>
    </div>"""]
        js = [f'    tl.fromTo("#{sid}-headin", {{x:900, opacity:0}}, {{x:0, opacity:1, duration:0.45, ease:"expo.out"}}, 0.05);',
              f'    tl.fromTo("#{sid}-num", {{scale:0, rotation:-90}}, {{scale:1, rotation:0, duration:0.5, ease:"back.out(2.4)"}}, 0.2);',
              f'    tl.fromTo("#{sid}-hm", {{opacity:0}}, {{opacity:1, duration:0.3}}, 0.5);',
              f'    tl.to("#{sid}-headin", {{opacity:0, duration:0.2, ease:"power2.in"}}, {dur - 0.22:.3f});']
        beats = s["beats"]
        for i, b in enumerate(beats):
            bid = f"{sid}-b{i}"
            bs = 0.2 if i == 0 else loc(s, b["s"]) - 0.1
            be = loc(s, beats[i + 1]["s"]) - 0.1 if i + 1 < len(beats) else dur
            nrows = []
            inner, feats = card_html(bid, b["card"] or {"type": "title", "text": it["headline"]}, nrows)
            bh = 500 if "team" in feats else BODY_H
            if "team" in feats: team_windows.append((s["start"] + bs, s["start"] + be))
            html.append(f"""    <div id="{bid}" class="clip" data-start="{bs:.3f}" data-duration="{be - bs:.3f}" data-track-index="1" style="position:absolute;left:0;top:{BODY_TOP}px;width:1080px;height:{bh}px;">
      <div id="{bid}-in" class="card center" style="top:0;height:{bh}px;">
        {inner}
      </div>
    </div>""")
            kind = "pop" if b["card"] and b["card"].get("type") in ("number", "stamp") else "up"
            if kind == "up":
                js.append(f'    tl.fromTo("#{bid}-in", {{opacity:0, y:60}}, {{opacity:1, y:0, duration:0.38, ease:"power3.out"}}, {bs:.3f});')
            else:
                js.append(f'    tl.fromTo("#{bid}-in", {{opacity:0, scale:0.8}}, {{opacity:1, scale:1, duration:0.34, ease:"back.out(1.8)"}}, {bs:.3f});')
            js.append(f'    tl.to("#{bid}-in", {{opacity:0, y:-30, duration:0.18, ease:"power2.in"}}, {be - 0.2:.3f});')
            cs = [loc(s, c["s"]) for c in b["chunks"]]
            if "count" in feats:
                v = b["card"]["value"]; dec = 1 if isinstance(v, float) and not float(v).is_integer() else 0
                js.append(f'    const {bid.replace("-", "_")}c = {{v:0}};\n    tl.fromTo({bid.replace("-", "_")}c, {{v:0}}, {{v:{v}, duration:0.7, ease:"power2.out", onUpdate:()=>{{ document.querySelector("#{bid}-count").textContent = {bid.replace("-", "_")}c.v.toFixed({dec}); }}}}, {bs + 0.3:.3f});')
                for k in range(10): pop_times.append((s["start"] + bs + 0.3 + 0.06 * k, "tick"))
            if "stamp" in feats:
                js.append(f'    tl.fromTo("#{bid}-stamp", {{scale:2.6, rotation:-20, opacity:0}}, {{scale:1, rotation:-8, opacity:1, duration:0.22, ease:"power4.in"}}, {bs + 0.12:.3f});')
                pop_times.append((s["start"] + bs + 0.34, "thud"))
            if "icon" in feats:
                js.append(f'    tl.fromTo("#{bid}-ic", {{y:-50, opacity:0}}, {{y:0, opacity:1, duration:0.45, ease:"bounce.out"}}, {bs + 0.25:.3f});')
            if "team" in feats:
                for k in range(nrows[0]):
                    js.append(f'    tl.fromTo("#{bid}-m{k}", {{opacity:0, y:40, scale:0.6}}, {{opacity:1, y:0, scale:1, duration:0.32, ease:"back.out(2.2)"}}, {bs + 0.25 + 0.14 * k:.3f});')
                    js.append(f'    tl.fromTo("#{bid}-m{k}", {{y:0}}, {{y:-10, duration:0.25, ease:"sine.inOut", yoyo:true, repeat:1, immediateRender:false}}, {bs + 1.2 + 0.1 * k:.3f});')
                    pop_times.append((s["start"] + bs + 0.25 + 0.14 * k, "pop"))
            if "rows" in feats:
                nr = nrows[0]
                if len(cs) >= nr: at = [cs[0] + 0.3] + cs[1:nr]
                else:
                    span = (be - 0.6) - (bs + 0.3); at = [bs + 0.3 + span * k / max(1, nr) for k in range(nr)]
                for k in range(nr):
                    js.append(f'    tl.fromTo("#{bid}-r{k}", {{opacity:0, x:-60}}, {{opacity:1, x:0, duration:0.35, ease:"power3.out"}}, {at[k]:.3f});')
                    pop_times.append((s["start"] + at[k], "pop"))
            if b["card"] and b["card"].get("chip"):
                js.append(f'    tl.fromTo("#{bid}-chip", {{scale:0}}, {{scale:1, duration:0.35, ease:"back.out(2.5)"}}, {bs + 1.0:.3f});')
        comp_file(PROJ, sid, "\n".join(html), "\n".join(js))

    for tt, kind in pop_times:
        if kind == "pop": put(POP, tt, 0.10)
        elif kind == "thud": put(tone(150, 0.35, 12, 0.6), tt, 0.35)
        else: put(tone(1500 + 60 * (tt % 1), 0.05, 60, 0.0), tt, 0.04)

    # --- 宣伝カード（前半：御社のロゴから作ります → 後半：LINEでお問い合わせ・概要欄のリンクから）
    cd = round(cta["end"] - cta["start"], 3); c0 = loc(cta, cta["vs"])
    p2 = round(loc(cta, cta["beats"][1]["s"]) - 0.15, 3)
    UP = V["dir"] == "up"
    ARR = "▲" if UP else "▼"
    cta_html = f"""    <div id="cta-card" class="clip" data-start="0.05" data-duration="{cd - 0.05:.3f}" data-track-index="0" style="position:absolute;left:0;top:385px;width:1080px;height:520px;">
      <div id="cta-in" class="card center" style="top:0;height:520px;padding:0 30px;">
        <div id="cta-swap" style="position:relative;width:860px;height:200px;">
          <div id="cta-a" class="center" style="position:absolute;inset:0;">
            <div id="cta-h" style="font-size:46px;line-height:1.32;white-space:nowrap;">このキャラクターのような<span class="hl">AI動画</span>を、<br/><span class="hl">御社のロゴ</span>から作ります</div>
            <div id="cta-tag" class="tag" style="font-size:36px;margin-top:16px;">キャラクターAI動画のご相談はこちら</div>
          </div>
          <div id="cta-b" class="center" style="position:absolute;inset:0;opacity:0;">
            <div id="cta-q" style="font-size:48px;line-height:1.32;white-space:nowrap;">くわしくは <span style="display:inline-block;background:var(--line);color:#fff;font-family:RoundM;font-size:40px;padding:0 16px;border-radius:14px;line-height:1.3;">LINE</span> で<br/><span class="hl">お問い合わせ</span>ください</div>
            <div id="cta-down" class="tag" style="font-size:38px;margin-top:16px;"><span id="cta-arr1" style="display:inline-block;">{ARR}</span> {esc(V["where"])} <span id="cta-arr2" style="display:inline-block;">{ARR}</span></div>
          </div>
        </div>
        <div id="cta-line" style="margin-top:18px;display:flex;align-items:center;gap:16px;">
          <span style="display:inline-block;background:var(--line);color:#fff;font-family:RoundM;font-size:30px;padding:2px 18px;border-radius:14px;">LINE公式</span>
          <span style="font-size:48px;letter-spacing:0.02em;">{LINE_ID}</span>
        </div>
        <div id="cta-site" style="margin-top:6px;font-size:44px;" class="c">{SITE}</div>
        <div id="cta-disc" style="margin-top:12px;font-size:28px;line-height:1.45;color:#dfe8fb;">{DISCLOSURE}<br/><span style="color:var(--cyan);font-size:{fit([f"音声：{CREDIT}"], 28, 20, 800)}px;">音声：{CREDIT}</span></div>
      </div>
    </div>"""
    cta_js = f"""    tl.fromTo("#cta-in", {{opacity:0, scale:0.85}}, {{opacity:1, scale:1, duration:0.45, ease:"back.out(1.6)"}}, 0.05);
    tl.fromTo("#cta-h", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.35, ease:"power3.out"}}, 0.2);
    tl.fromTo("#cta-tag", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.35, ease:"power3.out"}}, 0.55);
    tl.fromTo("#cta-tag", {{scale:1}}, {{scale:1.06, duration:0.4, yoyo:true, repeat:3, ease:"sine.inOut", immediateRender:false}}, 1.4);
    tl.fromTo("#cta-line", {{opacity:0, x:-50}}, {{opacity:1, x:0, duration:0.35, ease:"power3.out"}}, 0.85);
    tl.fromTo("#cta-site", {{opacity:0, x:50}}, {{opacity:1, x:0, duration:0.35, ease:"power3.out"}}, 1.05);
    tl.fromTo("#cta-disc", {{opacity:0}}, {{opacity:1, duration:0.35}}, 1.3);
    tl.to("#cta-a", {{opacity:0, y:-20, duration:0.25, ease:"power2.in"}}, {p2:.3f});
    tl.fromTo("#cta-b", {{opacity:0, y:24}}, {{opacity:1, y:0, duration:0.35, ease:"power3.out"}}, {p2 + 0.2:.3f});
    tl.fromTo("#cta-arr1, #cta-arr2", {{y:0}}, {{y:{-12 if UP else 12}, duration:0.3, ease:"sine.inOut", yoyo:true, repeat:{max(1, int((cd - p2 - 0.8) / 0.3) // 2 * 2 - 1)}, immediateRender:false}}, {p2 + 0.6:.3f});
    tl.fromTo("#cta-line", {{scale:1}}, {{scale:1.08, duration:0.35, yoyo:true, repeat:3, ease:"sine.inOut", immediateRender:false}}, {p2 + 0.5:.3f});"""
    comp_file(PROJ, "cta", cta_html, cta_js)
    put(chime(1046.5, 0.8), cta["start"] + 0.9, 0.10)
    put(chime(1318.5, 0.5), cta["start"] + p2 + 0.2, 0.08)

    # --- しめのあいさつ（「また明日ね！」＋タートルが大きく手をふる）
    yd = round(bye["end"] - bye["start"], 3)
    blines = bye_text.split("/"); bsz = fit(blines, 110, 60, 820, "R")
    comp_file(PROJ, "bye", f"""    <div id="bye-card" class="clip" data-start="0.05" data-duration="{yd - 0.05:.3f}" data-track-index="0" style="position:absolute;left:0;top:400px;width:1080px;height:300px;">
      <div id="bye-in" class="center" style="position:absolute;left:60px;right:60px;top:0;height:300px;">
        <div id="bye-t" style="font-family:RoundM;font-size:{bsz}px;line-height:1.2;color:var(--yellow);white-space:nowrap;text-shadow:0 6px 0 #08101f, 0 0 30px rgba(60,214,240,0.6);">{mark(bye_text)}</div>
        <div id="bye-s" style="margin-top:14px;font-size:30px;color:var(--dim);">AI動画編集部 ｜ タートルアド</div>
      </div>
    </div>""", f"""    tl.fromTo("#bye-t", {{scale:0.3, opacity:0, rotation:-8}}, {{scale:1, opacity:1, rotation:0, duration:0.5, ease:"back.out(2.2)"}}, 0.1);
    tl.fromTo("#bye-t", {{y:0}}, {{y:-14, duration:0.4, ease:"sine.inOut", yoyo:true, repeat:{max(1, int((yd - 0.8) / 0.4) // 2 * 2 - 1)}, immediateRender:false}}, 0.7);
    tl.fromTo("#bye-s", {{opacity:0}}, {{opacity:1, duration:0.3}}, 0.5);""")
    put(chime(1567.98, 0.6), bye["start"] + 0.15, 0.10)

    # --- 上の帯・クレジット（いつも出ている）
    top_txt = f'<span style="color:var(--cyan);">AI動画編集部</span><br/>{esc(program)} <span style="color:var(--yellow);">{d.month}/{d.day}号</span>'
    tbsz = fit([f"{program} {d.month}/{d.day}号"], 38, 28, 820, "R")
    comp_file(PROJ, "chrome", f"""    <div id="topbar-in" data-layout-ignore>
      <img id="toplogo" src="assets/img/logo.png" style="width:84px;height:84px;" />
      <div style="font-family:RoundM;font-size:{tbsz}px;line-height:1.15;">{top_txt}</div>
    </div>
    <div id="band">AIが情報収集から動画まで作っています</div>
    <div id="credit" data-layout-ignore style="font-size:{fit([f"turtle ad ｜ 音声：{CREDIT}"], 26, 18, 960)}px;">turtle ad ｜ 音声：{CREDIT}</div>""",
    """    tl.fromTo("#topbar-in", {y:-30}, {y:0, duration:0.4, ease:"power3.out"}, 0);
    tl.fromTo("#band", {y:-12}, {y:0, duration:0.45, ease:"expo.out"}, 0);
    tl.fromTo("#toplogo", {rotation:0}, {rotation:360, duration:0.8, ease:"power2.inOut"}, 0.1);""",
    """    #topbar-in { position:absolute; left:60px; right:60px; top:150px; height:108px; display:flex; align-items:center; gap:20px; }
    #band { position:absolute; left:90px; right:90px; top:292px; height:68px; border-radius:34px; background:var(--yellow); color:var(--ink); font-size:36px; line-height:68px; text-align:center; }
    #credit { position:absolute; left:0; right:0; top:1262px; height:44px; text-align:center; font-size:26px; color:var(--dim); }""")

    # --- タートル（口パク・まばたき・手をふる・お辞儀）
    def mouth_changes(cs):
        segs = []
        for c in cs:
            for a_, b_, v in c["vis"]:
                st = 2 if v in ("a", "o", "e") else 1 if v in ("i", "u") else 0
                if st: segs.append((c["s"] + a_, c["s"] + b_, st))
        changes = [(0.0, 0)]
        for a_, b_, st in segs:
            a_ = round(a_ * FPS) / FPS; b_ = round(b_ * FPS) / FPS
            if b_ - a_ < 1 / FPS: b_ = a_ + 1 / FPS
            if changes[-1][0] > a_: a_ = changes[-1][0]
            if changes[-1][1] != st: changes.append((a_, st))
            changes.append((b_, 0))
        clean = [changes[0]]
        for i in range(1, len(changes)):
            tc, st = changes[i]
            if i + 1 < len(changes) and st == 0 and changes[i + 1][0] - tc < 1.5 / FPS: continue
            if clean[-1][1] == st: continue
            clean.append((tc, st))
        return clean
    clean = mouth_changes([c for c in chunks if c.get("who", "leader") == "leader"])
    blinks = sorted(round(b_ + (0.4 if int(b_) % 2 else 0), 2) for b_ in list(np.arange(2.6, TOTAL - 0.5, 3.1)) + [0.9])
    events = sorted([(t_, "m", st) for t_, st in clean] + [(b_, "b", 1) for b_ in blinks] + [(round(b_ + 0.13, 3), "b", 0) for b_ in blinks])
    # 手をふるコマ（上げている手を左右に傾けた絵）を、口・まばたきの6枚それぞれに作る
    for m in (0, 1, 2):
        for b in (0, 1):
            base_im = Image.open(os.path.join(PROJ, "assets", "img", f"turtle_m{m}_b{b}.png")).convert("RGBA")
            for w, ang in ((1, 16), (2, -12)):
                im_ = base_im.copy(); box = (368, 212, 444, 306)
                arm = im_.crop(box); im_.paste(Image.new("RGBA", arm.size, (0, 0, 0, 0)), box[:2])
                big = Image.new("RGBA", (arm.width + 80, arm.height + 80), (0, 0, 0, 0)); big.paste(arm, (40, 40))
                im_.alpha_composite(big.rotate(ang, resample=Image.NEAREST, center=(20 + 40, 88 + 40)), (box[0] - 40, box[1] - 40))
                im_.save(os.path.join(PROJ, "assets", "img", f"turtle_m{m}_b{b}_w{w}.png"))
    # 手ふり：しめのあいさつのあいだ、0.18秒ごとに手の向きを切りかえる
    wave_ev = [(round(bye["start"] + 0.1 + k * 0.18, 3), "w", 1 + k % 2) for k in range(int((TOTAL - bye["start"] - 0.3) / 0.18))]
    wave_ev.append((round(TOTAL - 0.12, 3), "w", 0))
    events = sorted(events + wave_ev)
    mouth_js = []; cm, cb, cw = 0, 0, 0
    for t_, kind, v in events:
        if kind == "m": cm = v
        elif kind == "b": cb = v
        else: cw = v
        mouth_js.append(f'[{t_:.3f},"#tm{cm}{cb}{"w" + str(cw) if cw else ""}"]')
    face_ids = [f"#tm{m}{b}{x}" for m in (0, 1, 2) for b in (0, 1) for x in ("", "w1", "w2")]
    imgs = "\n".join(f'        <img id="tm{m}{b}{x}" src="assets/img/turtle_m{m}_b{b}{"_" + x if x else ""}.png" class="tface" style="opacity:{1 if (m, b, x) == (0, 0, "") else 0};" />' for m in (0, 1, 2) for b in (0, 1) for x in ("", "w1", "w2"))
    cs_ = cta["start"]; breathe_end = cs_ - 0.4
    breathe_rep = max(0, int((breathe_end - 1.5) / 1.2) - 1)
    by_ = bye["start"]
    p2_abs = cta["beats"][1]["s"] - 0.15
    if V["dir"] == "up":   # プロフィール・投稿のリンク（画面の上のほう）：上げた手で上を指すように、上へ何度もはねる
        turtle_inq = f"""    // 問い合わせ案内：上（プロフィール・投稿のリンク）を指すように、上へ何度もはねる
    tl.fromTo("#bow", {{rotation:0, y:0}}, {{rotation:6, y:-22, duration:0.22, ease:"sine.inOut", yoyo:true, repeat:5, transformOrigin:"50% 100%", immediateRender:false}}, {p2_abs + 0.3:.3f});"""
    else:
        turtle_inq = f"""    // 問い合わせ案内：下（概要欄）を指すように、下へ何度もうなずく
    tl.fromTo("#bow", {{rotation:0, y:0}}, {{rotation:-10, y:16, duration:0.22, ease:"sine.inOut", yoyo:true, repeat:5, transformOrigin:"50% 100%", immediateRender:false}}, {p2_abs + 0.3:.3f});"""
    # AI社員紹介：主役が出ているあいだ、タートルは左下に小さくよける（#slide）。しめのあいさつでは少し左へ
    g_in = g_out = None; slide_js = ""
    if G:
        g_in = scenes[1]["start"]; g_out = cta["start"]
        slide_js = f"""    // AI社員紹介：主役が出ているあいだは左下に小さくよける → 宣伝カードの前に戻る → しめでは少し左へ
    tl.fromTo("#slide", {{x:0, scale:1}}, {{x:-300, scale:0.5, duration:0.45, ease:"power3.inOut", transformOrigin:"50% 100%"}}, {g_in - 0.15:.3f});
    tl.to("#slide", {{x:0, scale:1, duration:0.4, ease:"power3.inOut", transformOrigin:"50% 100%"}}, {g_out - 0.5:.3f});
    tl.to("#slide", {{x:-120, duration:0.4, ease:"power3.inOut"}}, {by_ - 0.1:.3f});"""
    comp_file(PROJ, "turtle", f"""    <div id="slide"><div id="mover"><div id="bow"><div id="rig">
{imgs}
    </div></div></div></div>""", f"""{slide_js}
    // はじめに手をふる → 呼吸
    tl.fromTo("#rig", {{rotation:0, y:0}}, {{rotation:7, y:-14, duration:0.22, ease:"sine.inOut", yoyo:true, repeat:5, transformOrigin:"50% 90%"}}, 0.05);
    tl.fromTo("#rig", {{scaleY:1}}, {{scaleY:1.025, duration:1.2, ease:"sine.inOut", yoyo:true, repeat:{breathe_rep}, transformOrigin:"50% 100%", immediateRender:false}}, 1.5);
    // 宣伝カード：小さくなってカードの下へ → 手をふる → お辞儀
    tl.fromTo("#mover", {{scale:1, y:0}}, {{scale:0.58, y:30, duration:0.5, ease:"power3.inOut", transformOrigin:"50% 100%"}}, {cs_ - 0.2:.3f});
    tl.fromTo("#rig", {{rotation:0, y:0}}, {{rotation:9, y:-12, duration:0.2, ease:"sine.inOut", yoyo:true, repeat:5, transformOrigin:"50% 90%", immediateRender:false}}, {cs_ + 0.4:.3f});
{turtle_inq}
    // しめのあいさつ：もとの大きさに戻って、体をゆらしながら大きく手をふる
    tl.to("#mover", {{scale:1, y:0, duration:0.45, ease:"back.out(1.6)"}}, {by_ - 0.1:.3f});
    tl.fromTo("#rig", {{rotation:-6, y:0}}, {{rotation:6, y:-10, duration:0.36, ease:"sine.inOut", yoyo:true, repeat:{max(1, int((TOTAL - by_ - 0.5) / 0.36) // 2 * 2 - 1)}, transformOrigin:"50% 90%", immediateRender:false}}, {by_ + 0.1:.3f});
    // 仲間の紹介のあいだは、タートルはいったん隠れる
{chr(10).join(f'    tl.to("#mover", {{opacity:0, duration:0.2}}, {a - 0.05:.3f});{chr(10)}    tl.to("#mover", {{opacity:1, duration:0.25}}, {b:.3f});' for a, b in team_windows)}
    // 口パク・まばたき（VOICEVOX の音の時刻から作った表）
    const faces = {json.dumps(face_ids)};
    const mouth = [{",".join(mouth_js)}];
    for (const [t, id] of mouth) {{ tl.set(faces.filter(f => f !== id), {{opacity:0}}, t); tl.set(id, {{opacity:1}}, t); }}""",
    """    #slide { position:absolute; left:375px; top:745px; width:330px; height:330px; }
    #mover, #bow, #rig { position:absolute; left:0; top:0; width:330px; height:330px; }
    .tface { position:absolute; left:0; top:0; width:330px; height:330px; image-rendering:pixelated; }""")

    # --- AI社員紹介の主役（口パク・まばたき・名札）。本編のあいだはまん中、しめのあいさつでは右で手をふる
    if G:
        staff_faces(os.path.join(ROOT, G["img"]), os.path.join(PROJ, "assets", "img"), f"staff_{guest}")
        gclean = mouth_changes([c for c in chunks if c.get("who") == guest])
        gblinks = sorted(round(b_, 2) for b_ in np.arange(g_in + 1.7, TOTAL - 0.5, 2.9))
        gev = sorted([(t_, "m", st) for t_, st in gclean] + [(b_, "b", 1) for b_ in gblinks] + [(round(b_ + 0.13, 3), "b", 0) for b_ in gblinks])
        gm, gb, gjs = 0, 0, []
        for t_, kind, v in gev:
            if kind == "m": gm = v
            else: gb = v
            gjs.append(f'[{t_:.3f},"#gm{gm}{gb}"]')
        gimgs = "\n".join(f'        <img id="gm{m}{b}" src="assets/img/staff_{guest}_m{m}_b{b}.png" class="gface" style="opacity:{1 if (m, b) == (0, 0) else 0};" />' for m in (0, 1, 2) for b in (0, 1))
        vname = G["voice"]["name"]
        nsz = fit([G["name"]], 46, 28, 250, "R")
        g_bob_rep = max(1, int((g_out - g_in - 1.2) / 1.1) // 2 * 2 - 1)
        comp_file(PROJ, "guest", f"""    <div id="g-slide" style="opacity:0;"><div id="g-bob"><div id="g-rig">
{gimgs}
    </div></div></div>
    <div id="g-tag" style="opacity:0;">
      <div id="g-name" style="background:{G['color']};font-size:{nsz}px;">{esc(G['name'])}</div>
      <div id="g-voice">声：{esc(vname)}</div>
    </div>""", f"""    // 登場：下からぴょんと出る → 自己紹介のあいだ小さくはずむ → 宣伝カードの前にいったん下がる
    tl.fromTo("#g-slide", {{opacity:0, y:120, scale:0.4}}, {{opacity:1, y:0, scale:1, duration:0.5, ease:"back.out(2)", transformOrigin:"50% 100%"}}, {g_in + 0.05:.3f});
    tl.fromTo("#g-tag", {{opacity:0, x:60}}, {{opacity:1, x:0, duration:0.35, ease:"power3.out"}}, {g_in + 0.4:.3f});
    tl.fromTo("#g-rig", {{rotation:0, y:0}}, {{rotation:-7, y:-16, duration:0.22, ease:"sine.inOut", yoyo:true, repeat:3, transformOrigin:"50% 90%"}}, {g_in + 0.55:.3f});
    tl.fromTo("#g-bob", {{y:0}}, {{y:-8, duration:1.1, ease:"sine.inOut", yoyo:true, repeat:{g_bob_rep}, immediateRender:false}}, {g_in + 1.5:.3f});
    tl.to("#g-tag", {{opacity:0, duration:0.2}}, {g_out - 0.45:.3f});
    tl.to("#g-slide", {{opacity:0, y:60, scale:0.7, duration:0.3, ease:"power2.in", transformOrigin:"50% 100%"}}, {g_out - 0.45:.3f});
    // しめのあいさつ：右に小さく出て、いっしょに手をふる
    tl.fromTo("#g-slide", {{opacity:0, x:260, y:60, scale:0.4}}, {{opacity:1, x:260, y:0, scale:0.66, duration:0.45, ease:"back.out(1.8)", transformOrigin:"50% 100%", immediateRender:false}}, {by_ + 0.05:.3f});
    tl.fromTo("#g-rig", {{rotation:6, y:0}}, {{rotation:-6, y:-10, duration:0.36, ease:"sine.inOut", yoyo:true, repeat:{max(1, int((TOTAL - by_ - 0.6) / 0.36) // 2 * 2 - 1)}, transformOrigin:"50% 90%", immediateRender:false}}, {by_ + 0.3:.3f});
    // 口パク・まばたき（主役の声の時刻から）
    const gfaces = {json.dumps([f"#gm{m}{b}" for m in (0, 1, 2) for b in (0, 1)])};
    const gmouth = [{",".join(gjs)}];
    for (const [t, id] of gmouth) {{ tl.set(gfaces.filter(f => f !== id), {{opacity:0}}, t); tl.set(id, {{opacity:1}}, t); }}""",
        """    #g-slide { position:absolute; left:375px; top:745px; width:330px; height:330px; }
    #g-bob, #g-rig { position:absolute; left:0; top:0; width:330px; height:330px; }
    .gface { position:absolute; left:0; top:0; width:330px; height:330px; image-rendering:pixelated; }
    #g-tag { position:absolute; left:712px; top:830px; width:270px; display:flex; flex-direction:column; align-items:flex-start; gap:10px; }
    #g-name { font-family:"RoundM"; color:#08101f; padding:6px 20px; border-radius:22px; line-height:1.3; white-space:nowrap; border:3px solid #08101f; }
    #g-voice { font-size:24px; color:#dfe8fb; background:rgba(4,7,15,0.78); padding:4px 14px; border-radius:14px; white-space:nowrap; }""")

    # --- 場面転換のワイプ
    WB = [round(s["start"] - 0.32, 3) for s in scenes[1:]]
    comp_file(PROJ, "wipes", "\n".join(f'    <div id="wipe{i}-a" class="wbar" style="background:var(--cyan);" data-layout-ignore></div><div id="wipe{i}-b" class="wbar" style="background:var(--navy);" data-layout-ignore></div>' for i in range(len(WB))),
              "    tl.set(\".wbar\", {x:-2600, rotation:18}, 0);\n" + "\n".join(
                  f'    tl.fromTo("#wipe{i}-a", {{x:-2400, rotation:18}}, {{x:2400, rotation:18, duration:0.62, ease:"power2.inOut", immediateRender:false}}, {ws:.3f});\n'
                  f'    tl.fromTo("#wipe{i}-b", {{x:-2600, rotation:18}}, {{x:2200, rotation:18, duration:0.62, ease:"power2.inOut", immediateRender:false}}, {ws + 0.04:.3f});' for i, ws in enumerate(WB)),
              "    .wbar { position:absolute; left:0; top:-400px; width:900px; height:2720px; }")

    # --- つかみ（hook.punch）：AIニュースの表紙にもなる場面
    # 2026-12-18 オーナー「冒頭がちゃんとしてないと伸びない」：1コマ目から文字・顔・吹き出しが全部見える形にする（YouTubeが1コマ目を一覧の絵に使うことがあり、前は背景だけだった）。飛び込みは小さな弾みだけ
    # 2026-12-06 決定「答えを先に、ドーンと」／2026-12-09 オーナー要望「掛け合い動画（黄色の放射線）と区別がつくように色を変える。
    #   AIの方はもう少しおふざけでいい。サムネに変化を」→ 曜日ごとに色を変えた斜めのしま模様＋「AIニュース」のシール＋タートルのつっこみ吹き出し
    PUNCH_END = 0
    if punch:
        pc = scenes[0]["beats"][0]["chunks"][0]
        PUNCH_END = round(max(pc["e"] + 0.3, 3.5), 3)   # 2026-12-18：つかみの大きな文字を長く残す（前は2.2秒。掛け合い動画は約5秒残っていて約10倍見られている）
        THEMES = [  # 曜日（月〜日）ごと。黄色（掛け合い動画の色）は使わない
            ("#1ec8e8", "#12a6c9", "#ffe14d"), ("#ff6fae", "#ff4b95", "#fff35c"), ("#3ed98a", "#1fbd70", "#fff35c"),
            ("#9b7bff", "#7b58f2", "#ffe14d"), ("#ff7a52", "#f45a32", "#fff35c"), ("#2fd1c0", "#16b2a2", "#ffe14d"),
            ("#4d7bff", "#2f5cf0", "#ffe14d")]
        c1, c2, acc = THEMES[d.weekday()] if not punch.get("colors") else punch["colors"]
        plines = punch["text"].split("/")
        psizes = [fit([x], 185 if punch.get("pre") else 215, 100, 930, "R") for x in plines]   # 前置きがある日は少し小さく（重なり防止）   # 行ごとに、横幅いっぱいの大きさ
        def pmark(x):
            return re.sub(r"\*\*(.+?)\*\*", r'<span class="pr">\1</span>', esc(x))
        prow = "".join(f'<div id="pl{k}" class="pl" style="font-size:{psizes[k]}px;">{pmark(x)}</div>' for k, x in enumerate(plines))
        pre = esc(punch.get("pre", ""))   # 2026-12-10：小さな前置き（例「え？まさかの…」）。サムネのキーワード集（資料/ai_video/サムネ_クリックされる言葉.md）を参考に
        if pre: prow = f'<div id="p-pre" class="ppre">{pre}</div>' + prow
        kick = esc(punch.get("kicker") or ("AIニュース" if sc["type"] != "staff" else "AI社員紹介"))
        bubble = esc(punch.get("bubble", ""))
        bsz = fit([bubble], 200, 90, 820, "R") if bubble else 0   # 2026-12-09 オーナー「吹き出しは倍くらい」
        face = punch.get("face", "surprise")
        if face not in REACTIONS: sys.exit(f"punch.face は {' / '.join(REACTIONS)} のどれか: {face}")
        reaction_head(os.path.join(PROJ, "assets", "img", "turtle_m0_b0.png"), face, os.path.join(PROJ, "assets", "img", f"react_{face}.png"))
        comp_file(PROJ, "punch", f"""    <div id="p-bg" class="clip" data-start="0" data-duration="{PUNCH_END:.3f}" data-track-index="0" data-layout-allow-overlap data-layout-allow-occlusion style="position:absolute;inset:0;">
      <div id="p-rays" data-layout-allow-overlap data-layout-allow-occlusion></div>
      <div id="p-dots" data-layout-allow-overlap data-layout-allow-occlusion></div>
      <div id="p-kick" data-layout-allow-overlap><span class="k1">{kick}</span><span class="k2">{d.month}/{d.day}</span></div>
      <div id="p-text" data-layout-allow-overlap>{prow}</div>
      <div id="p-burst" data-layout-allow-overlap data-layout-allow-occlusion></div>
      <img id="p-head" src="assets/img/react_{face}.png" />
      <div id="p-mark" data-layout-allow-overlap data-layout-allow-occlusion>{"!!" if face in ("surprise", "shock", "angry") else ("♪" if face in ("laugh", "love") else "!?")}</div>
      {f'<div id="p-bub" data-layout-allow-overlap style="font-size:{bsz}px;">{bubble}</div>' if bubble else ''}
    </div>""",
            "\n".join([f'    tl.fromTo("#p-rays", {{x:0}}, {{x:-170, duration:{PUNCH_END:.3f}, ease:"none"}}, 0);',
                       '    tl.fromTo("#p-kick", {scale:1.15, rotation:-7, opacity:1}, {scale:1, rotation:-7, opacity:1, duration:0.3, ease:"back.out(2.2)"}, 0);',
                       '    tl.fromTo("#p-head", {scale:0.85, rotation:-4, y:40}, {scale:1, rotation:-10, y:0, duration:0.32, ease:"back.out(2.2)"}, 0);',
                       f'    tl.to("#p-head", {{x:14, duration:0.05, yoyo:true, repeat:{max(1, int((PUNCH_END - 0.7) / 0.05) - 1)}, ease:"none"}}, 0.5);',
                       f'    tl.fromTo("#p-burst", {{scale:0.8, opacity:1}}, {{scale:1, opacity:1, duration:0.3, ease:"power3.out"}}, 0);',
                       f'    tl.fromTo("#p-burst", {{rotation:0}}, {{rotation:30, duration:{PUNCH_END:.3f}, ease:"none"}}, 0);',
                       '    tl.fromTo("#p-mark", {scale:0.7, rotation:0}, {scale:1, rotation:12, duration:0.25, ease:"back.out(3)"}, 0);']
                      + [f'    tl.fromTo("#pl{k}", {{scale:1.18, opacity:1}}, {{scale:1, opacity:1, duration:0.28, ease:"back.out(1.6)"}}, {0.04 * k:.3f});' for k in range(len(plines))]
                      + ([f'    tl.fromTo("#p-bub", {{scale:0.85, rotation:-4}}, {{scale:1, rotation:-4, duration:0.3, ease:"back.out(2.5)"}}, 0);'] if bubble else [])
                      + (['    tl.fromTo("#p-pre", {x:-30, opacity:1}, {x:0, opacity:1, duration:0.25, ease:"back.out(2)"}, 0.0);'] if pre else [])
                      + [f'    tl.to("#p-text", {{scale:1.04, duration:0.12, yoyo:true, repeat:1, ease:"power1.inOut"}}, 0.35);',
                         f'    tl.to("#p-bg", {{opacity:0, scale:1.08, duration:0.22, ease:"power2.in"}}, {PUNCH_END - 0.22:.3f});']),
            f"""    #p-bg {{ background:{c1}; overflow:hidden; }}
    #p-rays {{ position:absolute; left:-400px; top:-400px; width:2100px; height:2800px;
      background:repeating-linear-gradient(135deg, {c1} 0px, {c1} 60px, {c2} 60px, {c2} 120px); }}
    #p-dots {{ position:absolute; inset:0; background-image:radial-gradient(rgba(255,255,255,0.22) 7px, transparent 8px); background-size:44px 44px; }}
    #p-kick {{ position:absolute; left:50px; top:110px; transform:rotate(-7deg); transform-origin:left center; display:flex; align-items:center; gap:0; }}
    #p-kick .k1 {{ font-family:"RoundM"; font-size:64px; color:#10142a; background:{acc}; padding:6px 26px; border:7px solid #10142a; border-radius:18px 0 0 18px; }}
    #p-kick .k2 {{ font-family:"RoundM"; font-size:64px; color:#fff; background:#10142a; padding:6px 22px; border:7px solid #10142a; border-radius:0 18px 18px 0; }}
    #p-text {{ position:absolute; left:40px; right:40px; top:210px; height:740px; display:flex; flex-direction:column; justify-content:center; align-items:center; transform:rotate(-3deg); }}
    #p-burst {{ position:absolute; left:330px; top:1140px; width:1100px; height:1100px; border-radius:50%;
      background:repeating-conic-gradient(from 0deg, rgba(255,255,255,0.55) 0deg 7deg, transparent 7deg 20deg);
      -webkit-mask-image:radial-gradient(circle, #000 35%, transparent 70%); }}
    #p-head {{ position:absolute; left:360px; top:1260px; width:860px; height:503px; image-rendering:pixelated; transform-origin:50% 60%; }}
    #p-mark {{ position:absolute; left:880px; top:1170px; font-family:"RoundM"; font-size:170px; color:#ff3b3b; line-height:1;
      -webkit-text-stroke:18px #10142a; paint-order:stroke fill; }}
    #p-bub {{ position:absolute; left:30px; top:985px; padding:18px 44px; background:#fff; color:#10142a; font-family:"RoundM";
      border:8px solid #10142a; border-radius:70px; line-height:1.15; white-space:nowrap; transform:rotate(-6deg); box-shadow:0 10px 0 rgba(16,20,42,0.45); }}
    #p-bub::after {{ content:""; position:absolute; right:120px; bottom:-74px; border:34px solid transparent; border-top:46px solid #10142a; border-left-width:10px; }}
    .pl {{ font-family:"RoundM"; font-weight:800; color:#fff; line-height:1.12; white-space:nowrap; letter-spacing:-0.02em;
      -webkit-text-stroke:26px #10142a; paint-order:stroke fill; filter:drop-shadow(0 12px 0 rgba(16,20,42,0.45)); }}
    .pr {{ color:{acc}; -webkit-text-stroke:26px #10142a; paint-order:stroke fill; }}
    .ppre {{ font-family:"RoundM"; font-size:72px; color:#fff; background:#ff3b3b; padding:6px 30px; margin-bottom:18px; border:7px solid #10142a;
      border-radius:16px; transform:rotate(-2deg); white-space:nowrap; box-shadow:0 8px 0 rgba(16,20,42,0.45); }}""")

    def host(n, s_, e_, track, z, kind="graphics"):
        return (f'      <div id="{n}" data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="{s_:.3f}" '
                f'data-duration="{e_ - s_:.3f}" data-track-index="{track}" data-track-kind="{kind}" data-width="1080" data-height="1920" style="z-index:{z};"></div>')
    scene_hosts = "\n".join(host(s["name"], s["start"], s["end"], 1, 10) for s in scenes)
    open(os.path.join(PROJ, "index.html"), "w").write(f"""<!doctype html>
<html lang="ja">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      :root {{ {COLORS} }}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ margin:0; width:1080px; height:1920px; overflow:hidden; background:var(--navy); }}
      #root {{ position:relative; width:100%; height:100%; }}
      #bg {{ position:absolute; inset:0; }}
      #bg img {{ position:absolute; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
      <div id="bg" data-layout-ignore>
        <img id="bgimg" src="assets/img/bg.png" style="left:0;top:0;width:1080px;height:1920px;" />
        <img id="glow" src="assets/img/glow.png" style="left:90px;top:620px;width:900px;height:900px;" />
      </div>
{host("chrome", 0, TOTAL, 0, 5)}
{host("turtle", 0, TOTAL, 2, 20)}
{host("guest", 0, TOTAL, 5, 21) if G else ""}
{scene_hosts}
{host("captions", 0, TOTAL, 3, 30, "captions")}
{host("wipes", 0, TOTAL, 4, 40)}
{host("punch", 0, PUNCH_END, 9, 25) if PUNCH_END else ""}
      <audio id="voice" class="clip" src="assets/audio/voice.wav" data-start="0" data-duration="{TOTAL}" data-track-index="6" data-volume="1"></audio>
      <audio id="bgm" class="clip" src="assets/audio/bgm.wav" data-start="0" data-duration="{TOTAL}" data-track-index="7" data-volume="0.22"></audio>
      <audio id="sfx" class="clip" src="assets/audio/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="8" data-volume="1"></audio>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#glow", {{x:-60, y:0, scale:1}}, {{x:60, y:-40, scale:1.12, duration:{CUT / 2:.3f}, ease:"sine.inOut", yoyo:true, repeat:1}}, 0);
      tl.to("#glow", {{x:20, y:-20, scale:1.06, duration:{TOTAL - CUT - 0.02:.3f}, ease:"sine.inOut"}}, {CUT + 0.02:.3f});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""")
    write_wav(os.path.join(AUD, "sfx.wav"), sfx[:int(TOTAL * SR)])
    times["build"] = time.time() - t0
    log(f"② 場面組み立て {times['build']:.1f}秒（{PROJ}）")

    # 秒数表（場所ごとの版の最後の一言もここで確かめられるように、版の名前をつけて書く）
    rows = ["| 時間（秒） | 場面 | 話す人 | 字幕 | 速さ | 読み（VOICEVOXの読み） |", "|---|---|---|---|---|---|"]
    for s in scenes:
        for b in s["beats"]:
            for c in b["chunks"]:
                who_lab = "タートル" if c["who"] == "leader" else STAFF[c["who"]]["name"] + "（" + STAFF[c["who"]]["voice"]["name"] + "）"
                rows.append(f"| {c['s']:.2f}〜{c['e']:.2f} | {s['name']} | {who_lab} | {plain(c['sub']).replace('/', ' ')} | {c['speed']} | {c['kana']} |")
    hyou = (f"## 版：{V['label']}\n\n- 縦1080×1920・30fps・全体 {TOTAL} 秒・声 {CREDIT}（{voice_cfg['style']}・抑揚 {voice_cfg['intonation']}・高さ {voice_cfg['pitch']}） 速さ {speed}・つなぎ目 {CUT:.3f} 秒\n- 場面："
            + " / ".join(f"{s['name']} {s['start']:.2f}〜{s['end']:.2f}" for s in scenes) + "\n\n" + "\n".join(rows) + "\n")

    # チェック（場所ごとの版で共通の中身）
    if sc["type"] == "greeting":   # あいさつ動画は全体で 45 秒以内
        if TOTAL > T["max"]: warn.append(f"全体 {TOTAL} 秒は {T['max']} 秒を超えています（セリフを削る）")
    else:                          # 毎日の動画は本編（宣伝カードの前まで）が目安の範囲＋最後の部分
        main_len = round(cta["start"], 2)
        if main_len < T["min"] or main_len > T["max"]:
            warn.append(f"本編 {main_len} 秒は、この型の目安 {T['min']}〜{T['max']} 秒の外です（セリフを足す・削る）")
    if not (7.0 <= cd <= 12.0): warn.append(f"宣伝カード＋問い合わせ案内の長さ {cd:.2f} 秒（目安 8〜11 秒）")
    if TOTAL - cta["start"] > 16: warn.append(f"最後の部分（宣伝＋問い合わせ＋しめ）が {TOTAL - cta['start']:.1f} 秒と長め")
    if scenes[0]["vs"] > 0.3: warn.append("つかみの声の始まりが遅い")
    for it in (sc["items"] if sc["type"] not in ("greeting", "staff") else []):   # あいさつ・AI社員紹介（自社の実例）は出典URLなしでよい
        if not it.get("source_url"): warn.append(f"出典URLがありません: {it['headline']}")
    return dict(variant=variant, PROJ=PROJ, TOTAL=TOTAL, CUT=CUT, body_custom=body_custom, body_key=body_key, scenes=scenes, cta=cta, bye=bye, warn=warn, hyou=hyou,
                program=program, hook_head=hook_head, d=d, credit=CREDIT, times=times, speed=speed, voice_cfg=voice_cfg)


# ------------------------------------------------------------------ 場所ごとの文章（概要欄・キャプション・Xの投稿）
def x_count(s):
    """Xの文字数（日本語などは1文字=2、英数字・記号の一部は1、URLは23）。上限280。"""
    n = 0
    for part in re.split(r"(https?://\S+)", s):
        if re.match(r"https?://", part): n += 23; continue
        for ch in part:
            o = ord(ch)
            n += 1 if (o <= 4351 or 8192 <= o <= 8205 or 8208 <= o <= 8223 or 8242 <= o <= 8247) else 2
    return n

def sentences_upto(text, lo, hi):
    """文（。！？で区切る）を lo 字を超えるまでつなぐ（hi 字は超えない）。"""
    out = ""
    for snt in re.findall(r"[^。！？!?\n]+[。！？!?]?", text):
        snt = snt.strip()
        if not snt: continue
        if out and len(out) + len(snt) > hi: break
        out += snt
        if len(out) >= lo: break
    return out

def write_texts(sc, OUT, info, with_tiktok_x=False):
    d, program, hook_head, credit = info["d"], info["program"], info["hook_head"], info["credit"]
    sns = sc.get("sns", {})
    ai_note = "この動画は、タートルアドのAIチームが情報収集から台本・音声・映像まで作っています。"
    # --- YouTube 概要欄（今までの形のまま）
    srcs = [f"・{it['headline']}（{it.get('source_label', '').replace('出典：', '')}）\n  {it['source_url']}" for it in sc["items"] if it.get("source_url")]
    for it in sc["items"]:
        for u in it.get("source_urls_extra", []): srcs.append(f"  {u}")
    titles = sc.get("titles") or [f"{hook_head}｜{program} {d.month}/{d.day}"]
    title_txt = f"{sc['title']} #Shorts" if sc.get("title") else "\n".join(f"【タイトル案{k + 1}】{x} #Shorts" for k, x in enumerate(titles)) if len(titles) > 1 else f"【タイトル案】{titles[0]} #Shorts"
    src_txt = ("■ 出典\n" + "\n".join(srcs) + "\n\n") if srcs else ""
    tags = sc.get("hashtags", "#AIニュース #生成AI #中小企業 #タートルアド")
    desc = f"""{title_txt}

{CONTACT_BLOCK}

{sc.get('description_extra', '')}

{src_txt}{ai_note}
音声：{credit}

{tags}
"""
    open(os.path.join(OUT, "概要欄_youtube.txt"), "w").write(desc)
    open(os.path.join(OUT, "概要欄.txt"), "w").write(desc)   # 今までの名前（n8n の YouTube 自動投稿の手順が使う）。中身は 概要欄_youtube.txt と同じ

    # --- SNS 共通の材料（台本の "sns" で上書きできる）
    headline = sns.get("headline") or sc.get("title") or (titles[0] if titles else f"{hook_head}｜{program}")
    first_para = (sc.get("description_extra", "").split("\n\n")[0]).strip()
    body = sns.get("body") or first_para or hook_head
    short = sns.get("short") or sentences_upto(body, 40, 80) or hook_head
    src_names = sorted({it.get("source_label", "").replace("出典：", "") for it in sc["items"] if it.get("source_url") and it.get("source_label")})
    src_line = ("出典：" + "・".join(src_names)) if src_names and sc["type"] not in ("greeting", "staff") else ""
    def tagline(lst): return " ".join(x if x.startswith("#") else "#" + x for x in lst)
    extra_tag = {"weekday": "#AIニュース", "saturday": "#AI活用事例", "sunday": "#AIニュース", "greeting": "#はじめまして", "staff": "#AI社員"}[sc["type"]]
    warn = []

    # --- Instagram（リンクは押せないので貼らない）
    # 2026-12-12 オーナー決定（AI3人で検討→チェック役が審査）：Instagramのハッシュタグは上限5個（2025-12〜Instagramの仕様）。
    # 全国の経営者・個人事業主に届く5個に固定。台本の insta_hashtags があっても先頭5個までしか使わない。
    ig_tags = (sns.get("insta_hashtags") or ["#AI活用", "#生成AI", "#中小企業", "#個人事業主", "#業務効率化"])[:5]
    ig = "\n".join(x for x in [
        headline, "", body, "",
        "▼ くわしくはプロフィールのリンクから",
        "LINEでのご相談・お問い合わせも、プロフィールのリンクからどうぞ。",
        src_line,
        "", ai_note, f"音声：{credit}", "", tagline(ig_tags)] if x is not None)
    ig = re.sub(r"\n{3,}", "\n\n", ig).strip() + "\n"
    if len(ig) > 2200: warn.append(f"Instagramのキャプションが {len(ig)} 字（上限2200字）")
    if not (1 <= len(ig_tags) <= 5): warn.append(f"Instagramのハッシュタグが {len(ig_tags)} 個（5個まで）")
    open(os.path.join(OUT, "キャプション_instagram.txt"), "w").write(ig)

    if not with_tiktok_x:  # 2026-12-04 オーナー決定：TikTok・X はやめた
        return {"ig_len": len(ig.strip()), "ig_tags": len(ig_tags), "tt_len": 0, "x_count": 0, "warn": warn}

    # --- TikTok（短め・150字前後）
    tt_tags = sns.get("tiktok_hashtags") or ["#AI", "#生成AI", "#中小企業", "#AI活用", "#タートルアド"]
    def tiktok(sh):
        return "\n".join(x for x in [sns.get("tiktok_headline") or hook_head or headline, sh, "くわしくはプロフィールのリンクから",
                                     f"AIチームが制作／音声：{credit}", tagline(tt_tags)] if x) + "\n"
    tt = tiktok(short)
    if len(tt) > 190: tt = tiktok(sentences_upto(short, 20, 60))
    if len(tt.strip()) > 190: warn.append(f"TikTokのキャプションが {len(tt.strip())} 字と長め（150字前後に）")
    open(os.path.join(OUT, "キャプション_tiktok.txt"), "w").write(tt)

    # --- X（280カウント以内・リンク1つ・ハッシュタグ1〜2個）
    x_tags = sns.get("x_hashtags") or ["#生成AI", "#中小企業"]
    def xpost(head, sh):
        return "\n".join(x for x in [head, sh, "くわしくはこちら（LINEでのご相談も）", LINKS_URL,
                                     tagline(x_tags), f"※AIが制作／音声 {credit}"] if x)
    x_head = sns.get("x_headline") or headline
    x_body = sns.get("x_body") or short
    xt = xpost(x_head, x_body)
    if x_count(xt) > 280: xt = xpost(x_head, sentences_upto(x_body, 10, 40))
    if x_count(xt) > 280: xt = xpost(x_head, "")
    if x_count(xt) > 280: warn.append(f"Xの投稿が {x_count(xt)} カウント（上限280）。台本の sns.x_headline / x_body を短く")
    open(os.path.join(OUT, "投稿_x.txt"), "w").write(xt + "\n")
    return {"ig_len": len(ig.strip()), "ig_tags": len(ig_tags), "tt_len": len(tt.strip()), "x_count": x_count(xt), "warn": warn}


# ------------------------------------------------------------------ 書き出し・つなぐ
def hf_cmd():
    return ["node", HF_CLI] if os.path.exists(HF_CLI) else ["npx", "--yes", "hyperframes@0.9.72"]

def render(proj, out, q, logf, start=None, end=None):
    env = dict(os.environ, **TELEMETRY_OFF)
    cmd = hf_cmd() + ["render", "--quality", q, "-o", out]
    if start is not None: cmd += ["--start", f"{start:.4f}"]
    if end is not None: cmd += ["--end", f"{end:.4f}"]
    with open(logf, "a") as lf:
        lf.write(f"\n===== {' '.join(cmd)}  (cwd={proj})\n"); lf.flush()
        r = subprocess.run(cmd, cwd=proj, env=env, stdout=lf, stderr=subprocess.STDOUT)
    return r.returncode == 0 and os.path.exists(out)

def probe(p, entries, stream=None):
    cmd = ["ffprobe", "-v", "error"] + (["-select_streams", stream] if stream else []) + ["-show_entries", entries, "-of", "csv=p=0", p]
    return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()

def nframes(p):
    v = probe(p, "stream=nb_frames", "v:0")
    try: return int(v.split(",")[0])
    except Exception: return 0

def splice(head, tail, out, work):
    """本編（head）と最後の部分（tail）をつなぐ。映像はそのままつなぎ（再圧縮なし）、音はWAVでつないでから1回だけAACにする。"""
    hf_n = nframes(head)
    if not hf_n: return False
    lst = os.path.join(work, f"concat_{os.path.basename(out)}.txt")
    open(lst, "w").write(f"file '{head}'\nfile '{tail}'\n")
    hw, tw, aw = (os.path.join(work, x) for x in ("_head.wav", "_tail.wav", "_all.wav"))
    for src, dst in ((head, hw), (tail, tw)):
        if subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vn", "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s16le", dst]).returncode: return False
    def rd(p):
        with wave.open(p) as f: return np.frombuffer(f.readframes(f.getnframes()), np.int16).reshape(-1, 2)
    a, b = rd(hw), rd(tw)
    n_head = round(hf_n / FPS * SR)   # 本編の音は、本編の映像のコマ数ちょうどの長さにそろえる
    a = a[:n_head] if len(a) >= n_head else np.vstack([a, np.zeros((n_head - len(a), 2), np.int16)])
    allv = np.vstack([a, b])
    with wave.open(aw, "w") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes(allv.tobytes())
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", aw,
                        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-shortest", out])
    for x in (hw, tw, aw):
        if os.path.exists(x): os.remove(x)
    return r.returncode == 0 and os.path.exists(out)


# ------------------------------------------------------------------ メイン
def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    if not args: sys.exit(__doc__)
    t_begin = time.time(); times = {}
    spath = os.path.abspath(args[0]); OUT = os.path.dirname(spath)
    sc = load_script(spath)
    only = [v for f in flags if f.startswith("--only=") for v in f.split("=", 1)[1].split(",") if v]
    for v in only:
        if v not in VARIANTS: sys.exit(f"--only は {' / '.join(VARIANTS)} のどれか: {v}")
    # 2026-12-04 オーナー決定：TikTok・X はやめた → ふだんは YouTube版と Instagram版だけ
    vlist = [v for v in VARIANTS if (v in only) if only] or [v for v in VARIANTS if v != "x"]
    with_tx = "x" in vlist

    # ①② 声づくり・場面組み立て（場所ごと）
    t0 = time.time(); B = {}
    for k, v in enumerate(vlist):
        proj = os.path.join(OUT, "project" if v == "youtube" else f"project_{v}")
        B[v] = build(sc, OUT, v, proj, quiet=k > 0)
        log(f"  版 {VARIANTS[v]['label']}: 全体 {B[v]['TOTAL']} 秒（つなぎ目 {B[v]['CUT']:.3f} 秒）→ {proj}")
    times["voice+build"] = time.time() - t0
    first = B[vlist[0]]
    open(os.path.join(OUT, "秒数表.md"), "w").write(f"# 秒数表（{sc['date']} {first['program']}）\n\n" + "\n".join(B[v]["hyou"] for v in vlist))
    tx = write_texts(sc, OUT, first, with_tx)
    log(f"  文章：Instagram {tx['ig_len']}字・タグ{tx['ig_tags']}個" + (f" ／ TikTok {tx['tt_len']}字 ／ X {tx['x_count']}カウント（上限280）" if with_tx else ""))

    # ③ チェック
    t0 = time.time()
    report, warn = [], list(first["warn"]) + tx["warn"]
    for v in vlist:
        if B[v]["body_custom"]: warn.append(f"{VARIANTS[v]['label']} 版は本編の言葉を変えています（本編の書き出しが1回増えます）")
    env = dict(os.environ, **TELEMETRY_OFF)
    blocked = False
    for v in vlist:
        r = subprocess.run(hf_cmd() + ["check", "--json"], cwd=B[v]["PROJ"], env=env, capture_output=True, text=True)
        errs = None
        try:
            j = json.loads(r.stdout[r.stdout.index("{"):])
            open(os.path.join(OUT, "check.json" if v == "youtube" else f"check_{v}.json"), "w").write(json.dumps(j, ensure_ascii=False, indent=1))
            errs = sum(int(x.get("errorCount", 0)) for x in j.values() if isinstance(x, dict))
            if j.get("ok") is False and errs == 0: errs = 1
            wn = sum(int(x.get("warningCount", 0)) for x in j.values() if isinstance(x, dict))
            report.append(f"hyperframes check（{VARIANTS[v]['label']}）: ok={j.get('ok')} エラー {errs} / 注意 {wn}")
        except Exception:
            report.append(f"hyperframes check（{v}）の結果が読めません:\n" + (r.stdout[-2000:] + r.stderr[-2000:]))
        if errs is None or errs > 0 or r.returncode != 0: blocked = True
    times["check"] = time.time() - t0
    report += [f"注意: {w}" for w in warn] or ["注意: なし"]
    log("③ チェック\n  " + "\n  ".join(report))
    if blocked and "--force" not in flags:
        open(os.path.join(OUT, "チェック結果.txt"), "w").write("\n".join(report) + "\n")
        sys.exit("チェックでエラー。check.json を見て直すか、--force で書き出し。")
    if "--no-render" in flags:
        open(os.path.join(OUT, "チェック結果.txt"), "w").write("\n".join(report) + "\n（書き出しなし）\n")
        log(f"書き出しなしで終了（{time.time() - t_begin:.0f}秒）"); return

    # ④ 書き出し：本編は1回、最後の部分は場所ごと → つなぐ
    t0 = time.time()
    q = "draft" if "--draft" in flags else "delivery"
    work = os.path.join(OUT, "cache"); os.makedirs(work, exist_ok=True)
    logf = os.path.join(OUT, "render.log"); open(logf, "w").close()
    mp4s = {v: os.path.join(OUT, f"turtle_ai_{sc['date']}_{v}.mp4") for v in vlist}
    how = {}
    # 本編が同じ版どうし（本編の言葉・つなぎ目が同じ）をまとめ、本編は1回だけ書き出して、最後の部分だけ版ごとに書き出してつなぐ
    groups = {}
    for v in vlist: groups.setdefault((B[v]["body_key"], round(B[v]["CUT"], 4)), []).append(v)
    for gi, grp in enumerate(groups.values()):
        if len(grp) < 2 or "--full-each" in flags: continue
        b0_ = B[grp[0]]; CUT = b0_["CUT"]; head = os.path.join(work, f"head{gi}.mp4"); t1 = time.time()
        ok = render(b0_["PROJ"], head, q, logf, end=CUT)
        times[f"render_head{gi}"] = time.time() - t1
        log(f"④ 本編の書き出し（{'・'.join(VARIANTS[v]['label'] for v in grp)}）{times[f'render_head{gi}']:.0f}秒（0〜{CUT:.2f}秒）" + ("" if ok else " ← 失敗。1本ずつ書き出しに切りかえ"))
        for v in grp:
            if not ok: break
            t1 = time.time(); tail = os.path.join(work, f"tail_{v}.mp4")
            if render(B[v]["PROJ"], tail, q, logf, start=CUT) and splice(head, tail, mp4s[v], work):
                how[v] = "本編＋最後の部分をつないだ"
            times[f"render_tail_{v}"] = time.time() - t1
            log(f"   最後の部分（{VARIANTS[v]['label']}）{times[f'render_tail_{v}']:.0f}秒" + ("" if v in how else " ← 失敗。この版は最初から書き出し"))
    for v in vlist:
        if v in how: continue
        t1 = time.time()
        if os.path.exists(mp4s[v]): os.remove(mp4s[v])
        if not render(B[v]["PROJ"], mp4s[v], q, logf): sys.exit(f"書き出し失敗（{v}）。{logf} を見てください")
        how[v] = "最初から1本で書き出し"; times[f"render_full_{v}"] = time.time() - t1
        log(f"   {VARIANTS[v]['label']} を最初から書き出し {times[f'render_full_{v}']:.0f}秒")
    times["render"] = time.time() - t0

    # ⑤ 確認（長さ・音・確認コマ）
    t0 = time.time()
    for v in vlist:
        real = float(probe(mp4s[v], "format=duration") or 0); tot = B[v]["TOTAL"]
        ast = probe(mp4s[v], "stream=codec_name", "a")
        report.append(f"{os.path.basename(mp4s[v])}: {real:.2f} 秒（予定 {tot} 秒）・音声 {ast or 'なし ← 要確認'}・{how[v]}"
                      + ("" if abs(real - tot) < 0.2 else " ← ずれあり"))
    fdir = os.path.join(OUT, "確認コマ"); shutil.rmtree(fdir, ignore_errors=True); os.makedirs(fdir)
    def grab(mp4, ts, name):
        p = os.path.join(fdir, name)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ts:.3f}", "-i", mp4, "-frames:v", "1", p])
        return Image.open(p).convert("RGB") if os.path.exists(p) else None
    def sheet(ims, path, cols=4):
        tw, th = 270, 480; rows_n = math.ceil(len(ims) / cols)
        sh = Image.new("RGB", (cols * tw, rows_n * (th + 30)), (20, 20, 20)); dd = ImageDraw.Draw(sh)
        for k, (lab, im) in enumerate(ims):
            x, y = (k % cols) * tw, (k // cols) * (th + 30)
            if im: sh.paste(im.resize((tw, th)), (x, y + 30))
            dd.text((x + 8, y + 4), lab, fill=(255, 255, 255), font=font("B", 20))
        sh.save(path, quality=88)
    b0 = first; sc_, cta, bye, TOT = b0["scenes"], b0["cta"], b0["bye"], b0["TOTAL"]
    shots = [0.1, 1.2] + [round((b["s"] + b["e"]) / 2, 2) for s in sc_[1:-2] for b in s["beats"]] + [round(cta["start"] + 1.8, 2), round(cta["beats"][1]["s"] + 1.5, 2), round(bye["start"] + 0.9, 2), round(TOT - 0.15, 2)]
    m0 = mp4s[vlist[0]]
    sheet([(f"{ts:.2f}s", grab(m0, ts, f"{k:02d}_{ts:05.2f}s.png")) for k, ts in enumerate(shots)], os.path.join(fdir, "contact_sheet.jpg"))
    # 場所ごとの最後の部分の見くらべ（1行＝1つの版：つなぎ目の前・後／問い合わせ案内／しめ）
    cmp_ims = []
    for v in vlist:
        b = B[v]; c = b["CUT"]
        for lab, ts in (("つなぎ目の前", c - 1 / FPS), ("つなぎ目の後", c + 1 / FPS), ("問い合わせ", b["cta"]["beats"][1]["s"] + 1.8), ("しめ", b["bye"]["start"] + 0.9)):
            cmp_ims.append((f"{v} {lab}", grab(mp4s[v], ts, f"最後_{v}_{lab}.png")))
    sheet(cmp_ims, os.path.join(fdir, "最後_場所ごと.jpg"))
    # 表紙（2026-12-06 オーナー要望：Instagramのカバー・YouTubeのサムネに、冒頭のタイトルの場面を使う）
    # 冒頭1.5秒の場面（番組名・見出し・日付が全部出ている）を 表紙.jpg に書き出す。n8n が YouTube のサムネに使う
    # Instagram は n8n が thumb_offset=1500（同じ1.5秒の場面）で指定する。秒数を変えるときは両方そろえる
    COVER_SEC = 1.5
    cover = os.path.join(OUT, "表紙.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{COVER_SEC:.3f}", "-i", mp4s[vlist[0]], "-frames:v", "1", "-q:v", "2", cover])
    report.append(f"表紙: 表紙.jpg（{COVER_SEC}秒の場面）" + ("" if os.path.exists(cover) else " ← 作れませんでした"))
    times["verify"] = time.time() - t0
    total_t = time.time() - t_begin
    report.append("所要時間: " + " / ".join(f"{k} {v:.0f}秒" for k, v in times.items()) + f" / 合計 {total_t:.0f}秒")
    open(os.path.join(OUT, "チェック結果.txt"), "w").write("\n".join(report) + "\n")

    # 送るもの一覧（毎朝オーナーへまとめて送るときの一覧）
    files = [(os.path.basename(mp4s[v]), f"動画（{VARIANTS[v]['label']}用）") for v in vlist] + [
        ("概要欄_youtube.txt", "YouTube：1行目がタイトル、3行目からが概要欄"),
        ("キャプション_instagram.txt", "Instagramリール：そのまま貼る（リンクは貼らない。プロフィールのリンクへ案内）"),
    ] + ([("キャプション_tiktok.txt", "TikTok：そのまま貼る"),
        ("投稿_x.txt", f"X：そのまま貼る（{tx['x_count']}/280カウント）")] if with_tx else []) + [
        ("表紙.jpg", "表紙（YouTubeのサムネ・Instagramのカバーと同じ1.5秒の場面）"),
        ("確認コマ/contact_sheet.jpg", "場面ごとのコマ（見た目の確認）"),
        ("確認コマ/最後_場所ごと.jpg", "場所ごとの最後の部分の見くらべ")]
    lines = [f"# {sc['date']} 送るもの一覧（AI動画編集部）", ""]
    for f, what in files:
        p = os.path.join(OUT, f)
        size = f"{os.path.getsize(p) / 1e6:.1f}MB" if os.path.exists(p) and f.endswith(".mp4") else ""
        lines.append(f"- {f} {size} … {what}" + ("" if os.path.exists(p) else " ← まだありません"))
    lines += ["", f"プロフィール（Instagram）に入れる共通のリンク：{LINKS_URL}"]
    open(os.path.join(OUT, "送るもの一覧.txt"), "w").write("\n".join(lines) + "\n")
    log("⑤ 確認\n  " + "\n  ".join(report[-(len(vlist) + 1):]))
    log(f"完成: {OUT}\n" + "\n".join(f"  {mp4s[v]}" for v in vlist) + f"\n確認コマ: {fdir}/contact_sheet.jpg ・ 最後_場所ごと.jpg\n文章: 概要欄_youtube.txt / キャプション_instagram.txt" + (" / キャプション_tiktok.txt / 投稿_x.txt" if with_tx else ""))

if __name__ == "__main__":
    main()
