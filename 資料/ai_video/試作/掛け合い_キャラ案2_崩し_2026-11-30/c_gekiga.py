# 案3「ゆる⇄劇画」：ふだんは線の少ないゆるキャラ。驚き・ツッコミのときだけ
# 顔の形ごと劇画（角ばったアゴ・太いまゆ・影の斜線・歯をくいしばる口）に崩れる
import math
from PIL import ImageDraw, ImageFont
from pen import *

LW = 8
HL = 6  # 劇画の影の線（輪郭より少し細い・太さはそろえる）
expr_list = ["normal", "surprise", "happy", "flat"]
F_ROUND = "/home/user/fermat/資料/ai_video/fonts/RoundedMplus1c-ExtraBold.ttf"


def P(seed):
    return Pen(lw=LW, wob=1.6, jag=0, seed=seed)


HX, HY = 300, 300
GEKI_FACE = [(126, 215), (130, 330), (168, 432), (236, 492), (300, 508), (364, 492), (432, 432), (470, 330), (474, 215)]


def geki_face(p):
    top = Pen.ellpts(HX, HY, 176, 190, 190, 350, 12)
    p.shape(GEKI_FACE + top[::-1], SKIN)
    # 頬の影（斜線）
    segs = [[(110 + i * 22, 520), (170 + i * 22, 380)] for i in range(0, 5)]
    segs += [[(370 + i * 22, 520), (430 + i * 22, 380)] for i in range(0, 6)]
    p.hatch([(130, 360), (168, 432), (236, 492), (250, 460), (190, 400), (175, 360)], segs, HL)
    p.hatch([(470, 360), (432, 432), (364, 492), (350, 460), (410, 400), (425, 360)], segs, HL)
    p.line([(276, 496), (324, 496)], HL)  # アゴのくぼみ


def geki_nose(p):
    p.line([(304, 318), (290, 405)], HL)
    p.line([(276, 408), (290, 420), (304, 414), (318, 420), (332, 408)], HL, step=0)
    p.hatch([(304, 330), (318, 400), (330, 404), (318, 330)], [[(300 + k * 8, 410), (320 + k * 8, 320)] for k in range(4)], HL - 2)
    p.line([(250, 418), (232, 470)], HL); p.line([(350, 418), (368, 470)], HL)


def geki_eye(p, cx, cy, w=50, h=26, pupil=5, lid=True, side=1):
    pts = [(cx - w, cy + 4), (cx - w * 0.4, cy - h), (cx + w * 0.5, cy - h * 0.9), (cx + w, cy + 2), (cx + w * 0.3, cy + h * 0.7), (cx - w * 0.5, cy + h * 0.6)]
    p.shape(pts, WHITE, HL)
    if lid:
        p.line([(cx - w - 6, cy + 2), (cx - w * 0.4, cy - h - 6), (cx + w * 0.5, cy - h - 4), (cx + w + 8, cy)], LW, step=0)
    p.dot(cx, cy - 2, pupil)
    for k in range(2):  # 目の下のしわ
        p.line([(cx - w * 0.6, cy + h + 10 + k * 12), (cx + w * 0.4, cy + h + 6 + k * 12)], HL - 2)


def geki_mouth(p, cx, cy, m, w=70):
    if m == 0:  # 歯をくいしばる
        box = [(cx - w, cy - 16), (cx + w, cy - 16), (cx + w - 6, cy + 20), (cx - w + 6, cy + 20)]
        p.shape(box, WHITE, LW)
        p.line([(cx - w + 4, cy + 2), (cx + w - 4, cy + 2)], HL - 2)
        for k in range(-3, 4):
            p.line([(cx + k * 18, cy - 14), (cx + k * 18, cy + 18)], HL - 2)
        return
    h = 50 if m == 1 else 95
    ww = w if m == 1 else w + 14
    pts = [(cx - ww, cy - 18), (cx + ww, cy - 18), (cx + ww * 0.7, cy - 18 + h), (cx - ww * 0.7, cy - 18 + h)]
    p.shape(pts, MOUTH, LW)
    p.shape([(cx - ww + 8, cy - 16), (cx + ww - 8, cy - 16), (cx + ww - 14, cy), (cx - ww + 14, cy)], WHITE, HL - 2)
    p.shape([(cx - ww * 0.7 + 8, cy - 22 + h), (cx + ww * 0.7 - 8, cy - 22 + h), (cx + ww * 0.6, cy - 36 + h), (cx - ww * 0.6, cy - 36 + h)], WHITE, HL - 2)
    for k in range(-3, 4):
        p.line([(cx + k * 18, cy - 16), (cx + k * 18, cy - 2)], HL - 3)


