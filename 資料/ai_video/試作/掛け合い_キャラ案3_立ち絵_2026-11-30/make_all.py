# 4案の画像（立ち絵・表情・冒頭コマ・会話コマ）と比較シートを作る
import os
from PIL import Image, ImageDraw, ImageFilter
import a_manju, b_anime, c_yuru, d_manga
from frames import opening, talk, font, F_BOLD, F_ROUND, fit

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
BG = (255, 250, 238)
JP = {"normal": "ふつう", "surprise": "驚き", "happy": "笑顔", "jito": "ジト目"}


def white_cut(im):
    """白背景を透明に（AIの表情シート用）"""
    rgb = im.convert("RGB")
    tmp = rgb.copy()
    for xy in ((2, 2), (im.width - 3, 2), (2, im.height - 3), (im.width - 3, im.height - 3)):
        ImageDraw.floodfill(tmp, xy, (255, 0, 255), thresh=40)
    mask = Image.new("L", im.size, 255)
    px, m = tmp.load(), mask.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y] == (255, 0, 255):
                m[x, y] = 0
    out = rgb.convert("RGBA")
    out.putalpha(mask.filter(ImageFilter.GaussianBlur(1)))
    return out


def label(d, xy, s, size=40, fill=(60, 50, 50)):
    d.text(xy, s, font=font(F_BOLD, size), fill=fill, anchor="mm")


