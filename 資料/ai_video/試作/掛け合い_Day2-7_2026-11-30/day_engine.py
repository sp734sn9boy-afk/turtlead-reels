# 掛け合いショート Day2〜7 を台本ファイル（days/dayN.json）から作る
# 型は Day1（D版）と同じ：サムネ風の冒頭ドーン／セリフ1つ＝1場面／話し終わってから次の人／最後に案内2秒
import json, math, os, subprocess, sys, wave, urllib.request, urllib.parse
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import b2_anime

W, H, FPS = 1080, 1920, 30
B = os.path.dirname(os.path.abspath(__file__))
FONTD = "/home/user/fermat/資料/ai_video/fonts/"
F_BOLD = FONTD + "NotoSansJP-Bold.ttf"
F_ROUND = FONTD + "RoundedMplus1c-ExtraBold.ttf"
COL = {"kai": (255, 120, 20), "mina": (40, 140, 210)}
SPK = {("kai", "normal"): 12, ("kai", "wai"): 32, ("mina", "normal"): 8}
CTA = [{"who": "kai", "sub": "作りたい人は", "read": "つくりたい人は", "speed": 1.15},
       {"who": "mina", "sub": "turtle adまで。", "read": "タートル、アドまで。", "speed": 1.1}]

_font = {}


def font(p, s):
    if (p, s) not in _font:
        _font[(p, s)] = ImageFont.truetype(p, s)
    return _font[(p, s)]


def text(d, xy, s, size, fill, stroke=(255, 255, 255), sw=0, anchor="mm", fp=F_BOLD, spacing=10):
    d.multiline_text(xy, s, font=font(fp, size), fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor,
                     align="center", spacing=spacing)


# ---------- 声 ----------
_op = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def vv(path, data=None):
    r = urllib.request.Request("http://localhost:50021" + path, data=json.dumps(data).encode() if data is not None else None,
                               method="POST", headers={"Content-Type": "application/json"})
    return _op.open(r).read()


def make_voice(line, out):
    sid = SPK[(line["who"], line.get("style", "normal"))]
    read = line.get("read", line["sub"].replace("/", ""))
    q = json.loads(vv(f"/audio_query?speaker={sid}&text=" + urllib.parse.quote(read)))
    for ap in q["accent_phrases"]:  # 「てげてげ」は平板（2026-11-30 代表決定：聞き比べ1番）
        ms = ap["moras"]
        if "".join(m["text"] for m in ms[:4]) == "テゲテゲ":
            hi = max(m["pitch"] for m in ms)
            for j, m in enumerate(ms):
                m["pitch"] = hi - 0.38 if j == 0 else hi
    for ap in q["accent_phrases"]:  # 「タートルアド」は「タートル」で少し区切る（2026-11-30 代表）
        if "".join(m["text"] for m in ap["moras"]) in ("タートル", "タアトル") and ap.get("pause_mora"):
            ap["pause_mora"]["vowel_length"] = 0.09
    q["speedScale"] = line.get("speed", 1.2 if line["who"] == "mina" else 1.25)
    q["intonationScale"] = 1.4 if line["who"] == "kai" else 1.2
    q["prePhonemeLength"] = 0.03
    q["postPhonemeLength"] = 0.06
    open(out, "wb").write(vv(f"/synthesis?speaker={sid}", q))


def load_wav(p):
    with wave.open(p) as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return a, sr


# ---------- キャラ（案B改：立ち絵1枚＋目と口だけ差し替え） ----------
_char = {}


def char(who, kind, mouth, n):
    blink = (n + (0 if who == "kai" else 47)) % 95 < 4
    k = (who, kind, mouth, blink)
    if k not in _char:
        kw = {"kai": ("normal", 0, False), "mina": ("normal", 0, False)}
        kw[who] = (kind, mouth, blink)
        im = b2_anime.one(who, **kw)
        bb = im.getbbox()
        im = im.crop((bb[0], bb[1], bb[2], im.height))
        sc = 900 / im.height
        _char[k] = im.resize((int(im.width * sc), 900), Image.LANCZOS)
    return _char[k]


def paste(im, sp, cx, by, scale=1.0, rot=0):
    if scale != 1.0:
        sp = sp.resize((int(sp.width * scale), int(sp.height * scale)), Image.LANCZOS)
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    im.paste(sp, (int(cx - sp.width / 2), int(by - sp.height)), sp)


# ---------- 小道具 ----------
_img = {}


def img(name):
    if name not in _img:
        _img[name] = Image.open(os.path.join(B, "props", name)).convert("RGB")
    return _img[name]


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