def gogogo(p, x, y, size=70, n=3):
    d = ImageDraw.Draw(p.im)
    f = ImageFont.truetype(F_ROUND, int(size * p.S))
    for i in range(n):
        d.text(((x + i * 18) * p.S, (y + i * size * 0.9) * p.S), "ゴ", font=f, fill=OL, stroke_width=int(4 * p.S), stroke_fill=WHITE)


def yuru_mouth(p, cx, cy, kind, m):
    if m == 0:
        if kind == "happy":
            p.arc(cx, cy - 18, 30, 24, 20, 160)
        elif kind == "trouble":
            p.line([(cx - 26, cy + 4), (cx - 10, cy - 6), (cx + 6, cy + 4), (cx + 22, cy - 6)], step=0)
        else:
            p.arc(cx, cy - 10, 14, 10, 20, 160)
        return
    w, h = (22, 22) if m == 1 else (34, 40)
    if kind == "happy":
        w, h = w + 8, h + 4
    p.shape([(cx - w, cy - 6), (cx + w, cy - 6)] + Pen.ellpts(cx, cy - 6, w, h, 0, 180, 12)[1:], MOUTH)
    p.ell(cx, cy - 6 + h * 0.6, w * 0.5, h * 0.25, TONGUE, n=12, outline=False)


