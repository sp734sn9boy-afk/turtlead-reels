#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
マイタウンガイド（@my_town_guide）のリールを作る道具（2026-12-04 仕組み担当 Claude 作成）

使い方は 資料/guide_reels/手順.md を読むこと。サブコマンド:
  ebooks              電子ブックの誌面画像（ページごと）を取ってくる（公開ページ turtle-ad.com/ebooks/）
  groups              企業一覧.xlsx を名寄せして まとめ用の組 / 1ページ企業一覧 のCSVを作る
  page   <版> <ページ>  誌面の1ページを確認用JPGに書き出す（中身の確認用）
  one    <会社ID>      1ページ企業の月替わりリールを作る（spec_1page.json の1件）
  matome <組ID>        地域・業種まとめリールを作る（まとめ組.csv の1組）
  check  <mp4>         書き出した動画の確認（形式・長さ・音量・最初/途中/最後のコマ）
  track               予定表に入れる行.json から 月別の投稿管理.csv を作る（済の印は残す）
  plan   <開始日> <終了日> 投稿時刻を n8n のルールどおりに計算し、予定表に入れる行（予定表に入れる行.json）を作る

動画の形：1080x1920 / H.264 (yuv420p, high) / AAC 44.1kHz / 30fps / 15〜60秒
声：VOICEVOX:春日部つむぎ（speaker 8）。my_town_guide の自動投稿は投稿文に「VOICEVOX:春日部つむぎ」が無いと止まる。
"""
import json, os, re, subprocess, sys, math, glob, csv, hashlib, unicodedata, datetime, urllib.request, urllib.parse
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_B = os.path.join(HERE, 'fonts', 'NotoSansJP-Bold.ttf')
FONT_R = os.path.join(HERE, 'fonts', 'RoundedMplus1c-ExtraBold.ttf')
EBOOK_DIR = os.environ.get('GUIDE_EBOOKS', '/tmp/guide_ebooks')   # 誌面画像の置き場（リポジトリに入れない）
WORK = os.environ.get('GUIDE_WORK', '/tmp/guide_work')
OUT = os.path.join(HERE, 'out')                                      # 完成動画（リポジトリに入れる・1本数MB）
VV = os.environ.get('VOICEVOX', 'http://localhost:50021')
SPEAKER = 8  # 春日部つむぎ ノーマル
W, H, FPS = 1080, 1920, 30

# 版（誌面読取JSONのファイル名）→ 電子ブックの名前・表示名
EDITIONS = {
    'aira': ('aira-2026', '姶良市'), 'akune': ('akune-2026', '阿久根市'), 'amami': ('amami-2026', '奄美大島'),
    'hioki': ('hioki-2026', '日置市'), 'ibusuki': ('ibusuki-2025', '指宿市'), 'ichiki': ('ichikikushikino-2026', 'いちき串木野市'),
    'isa': ('isa-2026', '伊佐'), 'izumi': ('izumi-2025', '出水市'), 'kanoya': ('kanoya-2026', '鹿屋市'),
    'kimotsuki': ('kimotsuki-2026', '肝属'), 'kirishima': ('kirishima-2026', '霧島市'), 'matsumoto': ('matsumoto-2026', '松元'),
    'minamikyushu': ('minamikyushu-2026', '南九州市'), 'minamisatsuma': ('minamisatsuma-2025', '南さつま市'),
    'okinoerabu': ('okinoerabu-2026', '沖永良部'), 'satsuma': ('satsuma-2026', 'さつま町'), 'sendai': ('satsumasendai-2026', '薩摩川内市'),
    'shibushi': ('shibushi-2026', '志布志'), 'soo': ('soo-2026', '曽於市'), 'tanegashima': ('tanegashima-2026', '種子島'),
    'tokunoshima': ('tokunoshima-2026', '徳之島'),
}
# 電子ブックがまだ2025年版の版（誌面画像が2026年の冊子と違う可能性 → まとめに使わない）
OLD_EBOOK = {'ibusuki', 'izumi', 'minamisatsuma'}
LABEL2KEY = {v[1]: k for k, v in EDITIONS.items()}
LABEL2KEY.update({'志布志市': 'shibushi', '伊佐市': 'isa', '奄美': 'amami'})

GENRE = {'飲食': '飲食店', '自動車': '車屋さん', '工務店・建築': '工務店・建築会社', 'リフォーム': 'リフォーム会社',
         '塗装・防水・板金': '塗装・板金の会社', '小売': 'お店', '葬祭': '葬儀社', '林業・農業': '林業・農業の会社',
         '観光・宿泊': '宿・おでかけスポット', '介護・福祉': '介護・福祉サービス', '士業・保険': '相談できる専門家',
         '医療・歯科': '病院・歯科・薬局', 'その他': '地域の会社', '酒類・その他': '焼酎・お酒の蔵元',
         'ゴルフ・レジャー': 'レジャー・遊び場', '不動産': '不動産会社', '美容・理容': '美容サロン', 'コンビニ・お買い物': 'お店'}

# 1ページ企業（まとめに入れない）。2026-12-04 オーナー決定の22社＋対象のまま5社＋投稿済み10社
ONE_PAGE_NAMES = ['杉優鹿児島', '匠塗', '忠元斎場', '孔明閣', 'カネユミ建築', '大徳防水', '正徳林業', 'くじら亭', '蒼天産業', '山坂',
                  '荒平建築板金塗装', '川畑建築板金工業', 'アスカレンタカー', '森商事', 'カーライフ清水', 'フラット7', 'SOUTH-HILL',
                  'KN工業', '吉村工務店', 'システムラボ', 'ゆしきゃ', 'トータル', '美建', '塗木板金塗装', 'ナカハラ', 'あおきスタンド',
                  '嘉和山業', '宮田塗装', '上野住建', '心栄建設', 'RISE', '大蔵堂', '日置住建', '松元塗装', '中原総建', 'SARIX', 'ひかり',
                  'アスカコーポレーション', '主婦の店', 'にくまる亭', 'JA葬祭', 'ルミエール', '竹中池']
# まとめの地域の順番（2026-12-04 オーナー決定）。この順に毎日1本ずつ回す。ほかの版はこの後ろ
ISLANDS = {'amami', 'tokunoshima', 'okinoerabu', 'tanegashima'}  # 飲食店のまとめは離島だけ（2026-12-04 オーナー決定）
MATOME_ORDER = ['isa', 'aira', 'akune', 'soo', 'shibushi', 'kimotsuki', 'kanoya', 'matsumoto', 'amami']


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, **kw)


def norm(s):
    s = unicodedata.normalize('NFKC', str(s or ''))
    for w in ['株式会社', '有限会社', '合同会社', '(株)', '(有)', '(合)', '㈱', '㈲', '一般社団法人', '社会福祉法人', '公益社団法人', '医療法人']:
        s = s.replace(unicodedata.normalize('NFKC', w), '')
    s = re.sub(r'[\(（][^)）]*[\)）]', '', s)
    return re.sub(r'[\s・/／\-ー〜~、。,.!！\'"「」]', '', s).lower()


# ---------------------------------------------------------------- 誌面画像
def cmd_ebooks():
    os.makedirs(EBOOK_DIR, exist_ok=True)
    for key, (book, label) in EDITIONS.items():
        d = os.path.join(EBOOK_DIR, book)
        os.makedirs(d, exist_ok=True)
        html = urllib.request.urlopen(f'https://www.turtle-ad.com/ebooks/{book}/', timeout=30).read().decode('utf-8')
        base = re.search(r'base href="([^"]+)"', html).group(1)
        n = len(re.findall(r'"page": \d+', html))
        for i in range(1, n + 1):
            p = os.path.join(d, f'{i:02d}.webp')
            if not os.path.exists(p):
                urllib.request.urlretrieve(f'https://www.turtle-ad.com{base}{i:02d}-zoom.webp', p)
        print(book, n, 'pages')


def page_path(key, page):
    p = os.path.join(EBOOK_DIR, EDITIONS[key][0], f'{int(page):02d}.webp')
    if not os.path.exists(p):
        raise SystemExit(f'誌面画像がありません: {p}（先に ebooks を実行）')
    return p


def cmd_page(key, page, out=None):
    im = Image.open(page_path(key, page)).convert('RGB')
    im.thumbnail((1000, 1000))
    out = out or os.path.join(WORK, f'page_{key}_{int(page):02d}.jpg')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, quality=85)
    print(out)


# ---------------------------------------------------------------- 名寄せ・組づくり
def load_reads():
    reads = {}
    for f in glob.glob(os.path.join(HERE, '誌面読取', '*.json')):
        key = os.path.basename(f)[:-5]
        reads[key] = json.load(open(f, encoding='utf-8'))[0]['pages']
    return reads


SIZE_RANK = {'1ページ': 5, '1/2ページ': 4, '1/4ページ': 3, '小枠': 1}


def find_page(reads, key, name, phone=''):
    """その版の誌面読取から、会社がのっているページ（一番大きい枠）を探す"""
    n = norm(name)
    ph = re.sub(r'\D', '', str(phone or ''))[:10]
    best = None
    for p in reads.get(key, []):
        for a in p['ads']:
            an = norm(a['name'])
            hit = (n and an and (n in an or an in n)) or (ph and len(ph) >= 9 and ph in re.sub(r'\D', '', a.get('phone', '')))
            if hit:
                r = SIZE_RANK.get(a.get('size', ''), 2)
                if not best or r > best[0]:
                    best = (r, p['page'], a)
    return best


def cmd_groups(xlsx):
    import openpyxl
    wb = openpyxl.load_workbook(xlsx, data_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    head = [str(h) for h in rows[0]]
    idx = {h: i for i, h in enumerate(head)}
    reads = load_reads()
    seen = {}
    comp = []
    for r in rows[1:]:
        if not r or not r[idx['会社名']]:
            continue
        name = str(r[idx['会社名']]).strip()
        basis = str(r[idx['1ページ判定の根拠']] or '')
        if '対象外' in basis:
            continue
        areas = [a.strip() for a in str(r[idx['掲載エリア']] or '').split('、') if a.strip()]
        phone = str(r[idx['電話']] or '')
        k = norm(name)
        ph = re.sub(r'\D', '', phone)[:10]
        dup = seen.get(k) or (ph and len(ph) >= 9 and seen.get('tel' + ph + str(r[idx['業種']])))
        if dup:
            continue
        rec = dict(no=r[idx['No']], name=name, region=r[idx['地域']], areas=areas, genre=str(r[idx['業種']] or 'その他'),
                   addr=str(r[idx['所在地']] or ''), phone=phone, one=str(r[idx['1ページ以上']] or ''), basis=basis)
        seen[k] = rec
        if ph:
            seen['tel' + ph + rec['genre']] = rec
        comp.append(rec)
    # 1ページ企業は まとめに入れない
    def is_one(c):
        return any(norm(x) in norm(c['name']) for x in ONE_PAGE_NAMES)
    pool = {}
    skipped = []
    for c in comp:
        if is_one(c):
            continue
        key = next((LABEL2KEY.get(a) for a in c['areas'] if LABEL2KEY.get(a) and LABEL2KEY.get(a) not in OLD_EBOOK), None)
        if not key:
            skipped.append((c, '電子ブックが2025年版か版不明'))
            continue
        hit = find_page(reads, key, c['name'], c['phone'])
        if not hit:
            # ほかの版も探す
            for a in c['areas']:
                k2 = LABEL2KEY.get(a)
                if k2 and k2 not in OLD_EBOOK:
                    hit = find_page(reads, k2, c['name'], c['phone'])
                    if hit:
                        key = k2
                        break
        if not hit:
            skipped.append((c, '誌面読取でページが見つからない'))
            continue
        c['key'], c['page'], c['size'] = key, hit[1], hit[2].get('size', '')
        if c['genre'] == '飲食' and key not in ISLANDS:
            skipped.append((c, '本土の飲食店はまとめに入れない（2026-12-04 オーナー決定。飲食店のまとめは離島だけ）'))
            continue
        pool.setdefault((key, c['genre']), []).append(c)
    groups = []
    rest = {}
    for (key, genre), cs in sorted(pool.items()):
        cs.sort(key=lambda c: -SIZE_RANK.get(c['size'], 2))
        while len(cs) >= 4:
            groups.append((key, GENRE.get(genre, genre), cs[:4]))
            cs = cs[4:]
        if len(cs) >= 3:
            groups.append((key, GENRE.get(genre, genre), cs))
        elif cs:
            rest.setdefault(key, []).extend(cs)
    for key, cs in sorted(rest.items()):
        while len(cs) >= 3:
            take = cs[:4] if len(cs) != 5 else cs[:3]
            groups.append((key, 'お店・会社', take))
            cs = cs[len(take):]
        for c in cs:
            skipped.append((c, '同じ地域で組が作れない（2社以下）'))
    # 並べ方：MATOME_ORDER の地域を順番に1本ずつ。同じ地域の中では業種が続かないように
    byed = {}
    for g in groups:
        byed.setdefault(g[0], []).append(g)
    for k in byed:  # 大きい枠が多い組を先に
        byed[k].sort(key=lambda g: (g[1] == 'お店・会社', -sum(SIZE_RANK.get(c['size'], 2) for c in g[2])))
    order = []
    eds = MATOME_ORDER + sorted(k for k in byed if k not in MATOME_ORDER)
    for phase in (MATOME_ORDER, [k for k in eds if k not in MATOME_ORDER]):
        while any(byed.get(k) for k in phase):
            for k in phase:
                if byed.get(k):
                    last = order[-1][1] if order else None
                    j = next((i for i, g in enumerate(byed[k]) if g[1] != last and g[1] != 'お店・会社'), None)
                    if j is None:
                        j = next((i for i, g in enumerate(byed[k]) if g[1] != last), 0)
                    order.append(byed[k].pop(j))
    with open(os.path.join(HERE, 'まとめ組.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['組ID', '順番', '版', '版キー', '業種', '会社1', 'ページ1', '会社2', 'ページ2', '会社3', 'ページ3', '会社4', 'ページ4', '投稿予定日', '状態'])
        for i, (key, genre, cs) in enumerate(order, 1):
            row = [f'G{i:03d}', i, EDITIONS[key][1], key, genre]
            for j in range(4):
                if j < len(cs):
                    row += [cs[j]['name'], cs[j]['page']]
                else:
                    row += ['', '']
            row += ['', '']
            wr.writerow(row)
    with open(os.path.join(HERE, 'まとめに入らなかった会社.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['No', '会社名', '掲載エリア', '業種', '理由'])
        for c, why in skipped:
            wr.writerow([c['no'], c['name'], '、'.join(c['areas']), c['genre'], why])
    one = [c for c in comp if is_one(c) or c['one'] == '○']
    with open(os.path.join(HERE, '1ページ企業_一覧.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['No', '会社名', '掲載エリア', '業種', '電話', '一覧の1ページ印', '1ページ判定の根拠'])
        for c in one:
            wr.writerow([c['no'], c['name'], '、'.join(c['areas']), c['genre'], c['phone'], c['one'], c['basis']])
    print('会社(名寄せ後)', len(comp), '/ まとめ組', len(order), '/ まとめ外', len(skipped), '/ 1ページ', len(one))


# ---------------------------------------------------------------- 声
def voice(text, out, speed=1.12):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    if os.path.exists(out):
        return out
    q = urllib.parse.quote(text)
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    aq = json.loads(op.open(urllib.request.Request(f'{VV}/audio_query?speaker={SPEAKER}&text={q}', method='POST'), timeout=60).read())
    aq['speedScale'] = speed
    aq['intonationScale'] = 1.15
    aq['prePhonemeLength'] = 0.05
    aq['postPhonemeLength'] = 0.15
    aq['outputSamplingRate'] = 44100
    req = urllib.request.Request(f'{VV}/synthesis?speaker={SPEAKER}', data=json.dumps(aq).encode(), method='POST',
                                 headers={'Content-Type': 'application/json'})
    open(out, 'wb').write(op.open(req, timeout=120).read())
    return out


def wav_len(p):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout
    return float(o.strip())


# ---------------------------------------------------------------- 描画の部品
_fc = {}


def font(size, rounded=False):
    k = (size, rounded)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(FONT_R if rounded else FONT_B, size)
    return _fc[k]


def wrap(text, f, maxw):
    """日本語を幅で折り返す（/ で強制改行）"""
    lines = []
    for para in text.split('/'):
        cur = ''
        for ch in para:
            if f.getlength(cur + ch) > maxw and cur:
                # 句読点・小さい字は行頭にしない
                if ch in '、。」）)ぁぃぅぇぉっゃゅょァィゥェォッャュョー！？!?' and len(cur) > 1:
                    lines.append(cur[:-1])
                    cur = cur[-1] + ch
                else:
                    lines.append(cur)
                    cur = ch
            else:
                cur += ch
        lines.append(cur)
    return lines


def fit_text(text, maxw, maxh, start=96, rounded=False, minsize=34, spacing=1.25):
    # まず「/ で区切った行を途中で折り返さない」大きさを探す（言葉の途中で改行しないため）
    segs = text.split('/')
    s = start
    while s >= minsize:
        f = font(s, rounded)
        if all(f.getlength(x) <= maxw for x in segs) and len(segs) * s * spacing <= maxh:
            return f, segs, s
        s -= 2
    s = start
    while s >= minsize:
        f = font(s, rounded)
        ls = wrap(text, f, maxw)
        if len(ls) * s * spacing <= maxh and all(f.getlength(l) <= maxw for l in ls):
            return f, ls, s
        s -= 4
    f = font(minsize, rounded)
    return f, wrap(text, f, maxw), minsize


def draw_lines(d, lines, f, size, cx, y, fill, spacing=1.25, stroke=0, stroke_fill=None):
    for i, l in enumerate(lines):
        w = f.getlength(l)
        d.text((cx - w / 2, y + i * size * spacing), l, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)


NAVY = (27, 33, 48)
CREAM = (249, 246, 238)
ORANGE = (240, 112, 56)
GREEN = (34, 158, 92)
BLUE = (38, 120, 196)
YELLOW = (255, 200, 48)
ACC = [GREEN, ORANGE, BLUE]


def pr_badge(d, edition):
    d.rounded_rectangle((36, 56, 116, 104), 10, fill=(255, 255, 255))
    d.text((52, 58), 'PR', font=font(34), fill=NAVY)
    t = f'MY TOWN GUIDE 2026 {edition}版'
    d.text((136, 62), t, font=font(30), fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))


def page_layer(src, box_w, box_h, zoom, focus=(0.5, 0.5)):
    """誌面画像を box に収める（zoom>1 で focus に寄る）"""
    iw, ih = src.size
    base = min(box_w / iw, box_h / ih)
    s = base * zoom
    cw, ch = box_w / s, box_h / s
    cx = min(max(focus[0] * iw, cw / 2), iw - cw / 2) if cw < iw else iw / 2
    cy = min(max(focus[1] * ih, ch / 2), ih - ch / 2) if ch < ih else ih / 2
    l, t = cx - cw / 2, cy - ch / 2
    img = src.crop((int(l), int(t), int(l + cw), int(t + ch))).resize((int(min(box_w, iw * s)), int(min(box_h, ih * s))), Image.BILINEAR)
    return img


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


# ---------------------------------------------------------------- 場面
class Scene:
    def __init__(self, kind, say, read=None, **kw):
        self.kind, self.say, self.read, self.kw = kind, say, read, kw
        self.dur = 0
        self.wav = None


def render_video(scenes, page_img, edition, out_mp4, workdir, accent=ORANGE):
    os.makedirs(workdir, exist_ok=True)
    # 声
    for i, sc in enumerate(scenes):
        txt = sc.read or sc.say
        h = hashlib.md5(txt.encode()).hexdigest()[:12]
        sc.wav = voice(txt, os.path.join(workdir, 'voice', f'{h}.wav'))
        sc.dur = wav_len(sc.wav) + sc.kw.get('pad', 0.35)
    total = sum(sc.dur for sc in scenes)
    # 音（シーンの頭に声を置く）
    concat = os.path.join(workdir, 'voice_all.wav')
    inputs, filt = [], []
    t = 0
    for i, sc in enumerate(scenes):
        inputs += ['-i', sc.wav]
        filt.append(f'[{i}:a]aresample=44100,adelay={int(t * 1000)}|{int(t * 1000)}[a{i}]')
        t += sc.dur
    filt.append(''.join(f'[a{i}]' for i in range(len(scenes))) + f'amix=inputs={len(scenes)}:normalize=0,apad,atrim=0:{total:.3f},loudnorm=I=-16:TP=-1.5:LRA=11[out]')
    run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(filt), '-map', '[out]', '-ar', '44100', '-ac', '2', concat])
    # 誌面（大きさを先にそろえておく）
    pg = page_img.convert('RGB')
    pg.thumbnail((1500, 2100))
    blur = pg.resize((W, int(pg.height * W / pg.width))).filter(ImageFilter.GaussianBlur(28))
    bg = Image.new('RGB', (W, H), NAVY)
    by = (H - blur.height) // 2
    bg.paste(blur, (0, by))
    bg = Image.blend(bg, Image.new('RGB', (W, H), NAVY), 0.55)
    # 映像
    tmp_v = os.path.join(workdir, 'video.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '24', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level', '4.1',
                          '-r', str(FPS), tmp_v], stdin=subprocess.PIPE)
    nframes = int(round(total * FPS))
    starts = []
    t = 0
    for sc in scenes:
        starts.append(t)
        t += sc.dur
    cache = {}
    for fi in range(nframes):
        tt = fi / FPS
        si = max(i for i, s in enumerate(starts) if s <= tt + 1e-9)
        sc = scenes[si]
        lt = tt - starts[si]
        fr = draw_scene(sc, lt, bg, pg, edition, accent, cache, si)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    p.wait()
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)
    run(['ffmpeg', '-v', 'error', '-y', '-i', tmp_v, '-i', concat, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k',
         '-ar', '44100', '-movflags', '+faststart', '-shortest', out_mp4])
    return total


def draw_scene(sc, lt, bg, pg, edition, accent, cache, si):
    k = sc.kind
    kw = sc.kw
    a = ease(lt / 0.35)
    img = bg.copy()
    d = ImageDraw.Draw(img)
    if k == 'hook':
        # 誌面を大きく見せて、上に問いかけの帯
        z = 1.0 + 0.06 * min(lt / max(sc.dur, 0.1), 1)
        pl = page_layer(pg, 980, 1380, z)
        img.paste(pl, ((W - pl.width) // 2, 330))
        d = ImageDraw.Draw(img)
        y0 = 560
        d.rectangle((0, y0, W, y0 + 560), fill=(0, 0, 0))
        img2 = Image.blend(img, bg, 0)
        d = ImageDraw.Draw(img)
        f1 = font(46)
        draw_lines(d, [kw.get('top', '').replace('/', '')], f1, 46, W / 2, y0 + 40, (255, 255, 255))
        d.rectangle((0, y0 + 120, W, y0 + 420), fill=accent)
        f, ls, s = fit_text(kw['big'], 960, 270, 104, rounded=False, minsize=56, spacing=1.18)
        th = len(ls) * s * 1.18
        draw_lines(d, ls, f, s, W / 2, y0 + 120 + (300 - th) / 2 - 6, (255, 255, 255), spacing=1.18)
        draw_lines(d, [kw.get('bottom', '')], f1, 46, W / 2, y0 + 450, (255, 255, 255))
    elif k == 'name':
        z = 1.0 + 0.08 * min(lt / max(sc.dur, 0.1), 1)
        pl = page_layer(pg, 940, 1180, z)
        img.paste(pl, ((W - pl.width) // 2, 170))
        d = ImageDraw.Draw(img)
        y0 = 1390
        d.rectangle((0, y0, W, y0 + 380), fill=CREAM)
        draw_lines(d, [kw.get('sub', '')], font(44), 44, W / 2, y0 + 36, (90, 90, 90))
        f, ls, s = fit_text(kw['title'], 980, 220, 104, minsize=50, spacing=1.15)
        draw_lines(d, ls, f, s, W / 2, y0 + 110 + (220 - len(ls) * s * 1.15) / 2, NAVY, spacing=1.15)
    elif k == 'point':
        n = kw['n']
        col = ACC[(n - 1) % 3]
        # 上：誌面（ゆっくり寄る）
        z = 1.25 + 0.15 * min(lt / max(sc.dur, 0.1), 1)
        pl = page_layer(pg, W, 900, z, kw.get('focus', (0.5, 0.5)))
        img.paste(pl, ((W - pl.width) // 2, 140))
        d = ImageDraw.Draw(img)
        y0 = 1040
        d.rectangle((0, y0, W, H), fill=CREAM)
        d.rectangle((0, y0, W, y0 + 14), fill=col)
        num = f'{n:02d}'
        d.text((W / 2 - font(150, True).getlength(num) / 2, y0 + 40), num, font=font(150, True), fill=col)
        f, ls, s = fit_text(kw['text'], 960, 360, 84, minsize=44, spacing=1.25)
        oy = int(30 * (1 - a))
        draw_lines(d, ls, f, s, W / 2, y0 + 250 + oy, NAVY, spacing=1.25)
        draw_lines(d, [f'強み {n} / {kw.get("of", 3)}' if kw.get('label', True) else ''], font(36), 36, W / 2, y0 + 700, (120, 120, 120))
    elif k == 'tel':
        pl = page_layer(pg, 760, 980, 1.0)
        img.paste(pl, ((W - pl.width) // 2, 170))
        d = ImageDraw.Draw(img)
        y0 = 1190
        d.rectangle((0, y0, W, y0 + 560), fill=accent)
        f, ls, s = fit_text(kw['title'], 980, 120, 64, minsize=40, spacing=1.1)
        draw_lines(d, ls, f, s, W / 2, y0 + 30, (255, 255, 255), spacing=1.1)
        tels = kw['tel'] if isinstance(kw['tel'], list) else [kw['tel']]
        if len(tels) <= 2:
            ft, _, ts = fit_text('TEL ' + max(tels, key=len), 1000, 120, 92, minsize=48)
            for i, tl in enumerate(tels):
                draw_lines(d, ['TEL ' + tl], ft, ts, W / 2, y0 + 170 + i * (ts + 22), (255, 255, 255))
        else:
            ft, _, ts = fit_text(max(tels, key=len), 1000, 60, 56, minsize=36)
            for i, tl in enumerate(tels):
                draw_lines(d, [tl], ft, ts, W / 2, y0 + 150 + i * (ts + 18), (255, 255, 255))
        if kw.get('addr'):
            f2, l2, s2 = fit_text(kw['addr'], 980, 110, 40, minsize=30, spacing=1.2)
            draw_lines(d, l2, f2, s2, W / 2, y0 + 410, (255, 255, 255), spacing=1.2)
    elif k == 'outro':
        pl = page_layer(pg, 700, 900, 1.0)
        img.paste(pl, ((W - pl.width) // 2, 200))
        d = ImageDraw.Draw(img)
        y0 = 1150
        d.rectangle((0, y0, W, y0 + 520), fill=CREAM)
        f, ls, s = fit_text(f'マイタウンガイド2026/{kw.get("edlabel", edition + "版")}に掲載中', 980, 170, 62, minsize=36, spacing=1.2)
        draw_lines(d, ls, f, s, W / 2, y0 + 40, NAVY, spacing=1.2)
        draw_lines(d, ['冊子は地域のお店などで無料配布中'], font(40), 40, W / 2, y0 + 230, (90, 90, 90))
        d.rounded_rectangle((120, y0 + 310, W - 120, y0 + 480), 50, fill=accent)
        draw_lines(d, ['フォローしてチェック'], font(38), 38, W / 2, y0 + 322, (255, 255, 255))
        draw_lines(d, ['@my_town_guide'], font(58), 58, W / 2, y0 + 384, (255, 255, 255))
    elif k == 'matome_hook':
        # 4社の誌面を並べた上に大きな見出し
        if 'grid' not in cache:
            cache['grid'] = make_grid(kw['pages'], kw.get('views'))
        img.paste(cache['grid'], (0, 0))
        img = Image.blend(img, Image.new('RGB', (W, H), NAVY), 0.35)
        d = ImageDraw.Draw(img)
        y0 = 620
        d.rectangle((0, y0, W, y0 + 640), fill=(255, 255, 255))
        draw_lines(d, [kw['top']], font(60), 60, W / 2, y0 + 50, accent)
        f, ls, s = fit_text(kw['big'], 980, 330, 130, minsize=64, spacing=1.12)
        draw_lines(d, ls, f, s, W / 2, y0 + 150 + (330 - len(ls) * s * 1.12) / 2, NAVY, spacing=1.12)
        draw_lines(d, [kw['bottom']], font(48), 48, W / 2, y0 + 520, (90, 90, 90))
    elif k == 'matome_item':
        if ('pg', si) not in cache:
            cache[('pg', si)] = load_page_small(kw['page'])
        p2 = cache[('pg', si)]
        frac, fx, fy = kw['view']
        bh = 860 if frac < 1 else 1240
        pl = view_layer(p2, 1040, bh, frac, fx, fy, 1.0 + 0.06 * min(lt / max(sc.dur, 0.1), 1))
        top = 200 + (1240 - bh) // 2
        img.paste(pl, ((W - pl.width) // 2, top + (bh - pl.height) // 2))
        d = ImageDraw.Draw(img)
        y0 = 1470
        d.rectangle((0, y0, W, H), fill=CREAM)
        d.rectangle((0, y0, W, y0 + 12), fill=ACC[(kw['n'] - 1) % 3])
        draw_lines(d, [f'{kw["n"]} / {kw["of"]}　{kw["genre"]}'], font(40), 40, W / 2, y0 + 34, (110, 110, 110))
        f, ls, s = fit_text(kw['name'], 1000, 200, 92, minsize=40, spacing=1.12)
        draw_lines(d, ls, f, s, W / 2, y0 + 100 + (200 - len(ls) * s * 1.12) / 2, NAVY, spacing=1.12)
        draw_lines(d, [f'誌面 {kw["pageno"]}ページに掲載'], font(32), 32, W / 2, y0 + 330, (130, 130, 130))
    if k not in ('matome_hook',):
        pr_badge(d, edition)
    else:
        pr_badge(d, edition)
    return img


def make_grid(pages, views=None):
    g = Image.new('RGB', (W, H), NAVY)
    cw, ch = W // 2, H // 2
    for i, pp in enumerate(pages[:4]):
        im = load_page_small(pp)
        if views:
            fr, fx, fy = views[i]
            im = view_layer(im, cw, ch, fr, fx, fy)
        s = max(cw / im.width, ch / im.height)
        im = im.resize((int(im.width * s), int(im.height * s)))
        l = (im.width - cw) // 2
        t = (im.height - ch) // 2
        g.paste(im.crop((l, t, l + cw, t + ch)), ((i % 2) * cw, (i // 2) * ch))
    return g


_pc = {}


def load_page_small(pp):
    if pp not in _pc:
        im = Image.open(page_path(*pp)).convert('RGB')
        im.thumbnail((1500, 2100))
        _pc[pp] = im
    return _pc[pp]


# ---------------------------------------------------------------- 1ページ企業
def cmd_one(cid, spec_file=None):
    spec_file = spec_file or os.path.join(HERE, 'spec_1page.json')
    specs = json.load(open(spec_file, encoding='utf-8'))
    sp = next(s for s in specs if s['id'] == cid)
    key, page = sp['page']
    pg = Image.open(page_path(key, page))
    ed = sp.get('edition_short', EDITIONS[key][1])
    nm_read = sp.get('name_read')  # 読み方が確かな時だけ名前を読む
    sc = []
    sc.append(Scene('hook', sp['hook_say'], sp.get('hook_read'), top=sp['hook_top'], big=sp['hook_big'], bottom=sp['hook_bottom']))
    name_say = sp.get('name_say') or (f'マイタウンガイド{ed}版にのっている、{sp["name"]}です。')
    sc.append(Scene('name', name_say, sp.get('name_say_read'), title=sp['name'], sub=sp['name_sub']))
    for i, pt in enumerate(sp['points'], 1):
        sc.append(Scene('point', pt['say'], pt.get('read'), n=i, of=len(sp['points']), text=pt['text'], focus=tuple(pt.get('focus', (0.5, 0.5))),
                        label=sp.get('point_label', True)))
    sc.append(Scene('tel', sp.get('tel_say', 'お問い合わせは、お電話で。番号は、投稿文にものせています。'), None,
                    title=sp['name'], tel=sp['tel'], addr=sp.get('addr_short', '')))
    sc.append(Scene('outro', sp.get('outro_say', 'くわしくは、マイタウンガイドで。フォローして、地域の情報をチェックしてね。'), None,
                    edlabel=sp.get('edlabel', ed + '版'), pad=0.9))
    out = os.path.join(OUT, sp['month'], f'{cid}_{sp["file_stub"]}_3つの強み_{sp["month"]}.mp4')
    acc = {'orange': ORANGE, 'green': GREEN, 'blue': BLUE}.get(sp.get('color', 'orange'), ORANGE)
    total = render_video(sc, pg, ed, out, os.path.join(WORK, cid), accent=acc)
    print(out, f'{total:.1f}s')
    return out


def caption_one(sp):
    c = sp['cap']
    L = [f"【PR】{c['title']}", '', c['lead'], '']
    for pt in sp['points']:
        L.append('✔ ' + pt['text'].replace('/', ' '))
    L.append('')
    if c.get('addr'):
        L.append('📍' + c['addr'])
    for t in c['tel']:
        L.append('📞 ' + t)
    L += ['', '💬 ' + c['question'], '', f"マイタウンガイド2026({c['eds']})に掲載中📖",
          '冊子は地域のお店などで無料配布中。電子ブックはプロフィールのリンクから見られます。', '',
          '▶ 鹿児島の地域情報は @my_town_guide をフォローしてチェック！', '', 'VOICEVOX:春日部つむぎ', '',
          f"#{c['tag'].replace(' ', '')} #{sp['area'].split('・')[0]} #鹿児島 #マイタウンガイド #PR"]
    return '\n'.join(L)


NG = ['治療', '治る', '治します', '完治', '薬いらず', '必ず痩', '絶対', '日本一', 'No.1', 'ナンバーワン', '最安']


def caption_ok(cap, kind):
    errs = [w for w in NG if w in cap]
    if 'VOICEVOX:春日部つむぎ' not in cap:
        errs.append('VOICEVOX表記なし')
    if '企業' in kind and not re.search(r'[0-9]{2,4}-[0-9]{2,4}-[0-9]{3,4}', cap):
        errs.append('電話番号なし')
    if len(re.findall(r'#\S+', cap)) > 5:
        errs.append('ハッシュタグ5個超')
    if '#PR' not in cap:
        errs.append('#PRなし')
    return errs


GENRE_Q = {'飲食店': '行ったことのあるお店はありますか？', '車屋さん': '車のことで、いま気になっていることはありますか？',
           '工務店・建築会社': '家づくりで気になっていることはありますか？', 'リフォーム会社': 'おうちで直したい所はありますか？',
           '塗装・板金の会社': 'おうちの外壁や屋根、気になっている所はありますか？'}


def caption_matome(g):
    ed, genre = g['版'], g['業種']
    names = [g[f'会社{i}'] for i in range(1, 5) if g.get(f'会社{i}')]
    n = len(names)
    L = [f'【PR】{ed}の{genre} {n}選', '', f'マイタウンガイド2026({ed}版)に載っている{genre}を{n}つ紹介します。', '']
    L += [f'{"①②③④"[i]} {nm}' for i, nm in enumerate(names)]
    L += ['', '電話番号や営業時間などは、誌面でチェックしてください。', '',
          '💬 ' + GENRE_Q.get(genre, '知っているお店・会社はありますか？') + ' コメントで教えてください', '',
          f'マイタウンガイド2026({ed}版)に掲載中📖', '冊子は地域のお店などで無料配布中。電子ブックはプロフィールのリンクから見られます。', '',
          '▶ 鹿児島の地域情報は @my_town_guide をフォローしてチェック！', '', 'VOICEVOX:春日部つむぎ', '',
          f'#{ed} #{genre.replace("・", "")} #鹿児島 #マイタウンガイド #PR']
    return '\n'.join(L)


# ---------------------------------------------------------------- まとめ
_ocr = {}


def locate(key, page, phone):
    """誌面の中で、その会社の電話番号が書いてある場所（0〜1の位置）を探す。見つからなければ None"""
    k = (key, page)
    if k not in _ocr:
        im = Image.open(page_path(key, page)).convert('L')
        im = im.resize((1400, int(im.height * 1400 / im.width)))
        tmp = os.path.join(WORK, 'ocr', f'{key}_{page}.png')
        os.makedirs(os.path.dirname(tmp), exist_ok=True)
        im.save(tmp)
        out = subprocess.run(['tesseract', tmp, '-', '--psm', '11', '-l', 'eng', 'tsv'], capture_output=True, text=True).stdout
        toks = []
        for ln in out.splitlines()[1:]:
            c = ln.split('\t')
            if len(c) >= 12 and c[11].strip():
                toks.append((int(c[6]), int(c[7]), int(c[8]), int(c[9]), re.sub(r'\D', '', c[11])))
        _ocr[k] = (toks, im.size)
    toks, (iw, ih) = _ocr[k]
    d = re.sub(r'\D', '', phone or '')
    if len(d) < 8:
        return None
    for want in (d[-8:], d[-4:]):
        hits = [t for t in toks if want and want in t[4]]
        if len(hits) == 1 or (hits and want == d[-8:]):
            t = hits[0]
            return ((t[0] + t[2] / 2) / iw, (t[1] + t[3] / 2) / ih)
    return None


def cell_view(key, page, phone, size):
    """会社の枠を大きく見せるための (見せる幅の割合, 中心x, 中心y)"""
    if size == '1ページ':
        return 1.0, 0.5, 0.5
    loc = locate(key, page, phone)
    if not loc:
        return 1.0, 0.5, 0.5
    px, py = loc
    if size == '1/2ページ':
        return 1.0, 0.5, max(0.0, py - 0.12)
    return 0.5, (0.25 if px < 0.5 else 0.75), max(0.0, py - 0.065)


def view_layer(src, bw, bh, frac, fx, fy, extra=1.0):
    iw, ih = src.size
    base = min(bw / iw, bh / ih)
    z = max(1.0, (bw / (frac * iw)) / base) * extra
    return page_layer(src, bw, bh, z, (fx, fy))

def cmd_matome(gid):
    rows = list(csv.DictReader(open(os.path.join(HERE, 'まとめ組.csv'), encoding='utf-8-sig')))
    g = next(r for r in rows if r['組ID'] == gid)
    key = g['版キー']
    ed = g['版']
    comps = [(g[f'会社{i}'], int(g[f'ページ{i}'])) for i in range(1, 5) if g.get(f'会社{i}')]
    reads = load_reads()
    views = []
    for nm, p in comps:
        ad = next((a for pp in reads[key] if pp['page'] == p for a in pp['ads'] if norm(a['name']) == norm(nm) or norm(nm) in norm(a['name']) or norm(a['name']) in norm(nm)), {})
        views.append(cell_view(key, p, ad.get('phone', ''), ad.get('size', '')))
    n = len(comps)
    genre = g['業種']
    nums = ['ひとつめ', 'ふたつめ', 'みっつめ', 'よっつめ']
    sc = [Scene('matome_hook', f'{ed}の{genre}を、{n}つ紹介します。', None, top=f'{ed}の', big=f'{genre}/{n}選', bottom='マイタウンガイド2026に掲載中',
                pages=[(key, p) for _, p in comps], views=views)]
    for i, (nm, p) in enumerate(comps, 1):
        sc.append(Scene('matome_item', f'{nums[i - 1]}は、こちら。', None, n=i, of=n, name=nm, genre=genre, page=(key, p), pageno=p, view=views[i - 1], pad=2.6))
    sc.append(Scene('outro', '電話番号などは、誌面でチェック。フォローして、地域の情報を見のがさないでね。', None, edlabel=ed + '版', pad=0.8))
    pg = load_page_small((key, comps[0][1]))
    month = datetime.date.today().strftime('%Y-%m')
    out = os.path.join(OUT, 'まとめ', f'{gid}_{ed}_{genre}.mp4'.replace('/', '・'))
    total = render_video(sc, pg, ed, out, os.path.join(WORK, gid), accent=GREEN)
    print(out, f'{total:.1f}s')
    return out


# ---------------------------------------------------------------- 確認
def cmd_check(mp4, sheet=None):
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', mp4], capture_output=True, text=True).stdout)
    v = next(s for s in pr['streams'] if s['codec_type'] == 'video')
    au = next((s for s in pr['streams'] if s['codec_type'] == 'audio'), None)
    dur = float(pr['format']['duration'])
    size = os.path.getsize(mp4) / 1e6
    vol = subprocess.run(['ffmpeg', '-i', mp4, '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    mean = float(re.search(r'mean_volume: (-?[\d.]+)', vol).group(1))
    mx = float(re.search(r'max_volume: (-?[\d.]+)', vol).group(1))
    ok = (v['codec_name'] == 'h264' and v['width'] == 1080 and v['height'] == 1920 and v['r_frame_rate'] == '30/1' and v['pix_fmt'] == 'yuv420p'
          and au and au['codec_name'] == 'aac' and 15 <= dur <= 60 and -30 < mean < -10 and mx <= -0.5)
    res = dict(file=mp4, ok=ok, video=f"{v['codec_name']} {v['width']}x{v['height']} {v['r_frame_rate']} {v['pix_fmt']}",
               audio=f"{au['codec_name']} {au['sample_rate']}Hz" if au else 'なし', dur=round(dur, 1), mb=round(size, 2), mean_db=mean, max_db=mx)
    # コマ（最初・1/4・半分・3/4・最後）
    ts = [0.3, dur * 0.25, dur * 0.5, dur * 0.75, dur - 0.3]
    ims = []
    for t in ts:
        o = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', mp4, '-frames:v', '1', '-vf', 'scale=270:480', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                           capture_output=True).stdout
        import io
        ims.append(Image.open(io.BytesIO(o)).convert('RGB'))
    sh = Image.new('RGB', (270 * len(ims), 480), 'white')
    for i, im in enumerate(ims):
        sh.paste(im, (270 * i, 0))
    sheet = sheet or os.path.join(WORK, 'check', os.path.basename(mp4).replace('.mp4', '_check.jpg'))
    os.makedirs(os.path.dirname(sheet), exist_ok=True)
    sh.save(sheet, quality=80)
    res['sheet'] = sheet
    print(json.dumps(res, ensure_ascii=False))
    return res


# ---------------------------------------------------------------- 投稿時刻
def cmd_slots(start, days):
    """n8n「Instagram 予定表から自動投稿(Claude版)」のルール（毎時0分に確認・1回1件・24時間でN本まで・3時間あける）で、
    my_town_guide の通常投稿の時刻表を作る。
    同じ時刻を毎日くり返すと「ちょうど24時間前の投稿」が数に入って1時間ずつずれるので、日ごとに時刻を変えてある。
    ・12/20まで（24時間で3本まで）：奇数日 9時・14時（1ページ）＋19時（まとめ）／偶数日 10時（1ページ）＋17時（まとめ）
    ・12/21から（24時間で2本まで）：毎日 まとめ1本（17時と19時を交互）。1ページは まとめの無い日に回すか、ルール見直し後に入れる
    """
    d0 = datetime.date.fromisoformat(start)
    for i in range(int(days)):
        d = d0 + datetime.timedelta(days=i)
        odd = d.day % 2 == 1
        boost = d <= datetime.date(2026, 12, 20)
        if boost:
            one = ['09:00', '14:00'] if odd else ['10:00']
            mat = '19:00' if odd else '17:00'
        else:
            one = []
            mat = '19:00' if odd else '17:00'
        print(d.isoformat(), 'まとめ', mat, '1ページ', ','.join(one) or '-')


# ---------------------------------------------------------------- 投稿時刻の計画（n8n のルールをまねて計算）
UTC = datetime.timezone.utc
JST = datetime.timezone(datetime.timedelta(hours=9))
LAG = datetime.timedelta(minutes=5)          # 毎時0分の実行から「投稿済み」になるまでのずれ（実績 2〜13分）
GOOD_HOURS = [9, 10, 11, 14, 15, 16, 17, 19, 20, 21]   # 日本時間。12・13・18時は他の投稿とぶつかりやすいので使わない
ONE_PAGE_ORDER = ['P02', 'P01', 'P03', 'P07', 'P04', 'P05', 'P06', 'P08', 'P09', 'P10', 'P11', 'P12', 'P13', 'P14', 'P15', 'P16',
                  'P17', 'P18', 'P19', 'P20', 'P21', 'P22', 'P23']


def _p(s):
    return datetime.datetime.fromisoformat(s.replace('Z', '+00:00'))


def plan(items, start_jst, end_jst, state_file=None, max_matome_per_day=1, sim_from=None):
    """items: [{'key','account','company','caption','kind':'1p'|'matome'}] を順番どおりに、投稿される見込みの時刻へ割り当てる"""
    st = json.load(open(state_file or os.path.join(HERE, '予定表の今の状態.json'), encoding='utf-8'))
    hist = [dict(account=h['account'], t=_p(h['t']), cap=h['cap']) for h in st['posted']]
    pend = [dict(account=r['account'], format=r['format'], postAt=_p(r['postAt']), company='', id=r['id']) for r in st['pending']]
    d = (sim_from or start_jst).date()
    while d <= end_jst.date() + datetime.timedelta(days=1):
        for acc, hm in st['daily_stories_utc']:
            t = datetime.datetime.fromisoformat(f'{d}T{hm}:00+00:00')
            if t >= (sim_from or start_jst):
                pend.append(dict(account=acc, format='STORIES', postAt=t, company='', id='auto'))
        d += datetime.timedelta(days=1)

    def can(acc, fmt, company, now):
        if fmt == 'STORIES':
            return True
        h = [x for x in hist if x['account'] == acc]
        lim = 3 if (acc == 'my_town_guide' and now < _p('2026-12-20T15:00:00Z')) else 2
        if sum(1 for x in h if now - x['t'] < datetime.timedelta(days=1)) >= lim:
            return False
        if any(now - x['t'] < datetime.timedelta(hours=3) for x in h):
            return False
        if company and any(now - x['t'] < datetime.timedelta(days=30) and company in x['cap'] for x in h):
            return False
        return True

    out = []
    queue = list(items)
    # ほかのアカウントの予定は「いま」から動かしておく（自分の行は start_jst から）
    now = (sim_from or start_jst).replace(minute=0, second=0, microsecond=0)
    matome_day = {}
    while now <= end_jst and queue:
        lh = now.astimezone(JST).hour
        if 8 <= lh <= 22:
            due = sorted([r for r in pend if r['postAt'] <= now], key=lambda r: r['postAt'])
            due = [r for r in due if can(r['account'], r['format'], r['company'], now)]
            if due:
                r = due[0]
                pend.remove(r)
                if r['format'] != 'STORIES':
                    hist.append(dict(account=r['account'], t=now + LAG, cap=''))
            elif lh in GOOD_HOURS and now >= start_jst:
                # 1ページを先に。まとめは1日1本まで
                day = now.astimezone(JST).date()
                for it in queue:
                    if it['kind'] == 'matome' and matome_day.get(day, 0) >= max_matome_per_day:
                        continue
                    if can('my_town_guide', 'REELS', it['company'], now):
                        queue.remove(it)
                        out.append(dict(it, postAt=now.astimezone(UTC).strftime('%Y-%m-%dT%H:%M:%S.000Z'),
                                        jst=now.astimezone(JST).strftime('%m/%d %H:%M')))
                        hist.append(dict(account='my_town_guide', t=now + LAG, cap=it['caption'] + ' ' + it['company']))
                        if it['kind'] == 'matome':
                            matome_day[day] = matome_day.get(day, 0) + 1
                    break  # 1回の実行で1件だけ。順番は守る（先頭が出せないときは待つ）
        now += datetime.timedelta(hours=1)
    return out, queue


RAW = 'https://raw.githubusercontent.com/sp734sn9boy-afk/turtlead-reels/claude/inspiring-cerf-jyt9oe/'


def raw_url(path):
    rel = os.path.relpath(path, os.path.dirname(os.path.dirname(HERE)))
    return RAW + urllib.parse.quote(rel)


def cmd_plan(start, end, month='2026-12', note_day=None):
    note_day = note_day or datetime.date.today().isoformat()
    specs = {s['id']: s for s in json.load(open(os.path.join(HERE, 'spec_1page.json'), encoding='utf-8'))}
    items = []
    for pid in ONE_PAGE_ORDER:
        sp = specs.get(pid)
        f = sp and os.path.join(OUT, sp['month'], f"{pid}_{sp['file_stub']}_3つの強み_{sp['month']}.mp4")
        if not sp or not os.path.exists(f):
            continue
        cap = caption_one(sp)
        items.append(dict(key=pid, kind='1p', company=sp['company'], caption=cap, area=sp['area'], file=f))
    for g in csv.DictReader(open(os.path.join(HERE, 'まとめ組.csv'), encoding='utf-8-sig')):
        f = os.path.join(OUT, 'まとめ', f"{g['組ID']}_{g['版']}_{g['業種']}.mp4".replace('/', '・'))
        if os.path.exists(f):
            items.append(dict(key=g['組ID'], kind='matome', company=f"まとめ{g['組ID']} {g['版']}・{g['業種']}",
                              caption=caption_matome(g), area=g['版'], file=f))
    s0 = datetime.datetime.fromisoformat(start + 'T08:00:00+09:00')
    e0 = datetime.datetime.fromisoformat(end + 'T22:00:00+09:00')
    sim_from = datetime.datetime.now(JST) + datetime.timedelta(hours=1)
    out, left = plan(items, s0, e0, sim_from=min(sim_from, s0))
    rows = []
    for o in out:
        kind = '1ページ企業' if o['kind'] == '1p' else '地域・業種まとめ'
        errs = caption_ok(o['caption'], kind)
        if errs:
            raise SystemExit(f"{o['key']} 投稿文の問題: {errs}")
        rows.append(dict(postAt=o['postAt'], account='my_town_guide', format='REELS', kind=kind, company=o['company'], area=o['area'],
                         fileId=raw_url(o['file']), fileName=os.path.basename(o['file']), caption=o['caption'], status='承認済み',
                         highlight='', igMediaId='', note=f'{note_day} 仕組み担当(Claude)作成・動画確認済み（{o["key"]}）'))
        print(o['jst'], o['key'], o['company'])
    json.dump(rows, open(os.path.join(HERE, '予定表に入れる行.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('行', len(rows), '/ 入らなかった', [x['key'] for x in left])


TRACK_EXTRA = [  # (会社, 版, メモ, {月: 予定})
    ('宮田塗装店', '', '投稿済み10社。1月から新しい切り口で月1本', {'2027-01': '予定'}),
    ('上野住建', '', '投稿済み10社。1月から新しい切り口で月1本', {'2027-01': '予定'}),
    ('心栄建設', '伊佐', '投稿済み(2026-11-18)。1月から新しい切り口で月1本', {'2026-11': '済', '2027-01': '予定'}),
    ('BodySalon RISE', '指宿市', '投稿済み(2026-11-09)。1月から新しい切り口で月1本', {'2026-11': '済', '2027-01': '予定'}),
    ('大蔵堂', '指宿市', '投稿済み(2026-11-16)。1月から新しい切り口で月1本', {'2026-11': '済', '2027-01': '予定'}),
    ('日置住建', '姶良市・南九州市', '投稿済み(2026-11-21)。1月から新しい切り口で月1本', {'2026-11': '済', '2027-01': '予定'}),
    ('松元塗装', '霧島市', '投稿済み(2026-11-22)。1月から新しい切り口で月1本', {'2026-11': '済', '2027-01': '予定'}),
    ('中原総建', '伊佐', '投稿済み(2026-11-09)。1月から新しい切り口で月1本', {'2026-11': '済', '2027-01': '予定'}),
    ('SARIX GOLF STUDIO', '志布志', '投稿済み(2026-11-19)。1月から新しい切り口で月1本', {'2026-11': '済', '2027-01': '予定'}),
    ('建築屋ひかり', '曽於市', '投稿済み(2026-11-17)。1月から新しい切り口で月1本', {'2026-11': '済', '2027-01': '予定'}),
    ('あおきスタンド', '曽於市', '嘉和山業のエネルギー事業部。同じ会社30日ルールにかからないよう1月に', {'2027-01': '予定'}),
    ('竹中池そうめん流し(合同会社ナカハラ)', '伊佐・霧島市・さつま町', 'オーナー決定：そうめん流しの時期(夏)に流す', {'2027-06': '予定'}),
    ('SOUTH-HILL GOLF PARK', '種子島', '誌面の電話番号が「0997-2-9112」で桁が足りず、自動投稿の電話番号チェックで止まるため未作成。誌面の番号の確認待ち', {}),
]


def cmd_track():
    months = ['2026-11', '2026-12'] + [f'2027-{m:02d}' for m in range(1, 13)]
    rows = json.load(open(os.path.join(HERE, '予定表に入れる行.json'), encoding='utf-8'))
    specs = {s['company']: s for s in json.load(open(os.path.join(HERE, 'spec_1page.json'), encoding='utf-8'))}
    f = os.path.join(HERE, '月別の投稿管理.csv')
    old = {}
    if os.path.exists(f):
        for r in csv.DictReader(open(f, encoding='utf-8-sig')):
            old[r['会社']] = r
    out = []
    for r in rows:
        if r['kind'] != '1ページ企業':
            continue
        sp = specs.get(r['company'], {})
        t = _p(r['postAt']).astimezone(JST).strftime('%m/%d %H:%M')
        out.append([r['company'], sp.get('cap', {}).get('eds', ''), '1ページ企業。毎月ちがう切り口で1本', {'2026-12': '予定 ' + t}])
    for c, ed, memo, m in TRACK_EXTRA:
        out.append([c, ed, memo, m])
    with open(f, 'w', encoding='utf-8-sig', newline='') as fp:
        w = csv.writer(fp)
        w.writerow(['会社', '掲載の版', 'メモ'] + months)
        for c, ed, memo, m in out:
            o = old.get(c, {})
            w.writerow([c, ed, memo] + [o.get(mm) if (o.get(mm) or '').startswith('済') else m.get(mm, '') for mm in months])
    print(f, len(out))


def jst(date, hm):
    dt = datetime.datetime.fromisoformat(f'{date}T{hm}:00+09:00')
    return dt.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')


if __name__ == '__main__':
    import urllib.parse
    a = sys.argv[1:]
    if not a:
        print(__doc__)
        sys.exit(0)
    c = a[0]
    if c == 'ebooks':
        cmd_ebooks()
    elif c == 'groups':
        cmd_groups(a[1])
    elif c == 'page':
        cmd_page(a[1], a[2])
    elif c == 'one':
        cmd_one(a[1])
    elif c == 'matome':
        cmd_matome(a[1])
    elif c == 'check':
        cmd_check(a[1])
    elif c == 'track':
        cmd_track()
    elif c == 'plan':
        cmd_plan(a[1], a[2])
    elif c == 'slots':
        cmd_slots(a[1], a[2])
    else:
        print(__doc__)
