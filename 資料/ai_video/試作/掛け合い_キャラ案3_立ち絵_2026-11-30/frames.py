# 動画の画面での見え方：①冒頭コマ（render.py VARIANT=="D" と同じ作り）②会話コマ（ゆっくり型に左右に立つ）
import math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
FONTD = "/home/user/fermat/資料/ai_video/fonts/"
F_BOLD = FONTD + "NotoSansJP-Bold.ttf"
F_ROUND = FONTD + "RoundedMplus1c-ExtraBold.ttf"
BEAR = Image.open("/home/user/kakeai/bear_design.png").convert("RGB")
HERE = os.path.dirname(os.path.abspath(__file__))


def font(p, s):
    return ImageFont.truetype(p, s)


def bear(size):
    return BEAR.crop((0, 60, 1080, 1540)).crop((40, 80, 1040, 1400)).resize(size, Image.LANCZOS)


def framed(im, photo, cx, cy, border=16, rot=0):
    w, h = photo.size
    card = Image.new("RGBA", (w + border * 2, h + border * 2), (255, 255, 255, 255))
    card.paste(photo, (border, border))
    if rot:
        card = card.rotate(rot, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
    sh.putalpha(card.split()[3].point(lambda v: v * 0.35))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    im.paste((0, 0, 0), (int(cx - card.width / 2 + 10), int(cy - card.height / 2 + 18)), sh)
    im.paste(card, (int(cx - card.width / 2), int(cy - card.height / 2)), card)


def fit(sp, h):
    return sp.resize((int(sp.width * h / sp.height), h), Image.LANCZOS)


def put(im, sp, cx, by, rot=0):
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    im.paste(sp, (int(cx - sp.width / 2), int(by - sp.height)), sp)


def series(d):
    d.rounded_rectangle((40, 120, 760, 196), 38, fill=(30, 30, 40, 215))
    d.text((64, 158), "カイとミナの鹿児島AIてげてげ日記", font=font(F_ROUND, 34), fill=(255, 255, 255), anchor="lm")
    d.rounded_rectangle((630, 132, 744, 184), 26, fill=(255, 205, 40))
    d.text((687, 158), "Day1", font=font(F_ROUND, 34), fill=(40, 30, 40), anchor="mm")


def opening(kai_surprise, kai_h=1000, kai_cx=790, kai_by=1960):
    """冒頭コマ（約0.6秒目）：黄色地・集中線・動く写真・大文字ドーン・カイの驚き顔"""
    im = Image.new("RGB", (W, H), (255, 214, 40))
    d = ImageDraw.Draw(im, "RGBA")
    cx0, cy0 = 540, 640
    for k in range(48):
        a = k * math.pi / 24 + 0.2
        d.polygon([(cx0 + 380 * math.cos(a), cy0 + 380 * math.sin(a)), (cx0 + 2400 * math.cos(a - 0.035), cy0 + 2400 * math.sin(a - 0.035)),
                   (cx0 + 2400 * math.cos(a + 0.035), cy0 + 2400 * math.sin(a + 0.035))], fill=(255, 255, 255, 150) if k % 2 else (255, 150, 0, 120))
    framed(im, bear((640, 845)), cx0, cy0, 18, rot=-3)
    d.text((cx0 - 190, cy0 - 400), "※写真はAIで作成", font=font(F_BOLD, 28), fill=(90, 80, 80), stroke_width=4, stroke_fill=(255, 255, 255), anchor="lm")
    ax, ay = 900, 330
    d.line([(ax + 40, ay - 70), (ax - 150, ay + 110)], fill=(230, 30, 30), width=34)
    d.polygon([(ax - 210, ay + 170), (ax - 95, ay + 150), (ax - 190, ay + 55)], fill=(230, 30, 30))
    put(im, fit(kai_surprise, kai_h), kai_cx, kai_by, rot=-8)
    d = ImageDraw.Draw(im, "RGBA")
    d.text((1010, 1300), "!!", font=font(F_ROUND, 150), fill=(230, 30, 30), stroke_width=12, stroke_fill=(255, 255, 255), anchor="mm")
    layer = Image.new("RGBA", (W, 760), (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    dl.text((W / 2, 150), "しろくまの写真が", font=font(F_ROUND, 112), fill=(255, 255, 255), stroke_width=16, stroke_fill=(30, 20, 30), anchor="mm")
    dl.text((W / 2, 440), "動いた!?", font=font(F_ROUND, 262), fill=(230, 30, 30), stroke_width=36, stroke_fill=(30, 20, 30), anchor="mm")
    dl.text((W / 2, 440), "動いた!?", font=font(F_ROUND, 262), fill=(255, 235, 60), stroke_width=14, stroke_fill=(230, 30, 30), anchor="mm")
    im.paste(layer, (0, 1020 - 380), layer)
    series(d)
    return im


def talk(kai_sp, mina_sp, h=640, by=1900, pair=None):
    """会話コマ：ゆっくり解説のように左右の下に2人。真ん中に写真と字幕"""
    im = Image.new("RGB", (W, H), (236, 248, 240))
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(-120, H + 120, 120):
        for x in range(-120, W + 120, 120):
            xx = x + (60 if (y // 120) % 2 else 0)
            d.ellipse((xx - 12, y - 12, xx + 12, y + 12), fill=(255, 255, 255, 140))
    d.rectangle((0, H - 470, W, H), fill=(200, 232, 214))
    d.text((W / 2, 300), "写真1枚 → 動く投稿に", font=font(F_ROUND, 70), fill=(20, 130, 90), stroke_width=10, stroke_fill=(255, 255, 255), anchor="mm")
    framed(im, bear((470, 620)), W / 2, 690, 14)
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((70, 1030, 1010, 1180), 30, fill=(255, 255, 255), outline=(38, 184, 152), width=10)
    d.text((W / 2, 1105), "AIで写真1枚から動画に！", font=font(F_BOLD, 68), fill=(30, 30, 40), anchor="mm")
    d.rounded_rectangle((820, 1000, 980, 1054), 26, fill=(38, 184, 152))
    d.text((900, 1027), "ミナ", font=font(F_ROUND, 34), fill=(255, 255, 255), anchor="mm")
    if pair is not None:
        put(im, pair, W / 2, by)
    else:
        put(im, fit(kai_sp, h), 270, by)
        put(im, fit(mina_sp, h), 810, by)
    series(d)
    d.text((48, 222), "※フィクションです", font=font(F_BOLD, 30), fill=(70, 60, 60), stroke_width=5, stroke_fill=(255, 255, 255), anchor="lm")
    return im