# ---------------- カイ ----------------
def kai(expr="normal", mouth_open=0, seed=0):
    p = P(seed)
    geki = expr == "surprise"
    p.tube([(260, 820), (256, 925)], 18, SKIN); p.tube([(340, 820), (346, 925)], 18, SKIN)
    p.ell(244, 938, 40, 20, HAIR); p.ell(360, 938, 40, 20, HAIR)
    p.shape([(212, 748), (388, 748), (392, 830), (306, 830), (300, 800), (294, 830), (208, 830)], HAIR)
    arms = {
        "normal": ([(232, 500), (192, 610), (190, 690)], [(368, 500), (408, 610), (410, 690)]),
        "surprise": ([(232, 500), (120, 470), (118, 330)], [(368, 500), (480, 470), (482, 330)]),
        "happy": ([(232, 500), (192, 610), (190, 690)], [(368, 500), (450, 470), (470, 400)]),
        "flat": ([(232, 500), (200, 610), (205, 690)], [(368, 500), (468, 450), (458, 270)]),
    }[expr]
    for a in arms:
        p.tube(a, 17, KAI)
    p.shape([(230, 470), (370, 470)] + [(405, 600), (410, 760), (190, 760), (195, 600)], KAI, step=40)
    p.line([(300, 495), (300, 760)])
    for i, (x, y) in enumerate((arms[0][-1], arms[1][-1])):
        if expr == "flat" and i == 1:
            continue
        p.ell(x, y, 24, 24, SKIN, n=16)
    if expr == "happy":
        p.tube([(476, 396), (484, 352)], 9, SKIN)
    if geki:
        geki_face(p)
    else:
        p.ell(HX, HY, 190, 178, SKIN)
    # 髪（もこもこの短髪＋もみあげ＋アホ毛）
    bumps = []
    for i in range(9):
        a = 190 + i * 20
        rr = 1.12 if i % 2 else 1.0
        t = math.radians(a)
        bumps.append((HX + 192 * rr * math.cos(t), HY + 182 * rr * math.sin(t)))
    edge = [(470, 240), (420, 205), (360, 222), (300, 196), (240, 222), (180, 205), (130, 240)]
    p.shape(bumps + edge, HAIR, step=0)
    p.shape([(112, 230), (140, 230), (140, 300), (118, 296)], HAIR)
    p.shape([(460, 230), (488, 230), (482, 296), (460, 300)], HAIR)
    p.line([(300, 112), (316, 60), (360, 40)])
    p.ell(374, 36, 16, 16, YEL, n=14)
    if expr == "normal":
        p.line([(240, 296), (240, 326)]); p.line([(360, 296), (360, 326)])
        p.ell(196, 360, 26, 14, CHEEK, outline=False); p.ell(404, 360, 26, 14, CHEEK, outline=False)
        yuru_mouth(p, 300, 400, "normal", mouth_open)
    elif geki:
        # 額の縦線（ガーン）
        p.hatch([(126, 215), (474, 215), (472, 290), (128, 290)], [[(140 + k * 22, 220), (140 + k * 22, 286)] for k in range(16)], HL - 2)
        p.shape([(160, 238), (270, 214), (276, 232), (166, 258)], OL, HL)  # 太いまゆ（上がる）
        p.shape([(330, 214), (440, 238), (434, 258), (324, 232)], OL, HL)
        geki_eye(p, 222, 302, 52, 30, 5)
        geki_eye(p, 378, 302, 52, 30, 5)
        geki_nose(p)
        geki_mouth(p, 300, 452, mouth_open, 62)
        for (x, y, r) in ((120, 150, 16), (500, 170, 20), (84, 330, 14), (520, 360, 16)):
            sweat(p, x, y, r)
    elif expr == "happy":
        p.arc(232, 318, 28, 22, 200, 340); p.arc(368, 318, 28, 22, 200, 340)
        p.ell(196, 360, 26, 14, CHEEK, outline=False); p.ell(404, 360, 26, 14, CHEEK, outline=False)
        yuru_mouth(p, 300, 396, "happy", mouth_open)
        star(p, 90, 130, 26)
    else:  # 困り（ゆるいまま）
        p.line([(206, 282), (256, 268)]); p.line([(344, 268), (394, 282)])
        p.dot(238, 312, 9); p.dot(362, 312, 9)
        yuru_mouth(p, 300, 400, "trouble", mouth_open)
        sweat(p, 120, 250, 22)
        p.ell(458, 262, 24, 24, SKIN, n=16)  # 頭をかく手
    return p.out()


