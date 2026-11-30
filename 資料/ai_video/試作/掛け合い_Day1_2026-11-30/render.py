# 掛け合いショート Day1 試作を組み立てる（1080x1920・30fps）
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BASE = os.path.dirname(os.path.abspath(__file__))
FONTD = "/home/user/fermat/資料/ai_video/fonts/"
F_BOLD = FONTD + "NotoSansJP-Bold.ttf"
F_ROUND = FONTD + "RoundedMplus1c-ExtraBold.ttf"
VARIANT = sys.argv[1] if len(sys.argv) > 1 else "A"  # A=本番案 / B=冒頭の別パターン

L = json.load(open(os.path.join(BASE, "lines.json")))
VOICE = []
for i in range(len(L)):
    with wave.open(os.path.join(BASE, f"voice/{i:02d}.wav")) as w:
        sr = w.getframerate()
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    VOICE.append((a, sr))

# セリフの開始時刻（秒）と字幕の分け方
if VARIANT == "A":
    T0 = [0.5, 2.6, 5.15, 7.65, 11.4, 12.65, 14.3, 15.65, 17.6, 18.62]
elif VARIANT in ("B", "D"):  # B: 0.12秒だけ止めて、すぐ動いて叫ぶ／D: サムネ風のドーン
    T0 = [0.12, 2.22, 4.77, 7.27, 11.02, 12.27, 13.92, 15.27, 17.22, 18.24]
else:  # C: おにぎり先出し（オチを0秒目に見せて「3分前」で本編へ）
    PRE = 1.6
    T0 = [x + PRE - 0.12 for x in [0.12, 2.22, 4.77, 7.27, 11.02, 12.27, 13.92, 15.27, 17.22, 18.24]]
START = T0[0] - (0.15 if VARIANT == "C" else 0)
if VARIANT == "D":
    START = 0.0
SLAM = 0.35  # D: 大きな文字が画面に「ドーン」と着く時刻
SUBS = [
    [("うわっ！しろくまが/動いた！！", 0)],
    [("AIで写真1枚から", 0), ("動画にしたの。", 0.55)],
    [("じゃあオレの/おにぎりも", 0), ("踊らせよ！", 0.6)],
    [("お店なら、", 0), ("商品写真を動かして", 0.32), ("インスタに出せるね。", 0.66)],
    [("…止まらん。", 0)],
    [("止め方は/聞いてないの？", 0)],
    [("てげてげで/いいっしょ。", 0)],
    [("てげてげにも/程があるでしょ。", 0)],
    [("作りたい人は", 0)],
    [("turtle adまで。", 0)],
]
if VARIANT == "C":  # 0秒目の「…止まらん。」（4番の声を使い回す）
    L.append(L[4]); VOICE.append(VOICE[4]); SUBS.append([("…止まらん。", 0)]); T0.append(0.3)
DUR = [len(a) / sr for a, sr in VOICE]
# 前の人が話し終わってから次の人が話す（声を作り直して長さが変わっても重ならないように）
for i in range(1, 10):
    gap = 0.35 if i == 7 else 0.25  # ツッコミの前は少し間をあける
    need = T0[i - 1] + DUR[i - 1] + gap
    if T0[i] < need:
        sh = need - T0[i]
        for j in range(i, 10):
            T0[j] += sh
END = T0[9] + DUR[9] + 0.3
NF = int(END * FPS)


def speaking(t):
    for i, s in enumerate(T0):
        if s <= t < s + DUR[i]:
            a, sr = VOICE[i]
            k = int((t - s) * sr)
            seg = a[max(0, k - 600): k + 600]
            r = float(np.sqrt((seg ** 2).mean())) if len(seg) else 0
            m = 2 if r > 0.09 else (1 if r > 0.03 else 0)
            return i, L[i][0], m
    return None, None, 0