def phone(chat, size=(620, 860), dark=False, title="AIチャット", reveal=99):
    """スマホのチャット画面をコードで描く。chat=[{"from":"me"/"ai","text":...,"red":bool}]"""
    w, h = size
    p = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle((0, 0, w, h), 56, fill=(25, 25, 32))
    bgc = (24, 28, 44) if dark else (246, 247, 250)
    d.rounded_rectangle((18, 18, w - 18, h - 18), 42, fill=bgc)
    d.rectangle((18, 60, w - 18, 130), fill=(40, 46, 70) if dark else (255, 255, 255))
    text(d, (w / 2, 96), title, 32, (230, 230, 240) if dark else (40, 40, 50), anchor="mm")
    y = 160
    for i, m in enumerate(chat[:reveal]):
        me = m["from"] == "me"
        f = font(F_BOLD, m.get("size", 40))
        s = m["text"]
        bb = d.multiline_textbbox((0, 0), s, font=f, spacing=8)
        bw, bh = bb[2] + 44, bb[3] + 34
        x0 = w - 40 - bw if me else 40
        col = (90, 200, 120) if me else ((60, 66, 96) if dark else (255, 255, 255))
        if m.get("red"):
            col = (230, 40, 40)
        d.rounded_rectangle((x0, y, x0 + bw, y + bh), 26, fill=col, outline=None if me else (210, 210, 220), width=0 if me else 2)
        tc = (255, 255, 255) if (me or dark or m.get("red")) else (30, 30, 40)
        d.multiline_text((x0 + 22, y + 14), s, font=f, fill=tc, spacing=8)
        if not me:
            text(d, (x0 + 4, y - 6), m.get("name", "AI"), 22, (140, 140, 160), anchor="lb")
        y += bh + 34
    return p


def flyer(style, t, size=(600, 820)):
    w, h = size
    p = Image.new("RGB", (w, h), (255, 255, 250))
    d = ImageDraw.Draw(p)
    if style == "bad":  # 文字だらけで大げさ
        d.rectangle((0, 0, w, h), fill=(255, 245, 120))
        for k in range(14):
            a = k * math.pi / 7
            d.polygon([(w / 2, 300), (w / 2 + 900 * math.cos(a), 300 + 900 * math.sin(a)), (w / 2 + 900 * math.cos(a + 0.2), 300 + 900 * math.sin(a + 0.2))], fill=(255, 200, 60))
        text(d, (w / 2, 150), "宇宙一の\nパフェ!!", 92, (230, 20, 20), (255, 255, 255), 10, fp=F_ROUND)
        text(d, (w / 2, 400), "地球最後の日まで\n半額!!!", 66, (20, 20, 160), (255, 255, 255), 8, fp=F_ROUND)
        for k, s in enumerate(["★超絶★神★伝説★", "今だけ!今だけ!今だけ!", "限定!最強!奇跡の味!", "※宇宙は含みません"]):
            text(d, (w / 2, 560 + k * 60), s, 34, (60, 30, 30))
    else:  # 「誰に・何を・いつまで」
        ph = img("parfait.png").resize((w - 80, w - 80), Image.LANCZOS)
        p.paste(ph, (40, 150))
        text(d, (w / 2, 70), "子育て中のご家族へ", 46, (40, 120, 60), fp=F_ROUND)
        text(d, (w / 2, h - 120), "いちごパフェ\n今月末まで 半額", 50, (220, 40, 80), (255, 255, 255), 6, fp=F_ROUND)
    return p