# ---------------- ミナ ----------------
def mina(expr="normal", mouth_open=0, seed=0):
    p = P(seed + 3)
    geki = expr in ("surprise", "flat")
    back = [(92, 650), (84, 300)] + Pen.ellpts(HX, HY, 218, 205, 180, 360, 16)[1:-1] + [(516, 300), (508, 650), (400, 636), (300, 650), (200, 636)]
    p.shape(back, HAIR)
    p.tube([(262, 840), (258, 930)], 16, SKIN); p.tube([(338, 840), (342, 930)], 16, SKIN)
    p.ell(246, 942, 36, 18, HAIR); p.ell(356, 942, 36, 18, HAIR)
    p.shape([(214, 750), (386, 750), (424, 850), (176, 850)], HAIR)
    arms = {
        "normal": ([(234, 505), (200, 610), (198, 690)], [(366, 505), (400, 610), (402, 690)]),
        "surprise": ([(234, 505), (150, 470), (140, 410)], [(366, 505), (450, 470), (460, 410)]),
        "happy": ([(234, 505), (200, 610), (198, 690)], [(366, 505), (450, 470), (480, 395)]),
        "flat": ([(234, 505), (200, 610), (198, 690)], [(366, 505), (460, 440)]),
    }[expr]
    for a in arms:
        p.tube(a, 16, MINA)
    p.shape([(234, 478), (366, 478), (402, 600), (408, 765), (192, 765), (198, 600)], MINA, step=40)
    p.shape([(262, 478), (300, 560), (338, 478)], WHITE, LW)
    for y in (600, 660, 720):
        p.dot(300, y, 7)
    hs = [arms[0][-1], arms[1][-1]] if expr != "flat" else [arms[0][-1]]
    for (x, y) in hs:
        p.ell(x, y, 22, 22, SKIN, n=16)
    if expr == "happy":
        p.tube([(488, 388), (500, 344)], 8, SKIN)
    if geki:
        geki_face(p)
    else:
        p.ell(HX, HY, 186, 176, SKIN)
    # 前髪（ぱっつん）
    p.shape(Pen.ellpts(HX, HY, 204, 196, 184, 356, 16) + [(500, 236), (100, 236)], HAIR)
    p.shape([(390, 170), (462, 150), (468, 176), (396, 196)], YEL, LW)
    if expr == "normal":
        p.ell(238, 312, 14, 11, OL, outline=False); p.ell(362, 312, 14, 11, OL, outline=False)
        p.line([(224, 310), (206, 306)]); p.line([(376, 310), (394, 306)])
        p.ell(196, 360, 26, 14, CHEEK, outline=False); p.ell(404, 360, 26, 14, CHEEK, outline=False)
        yuru_mouth(p, 300, 400, "normal", mouth_open)
    elif expr == "happy":
        p.arc(236, 320, 28, 22, 200, 340); p.arc(364, 320, 28, 22, 200, 340)
        p.ell(196, 360, 26, 14, CHEEK, outline=False); p.ell(404, 360, 26, 14, CHEEK, outline=False)
        yuru_mouth(p, 300, 396, "happy", mouth_open)
    elif expr == "surprise":
        p.hatch([(126, 236), (474, 236), (472, 290), (128, 290)], [[(140 + k * 22, 240), (140 + k * 22, 286)] for k in range(16)], HL - 2)
        p.shape([(166, 262), (266, 240), (270, 254), (170, 276)], OL, HL)
        p.shape([(334, 240), (434, 262), (430, 276), (330, 254)], OL, HL)
        geki_eye(p, 226, 312, 50, 30, 5)
        geki_eye(p, 374, 312, 50, 30, 5)
        for x0, s in ((176, -1), (424, 1)):  # まつげ
            p.line([(x0, 318), (x0 + s * 22, 300)], LW)
        geki_nose(p)
        geki_mouth(p, 300, 455, mouth_open, 56)
        sweat(p, 90, 200, 16); sweat(p, 510, 220, 18)
    else:  # ツッコミ（劇画のジト目＋目もとに影＋ゴゴゴ）
        p.hatch([(128, 250), (472, 250), (470, 350), (130, 350)], [[(120 + k * 20, 356), (180 + k * 20, 246)] for k in range(20)], HL - 2)
        p.shape([(168, 272), (280, 296), (276, 312), (164, 290)], OL, HL)  # Vの字まゆ
        p.shape([(432, 272), (320, 296), (324, 312), (436, 290)], OL, HL)
        for cx in (230, 370):
            p.shape([(cx - 50, 326), (cx + 50, 326), (cx + 38, 342), (cx - 38, 342)], WHITE, HL)
            p.dot(cx, 333, 5)
            p.line([(cx - 56, 322), (cx + 56, 322)], LW)
        geki_nose(p)
        if mouth_open == 0:
            p.line([(250, 460), (350, 456)], LW); p.line([(270, 478), (330, 478)], HL - 2)
        else:
            geki_mouth(p, 300, 456, mouth_open, 56)
        # 手刀
        x, y = 470, 420
        p.shape([(x - 24, y + 24), (x - 28, y - 56), (x + 4, y - 74), (x + 28, y - 10), (x + 20, y + 26)], SKIN)
        gogogo(p, 492, 450, 60)
    return p.out()


if __name__ == "__main__":
    from PIL import Image
    sh = Image.new("RGB", (2400, 2000), (250, 246, 236))
    for i, e in enumerate(expr_list):
        k = kai(e, i % 3); sh.paste(k, (600 * i, 0), k)
        m = mina(e, i % 3); sh.paste(m, (600 * i, 1000), m)
    sh.save("/tmp/claude-0/-home-user-turtlead-reels/dc061bd9-c4a7-597d-9b15-9f5eefe4b0df/scratchpad/c_test.jpg")