def sub_at(t):
    for i, s in enumerate(T0):
        if s - 0.05 <= t < s + DUR[i] + 0.25:
            cur = None
            for txt, frac in SUBS[i]:
                if t >= s + frac * DUR[i] - 0.05:
                    cur = txt
            return i, L[i][0], cur
    return None, None, None


# ---------- 素材 ----------
_font = {}


def font(p, s):
    if (p, s) not in _font:
        _font[(p, s)] = ImageFont.truetype(p, s)
    return _font[(p, s)]


BEAR = Image.open(os.path.join(BASE, "bear_design.png")).convert("RGB")
ONI = Image.open(os.path.join(BASE, "oni_design.png")).convert("RGB")
# おにぎりだけ切り抜く
_m = Image.new("L", ONI.size, 0)
ImageDraw.Draw(_m).polygon([(530, 248), (610, 260), (665, 320), (705, 420), (775, 575), (745, 690), (600, 748), (350, 672),
                            (298, 545), (340, 430), (410, 338)], fill=255)
_m = _m.filter(ImageFilter.GaussianBlur(6))
ONI_CUT = ONI.convert("RGBA")
ONI_CUT.putalpha(_m)
ONI_CUT = ONI_CUT.crop((280, 230, 800, 770))

_char = {}


# キャラ：案B改（AI立ち絵1枚を固定＋目と口だけ差し替え。2026-11-30 代表決定）
import b2_anime
EXMAP = {"kai": {"normal": "normal", "surprise": "surprise", "happy": "happy", "grin": "happy", "sweat": "jito"},
         "mina": {"normal": "normal", "point": "normal", "happy": "happy", "flat": "jito", "tsukkomi": "jito"}}
_FRAME = [0]
CH_H = 900  # 立ち絵（胸から上）の高さ


def char(who, expr, mouth):
    n = _FRAME[0]
    blink = (n + (0 if who == "kai" else 47)) % 95 < 4  # 約3秒に1回まばたき
    kind = EXMAP[who][expr]
    k = (who, kind, mouth, blink)
    if k not in _char:
        kw = {"kai": ("normal", 0, False), "mina": ("normal", 0, False)}
        kw[who] = (kind, mouth, blink)
        im = b2_anime.one(who, **kw)
        bb = im.getbbox()
        im = im.crop((bb[0], bb[1], bb[2], im.height))
        sc = CH_H / im.height
        im = im.resize((int(im.width * sc), CH_H), Image.LANCZOS)
        im.info["bust"] = True
        _char[k] = im
    return _char[k]


def bear_frame(t, start=0.5, size=(760, 1000)):
    """止まった写真が start 秒から動き出す（頭を左右に振る・息をする）"""
    img = BEAR.crop((0, 60, 1080, 1540))  # 余白つきで動かし、あとで内側だけ使う
    iw, ih = img.size
    if t >= start:
        u = t - start
        amp = min(1.0, u / 0.25)
        sway = math.sin(u * 7.0) * 75 * amp
        nod = math.sin(u * 14.0) * 16 * amp
        breathe = 1 + 0.025 * math.sin(u * 5) * amp
        mesh = []
        gx, gy = 8, 12
        for yi in range(gy):
            for xi in range(gx):
                x0, x1 = iw * xi / gx, iw * (xi + 1) / gx
                y0, y1 = ih * yi / gy, ih * (yi + 1) / gy

                def src(x, y):
                    cx = iw / 2
                    f = max(0.0, 1 - y / (ih * 0.55)) ** 1.6 * math.exp(-((x - cx) / (iw * 0.22)) ** 2)  # 頭のまわりだけ動かす
                    return (cx + (x - cx) / breathe - sway * f, y - nod * f + (1 - breathe) * (ih - y) * 0.6)
                q = [*src(x0, y0), *src(x0, y1), *src(x1, y1), *src(x1, y0)]
                mesh.append(((int(x0), int(y0), int(x1), int(y1)), q))
        img = img.transform(img.size, Image.MESH, mesh, Image.BICUBIC)
    img = img.crop((40, 80, 1040, 1400))
    return img.resize(size, Image.LANCZOS)