# ---- B案の部品 ----
HY = Image.open("b_ai_hyoujou.png").convert("RGB")
cw, ch = HY.width // 3, HY.height // 2
B_EX = {}
for r, who in enumerate(("kai", "mina")):
    for c, k in enumerate(("surprise", "happy", "jito")):
        B_EX[(who, k)] = white_cut(HY.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch)).resize((cw // 2, ch // 2), Image.LANCZOS))
BASE = b_anime.base()
B_FACE = {"kai": (100, 300, 1100, 1700), "mina": (1300, 480, 2300, 1880)}


def b_face(who, m=0, blink=False):
    st = {who: (m, blink)}
    return b_anime.draw(st).crop(B_FACE[who]).resize((400, 560), Image.LANCZOS)


MODS = {"A": a_manju, "C": c_yuru, "D": d_manga}
TITLE = {
    "A": "案A まんじゅう頭（ゆっくり型・顔だけ）",
    "B": "案B すっきりアニメ立ち絵（VOICEVOX型）",
    "C": "案C ゆる線画スタンプ（黒線＋1人1色）",
    "D": "案D 昭和マンガ顔（白目に黒目の点）",
}


def tachie(key):
    if key == "B":
        im = Image.new("RGB", (1600, 1100), BG)
        p = BASE.crop((0, 0, 2400, 2700)).resize((1222, 1375), Image.LANCZOS)
        im.paste(p, (189, 0), p)
        return im
    m = MODS[key]
    a, b = m.kai("normal"), m.mina("normal")
    h = 1000
    im = Image.new("RGB", (1600, 1100), BG)
    a, b = fit(a, h), fit(b, h)
    im.paste(a, (400 - a.width // 2, 1050 - h), a)
    im.paste(b, (1200 - b.width // 2, 1050 - h), b)
    return im


def hyoujou(key):
    im = Image.new("RGB", (2000, 1500), BG)
    d = ImageDraw.Draw(im)
    for r, who in enumerate(("kai", "mina")):
        for c, k in enumerate(("normal", "surprise", "happy", "jito")):
            if key == "B":
                sp = b_face(who) if k == "normal" else B_EX[(who, k)]
            else:
                sp = MODS[key].kai(k, 1 if k != "jito" else 0) if who == "kai" else MODS[key].mina(k, 1 if k != "jito" else 0)
            sp = fit(sp, 440) if key != "C" else fit(sp, 740).crop((0, 0, fit(sp, 740).width, 440))
            if sp.width > 470:
                sp = sp.resize((470, int(sp.height * 470 / sp.width)), Image.LANCZOS)
            im.paste(sp, (c * 500 + 250 - sp.width // 2, r * 500 + 20), sp)
            label(d, (c * 500 + 250, r * 500 + 478), ("カイ " if c == 0 else "") + JP[k] if c else ("カイ" if who == "kai" else "ミナ") + "：ふつう", 36)
    # 下の段：口パク3つ＋目パチ（ここだけ差し替えれば動く）
    d.text((40, 1030), "口パク（閉じ・半開き・大きく）と目パチ ＝ この部品だけ差し替えて動かす", font=font(F_BOLD, 38), fill=(200, 80, 40))
    for i, (mm, bl) in enumerate(((0, False), (1, False), (2, False), (0, True))):
        if key == "B":
            sp = b_face("kai", mm, bl)
        else:
            sp = MODS[key].kai("normal", mm, bl)
        sp = fit(sp, 380) if key != "C" else fit(sp, 640).crop((0, 0, fit(sp, 640).width, 380))
        im.paste(sp, (i * 500 + 250 - sp.width // 2, 1090), sp)
    return im


def kai_surprise(key):
    if key == "B":
        return B_EX[("kai", "surprise")]
    return MODS[key].kai("surprise", 2)


def frames(key):
    if key == "B":
        op = opening(kai_surprise("B"), 760, 800, 1960)
        pair = b_anime.draw({"kai": (0, False), "mina": (2, False)}).crop((0, 120, 2400, 2100))
        pair = pair.resize((880, int(1980 * 880 / 2400)), Image.LANCZOS)
        tk = talk(None, None, by=1920, pair=pair)
    else:
        m = MODS[key]
        hh = {"A": 860, "C": 1150, "D": 900}[key]
        op = opening(kai_surprise(key), hh, 800, 1960 + {"A": 0, "C": 330, "D": 60}[key])
        th = {"A": 520, "C": 700, "D": 640}[key]
        tk = talk(m.kai("normal", 0), m.mina("happy", 2), h=th, by=1900)
    return op, tk


out = {}
for key in "ABCD":
    t = tachie(key); t.save(f"案{key}_立ち絵.png")
    h = hyoujou(key); h.save(f"案{key}_表情と口パク.png")
    op, tk = frames(key)
    op.save(f"案{key}_冒頭コマ.png"); tk.save(f"案{key}_会話コマ.png")
    # 小さいアイコン（記号で誰かわかるか）
    if key == "B":
        ic = [B_EX[("kai", "happy")], B_EX[("mina", "happy")]]
    else:
        ic = [MODS[key].kai("happy", 0), MODS[key].mina("happy", 0)]
    out[key] = (t, h, op, tk, ic)
    print(key, "done")

# ---- 比較シート ----
INFO = {
    "A": ["顔だけ1頭身。ゆっくり解説と同じ置き方（画面下の左右）",
          "良い点：顔が大きく、スマホでも表情がはっきり。字幕と写真のじゃまをしない",
          "弱い点：ゆっくり解説の“まね”に見られる心配。体の動きは出せない",
          "量産：◎ 全部コード。毎日同じ顔・目パチ口パクも自動",
          "IPの強さ：○ ヘッドホン／丸メガネで記号は立つが、絵の格は控えめ"],
    "B": ["AIで作った“ちゃんとした絵”の立ち絵。VOICEVOX系の解説と同じ見せ方",
          "良い点：一番「アニメの主人公」っぽく、パッと見の質が高い。日本の絵柄で自然",
          "弱い点：絵柄自体は今どきのアニメ寄りで、似た絵は多い。表情はAIで作り足す",
          "量産：○ 立ち絵と表情はAIで1回だけ作って固定→目と口だけコードで差し替え",
          "IPの強さ：◎ オレンジのヘッドホン＋丸メガネ＆ミントのピンで、グッズ・LINEにも出せる"],
    "C": ["黒い線＋1人1色だけ。点の目。LINEスタンプのような記号キャラ",
          "良い点：小さくても誰かすぐわかる。スタンプ・アイコンに一番向く",
          "弱い点：あっさりしすぎて「パッとしない」に戻る心配。子ども向けに見えることも",
          "量産：◎ 全部コード。ポーズ追加も簡単",
          "IPの強さ：○ 記号は強いが、絵としての魅力は弱め"],
    "D": ["まん丸顔・白目に黒目の点・太まゆ・斜線のほっぺ。昔のマンガの味",
          "良い点：驚いた時の黒目が小さくなる顔がコミカルでサムネ映えする",
          "弱い点：レトロ感が好みを分ける。今っぽさは弱い",
          "量産：◎ 全部コード",
          "IPの強さ：○ 味はあるが、ありふれた“昔の漫画”に寄りやすい"],
}
SW = 2400
rowsH = 1180
sheet = Image.new("RGB", (SW, 300 + rowsH * 4 + 360), (255, 255, 255))
d = ImageDraw.Draw(sheet)
d.text((60, 60), "カイとミナ キャラ案3（立ち絵で動かす4案）", font=font(F_ROUND, 84), fill=(30, 30, 40))
d.text((60, 175), "全案共通：カイ＝オレンジ×紺・ヘッドホン（ボケ）／ミナ＝ミント×黒・丸メガネ＋桜島ピン（ツッコミ）   2026-11-30 試作", font=font(F_BOLD, 40), fill=(90, 80, 80))
COLS = {"A": (255, 138, 31), "B": (40, 120, 200), "C": (38, 160, 130), "D": (200, 70, 90)}
for i, key in enumerate("ABCD"):
    y0 = 300 + i * rowsH
    d.rectangle((0, y0, SW, y0 + 90), fill=COLS[key])
    d.text((50, y0 + 45), TITLE[key] + ("　★おすすめ" if key == "B" else ""), font=font(F_ROUND, 56), fill=(255, 255, 255), anchor="lm")
    t = Image.open(f"案{key}_立ち絵.png").resize((800, 550), Image.LANCZOS)
    sheet.paste(t, (30, y0 + 110))
    h = Image.open(f"案{key}_表情と口パク.png").resize((800, 600), Image.LANCZOS)
    sheet.paste(h, (30, y0 + 570))
    op = Image.open(f"案{key}_冒頭コマ.png").resize((540, 960), Image.LANCZOS)
    tk = Image.open(f"案{key}_会話コマ.png").resize((540, 960), Image.LANCZOS)
    sheet.paste(op, (860, y0 + 110)); sheet.paste(tk, (1420, y0 + 110))
    d.text((1130, y0 + 1095), "冒頭コマ", font=font(F_BOLD, 34), fill=(90, 80, 80), anchor="mm")
    d.text((1690, y0 + 1095), "会話コマ", font=font(F_BOLD, 34), fill=(90, 80, 80), anchor="mm")
    ty = y0 + 130
    for j, line in enumerate(INFO[key]):
        import textwrap
        for k, part in enumerate(textwrap.wrap(line, 11)):
            d.text((1990, ty), part, font=font(F_BOLD, 30), fill=(40, 30, 40) if j else (120, 100, 100))
            ty += 42
        ty += 22
y = 300 + rowsH * 4 + 30
d.rectangle((0, y - 10, SW, y + 340), fill=(255, 246, 220))
d.text((60, y + 20), "おすすめ：案B（AI立ち絵1枚を固定＋目と口だけコードで動かす）", font=font(F_ROUND, 58), fill=(200, 60, 30))
d.text((60, y + 110), "理由：4案で一番「看板キャラ」の格がある。普通の日本の男の子・女の子で、かわいすぎず崩しすぎず。", font=font(F_BOLD, 40), fill=(40, 30, 40))
d.text((60, y + 170), "量産：同じ1枚を毎日使うので顔がブレない（ゆっくり解説と同じ“差し替え式”）。表情は今回の1枚を固定して使う。", font=font(F_BOLD, 40), fill=(40, 30, 40))
d.text((60, y + 240), "画像：B＝CanvaのAI画像生成（追加費用なし）／A・C・D＝コードで描画。既存キャラ（ゆっくり・ずんだもん等）には似せていません。", font=font(F_BOLD, 34), fill=(110, 100, 100))
sheet.save("キャラ案3_比較.png")
print(sheet.size)