def draw_prop(im, pr, t, cx=540, cy=640, big=False):
    """場面の小道具を描く。t=その場面の中での秒"""
    if not pr:
        return
    k = pr["type"]
    sc = 1.15 if big else 1.0
    if k == "image":
        base = img(pr["file"])
        s = int(pr.get("size", 600) * sc)
        ph = base.resize((s, int(s * base.height / base.width)), Image.LANCZOS)
        anim = pr.get("anim", "")
        rot = 0
        if anim == "zoom":
            z = 1 + 0.08 * min(1, t / 1.5)
            ph = ph.resize((int(ph.width * z), int(ph.height * z)), Image.LANCZOS)
        if anim == "bounce":
            cy -= abs(math.sin(t * 6)) * 30
        if anim == "wobble":
            rot = math.sin(t * 9) * 4
        framed(im, ph, cx, cy, 14, rot=rot or pr.get("rot", -2))
        if pr.get("ai_note", True):
            d = ImageDraw.Draw(im)
            text(d, (cx + ph.width / 2 - 10, cy + ph.height / 2 + 34), "※画像はAIで作成", 26, (90, 80, 80), (255, 255, 255), 4, "rm")
    elif k == "phone":
        reveal = pr.get("reveal_from", 99)
        if "reveal_every" in pr:
            reveal = 1 + int(t / pr["reveal_every"])
        p = phone(pr["chat"], dark=pr.get("dark", False), title=pr.get("title", "AIチャット"), reveal=reveal)
        if big:
            p = p.resize((int(p.width * 0.78), int(p.height * 0.78)), Image.LANCZOS)
            cy -= 100
        else:
            p = p.resize((int(p.width * 0.95), int(p.height * 0.95)), Image.LANCZOS)
        im.paste(p, (int(cx - p.width / 2), int(cy - p.height / 2)), p)
        if pr.get("heartbreak") and t > pr["heartbreak"]:
            d = ImageDraw.Draw(im)
            u = min(1, (t - pr["heartbreak"]) / 0.25)
            hx, hy, r = cx + p.width / 2 + 40, cy - p.height / 2 + 60, 90
            for side in (-1, 1):
                off = side * 30 * u
                pts = [(hx + off, hy + r * 0.9), (hx - side * r * 1.05 + off, hy - r * 0.1), (hx - side * r * 0.55 + off, hy - r * 0.75), (hx + off, hy - r * 0.35)]
                d.polygon(pts, fill=(235, 50, 80), outline=(255, 255, 255), width=6)
            d.line([(hx, hy - r * 0.35), (hx - 20, hy), (hx + 15, hy + 30), (hx, hy + r * 0.9)], fill=(255, 255, 255), width=10)
    elif k == "flyer":
        f = flyer(pr["style"], t)
        if pr.get("crumple") is not None and t > pr["crumple"]:
            u = min(1, (t - pr["crumple"]) / 0.6)
            s = 1 - 0.8 * u
            f = f.resize((max(20, int(f.width * s)), max(20, int(f.height * s * (1 - 0.3 * u)))), Image.LANCZOS)
            f = f.convert("RGBA").rotate(u * 220, expand=True, resample=Image.BICUBIC)
            tx, ty = cx + 260 * u, cy + 260 * u * u
            d = ImageDraw.Draw(im)
            d.polygon([(cx + 180, cy + 300), (cx + 340, cy + 300), (cx + 320, cy + 470), (cx + 200, cy + 470)], fill=(110, 120, 130), outline=(40, 40, 50), width=6)
            im.paste(f, (int(tx - f.width / 2), int(ty - f.height / 2)), f)
        else:
            f = f.resize((int(f.width * 0.8 * sc), int(f.height * 0.8 * sc)), Image.LANCZOS)
            framed(im, f, cx, cy, 10, rot=-2)
            if pr["style"] == "good":
                text(ImageDraw.Draw(im), (cx + f.width / 2 - 10, cy + f.height / 2 + 34), "※写真はAIで作成", 26, (90, 80, 80), (255, 255, 255), 4, "rm")
    elif k == "board":  # 教室の黒板（コードで描く）。eraser="fly" で黒板消しが飛んでくる
        w0, h0 = int(760 * sc), int(520 * sc)
        bd = Image.new("RGBA", (w0, h0), (0, 0, 0, 0))
        dd = ImageDraw.Draw(bd)
        dd.rounded_rectangle((0, 0, w0, h0), 18, fill=(150, 100, 60))
        dd.rectangle((22, 22, w0 - 22, h0 - 60), fill=(36, 92, 64))
        dd.rectangle((10, h0 - 52, w0 - 10, h0 - 34), fill=(120, 80, 45))
        if pr.get("text"):
            text(dd, (w0 / 2, (h0 - 60) / 2 + 10), pr["text"], 70, (245, 245, 235), anchor="mm", fp=F_ROUND)
        im.paste(bd, (int(cx - w0 / 2), int(cy - h0 / 2)), bd)
        d = ImageDraw.Draw(im)
        if pr.get("eraser"):
            u = min(1, t / 0.45) if pr["eraser"] == "fly" else 1
            ex = cx + w0 / 2 - 140 + (1 - u) * 500
            ey = cy + h0 / 2 - 60 - math.sin(u * math.pi) * 160
            rot = (1 - u) * 300
            er = Image.new("RGBA", (190, 80), (0, 0, 0, 0))
            de_ = ImageDraw.Draw(er)
            de_.rounded_rectangle((0, 0, 190, 50), 10, fill=(60, 60, 70))
            de_.rectangle((6, 50, 184, 78), fill=(200, 200, 205))
            er = er.rotate(rot, expand=True, resample=Image.BICUBIC)
            im.paste(er, (int(ex - er.width / 2), int(ey - er.height / 2)), er)
    elif k == "laundry":  # ベランダの洗濯物（コードで描く）。ash=True で灰をかぶる
        w0, h0 = int(760 * sc), int(620 * sc)
        p = Image.new("RGB", (w0, h0), (120, 190, 245))
        dd = ImageDraw.Draw(p)
        for yy in range(h0):
            c = int(120 + 80 * yy / h0)
            dd.line([(0, yy), (w0, yy)], fill=(c, min(255, c + 60), 250))
        dd.ellipse((w0 - 170, 40, w0 - 70, 140), fill=(255, 240, 150))
        dd.line([(30, 120), (w0 - 30, 120)], fill=(170, 170, 180), width=10)
        for i_, x0 in enumerate(range(70, w0 - 140, 190)):
            sw = 150
            sh = [(x0, 140), (x0 + 40, 125), (x0 + sw - 40, 125), (x0 + sw, 140), (x0 + sw + 30, 210), (x0 + sw - 10, 230), (x0 + sw - 15, 380), (x0 + 15, 380), (x0 + 10, 230), (x0 - 30, 210)]
            dd.polygon(sh, fill=(255, 255, 255), outline=(150, 160, 170))
            dd.line([(x0 + sw / 2 - 10, 120), (x0 + sw / 2 - 10, 150)], fill=(120, 120, 130), width=6)
        dd.rectangle((0, h0 - 120, w0, h0), fill=(200, 205, 210))
        for xx in range(0, w0, 40):
            dd.line([(xx, h0 - 120), (xx, h0)], fill=(160, 165, 170), width=6)
        if pr.get("ash"):
            g = p.convert("L").convert("RGB")
            p = Image.blend(p, g, 0.85)
            p = Image.blend(p, Image.new("RGB", p.size, (110, 110, 110)), 0.35)
            dd = ImageDraw.Draw(p)
            rng = np.random.default_rng(int(t * 10))
            for _ in range(900):
                x_, y_ = rng.integers(0, w0), rng.integers(0, h0)
                dd.ellipse((x_, y_, x_ + 4, y_ + 4), fill=(70, 70, 70))
        framed(im, p, cx, cy, 14, rot=-2)
    elif k == "kakigori":  # 白熊（練乳かき氷）のイラスト（コードで描く）
        d = ImageDraw.Draw(im)
        r = int(230 * sc)
        bob = math.sin(t * 5) * 8
        cy2 = cy + bob
        d.polygon([(cx - r, cy2 + 40), (cx + r, cy2 + 40), (cx + r * 0.6, cy2 + 260), (cx - r * 0.6, cy2 + 260)], fill=(210, 235, 250), outline=(120, 160, 190), width=8)
        d.rectangle((cx - 40, cy2 + 260, cx + 40, cy2 + 320), fill=(210, 235, 250), outline=(120, 160, 190), width=8)
        d.ellipse((cx - 150, cy2 + 310, cx + 150, cy2 + 350), fill=(210, 235, 250), outline=(120, 160, 190), width=8)
        d.pieslice((cx - r, cy2 - r + 60, cx + r, cy2 + r + 60), 180, 360, fill=(255, 255, 255), outline=(200, 200, 210), width=6)
        d.rectangle((cx - r + 4, cy2 + 40, cx + r - 4, cy2 + 62), fill=(255, 255, 255))
        for (fx, fy, fr, col) in [(-120, -40, 34, (255, 160, 40)), (110, -30, 34, (255, 200, 60)), (-40, -140, 30, (230, 40, 70)), (60, -120, 28, (120, 200, 90)),
                                  (0, -60, 30, (255, 130, 160)), (-150, 20, 20, (120, 70, 60)), (150, 30, 20, (120, 70, 60)), (-60, 20, 18, (120, 70, 60)), (70, 10, 18, (120, 70, 60))]:
            d.ellipse((cx + fx - fr, cy2 + fy - fr, cx + fx + fr, cy2 + fy + fr), fill=col, outline=(60, 50, 50), width=4)
        text(d, (cx, cy2 + 400), "白熊＝練乳かき氷", 56, (40, 120, 200), (255, 255, 255), 10, fp=F_ROUND)
    elif k == "frame":  # Day7：動画の画面がスマホの中に小さくなる
        src = img(pr["file"])
        u = min(1, t / 0.6)
        s = 1 - 0.66 * u
        w0, h0 = int(W * s), int(H * s)
        fr = src.resize((w0, h0), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        pad = int(30 * u)
        d.rounded_rectangle((W / 2 - w0 / 2 - pad, cy - 80 - h0 / 2 - pad, W / 2 + w0 / 2 + pad, cy - 80 + h0 / 2 + pad), 50, fill=(25, 25, 32))
        im.paste(fr, (int(W / 2 - w0 / 2), int(cy - 80 - h0 / 2)))


def burst_bg(t, c1=(255, 214, 40)):
    im = Image.new("RGB", (W, H), c1)
    d = ImageDraw.Draw(im, "RGBA")
    for k in range(48):
        a = k * math.pi / 24 + t * 0.4
        d.polygon([(540 + 380 * math.cos(a), 640 + 380 * math.sin(a)), (540 + 2400 * math.cos(a - 0.035), 640 + 2400 * math.sin(a - 0.035)),
                   (540 + 2400 * math.cos(a + 0.035), 640 + 2400 * math.sin(a + 0.035))], fill=(255, 255, 255, 150) if k % 2 else (255, 150, 0, 120))
    return im


def soft_bg(c1, c2, t):
    im = Image.new("RGB", (W, H), c1)
    d = ImageDraw.Draw(im, "RGBA")
    off = (t * 40) % 120
    for y in range(-120, H + 120, 120):
        for x in range(-120, W + 120, 120):
            xx = x + off + (60 if (y // 120) % 2 else 0)
            d.ellipse((xx - 14, y + off - 14, xx + 14, y + off + 14), fill=(255, 255, 255, 60))
    d.rectangle((0, H - 520, W, H), fill=c2)
    return im


def shake(t, t0, dur=0.3, amp=26):
    if t0 <= t < t0 + dur:
        k = 1 - (t - t0) / dur
        return int(math.sin(t * 90) * amp * k), int(math.cos(t * 77) * amp * k)
    return 0, 0


def burst(d, cx, cy, r, word, n=14, col=(255, 230, 60, 255)):
    pts = []
    for k in range(n * 2):
        a = math.pi * k / n
        rr = r if k % 2 == 0 else r * 0.62
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col, outline=(40, 30, 40, 255), width=6)
    text(d, (cx, cy), word, int(r * 0.5), (220, 40, 40), (255, 255, 255), 6, fp=F_ROUND)


# ---------- 冒頭（2026-11-30 代表の決まり：文字を画面いっぱいにドーン。キャラは端でアクション） ----------
def line_land(i):
    """i行目の文字が着地する時刻"""
    return 0.08 + 0.15 * i + 0.16


def big_text(im, lines, t, top=330, bottom=1400):
    n = len(lines)
    area = (bottom - top) / n
    for i, ln in enumerate(lines):
        t0 = 0.08 + 0.15 * i
        if t < t0:
            continue
        lastline = i == n - 1
        sz = 400
        while True:
            bb = ImageDraw.Draw(im).textbbox((0, 0), ln, font=font(F_ROUND, sz), stroke_width=30)
            if (bb[2] - bb[0]) <= 1020 and (bb[3] - bb[1]) <= area * 0.98:
                break
            sz -= 6
        k = min(1, (t - t0) / 0.16)
        land = t0 + 0.16
        sc = 2.6 - 1.6 * k * k if k < 1 else 1 + 0.12 * math.exp(-(t - land) * 12) * math.cos((t - land) * 40)
        lay = Image.new("RGBA", (W, int(area * 1.25)), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        cy = lay.height / 2
        if lastline:
            dl.text((W / 2, cy), ln, font=font(F_ROUND, sz), fill=(230, 30, 30), stroke_width=34, stroke_fill=(30, 20, 30), anchor="mm")
            dl.text((W / 2, cy), ln, font=font(F_ROUND, sz), fill=(255, 235, 60), stroke_width=13, stroke_fill=(230, 30, 30), anchor="mm")
        else:
            dl.text((W / 2, cy), ln, font=font(F_ROUND, sz), fill=(255, 255, 255), stroke_width=24, stroke_fill=(30, 20, 30), anchor="mm")
        rot = (-3, 2, -2, 3)[i % 4]
        lay = lay.rotate(rot, resample=Image.BICUBIC, expand=False)
        lw, lh = int(lay.width * sc), int(lay.height * sc)
        ly = lay.resize((lw, lh), Image.BICUBIC)
        if k < 1:
            ly.putalpha(ly.split()[3].point(lambda v: int(v * min(1, 0.35 + k))))
        ox, oy = shake(t, land, 0.3, 18)
        ycen = top + area * (i + 0.5)
        im.paste(ly, (int(W / 2 - lw / 2 + ox), int(ycen - lh / 2 + oy)), ly)
    lastland = line_land(n - 1)
    if lastland <= t < lastland + 0.07:
        ImageDraw.Draw(im, "RGBA").rectangle((0, 0, W, H), fill=(255, 255, 255, 130))


ACT_EXPR = {"jump": "surprise", "nod": "normal", "laugh": "happy", "shake": "jito", "smile": "happy"}


def corner_chars(im, t, actions, charfn, speaking_who=None, mouth=0):
    """2人を画面の下の端に小さく出して、それぞれアクションさせる"""
    for who in ("kai", "mina"):
        act = actions.get(who, "nod")
        x = 190 if who == "kai" else 890
        y = H + 10
        rot = 0
        mo = mouth if speaking_who == who else 0
        u = max(0.0, t - 0.1)
        if act == "jump":
            y -= abs(math.sin(u * 7)) * 90 * math.exp(-u * 0.8)
            rot = (8 if who == "kai" else -8) * math.sin(u * 14) * math.exp(-u * 1.5)
        elif act == "nod":
            y += abs(math.sin(u * 6)) * 26
        elif act == "laugh":
            rot = 5 * math.sin(u * 16)
            y -= abs(math.sin(u * 8)) * 18
            if speaking_who != who:
                mo = 2 if math.sin(u * 16) > 0 else 1
        elif act == "shake":
            x += 14 * math.sin(u * 30) * math.exp(-u * 2)
        sp = charfn(who, ACT_EXPR.get(act, "normal"), mo)
        paste(im, sp, x, y, 0.6, rot=rot)
        if act == "jump" and t > 0.15:
            text(ImageDraw.Draw(im), (x + (120 if who == "kai" else -120), H - 520), "!!", 110, (230, 30, 30), (255, 255, 255), 10, fp=F_ROUND)


BGS = {"kai": ((255, 240, 220), (255, 200, 150)), "mina": ((226, 242, 255), (180, 215, 245))}


class Day:
    def __init__(self, spec):
        self.s = spec
        self.n = spec["day"]
        L = [dict(x) for x in spec["lines"]]
        self.cta_n = 0
        if spec.get("cta", True):
            L += [dict(x, expr="happy") for x in CTA]
            self.cta_n = 2
        self.L = L
        vd = os.path.join(B, "voice_days", f"day{self.n}")
        os.makedirs(vd, exist_ok=True)
        self.V = []
        for i, l in enumerate(L):
            p = os.path.join(vd, f"{i:02d}.wav")
            if not os.path.exists(p) or os.environ.get("REVOICE"):
                make_voice(l, p)
            self.V.append(load_wav(p))
        self.D = [len(a) / sr for a, sr in self.V]
        self.T = []
        t = 0.12
        for i, l in enumerate(L):
            self.T.append(t)
            gap = l.get("pause_after", 0.3 if i + 1 < len(L) and L[i + 1].get("hit") else 0.22)
            t += self.D[i] + gap
        self.END = self.T[-1] + self.D[-1] + spec.get("tail", 0.4)
        if spec.get("loop_end"):  # くり返す冒頭は、最初のセリフが言い終わるまで
            le = max(spec["loop_end"], self.T[0] + self.D[0] + 0.35)
            self.s = dict(spec, loop_end=le)
            self.END = self.T[-1] + self.D[-1] + 0.3 + le
        self.NF = int(self.END * FPS)
        self.HOOK_END = max(2.0, self.T[0] + self.D[0] + 0.15) if len(L) > 1 else self.END
        if len(L) > 1:
            self.HOOK_END = min(self.HOOK_END, self.T[1] - 0.1)

    def speaking(self, t):
        for i, s in enumerate(self.T):
            if s <= t < s + self.D[i]:
                a, sr = self.V[i]
                k = int((t - s) * sr)
                seg = a[max(0, k - 600): k + 600]
                r = float(np.sqrt((seg ** 2).mean())) if len(seg) else 0
                return i, (2 if r > 0.09 else (1 if r > 0.03 else 0))
        return None, 0

    def shot_index(self, t):
        idx = 0
        for i, s in enumerate(self.T):
            if t >= s - 0.1:
                idx = i
        return idx

    def overlays(self, im, t, i, show_sub=True):
        d = ImageDraw.Draw(im, "RGBA")
        d.rounded_rectangle((40, 120, 760, 196), 38, fill=(30, 30, 40, 215))
        text(d, (64, 158), "カイとミナの鹿児島AIてげてげ日記", 34, (255, 255, 255), anchor="lm", fp=F_ROUND)
        lab = self.s.get("label", f"Day{self.n}")
        lw_ = d.textbbox((0, 0), lab, font=font(F_ROUND, 34))[2]
        if lw_ <= 90:
            d.rounded_rectangle((630, 132, 744, 184), 26, fill=(255, 205, 40, 255))
            text(d, (687, 158), lab, 34, (40, 30, 40), fp=F_ROUND)
        else:  # 長いラベルは帯の外に出す
            d.rounded_rectangle((770, 126, 790 + lw_, 190), 30, fill=(255, 205, 40, 255))
            text(d, (780 + lw_ / 2, 158), lab, 34, (40, 30, 40), fp=F_ROUND)
        if self.s.get("fiction") and t >= self.HOOK_END:
            text(d, (48, 222), "※フィクションです", 30, (70, 60, 60), (255, 255, 255), 5, "lm")
        if not show_sub:
            return
        l = self.L[i]
        if not (self.T[i] - 0.05 <= t < self.T[i] + self.D[i] + 0.25):
            return
        subs = l["sub"]
        parts = l.get("split")  # [("文", 開始の割合)]
        s = subs
        if parts:
            for txt, fr in parts:
                if t >= self.T[i] + fr * self.D[i] - 0.05:
                    s = txt
        st = s.replace("/", "\n")
        sz = 84
        while d.multiline_textbbox((0, 0), st, font=font(F_BOLD, sz), spacing=12)[2] > 760:
            sz -= 2
        y, cx = l.get("sub_y", 1075), 480
        bb = d.multiline_textbbox((cx, y), st, font=font(F_BOLD, sz), anchor="mm", align="center", spacing=12)
        who = l["who"]
        d.rounded_rectangle((bb[0] - 40, bb[1] - 30, bb[2] + 40, bb[3] + 34), 36, fill=(255, 255, 255, 245), outline=COL[who] + (255,), width=10)
        text(d, (cx, y), st, sz, (35, 30, 40), anchor="mm", spacing=12)
        nm = "カイ" if who == "kai" else "ミナ"
        nx = bb[0] + 40 if who == "kai" else bb[2] - 40
        ny = bb[1] - 34
        d.rounded_rectangle((nx - 80, ny - 32, nx + 80, ny + 32), 32, fill=COL[who] + (255,))
        text(d, (nx, ny), nm, 38, (255, 255, 255), fp=F_ROUND)

    def hook(self, n, t):
        h = self.s["hook"]
        im = burst_bg(t)
        d = ImageDraw.Draw(im, "RGBA")
        lines = h["lines"]
        last = line_land(len(lines) - 1)
        dx, dy = shake(t, last, 0.4, 30)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_prop(layer, h.get("prop"), t, 540 + dx, 620 + dy, big=True)
        im.paste(layer, (0, 0), layer)
        d.rectangle((0, 0, W, H), fill=(0, 0, 0, 45))
        i, m = self.speaking(t)
        sp = self.L[0]["who"] if i == 0 else None
        corner_chars(im, t, h.get("actions", {"kai": "jump", "mina": "laugh"}), lambda w, e, mo: char(w, e, mo, n), sp, m)
        big_text(im, lines, t)
        if h.get("hook_sub") and t >= self.T[0]:
            l0 = self.L[0]
            st = l0["sub"].replace("/", "")
            f = font(F_BOLD, 50)
            bb = d.textbbox((W / 2, 262), st, font=f, anchor="mm")
            d.rounded_rectangle((bb[0] - 26, bb[1] - 18, bb[2] + 26, bb[3] + 18), 26, fill=(255, 255, 255, 240), outline=COL[l0["who"]] + (255,), width=7)
            text(d, (W / 2, 262), st, 50, (35, 30, 40), anchor="mm")
        self.overlays(im, t, 0, show_sub=False)
        return im

    def shot(self, n, t, idx):
        l = self.L[idx]
        st = t - (self.T[idx] - 0.1)
        i, m = self.speaking(t)
        who = l["who"]
        other = "mina" if who == "kai" else "kai"
        if idx >= len(self.L) - self.cta_n:  # 最後の案内
            im = soft_bg((255, 246, 228), (255, 222, 170), t)
            d = ImageDraw.Draw(im, "RGBA")
            paste(im, char("kai", "happy", m if (i is not None and self.L[i]["who"] == "kai") else 0, n), 290, H + 10, 0.95)
            paste(im, char("mina", "happy", m if (i is not None and self.L[i]["who"] == "mina") else 0, n), 800, H + 10, 0.95)
            text(d, (W / 2, 560), "作りたい人は", 110, (40, 30, 40), (255, 255, 255), 12, fp=F_ROUND)
            if idx == len(self.L) - 1:
                d.rounded_rectangle((170, 680, 910, 840), 80, fill=(30, 30, 40, 240))
                text(d, (W / 2, 758), "turtle ad", 104, (255, 205, 40), fp=F_ROUND)
                text(d, (W / 2, 920), "まで", 80, (40, 30, 40), (255, 255, 255), 10, fp=F_ROUND)
            text(d, (W / 2, 1060), "VOICEVOX:白上虎太郎 / VOICEVOX:春日部つむぎ", 36, (90, 80, 80), (255, 255, 255), 4)
            self.overlays(im, t, idx, show_sub=False)
            return im
        c1, c2 = l.get("bg", BGS[who])
        im = burst_bg(t, (255, 236, 200)) if l.get("burst") else soft_bg(tuple(c1), tuple(c2), t)
        d = ImageDraw.Draw(im, "RGBA")
        dx, dy = shake(t, self.T[idx], 0.35, 26) if l.get("hit") else (0, 0)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_prop(layer, l.get("prop"), st, 540, l.get("prop_y", 600))
        im.paste(layer, (dx, dy), layer)
        # 聞いている人は小さく横に、話している人は大きく
        ox = 790 if other == "mina" else 290
        sx = 330 if who == "kai" else 760
        oexp = l.get("other_expr", "normal")
        if l.get("solo") is not True:
            paste(im, char(other, oexp, 0, n), ox + dx, H + 10, 0.72)
        paste(im, char(who, l.get("expr", "normal"), m if i == idx else 0, n), sx + dx, H + 10, l.get("scale", 0.98))
        if l.get("deco"):
            dc = l["deco"]
            k = min(1, st / 0.18)
            sz0 = dc.get("size", 120)
            while max(d.textbbox((0, 0), ln, font=font(F_ROUND, sz0))[2] for ln in dc["text"].split("\n")) > 960:
                sz0 -= 4
            sz = int(sz0 * (1.8 - 0.8 * k))
            text(d, (W / 2 + dx, dc.get("y", 380) + dy), dc["text"], sz, tuple(dc.get("color", (230, 40, 40))), (255, 255, 255), 14, fp=F_ROUND, spacing=4)
        if l.get("stamp"):
            burst(d, l["stamp"].get("x", 540), l["stamp"].get("y", 620), 220, l["stamp"]["text"])
        self.overlays(im, t, idx)
        return im

    def frame(self, n):
        t = n / FPS
        if t < self.HOOK_END:
            return self.hook(n, t)
        if self.s.get("loop_end") and t >= self.END - self.s["loop_end"]:  # 最後に冒頭をもう一度（動き・音つき）
            return self.hook(n, t - (self.END - self.s["loop_end"]))
        return self.shot(n, t, max(1, self.shot_index(t)))

    def audio(self, out):
        SR = 48000
        N = int(self.END * SR) + SR
        mix = np.zeros(N)

        def add(sig, t, g=1.0):
            k = int(t * SR)
            if k >= N:
                return
            mix[k:k + len(sig)] += sig[:max(0, N - k)] * g

        for i, (a, sr) in enumerate(self.V):
            add(np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a), self.T[i])
        tt = lambda dur: np.arange(int(dur * SR)) / SR
        nl = len(self.s["hook"]["lines"])
        for j in range(nl):  # 文字が1行着くごとに「ドン」、最後の行は大きく
            x = tt(0.9 if j == nl - 1 else 0.35)
            g = 0.95 if j == nl - 1 else 0.55
            add((np.sin(2 * np.pi * (55 + 40 * np.exp(-x * 8)) * x) + np.random.default_rng(4 + j).standard_normal(len(x)) * np.exp(-x * 12) * 0.6) * np.exp(-x * (3 if j == nl - 1 else 9)), line_land(j), g)
        x = tt(0.09)
        pop = np.sin(2 * np.pi * (900 - 4000 * x) * x) * np.exp(-x * 40)
        for i in range(1, len(self.T)):
            add(pop, self.T[i] - 0.1, 0.25)
            if self.L[i].get("hit"):
                x2 = tt(0.25)
                add((np.random.default_rng(1).standard_normal(len(x2)) * 0.8 + np.sin(2 * np.pi * 180 * x2)) * np.exp(-x2 * 22), self.T[i], 0.4)
            if self.L[i].get("stamp"):
                x2 = tt(0.4)
                add(np.sin(2 * np.pi * (70 + 30 * np.exp(-x2 * 10)) * x2) * np.exp(-x2 * 6), self.T[i] + self.D[i] * 0.6, 0.6)
        if self.s.get("loop_end"):  # 最後の冒頭くり返しにも「ドン」と最初のセリフを入れる
            ls = self.END - self.s["loop_end"]
            a0, sr0 = self.V[0]
            add(np.interp(np.arange(0, len(a0), sr0 / SR), np.arange(len(a0)), a0), ls + self.T[0])
            for j in range(nl):
                x = tt(0.9 if j == nl - 1 else 0.35)
                add((np.sin(2 * np.pi * (55 + 40 * np.exp(-x * 8)) * x) + np.random.default_rng(4 + j).standard_normal(len(x)) * np.exp(-x * 12) * 0.6) * np.exp(-x * (3 if j == nl - 1 else 9)), ls + line_land(j), 0.95 if j == nl - 1 else 0.55)
        out_ch = np.zeros(int(0.9 * SR))
        for j, f in enumerate([1046, 1318, 1568]):
            x = tt(0.6)
            s = np.sin(2 * np.pi * f * x) * np.exp(-x * 6)
            out_ch[int(j * 0.08 * SR): int(j * 0.08 * SR) + len(s)] += s
        if self.cta_n:
            add(out_ch, self.T[-1] - 0.05, 0.25)
        bpm, beat = 128, 60 / 128
        chords = [[261.6, 329.6, 392.0], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [196.0, 246.9, 293.7]]
        bgm = np.zeros(N)
        k, t = 0, 0.0
        while t < self.END:
            ch = chords[(k // 4) % 4]
            for f in ch:
                x = tt(beat * 0.9)
                s = np.sin(2 * np.pi * f * x) * np.exp(-x * 7) + 0.3 * np.sin(4 * np.pi * f * x) * np.exp(-x * 12)
                j = int(t * SR)
                bgm[j:j + len(s)] += s[:max(0, N - j)] * (0.5 if k % 2 else 0.8)
            k += 1
            t += beat
        env = np.full(N, 0.045)
        env[: int(0.6 * SR)] = 0
        mix += bgm * env
        mix = mix[: int(self.END * SR)]
        mix = mix / max(1.0, np.abs(mix).max() / 0.95)
        with wave.open(out, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((mix * 32767).astype(np.int16).tobytes())


def render_seg(day, a, b, out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(a, b):
        p.stdin.write(day.frame(n).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    spec = json.load(open(os.path.join(B, "days", f"day{sys.argv[1]}.json")))
    day = Day(spec)
    mode = sys.argv[2]
    if mode == "info":
        print(day.NF, round(day.END, 2))
    elif mode == "still":
        for tt in [float(x) for x in sys.argv[3].split(",")]:
            day.frame(int(tt * FPS)).convert("RGB").save(os.path.join(B, f"out/day{day.n}_{tt:05.2f}.jpg"), quality=85)
    elif mode == "seg":
        render_seg(day, int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    elif mode == "audio":
        day.audio(sys.argv[3])