def onigiri(t, start, size=520):
    o = ONI_CUT
    if t >= start:
        u = t - start
        beat = u * 2 * math.pi * 2.2
        ang = math.sin(beat) * 18
        hop = abs(math.sin(beat)) * 70
        sq = 1 + 0.12 * math.cos(beat * 2)
        w0 = int(size / sq)
        h0 = int(size * sq)
        o = o.resize((w0, h0), Image.LANCZOS).rotate(ang, resample=Image.BICUBIC, expand=True)
        return o, -hop
    return o.resize((size, size), Image.LANCZOS), 0


# ---------- 描く道具 ----------
def bg(color1, color2, t, dots=(255, 255, 255, 60)):
    im = Image.new("RGB", (W, H), color1)
    d = ImageDraw.Draw(im, "RGBA")
    off = (t * 40) % 120
    for y in range(-120, H + 120, 120):
        for x in range(-120, W + 120, 120):
            xx = x + off + (60 if (y // 120) % 2 else 0)
            d.ellipse((xx - 14, y + off - 14, xx + 14, y + off + 14), fill=dots)
    d.rectangle((0, H - 520, W, H), fill=color2)
    return im


def paste(im, sprite, cx, by, scale=1.0, rot=0):
    if sprite.info.get("bust"):  # 胸から上の立ち絵は、下の切れ目が見えないよう画面の下まで
        by = max(by, H + 10)
    sp = sprite
    if scale != 1.0:
        sp = sp.resize((int(sp.width * scale), int(sp.height * scale)), Image.LANCZOS)
    if rot:
        sp = sp.rotate(rot, resample=Image.BICUBIC, expand=True)
    im.paste(sp, (int(cx - sp.width / 2), int(by - sp.height)), sp)


def framed(im, photo, cx, cy, border=16, rot=0, shadow=True):
    w, h = photo.size
    card = Image.new("RGBA", (w + border * 2, h + border * 2), (255, 255, 255, 255))
    card.paste(photo, (border, border))
    if rot:
        card = card.rotate(rot, resample=Image.BICUBIC, expand=True)
    if shadow:
        sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
        sh.putalpha(card.split()[3].point(lambda v: v * 0.35))
        sh = sh.filter(ImageFilter.GaussianBlur(14))
        im.paste((0, 0, 0), (int(cx - card.width / 2 + 10), int(cy - card.height / 2 + 18)), sh)
    im.paste(card, (int(cx - card.width / 2), int(cy - card.height / 2)), card)


def text(d, xy, s, size, fill, stroke, sw, anchor="mm", fp=F_BOLD, spacing=10):
    d.multiline_text(xy, s, font=font(fp, size), fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor,
                     align="center", spacing=spacing)


def pill(d, box, fill, r=40):
    d.rounded_rectangle(box, r, fill=fill)


COL = {"kai": (255, 120, 20), "mina": (40, 140, 210)}


def draw_overlays(im, t):
    d = ImageDraw.Draw(im, "RGBA")
    # シリーズ名（左上・毎回）
    pill(d, (40, 120, 760, 196), (30, 30, 40, 215), 38)
    text(d, (64, 158), "カイとミナの鹿児島AIてげてげ日記", 34, (255, 255, 255), (0, 0, 0), 0, "lm", F_ROUND)
    pill(d, (630, 132, 744, 184), (255, 205, 40, 255), 26)
    text(d, (687, 158), "Day1", 34, (40, 30, 40), (0, 0, 0), 0, "mm", F_ROUND)
    if not (VARIANT == "C" and t < PRE) and not (VARIANT == "D" and t < T0[1] - 0.1):  # 冒頭の1秒は文字を1つにしぼる
        text(d, (48, 222), "※フィクションです", 30, (70, 60, 60), (255, 255, 255), 5, "lm", F_BOLD)
    # 字幕（白い箱・話す人の色のふち）。顔にかからない高さに固定
    i, who, s = sub_at(t)
    if s and i not in (6, 7, 8, 9) and not (VARIANT == "D" and i == 0):
        st = s.replace("/", "\n")
        sz = 84
        while d.multiline_textbbox((0, 0), st, font=font(F_BOLD, sz), spacing=12)[2] > 760:
            sz -= 2
        y = (1480 if VARIANT == "C" else 1265) if i == 0 else (1500 if i == 10 else 1075)
        CXS = 480
        f = font(F_BOLD, sz)
        bb = d.multiline_textbbox((CXS, y), st, font=f, anchor="mm", align="center", spacing=12)
        d.rounded_rectangle((bb[0] - 40, bb[1] - 30, bb[2] + 40, bb[3] + 34), 36, fill=(255, 255, 255, 245),
                            outline=COL[who] + (255,), width=10)
        text(d, (CXS, y), st, sz, (35, 30, 40), (255, 255, 255), 0, "mm", F_BOLD, 12)
        nm = "カイ" if who == "kai" else "ミナ"
        nx = bb[0] + 40 if who == "kai" else bb[2] - 40
        ny = bb[1] - 34
        pill(d, (nx - 80, ny - 32, nx + 80, ny + 32), COL[who] + (255,), 32)
        text(d, (nx, ny), nm, 38, (255, 255, 255), (0, 0, 0), 0, "mm", F_ROUND)


def burst(d, cx, cy, r, n=14, col=(255, 230, 60, 255)):
    pts = []
    for k in range(n * 2):
        a = math.pi * k / n
        rr = r if k % 2 == 0 else r * 0.62
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col, outline=(40, 30, 40, 255), width=6)


def notes(d, t, cx, cy, spread=330):
    for k in range(4):
        u = (t * 0.9 + k * 0.25) % 1.0
        x = cx + math.sin(k * 2.1 + t * 2) * spread * (0.6 + 0.4 * k / 3) * (1 if k % 2 else -1)
        y = cy - u * 260
        a = int(255 * (1 - u))
        text(d, (x, y), "♪" if k % 2 else "♫", 90, (255, 80, 140, a), (255, 255, 255, a), 6, "mm", F_BOLD)


def shake(t, t0, dur=0.3, amp=26):
    if t0 <= t < t0 + dur:
        k = 1 - (t - t0) / dur
        return int(math.sin(t * 90) * amp * k), int(math.cos(t * 77) * amp * k)
    return 0, 0


# ---------- 場面 ----------
def frame(n):
    _FRAME[0] = n
    t = n / FPS
    si, who, m = speaking(t)
    mk = m if who == "kai" else 0
    mm = m if who == "mina" else 0
    S = T0
    if VARIANT == "C" and t < PRE:  # 0: 踊るおにぎり→ぼうぜんのカイ→「3分前」
        tt = t if t < 1.2 else 1.2 - (t - 1.2) * 3  # 1.2秒からは早戻し
        im = bg((255, 228, 240), (250, 190, 215), tt, (255, 255, 255, 90))
        d = ImageDraw.Draw(im, "RGBA")
        zoom = 1.0 if tt < 0.2 else max(0.72, 1 - (tt - 0.2) * 0.5)
        o, hop = onigiri(tt + 3, 0, int(820 * zoom))
        paste(im, o, 540, 1330 - (1 - zoom) * 300 + hop, 1.0)
        notes(d, tt, 540, 800, 380)
        if tt >= 0.2:
            paste(im, char("kai", "sweat", mk), 180, 2000, 0.6)
        text(d, (W / 2, 370), "写真のおにぎりが\n止まらん", 100, (220, 40, 40), (255, 255, 255), 16, "mm", F_ROUND, 4)
        if t >= 1.2:  # 早戻し：横じま＋「3分前」
            for y in range(0, H, 24):
                d.rectangle((0, y, W, y + 8), fill=(0, 0, 0, 60))
            pill(d, (250, 860, 830, 1060), (20, 20, 30, 220), 60)
            text(d, (W / 2, 960), "◀◀ 3分前", 96, (255, 255, 255), (0, 0, 0), 0, "mm", F_ROUND)
        draw_overlays(im, t)
        return im
    if VARIANT == "D" and t < S[1] - 0.1:  # D: サムネ風。集中線＋動く写真＋大文字ドーン＋驚き顔のアップ
        im = Image.new("RGB", (W, H), (255, 214, 40))
        d = ImageDraw.Draw(im, "RGBA")
        cx0, cy0 = 540, 640
        for k in range(48):  # 集中線（ゆっくり回る）
            a = k * math.pi / 24 + t * 0.4
            d.polygon([(cx0 + 380 * math.cos(a), cy0 + 380 * math.sin(a)), (cx0 + 2400 * math.cos(a - 0.035), cy0 + 2400 * math.sin(a - 0.035)),
                       (cx0 + 2400 * math.cos(a + 0.035), cy0 + 2400 * math.sin(a + 0.035))], fill=(255, 255, 255, 150) if k % 2 else (255, 150, 0, 120))
        # 動く写真（大きく）
        dx, dy = shake(t, SLAM, 0.4, 34)
        ph = bear_frame(t, 0.0, (640, 845))
        framed(im, ph, cx0 + dx, cy0 + dy, 18, rot=-3)
        text(d, (cx0 - 190 + dx, cy0 - 400 + dy), "※写真はAIで作成", 28, (90, 80, 80), (255, 255, 255), 4, "lm")
        # 赤い矢印（しろくまの顔をさす）
        if t >= 0.5:
            u = min(1, (t - 0.5) / 0.15)
            ax, ay = 900, 330 - 60 * (1 - u)
            d.line([(ax + 40, ay - 70), (ax - 150, ay + 110)], fill=(230, 30, 30), width=34)
            d.polygon([(ax - 210, ay + 170), (ax - 95, ay + 150), (ax - 190, ay + 55)], fill=(230, 30, 30))
        # カイの驚き顔（大きく下から飛び込む）
        if t >= 0.12:
            u = t - 0.12
            pop = 1 - math.exp(-u * 9) * math.cos(u * 18)
            paste(im, char("kai", "surprise", mk), 790, 2330 + (1 - pop) * 700, 1.45, rot=-10 + 4 * math.sin(t * 20) * math.exp(-u * 3))
            text(d, (1010, 1300), "!!", 150, (230, 30, 30), (255, 255, 255), 12, "mm", F_ROUND)
        # 大きな文字がドーン
        if t >= 0.12:
            u = t - 0.12
            k = min(1, u / (SLAM - 0.12))
            sc = 3.6 - 2.6 * k * k if k < 1 else 1 + 0.15 * math.exp(-(t - SLAM) * 12) * math.cos((t - SLAM) * 40)
            ox, oy = shake(t, SLAM, 0.4, 20)
            layer = Image.new("RGBA", (W, 760), (0, 0, 0, 0))
            dl = ImageDraw.Draw(layer)
            dl.text((W / 2, 150), "しろくまの写真が", font=font(F_ROUND, 112), fill=(255, 255, 255), stroke_width=16, stroke_fill=(30, 20, 30), anchor="mm")
            dl.text((W / 2, 440), "動いた!?", font=font(F_ROUND, 262), fill=(230, 30, 30), stroke_width=36, stroke_fill=(30, 20, 30), anchor="mm")
            dl.text((W / 2, 440), "動いた!?", font=font(F_ROUND, 262), fill=(255, 235, 60), stroke_width=14, stroke_fill=(230, 30, 30), anchor="mm")
            lw, lh = int(W * sc), int(760 * sc)
            ly = layer.resize((lw, lh), Image.BICUBIC)
            if k < 1:
                ly.putalpha(ly.split()[3].point(lambda v: int(v * min(1, 0.3 + k))))
            im.paste(ly, (int(W / 2 - lw / 2 + ox), int(1020 - lh / 2 + oy)), ly)
        if SLAM <= t < SLAM + 0.08:  # 着地の白フラッシュ
            d.rectangle((0, 0, W, H), fill=(255, 255, 255, 140))
        draw_overlays(im, t)
        return im
    if t < S[1] - 0.1:  # A: 動く写真＋カイが飛びのく
        start = START
        im = bg((255, 246, 228), (255, 222, 170), t)
        d = ImageDraw.Draw(im, "RGBA")
        bx, by = (540, 840) if VARIANT == "C" else (540, 780)
        zoom = 1.0
        if t >= start:
            zoom = 1 + 0.06 * min(1, (t - start) / 0.15)
        pw, phh = (760, 1004) if VARIANT == "C" else (530, 700)
        ph = bear_frame(t, start, (int(pw * zoom), int(phh * zoom)))
        dx, dy = shake(t, start, 0.35, 22)
        framed(im, ph, bx + dx, by + dy, rot=-2 if t < start else 0)
        text(d, (bx - pw * 0.28, by - phh * 0.46), "※写真はAIで作成", 30, (90, 80, 80), (255, 255, 255), 4)
        if t >= start:
            burst(d, 905, 470, 105)
            text(d, (905, 470), "ﾋﾞｸｯ", 54, (220, 40, 40), (255, 255, 255), 6, "mm", F_ROUND)
        # 冒頭の文字（10〜15字）
        if VARIANT == "C":
            pass  # 冒頭の文字は0秒目のおにぎりの場面で出した
        elif VARIANT == "A":
            text(d, (W / 2, 290), "この写真、動きます", 96, (40, 30, 40), (255, 255, 255), 14, "mm", F_ROUND)
        else:
            text(d, (W / 2, 290), "写真が勝手に動いた!?", 92, (220, 40, 40), (255, 255, 255), 14, "mm", F_ROUND)
        # カイ
        if t < start:
            paste(im, char("kai", "normal", 0), 210, 1960, 0.8)
        elif VARIANT == "C":
            u = t - start
            jump = max(0, math.sin(min(u, 0.5) / 0.5 * math.pi)) * 160
            paste(im, char("kai", "surprise", mk), 170, 2010 - jump, 0.55, rot=12 if u < 0.6 else 0)
        else:
            u = t - start
            jump = max(0, math.sin(min(u, 0.5) / 0.5 * math.pi)) * 230
            paste(im, char("kai", "surprise", mk), 210 - min(u, 0.35) * 120, 1960 - jump * 0.6, 0.8, rot=12 if u < 0.6 else 0)
        draw_overlays(im, t)
        return im
    if t < S[2] - 0.1:  # B: ミナが説明（写真1枚→動画）
        im = bg((226, 242, 255), (180, 215, 245), t)
        d = ImageDraw.Draw(im, "RGBA")
        still = BEAR.crop((40, 140, 1040, 1460)).resize((330, 436), Image.LANCZOS)
        framed(im, still, 230, 580, 10, rot=-4)
        text(d, (230, 835), "写真1枚", 54, (40, 30, 40), (255, 255, 255), 8, "mm", F_ROUND)
        text(d, (510, 580), "▶", 90, (255, 120, 20), (255, 255, 255), 8)
        mv = bear_frame(t, 0, (360, 475))
        framed(im, mv, 780, 580, 10, rot=3)
        text(d, (780, 855), "動画に！", 58, (220, 40, 40), (255, 255, 255), 8, "mm", F_ROUND)
        paste(im, char("mina", "point", mm), 760, 1980, 1.0)
        draw_overlays(im, t)
        return im
    dance0 = S[2] + DUR[2] + 0.05
    if t < dance0:  # C: カイ「おにぎりも踊らせよ」
        im = bg((255, 240, 220), (255, 200, 150), t)
        d = ImageDraw.Draw(im, "RGBA")
        o, hop = onigiri(t, 99, 420)
        paste(im, o, 760, 830, 1.0)
        text(d, (760, 880), "オレのおにぎり", 46, (40, 30, 40), (255, 255, 255), 6, "mm", F_ROUND)
        paste(im, char("kai", "happy", mk), 330, 1980, 1.0)
        draw_overlays(im, t)
        return im
    if t < S[3] + 0.32 * DUR[3] - 0.05:  # D: おにぎりが踊る（大きく）
        im = bg((255, 228, 240), (250, 190, 215), t, (255, 255, 255, 90))
        d = ImageDraw.Draw(im, "RGBA")
        o, hop = onigiri(t, dance0, 640)
        paste(im, o, 540, 1000 + hop, 1.0)
        notes(d, t, 540, 600)
        if t < S[3]:
            text(d, (W / 2, 330), "ノリノリ♪", 110, (255, 80, 140), (255, 255, 255), 14, "mm", F_ROUND)
        else:
            paste(im, char("mina", "happy", mm), 900, 1900, 0.75)
        draw_overlays(im, t)
        return im
    if t < S[4] - 0.4:  # E: お店の投稿にできる（スマホ画面のイメージ）
        im = bg((235, 250, 238), (190, 230, 200), t)
        d = ImageDraw.Draw(im, "RGBA")
        # スマホの枠
        d.rounded_rectangle((260, 330, 820, 1240), 60, fill=(30, 30, 40))
        d.rounded_rectangle((285, 360, 795, 1210), 44, fill=(255, 255, 255))
        d.ellipse((310, 390, 370, 450), fill=(255, 170, 60))
        text(d, (390, 420), "おにぎり屋さん", 34, (40, 30, 40), (0, 0, 0), 0, "lm")
        d.rectangle((285, 470, 795, 980), fill=(250, 238, 222))
        o, hop = onigiri(t, dance0, 380)
        paste(im, o, 540, 940 + hop * 0.6, 1.0)
        text(d, (330, 1030), "♡ 1,024   ↗ シェア", 44, (40, 30, 40), (0, 0, 0), 0, "lm")
        text(d, (330, 1100), "新商品、踊ってます。", 34, (40, 30, 40), (0, 0, 0), 0, "lm")
        text(d, (W / 2, 290), "商品写真 → 動く投稿に", 72, (30, 120, 60), (255, 255, 255), 12, "mm", F_ROUND)
        paste(im, char("mina", "point", mm), 880, 1900, 0.75)
        draw_overlays(im, t)
        return im
    if t < S[5] - 0.15:  # F: カイ「…止まらん」（後ろでまだ踊っている）
        im = bg((235, 235, 245), (200, 200, 220), t)
        d = ImageDraw.Draw(im, "RGBA")
        o, hop = onigiri(t, dance0, 380)
        paste(im, o, 780, 820 + hop, 1.0)
        notes(d, t, 780, 520, 200)
        paste(im, char("kai", "sweat", mk), 400, 1990, 1.05)
        text(d, (300, 520), "まだ踊ってる…", 56, (90, 90, 120), (255, 255, 255), 8, "mm", F_ROUND)
        draw_overlays(im, t)
        return im
    if t < S[6] - 0.1:  # G: ミナ「止め方は聞いてないの？」
        im = bg((226, 242, 255), (180, 215, 245), t)
        d = ImageDraw.Draw(im, "RGBA")
        o, hop = onigiri(t, dance0, 260)
        paste(im, o, 230, 760 + hop * 0.5, 1.0)
        paste(im, char("mina", "flat", mm), 620, 1990, 1.05)
        draw_overlays(im, t)
        return im
    if t < S[7] - 0.05:  # H: カイ決めゼリフ
        im = bg((255, 236, 200), (255, 205, 120), t, (255, 255, 255, 110))
        d = ImageDraw.Draw(im, "RGBA")
        # 放射線
        for k in range(24):
            a = k * math.pi / 12 + t
            d.polygon([(540, 900), (540 + 1600 * math.cos(a), 900 + 1600 * math.sin(a)),
                       (540 + 1600 * math.cos(a + 0.12), 900 + 1600 * math.sin(a + 0.12))], fill=(255, 255, 255, 70))
        paste(im, char("kai", "grin", mk), 520, 1990, 1.1)
        text(d, (W / 2, 470), "てげてげで\nいいっしょ", 130, (255, 120, 20), (255, 255, 255), 14, "mm", F_ROUND, 6)
        draw_overlays(im, t)
        return im
    if t < S[8] - 0.1:  # I: ミナのツッコミ（カイがよろける）
        im = bg((255, 230, 230), (245, 190, 190), t)
        d = ImageDraw.Draw(im, "RGBA")
        hit = S[7] + 0.1
        dx, dy = shake(t, hit, 0.35, 30)
        u = max(0, t - hit)
        paste(im, char("kai", "sweat", 0), 300 - min(u, 0.3) * 200 + dx, 1960 + dy, 0.95, rot=min(u, 0.3) * 60)
        paste(im, char("mina", "tsukkomi", mm), 760, 1960, 0.95)
        if t >= hit:
            burst(d, 560, 1180, 130, 16, (255, 255, 255, 230))
            text(d, (560, 1180), "ﾋﾞｼｯ", 70, (220, 40, 40), (255, 255, 255), 6, "mm", F_ROUND)
        text(d, (W / 2, 420), "てげてげにも\n程があるでしょ", 112, (40, 140, 210), (255, 255, 255), 14, "mm", F_ROUND)
        draw_overlays(im, t)
        return im
    # J: 最後の案内（2秒）
    im = bg((255, 246, 228), (255, 222, 170), t)
    d = ImageDraw.Draw(im, "RGBA")
    paste(im, char("kai", "happy", mk), 280, 1960, 0.95)
    paste(im, char("mina", "happy", mm), 800, 1960, 0.95)
    text(d, (W / 2, 560), "作りたい人は", 110, (40, 30, 40), (255, 255, 255), 12, "mm", F_ROUND)
    if t >= S[9] - 0.05:
        pill(d, (170, 680, 910, 840), (30, 30, 40, 240), 80)
        text(d, (W / 2, 758), "turtle ad", 104, (255, 205, 40), (0, 0, 0), 0, "mm", F_ROUND)
        text(d, (W / 2, 920), "まで", 80, (40, 30, 40), (255, 255, 255), 10, "mm", F_ROUND)
    text(d, (W / 2, 1060), "VOICEVOX:白上虎太郎 / VOICEVOX:春日部つむぎ", 36, (90, 80, 80), (255, 255, 255), 4)
    draw_overlays(im, t)
    return im


def render_range(a, b, out):
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(a, b):
        p.stdin.write(frame(n).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    mode = sys.argv[2] if len(sys.argv) > 2 else "all"
    if mode == "still":
        for tt in [float(x) for x in sys.argv[3].split(",")]:
            frame(int(tt * FPS)).convert("RGB").save(os.path.join(BASE, f"out/still_{VARIANT}_{tt:05.2f}.jpg"), quality=85)
        sys.exit()
    if mode == "seg":
        a, b = int(sys.argv[3]), int(sys.argv[4])
        render_range(a, b, sys.argv[5])
        sys.exit()
    print(NF, END)
    json.dump({"T0": T0, "DUR": DUR, "END": END, "NF": NF}, open(os.path.join(BASE, f"out/timing_{VARIANT}.json"), "w"))
