# 3案の「全身」「表情・口パク」「冒頭のコマ」と、比較シートをまとめて作る
# 使い方: python3 make_sheets.py
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import pen
import a_zure, b_bou, c_gekiga

HERE = os.path.dirname(os.path.abspath(__file__))
FONTD = "/home/user/fermat/資料/ai_video/fonts/"
F_BOLD = FONTD + "NotoSansJP-Bold.ttf"
F_ROUND = FONTD + "RoundedMplus1c-ExtraBold.ttf"
BEAR = Image.open("/home/user/kakeai/bear_design.png").convert("RGB")
BG = (250, 246, 236)
INK = (40, 32, 40)

STYLES = [
    dict(key="1", mod=a_zure, name="案1 ズレ顔らくがき", color=(232, 110, 40), crop=650,
         kai_label=["ふつう", "驚き（顔が崩壊）", "ドヤ顔（鼻がのびる）", "困り"],
         mina_label=["ふつう", "驚き（顔が崩壊）", "笑顔", "ジト目＋手刀"]),
    dict(key="2", mod=b_bou, name="案2 でか頭・棒人間", color=(130, 90, 190), crop=760,
         kai_label=["ふつう", "驚き（顔がタテにのびる）", "ドヤ顔", "困り"],
         mina_label=["ふつう", "驚き", "笑顔", "ジト目＋腕組み"]),
    dict(key="3", mod=c_gekiga, name="案3 ゆる⇄劇画", color=(30, 140, 130), crop=600,
         kai_label=["ふつう（ゆる）", "驚き（劇画に変身）", "ドヤ顔（ゆる）", "困り（ゆる）"],
         mina_label=["ふつう（ゆる）", "驚き（劇画）", "笑顔（ゆる）", "ツッコミ（劇画）"]),
]
EXPRS = ["normal", "surprise", "happy", "flat"]

_f = {}


def font(p, s):
    if (p, s) not in _f:
        _f[(p, s)] = ImageFont.truetype(p, s)
    return _f[(p, s)]


def T(d, xy, s, size, fill=INK, anchor="la", fp=F_BOLD, stroke=0, sf=(255, 255, 255)):
    d.text(xy, s, font=font(fp, size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf)


def trim(im):
    bb = im.getbbox()
    return im.crop(bb) if bb else im


# ---------- 各案の画像 ----------
def full_pair(st):
    m = st["mod"]
    k, n = m.kai("normal", 0), m.mina("normal", 0)
    W = 1200
    im = Image.new("RGB", (W, k.height + 120), BG)
    im.paste(k, (40, 60), k)
    im.paste(n, (W - 40 - n.width, 60), n)
    d = ImageDraw.Draw(im)
    T(d, (40 + k.width / 2, 30), "カイ（ボケ）", 40, anchor="mm")
    T(d, (W - 40 - n.width / 2, 30), "ミナ（ツッコミ）", 40, anchor="mm")
    return im


def expr_sheet(st):
    m, ch = st["mod"], st["crop"]
    cw = 600
    rows = [("カイ", m.kai, st["kai_label"]), ("ミナ", m.mina, st["mina_label"])]
    H = 2 * (ch + 70) + 70 + int(ch * 0.5) + 60
    im = Image.new("RGB", (cw * 4, H), BG)
    d = ImageDraw.Draw(im)
    y = 0
    for who, f, labels in rows:
        for i, e in enumerate(EXPRS):
            c = f(e, 1 if e != "flat" else 0)
            c = c.crop((0, 0, cw, ch))
            im.paste(c, (cw * i, y + 60), c)
            T(d, (cw * i + cw / 2, y + 30), f"{who}：{labels[i]}", 34, anchor="mm")
        y += ch + 70
    # 口パク3段（ふつうの顔）
    T(d, (20, y + 20), "口パク3段階（閉じ・半開き・開き）", 34)
    sw = cw // 2
    for j, f in enumerate((m.kai, m.mina)):
        for mo in range(3):
            c = f("normal", mo).crop((0, 0, cw, ch))
            c = c.resize((sw, int(ch * sw / cw)), Image.LANCZOS)
            x = j * cw * 2 + mo * (sw + 40) + 40
            im.paste(c, (x, y + 70), c)
    return im


def coma(st):
    """冒頭のコマ（render.py の VARIANT D と同じ作り。文字が着地した後の1枚）"""
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), (255, 214, 40))
    d = ImageDraw.Draw(im, "RGBA")
    cx0, cy0, t = 540, 640, 1.0
    for k in range(48):
        a = k * math.pi / 24 + t * 0.4
        d.polygon([(cx0 + 380 * math.cos(a), cy0 + 380 * math.sin(a)), (cx0 + 2400 * math.cos(a - 0.035), cy0 + 2400 * math.sin(a - 0.035)),
                   (cx0 + 2400 * math.cos(a + 0.035), cy0 + 2400 * math.sin(a + 0.035))], fill=(255, 255, 255, 150) if k % 2 else (255, 150, 0, 120))
    ph = BEAR.crop((0, 60, 1080, 1540)).crop((40, 80, 1040, 1400)).resize((640, 845), Image.LANCZOS)
    card = Image.new("RGBA", (640 + 36, 845 + 36), (255, 255, 255, 255))
    card.paste(ph, (18, 18))
    card = card.rotate(-3, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
    sh.putalpha(card.split()[3].point(lambda v: v * 0.35))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    im.paste((0, 0, 0), (int(cx0 - card.width / 2 + 10), int(cy0 - card.height / 2 + 18)), sh)
    im.paste(card, (int(cx0 - card.width / 2), int(cy0 - card.height / 2)), card)
    d = ImageDraw.Draw(im, "RGBA")
    T(d, (cx0 - 190, cy0 - 400), "※写真はAIで作成", 28, (90, 80, 80), "lm", stroke=4)
    ax, ay = 900, 330
    d.line([(ax + 40, ay - 70), (ax - 150, ay + 110)], fill=(230, 30, 30), width=34)
    d.polygon([(ax - 210, ay + 170), (ax - 95, ay + 150), (ax - 190, ay + 55)], fill=(230, 30, 30))
    # 驚いたカイ（大きく描いて、右下から飛び込む）
    pen.OUT = 1.35
    k = st["mod"].kai("surprise", 2)
    pen.OUT = 1.0
    k = k.rotate(-8, resample=Image.BICUBIC, expand=True)
    bb = k.getbbox()
    top = bb[1]
    im.paste(k, (int(770 - k.width / 2), int(1215 - top)), k)
    d = ImageDraw.Draw(im, "RGBA")
    T(d, (1000, 1380), "!!", 140, (230, 30, 30), "mm", F_ROUND, 12)
    # 大きな文字
    layer = Image.new("RGBA", (W, 760), (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    dl.text((W / 2, 150), "しろくまの写真が", font=font(F_ROUND, 112), fill=(255, 255, 255), stroke_width=16, stroke_fill=(30, 20, 30), anchor="mm")
    dl.text((W / 2, 440), "動いた!?", font=font(F_ROUND, 262), fill=(230, 30, 30), stroke_width=36, stroke_fill=(30, 20, 30), anchor="mm")
    dl.text((W / 2, 440), "動いた!?", font=font(F_ROUND, 262), fill=(255, 235, 60), stroke_width=14, stroke_fill=(230, 30, 30), anchor="mm")
    im.paste(layer, (0, 1020 - 380), layer)
    # シリーズ名
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((40, 120, 760, 196), 38, fill=(30, 30, 40, 215))
    T(d, (64, 158), "カイとミナの鹿児島AIてげてげ日記", 34, (255, 255, 255), "lm", F_ROUND)
    d.rounded_rectangle((630, 132, 744, 184), 26, fill=(255, 205, 40, 255))
    T(d, (687, 158), "Day1", 34, INK, "mm", F_ROUND)
    return im


# ---------- 比較シート ----------
NOTES = {
    "1": ["良い点：らくがき感が一番強く「わざと」が伝わる。驚きで目と口が顔からはみ出す",
          "弱い点：線がガタガタなので、きれい好きな人には雑に見えるおそれ",
          "動かしやすさ：○（顔の形が毎回少しゆれるので、線のプルプル効果も出せる）"],
    "2": ["良い点：遠目・小さい画面でも一番見分けやすい。作るのも一番速い",
          "弱い点：体が棒なので、手の動き（指さし・手刀）が伝わりにくい",
          "動かしやすさ：◎（目と口と腕の棒を替えるだけ）"],
    "3": ["良い点：ふだんとのギャップで一番笑いが取れる。驚き・ツッコミが強く記憶に残る",
          "弱い点：劇画の顔は線が多く、小さい画面だとつぶれやすい。使いすぎると飽きる",
          "動かしやすさ：○（ゆる顔は簡単。劇画顔は口パクを歯の形で作る）"],
}


def compare(parts):
    W = 2400
    pad = 40
    blocks = []
    for st in STYLES:
        fp, ex, cm = parts[st["key"]]
        cm_h = 1000
        cm_s = cm.resize((int(cm.width * cm_h / cm.height), cm_h), Image.LANCZOS)
        fp_s = fp.resize((520, int(fp.height * 520 / fp.width)), Image.LANCZOS)
        ex_w = W - cm_s.width - fp_s.width - pad * 4
        ex_s = ex.resize((ex_w, int(ex.height * ex_w / ex.width)), Image.LANCZOS)
        body_h = max(cm_h, fp_s.height, ex_s.height)
        h = 100 + body_h + 270
        b = Image.new("RGB", (W, h), (255, 255, 255))
        d = ImageDraw.Draw(b)
        d.rectangle((0, 0, W, 90), fill=st["color"])
        T(d, (pad, 45), st["name"], 56, (255, 255, 255), "lm")
        T(d, (pad + fp_s.width / 2, 110), "全身（ふつう）", 30, st["color"], "ma")
        b.paste(fp_s, (pad, 150))
        T(d, (pad * 2 + fp_s.width + ex_s.width / 2, 110), "表情4つ＋口パク", 30, st["color"], "ma")
        b.paste(ex_s, (pad * 2 + fp_s.width, 150))
        T(d, (W - pad - cm_s.width / 2, 110), "動画の冒頭のコマ", 30, st["color"], "ma")
        b.paste(cm_s, (W - pad - cm_s.width, 150))
        y = 150 + body_h + 30
        for i, line in enumerate(NOTES[st["key"]]):
            T(d, (pad, y + i * 60), line, 40)
        blocks.append(b)
    head_h, foot_h = 200, 230
    H = head_h + sum(b.height + 30 for b in blocks) + foot_h
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    T(d, (pad, 40), "カイとミナ 崩しキャラ案（思いっきり崩した3案）", 76)
    T(d, (pad, 140), "カイ＝ボケ（オレンジ・ツンツン頭）／ミナ＝ツッコミ（水色・黒髪）　2026-11-30 試作　すべてコードで描画（AI画像なし）", 36, (110, 100, 100))
    y = head_h
    for b in blocks:
        im.paste(b, (0, y))
        y += b.height + 30
    d.rectangle((0, y, W, H), fill=(255, 240, 220))
    T(d, (pad, y + 40), "おすすめ：案3 ゆる⇄劇画（次点：案1）", 64, (200, 60, 30))
    T(d, (pad, y + 130), "ふだんは見やすいゆる顔、ここぞの驚き・ツッコミだけ劇画に崩す → 冒頭1秒の「止める力」が一番強い", 38)
    return im


if __name__ == "__main__":
    parts = {}
    for st in STYLES:
        k = st["key"]
        fp, ex, cm = full_pair(st), expr_sheet(st), coma(st)
        fp.save(os.path.join(HERE, f"案{k}_全身.png"))
        ex.save(os.path.join(HERE, f"案{k}_表情と口パク.png"))
        cm.save(os.path.join(HERE, f"案{k}_冒頭コマ.png"))
        parts[k] = (fp, ex, cm)
    c = compare(parts)
    c.save(os.path.join(HERE, "崩しキャラ案_比較.png"))
    c.resize((1200, int(c.height * 1200 / c.width)), Image.LANCZOS).save("/tmp/claude-0/-home-user-turtlead-reels/dc061bd9-c4a7-597d-9b15-9f5eefe4b0df/scratchpad/cmp_small.jpg", quality=85)
    print(c.size)
