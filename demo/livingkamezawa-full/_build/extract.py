#!/usr/bin/env python3
"""今のサイト（livingkamezawa.com）の保存HTMLから、量の多いページの中身を取り出して _data/*.json に保存する。
使い方: python3 _build/extract.py
材料: ../livingkamezawa/_research/full/（map.json）。足りないページは ../livingkamezawa/_research/extra/ に取りに行って保存する。
原文は言い換えない。サイト共通のメニュー・サイドバー・バナーは除く。"""
import os, re, json, time, sys, urllib.request, urllib.parse
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import htmldom as D

SITE = os.path.normpath(os.path.join(HERE, '..'))
RES = os.path.normpath(os.path.join(SITE, '..', 'livingkamezawa', '_research'))
FULL = os.path.join(RES, 'full')
EXTRA = os.path.join(RES, 'extra')
DATA = os.path.join(SITE, '_data')
BASE = 'https://www.livingkamezawa.com'
SECTIONS = ['works', 'voice', 'menu', 'blog', 'chirashi', 'events']
os.makedirs(EXTRA, exist_ok=True)
os.makedirs(DATA, exist_ok=True)

MAP = json.load(open(os.path.join(FULL, 'map.json')))
# 保存名がぶつかっているページ（/a/t.html と /a/_t.html など）は extra から読む
_by = {}
for k, v in MAP.items():
    _by.setdefault(v, []).append(k)
COLLIDE = {k for v, ks in _by.items() if len(ks) > 1 and len({x.rstrip('/') for x in ks}) > 1 for k in ks}


def norm(href, cur='/'):
    href = (href or '').strip()
    if not href or href.startswith(('mailto:', 'tel:', 'javascript:', '#')):
        return None
    u = urllib.parse.urljoin(BASE + cur, href)
    if not re.match(r'^https?://(www\.)?livingkamezawa\.com', u):
        return None
    p = urllib.parse.urlparse(u).path
    p = urllib.parse.unquote(p)
    if p.endswith('/index.html'):
        p = p[:-10]
    return p


def load(path):
    """path（/works/bath/d_1.html など）のHTMLを返す。無ければ取りに行く。"""
    if path in MAP and path not in COLLIDE:
        f = os.path.join(FULL, MAP[path] + '.html')
        if os.path.exists(f):
            return open(f, encoding='utf-8', errors='replace').read()
    n = path.strip('/').replace('/', '__') or 'root'
    f = os.path.join(EXTRA, n)
    if os.path.exists(f):
        return open(f, encoding='utf-8', errors='replace').read() or None
    url = BASE + urllib.parse.quote(path, safe='/%._-~')
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=30) as r:
            body = r.read().decode('utf-8', errors='replace')
    except Exception as e:
        print('  取得できず', path, e)
        body = ''
    time.sleep(0.2)
    open(f, 'w', encoding='utf-8').write(body)
    return body or None


def absurl(src, cur):
    if not src:
        return ''
    u = urllib.parse.urljoin(BASE + cur, src.strip())
    return urllib.parse.quote(u, safe=':/%?=&~#+,;@!$\'()*')


# ---------------- 文書を「見出し・段落・写真・項目」の並びにする ----------------
SKIP_ID = {'RCrumb1', 'blog_kiji_list', 'popup-overlay', 'fb-root'}
SKIP_CLS = {'Socialbtn', 'ichiran_box', 'pg_works_new-fv', 'pg_works_attention', 'move_bnr', 'lineup_btn_toiawase',
            'event_contact_link', 'pg_list', 'd-1024', 'd1024-320', 'leaflet_intro', 'section_cta'}
SKIP_IMG = re.compile(r'(/img/bnr/|/images/bnr/|/images/cta/|chirashi_click|chirashitop|kabu\.png|/menu/images/menu_0|'
                      r'blog_ichiran|toiawase|bnr|/images/ttl/|kakoevents|events_catch|hd_title|social|twitter|facebook|line_btn|/images/nav_)', re.I)
HEAD_IMG = re.compile(r'/temp/', re.I)  # 旧デザインの「画像の見出し」
LABEL_FILE = {'jire-youbou': 'お客様のご要望', 'jire-kimete': 'ご提案内容', 'jire-gaiyou1': '施工箇所', 'jire-gaiyou2': '施工内容',
              'jire-gaiyou3': '使用商材', 'jire-gaiyou4': '地名', 'temp_24_730': '施工前はこちら', 'temp_27_730': '施工中の様子',
              'temp_31_730': '施工が完了しました', 'jirei_koe': 'この事例のお客様の声はこちら', 'koe_jirei': '実際の施工事例はこちら'}
BLOCK = {'p', 'div', 'li', 'ul', 'ol', 'dl', 'dt', 'dd', 'section', 'article', 'blockquote', 'center', 'form', 'hr', 'figure'}
HEAD = {'h1', 'h2', 'h3', 'h4', 'h5', 'h6'}


def classes(n):
    return set(n.get('class').split())


def skipped(n):
    return n.get('id') in SKIP_ID or (classes(n) & SKIP_CLS)


def img_label(img):
    alt = (img.get('alt') or '').strip()
    src = img.get('src')
    base = os.path.splitext(os.path.basename(urllib.parse.unquote(src)))[0]
    if base in LABEL_FILE:
        return LABEL_FILE[base]
    return alt


def clean(s):
    s = s.replace('\r', '')
    s = re.sub(r'[ \t\f\v]+', ' ', s)
    lines = [l.strip(' ') for l in s.split('\n')]
    out = []
    for l in lines:
        if l == '' and (not out or out[-1] == ''):
            continue
        out.append(l)
    return '\n'.join(out).strip()


def kind_of(n):
    for a in [n] + list(n.ancestors()):
        if not hasattr(a, 'has_class'):
            continue
        if a.has_class('pg_works_new-after') or a.has_class('after'):
            return 'after'
        if a.has_class('pg_works_new-before'):
            return 'before'
    return ''


class Lin:
    def __init__(self, cur):
        self.cur = cur
        self.out = []
        self.buf = []

    def flush(self):
        t = clean(''.join(self.buf))
        self.buf = []
        if t:
            self.out.append({'t': 'p', 'text': t})

    def img(self, n):
        src = n.get('src')
        if not src or SKIP_IMG.search(src):
            return
        for a in n.ancestors():
            if getattr(a, 'tag', '') == 'a':
                p = norm(a.get('href'), self.cur)
                if p and p.split('/')[1:2] and p.split('/')[1] in SECTIONS and not re.search(r'\.(jpe?g|png|gif)$', p, re.I):
                    self.flush()
                    self.out.append({'t': 'rel', 'href': p, 'text': img_label(n)})
                    return
                break
        if HEAD_IMG.search(src):
            lab = img_label(n)
            if lab:
                self.flush()
                self.out.append({'t': 'h', 'text': lab})
            return
        self.flush()
        b = {'t': 'img', 'src': absurl(src, self.cur), 'alt': (n.get('alt') or '').strip()}
        k = kind_of(n)
        if k:
            b['kind'] = k
        self.out.append(b)

    def table(self, t):
        rows = []
        for tr in t.find_all('tr'):
            # 入れ子の表の行は入れ子側で処理する
            near = next((a for a in tr.ancestors() if getattr(a, 'tag', '') == 'table'), None)
            if near is t:
                rows.append(tr)
        i = 0
        while i < len(rows):
            tr = rows[i]
            cells = [c for c in tr.children if not isinstance(c, str) and c.tag in ('td', 'th')]
            ths = [c for c in cells if c.tag == 'th']
            tds = [c for c in cells if c.tag == 'td']
            nested = any(c.find('table') for c in cells)
            if nested:
                for c in cells:
                    self.walk(c)
                    self.flush()
                i += 1
                continue
            if ths and tds and len(ths) == 1:
                th = ths[0]
                lab = clean(D.text(th))
                if not lab and th.find('img'):
                    lab = img_label(th.find('img'))
                td = tds[0]
                if td.find('img'):
                    self.flush()
                    self.out.append({'t': 'h', 'text': lab})
                    self.walk(td)
                    self.flush()
                else:
                    self.flush()
                    self.out.append({'t': 'kv', 'k': lab, 'v': clean(D.text(td))})
                i += 1
                continue
            imgs_by_col = [[im for im in c.find_all('img') if not SKIP_IMG.search(im.get('src'))] for c in cells]
            if any(imgs_by_col):
                caps = None
                if i + 1 < len(rows):
                    nxt = [c for c in rows[i + 1].children if not isinstance(c, str) and c.tag in ('td', 'th')]
                    if nxt and not any(c.find('img') for c in nxt) and any(clean(D.text(c)) for c in nxt):
                        caps = [clean(D.text(c)) for c in nxt]
                for ci, c in enumerate(cells):
                    start = len(self.out)
                    self.walk(c)
                    self.flush()
                    if caps and ci < len(caps) and caps[ci]:
                        # その列の最後の写真に説明を付ける
                        for b in reversed(self.out[start:]):
                            if b['t'] == 'img':
                                b['cap'] = caps[ci]
                                break
                        else:
                            self.out.append({'t': 'p', 'text': caps[ci]})
                i += 2 if caps else 1
                continue
            for c in cells:
                self.walk(c)
                self.flush()
            i += 1

    def walk(self, n):
        for ch in n.children:
            if isinstance(ch, str):
                self.buf.append(re.sub(r'[\r\n]+', ' ', ch))
                continue
            tg = ch.tag
            if skipped(ch):
                continue
            if tg == 'br':
                self.buf.append('\n')
            elif tg == 'img':
                self.img(ch)
            elif tg == 'table':
                self.flush()
                self.table(ch)
            elif tg in HEAD or (tg == 'div' and ch.has_class('pg_works_construction')):
                self.flush()
                im = ch.find('img')
                t = clean(D.text(ch))
                if t:
                    self.out.append({'t': 'h', 'text': t, 'lv': tg})
                elif im is not None:
                    self.img(im)
            elif tg == 'dl':
                self.flush()
                dts = ch.find_all('dt')
                for dt in dts:
                    dd = dt.parent.children[dt.parent.children.index(dt) + 1:] if dt.parent else []
                    v = ''
                    for x in dd:
                        if not isinstance(x, str) and x.tag == 'dd':
                            v = clean(D.text(x)); break
                        if not isinstance(x, str) and x.tag == 'dt':
                            break
                    self.out.append({'t': 'kv', 'k': clean(D.text(dt)), 'v': v})
            elif tg in ('script', 'style', 'iframe', 'button', 'nav'):
                continue
            elif tg in BLOCK:
                self.flush()
                self.walk(ch)
                self.flush()
            else:
                self.walk(ch)

    def run(self, n):
        self.walk(n)
        self.flush()
        # 余計なもの（MTの残骸など）を落とす
        res = []
        for b in self.out:
            if b['t'] == 'p' and re.fullmatch(r'\$mt:[^$]*\$>?', b['text']):
                continue
            res.append(b)
        return res


def lin(node, cur):
    return Lin(cur).run(node)


def main_node(root):
    return root.find('div', id='main') or root


def txt(n):
    return clean(D.text(n)) if n is not None else ''


# ---------------- 全ページを集める（足りないものは取りに行く） ----------------
def discover():
    seen, queue = set(), ['/%s/' % s for s in SECTIONS]
    pages = {}
    while queue:
        p = queue.pop(0)
        key = p if (p.endswith('/') or p.endswith('.html')) else p + '/'
        if key in seen:
            continue
        seen.add(key)
        h = load(key)
        if not h:
            continue
        pages[key] = h
        root = D.parse(h)
        m = main_node(root)
        for a in m.find_all('a'):
            n = norm(a.get('href'), key)
            if not n or n.split('/')[1] not in SECTIONS:
                continue
            if re.search(r'\.(jpe?g|png|gif|pdf|css|xml|js)$', n, re.I):
                continue
            if '/assets_c/' in n:
                continue
            if not (n.endswith('/') or n.endswith('.html')):
                n += '/'
            if n not in seen:
                queue.append(n)
    return pages


def is_list(h):
    return 'works_block' in h or 'class="all_listbox"' in h and 'SH1' not in h


def wid(path):
    s = path.strip('/').split('/', 1)[1] if '/' in path.strip('/') else path.strip('/')
    s = re.sub(r'\.html$', '', s)
    s = re.sub(r'(^|/)_', r'\1u', s)  # /a/_t.html と /a/t.html を別のIDに
    s = re.sub(r'[^A-Za-z0-9]+', '-', s).strip('-')
    return s


# ---------------- 施工事例 ----------------
WORK_CATS = OrderedDict()  # slug -> 名前（今のサイトの並び）
DATA_KEYS_SKIP = re.compile(r'要望|提案')


def works(pages):
    # 分類の並びと所属
    top = D.parse(pages['/works/'])
    for a in main_node(top).find_all('a', cls='cmn_btn'):
        p = norm(a.get('href'))
        if p and re.fullmatch(r'/works/[^/]+/', p):
            WORK_CATS[p.split('/')[2]] = txt(a)
    member = {}
    order, listinfo = [], {}
    for p, h in pages.items():
        if not p.startswith('/works/') or 'works_block' not in h:
            continue
        seg = p.split('/')[2] if len(p.split('/')) > 3 else ''
        cat = seg if seg in WORK_CATS else None
        m = main_node(D.parse(h))
        for blk in m.find_all('div', cls='works_block'):
            a = blk.find('a')
            dp = norm(a.get('href'), p) if a else None
            if not dp:
                continue
            if cat:
                member.setdefault(dp, [])
                if cat not in member[dp]:
                    member[dp].append(cat)
            lis = [txt(x) for x in blk.find_all('li') if not x.find('img') and not x.find('ul')]
            im = blk.find('img')
            info = listinfo.setdefault(dp, {})
            if im is not None and im.get('src'):
                info['thumb'] = absurl(im.get('src'), p)
            if lis:
                info['list_title'] = lis[0]
                extra = [x for x in lis[1:] if x and x != '詳しくはこちら' and not x.endswith('事例')]
                if extra:
                    info['catch'] = extra[0]
            if not cat and re.fullmatch(r'/works/(index(_\d+)?\.html)?', p):
                n = 1 if p == '/works/' else int(re.search(r'_(\d+)', p).group(1)) if '_' in p else 1
                order.append((n, len(order), dp))
    order = [dp for _, _, dp in sorted(order)]
    seen_o = []
    for dp in order:
        if dp not in seen_o:
            seen_o.append(dp)
    items = []
    for p, h in pages.items():
        if not p.startswith('/works/') or 'works_block' in h or 'SH1' not in h:
            continue
        root = D.parse(h)
        ent = root.find('div', id='jirei_entry') or main_node(root)
        crumbs = [txt(li) for li in (root.find('ul', id='RCrumb1') or D.Node('x')).find_all('li')]
        title = txt(ent.find(cls='SH1'))
        sh = ent.find(cls='SH1')
        if sh is not None:
            sh.parent.children.remove(sh)
        blocks = lin(ent, p)
        data, demand, proposal, body = [], [], [], []
        for b in blocks:
            if b['t'] == 'kv':
                if '要望' in b['k']:
                    demand.append(b['v'])
                elif '提案' in b['k']:
                    proposal.append(b['v'])
                elif b['k'] or b['v']:
                    data.append([b['k'], b['v']])
                continue
            if b['t'] == 'h':
                mm = re.match(r'^(施行金額|施工金額|費用)[\s　]+(.+)$', b['text'], re.S)
                if mm:
                    data.append([mm.group(1), mm.group(2).strip()]); continue
                if b['text'] in ('施工事例データ',):
                    continue
            body.append(b)
        # 見出しで「施工前・施工中・完成」を分ける
        secs, cur = [], {'heading': '', 'kind': '', 'items': []}
        for b in body:
            if b['t'] == 'h':
                if cur['items'] or cur['heading']:
                    secs.append(cur)
                t = b['text']
                k = 'before' if re.search(r'施工前|着工前|before|ビフォー', t, re.I) else 'during' if '施工中' in t or '工事中' in t else \
                    'after' if re.search(r'完成|完了|施工後|after|アフター', t, re.I) else ''
                cur = {'heading': t, 'kind': k, 'items': []}
            else:
                cur['items'].append(b)
        if cur['items'] or cur['heading']:
            secs.append(cur)
        catname = re.sub(r'事例一覧$', '', crumbs[2]) if len(crumbs) > 2 else ''
        slug = p.split('/')[2]
        cats = list(member.get(p, []))
        if slug in WORK_CATS and slug not in cats:
            cats.insert(0, slug)
        dmap = {k: v for k, v in data}
        area = dmap.get('住所') or dmap.get('地名') or ''
        if not area:
            mm = re.match(r'^(?:鹿児島県|宮崎県)?\s*([^\s　]+?(?:市|町|村)[^\s　]*)[\s　]', title)
            area = mm.group(1) if mm else ''
        info = listinfo.get(p, {})
        allimgs = [b for s in secs for b in s['items'] if b['t'] == 'img']
        cover = next((b['src'] for s in secs if s['kind'] == 'after' for b in s['items'] if b['t'] == 'img'), None) \
            or next((b['src'] for b in allimgs if b.get('kind') == 'after'), None) or (allimgs[0]['src'] if allimgs else info.get('thumb', ''))
        items.append(OrderedDict([
            ('id', wid(p)), ('url', BASE + p), ('title', title), ('list_title', info.get('list_title', '')),
            ('catch', info.get('catch', '')), ('category', catname), ('cats', cats), ('area', area),
            ('cost', dmap.get('費用') or dmap.get('施行金額') or dmap.get('施工金額') or ''),
            ('period', dmap.get('工期', '')), ('content', dmap.get('施工内容') or dmap.get('施工箇所') or ''),
            ('data', data), ('demand', demand), ('proposal', proposal), ('thumb', info.get('thumb') or cover), ('cover', cover),
            ('sections', secs), ('date', ''),
        ]))
    rank = {u: i for i, u in enumerate(seen_o)}
    items.sort(key=lambda x: (rank.get(x['url'][len(BASE):], 9999), x['url']))
    return items


# ---------------- お客様の声 ----------------
def voice(pages, work_urls):
    order = []
    thumbs = {}
    for p in sorted(k for k in pages if re.fullmatch(r'/voice/(index(_\d+)?\.html)?', k)):
        m = main_node(D.parse(pages[p]))
        for a in m.find_all('a'):
            n = norm(a.get('href'), p)
            if n and n.startswith('/voice/') and n != '/voice/' and not re.search(r'index(_\d+)?\.html$', n):
                if not n.endswith(('.html', '/')):
                    n += '/'
                if n not in order:
                    order.append(n)
                im = a.find('img')
                if im is not None and n not in thumbs:
                    thumbs[n] = absurl(im.get('src'), p)
    items = []
    for p, h in pages.items():
        if not p.startswith('/voice/') or 'SH1' not in h:
            continue
        root = D.parse(h)
        m = main_node(root)
        title = txt(m.find(cls='SH1'))
        sh = m.find(cls='SH1'); sh.parent.children.remove(sh)
        blocks = lin(m, p)
        photos = [b for b in blocks if b['t'] == 'img']
        texts = [b['text'] for b in blocks if b['t'] == 'p']
        heads = [b['text'] for b in blocks if b['t'] == 'h']
        rel = [b['href'] for b in blocks if b['t'] == 'rel']
        rel = [r if r.endswith(('.html', '/')) else r + '/' for r in rel]
        mm = re.match(r'^(.+?)(?:で.*?された|[\s　]+)?([A-Za-zＡ-Ｚａ-ｚ]様)の声$', title)
        items.append(OrderedDict([
            ('id', wid(p)), ('url', BASE + p), ('title', title), ('area', mm.group(1) if mm else ''),
            ('name', mm.group(2) if mm else ''), ('photos', photos), ('headings', heads), ('text', texts),
            ('related_works', [BASE + r for r in rel]), ('thumb', thumbs.get(p) or (photos[0]['src'] if photos else '')),
            ('date', ''),
        ]))
    rank = {u: i for i, u in enumerate(order)}
    items.sort(key=lambda x: (rank.get(x['url'][len(BASE):], 9999), x['url']))
    return items


# ---------------- 価格表 ----------------
def menu(pages):
    cats = []
    m = main_node(D.parse(pages['/menu/']))
    intro = txt(m.find('p', cls='tc_txt'))
    for li in m.find_all('li'):
        a = li.find('a')
        if a is None or li.find('div', cls='lineup_list_title') is None:
            continue
        p = norm(a.get('href'))
        cats.append(OrderedDict([('slug', p.split('/')[2]), ('name', txt(li.find(cls='lineup_list_title'))),
                                 ('from_price', txt(li.find(cls='lineup_list_price1'))), ('tax', txt(li.find(cls='lineup_list_price2'))),
                                 ('thumb', absurl((li.find('img') or D.Node('i')).get('src'), '/menu/'))]))
    items = []
    for c in cats:
        cp = '/menu/%s/' % c['slug']
        cm = main_node(D.parse(pages[cp]))
        prods = []
        for a in cm.find_all('a'):
            n = norm(a.get('href'), cp)
            if n and re.fullmatch(r'/menu/%s/[^/]+/' % re.escape(c['slug']), n) and n not in prods:
                prods.append(n)
        for n in prods:
            if n not in pages:
                pages[n] = load(n)
            root = D.parse(pages[n])
            ent = root.find('div', id='lineup') or main_node(root)
            title = txt(ent.find(cls='SH1'))
            box = ent.find('div', cls='lineup_cnt_box')
            name = txt(box.find('h3')) if box is not None else title
            period = txt(ent.find(cls='lineup_cnt_period'))
            dat = ent.find('div', cls='lineup_cnt_data')
            img = dat.find('img') if dat is not None else None
            fields = []
            if dat is not None:
                for b in lin(dat, n):
                    if b['t'] == 'h':
                        fields.append([b['text'], ''])
                    elif b['t'] == 'p':
                        if fields:
                            fields[-1][1] = (fields[-1][1] + '\n' + b['text']).strip()
                        else:
                            fields.append(['', b['text']])
            fp = ent.find(cls='lineup_cnt_final_price')
            tax = txt(fp.find('span')) if fp is not None and fp.find('span') is not None else ''
            price = txt(fp)
            if tax and price.endswith(tax):
                price = price[:-len(tax)].strip()
            plabel = txt((ent.find(cls='lineup_cnt_price_box1') or D.Node('x')).find('h4'))
            inc_note = ''
            b2 = ent.find(cls='lineup_cnt_price_box2')
            if b2 is not None and b2.find('img') is not None:
                inc_note = b2.find('img').get('alt')
            incl = [txt(o.find('div')) for o in ent.find_all(cls='lineup_cnt_option')]
            items.append(OrderedDict([
                ('id', c['slug'] + '-' + wid('/x/' + n.split('/')[3])), ('url', BASE + n), ('category', c['slug']), ('category_name', c['name']),
                ('title', title), ('name', name), ('period', period), ('image', absurl(img.get('src'), n) if img is not None else ''),
                ('fields', fields), ('price_label', plabel), ('price', price), ('tax', tax), ('includes_note', inc_note), ('includes', incl),
            ]))
    return {'intro': intro, 'categories': cats, 'items': items}


# ---------------- 現場ブログ ----------------
def blog(pages):
    items = []
    for p, h in pages.items():
        if not p.startswith('/blog/') or 'blog_belt01' not in h or '投稿日' not in h or not p.endswith('.html') \
                or re.search(r'/index(_\d+)?\.html$', p):
            continue
        root = D.parse(h)
        m = main_node(root)
        title = txt(m.find(cls='blog_belt01'))
        date, theme = '', ''
        meta = None
        for ul in m.find_all('ul'):
            t = txt(ul)
            if '投稿日' in t:
                meta = ul
                md = re.search(r'投稿日：\s*(\d{4})年\s*(\d{1,2})月\s*(\d{1,2})日', t)
                if md:
                    date = '%s-%02d-%02d' % (md.group(1), int(md.group(2)), int(md.group(3)))
                mt = re.search(r'テーマ：\s*(.*)', t)
                theme = mt.group(1).strip() if mt else ''
                break
        # 本文：タイトル・日付・一覧へ戻る・前後の記事 を除いた残り
        for n in [m.find(cls='blog_belt01'), meta] + [d for d in m.find_all('div', cls='clearfix') if d.find('img') is not None and 'blog_ichiran' in d.find('img').get('src')]:
            if n is not None and n.parent is not None and n in n.parent.children:
                n.parent.children.remove(n)
        blocks = lin(m, p)
        imgs = [b for b in blocks if b['t'] == 'img']
        items.append(OrderedDict([('id', wid(p)), ('url', BASE + p), ('title', title), ('date', date), ('theme', theme),
                                  ('thumb', imgs[0]['src'] if imgs else ''), ('blocks', blocks)]))
    items.sort(key=lambda x: (x['date'], x['url']), reverse=True)
    return items


# ---------------- チラシ ----------------
SIDE = re.compile(r'[\s　]*[（(](表|裏)面?[）)][\s　]*$')


def chirashi(pages):
    m = main_node(D.parse(pages['/chirashi/']))
    blocks = [b for b in lin(m, '/chirashi/') if not (b['t'] == 'h' and b['text'] in ('最新のチラシ情報', '過去のチラシ情報'))]
    sheets = []
    for i, b in enumerate(blocks):
        if b['t'] == 'h' and i + 1 < len(blocks) and blocks[i + 1]['t'] == 'img':
            j = i + 1
            imgs = []
            while j < len(blocks) and blocks[j]['t'] == 'img':
                imgs.append(blocks[j]['src']); j += 1
            ms = SIDE.search(b['text'])
            for k, src in enumerate(imgs):
                side = ms.group(1) if ms else ('表' if len(imgs) > 1 and k == 0 else '裏' if len(imgs) > 1 else '')
                sheets.append(OrderedDict([('side', side), ('label', b['text']), ('image', src), ('heading', ''), ('text', '')]))
            b['_used'] = True
            for x in blocks[i + 1:j]:
                x['_used'] = True
        elif b['t'] == 'h' and re.search(r'（\d{4}年\d{1,2}月）$', b['text']):
            print('  チラシ画像が無い見出し:', b['text'])  # 今のサイトでも画像が無い
        elif not b.get('_used') and sheets and b['t'] in ('h', 'p'):
            cur = sheets[-1]
            if b['t'] == 'h' and not cur['heading'] and not cur['text']:
                cur['heading'] = b['text']
            else:
                cur['text'] = (cur['text'] + '\n\n' + b['text']).strip()
    items = []
    for sh in sheets:
        base = SIDE.sub('', sh['label']).strip()
        ym = re.match(r'^(\d{4})年\s*(\d{1,2})月', base) or re.search(r'（(\d{4})年(\d{1,2})月）', base)
        y = mo = None
        if ym:
            y, mo = int(ym.group(1)), int(ym.group(2))
        else:
            fm = re.search(r'/(20\d\d)(0[1-9]|1[0-2])', sh['image'])
            if fm:
                y, mo = int(fm.group(1)), int(fm.group(2))
        key = '%d-%02d' % (y, mo) if y else base
        if items and items[-1]['_key'] == key:
            items[-1]['sheets'].append(sh)
            continue
        items.append(OrderedDict([('_key', key), ('id', key if y else ''), ('year', y), ('month', mo), ('title', base), ('sheets', [sh])]))
    used = set()
    for n, e in enumerate(items):
        e.pop('_key')
        if not e['id']:
            e['id'] = 'old-%02d' % n
        while e['id'] in used:
            e['id'] += '-2'
        used.add(e['id'])
    return {'items': items}


# ---------------- イベント ----------------
def events(pages):
    items = []
    for p in ['/events/', '/events/020/']:
        if p not in pages:
            continue
        m = main_node(D.parse(pages[p]))
        for box in m.find_all('div', cls='events_blog_box'):
            title = txt(box.find('h2'))
            inner = box.find(cls='events_box_inner')
            img = inner.find('img') if inner is not None else None
            fin = box.find(cls='events_fin') is not None
            info = []
            if inner is not None:
                for b in lin(inner, p):
                    if b['t'] == 'kv':
                        info.append([b['k'], b['v']])
            entry = box.find(cls='events_box_entry')
            body = lin(entry, p) if entry is not None else []
            src = absurl(img.get('src'), p) if img is not None else ''
            ym = re.search(r'/(20\d\d)(\d\d)', src)
            year = int(ym.group(1)) if ym else None
            month = int(ym.group(2)) if ym else None
            # 終わる日（日時の最後の「日」の数字）
            end = ''
            when = dict(info).get('日時', '')
            days = re.findall(r'(\d{1,2})日', when)
            mon = re.search(r'(\d{1,2})月', when)
            if year and days:
                end = '%d-%02d-%02d' % (year, int(mon.group(1)) if mon else month, int(days[-1]))
            items.append(OrderedDict([('id', '%s-%s' % (year or 'x', re.sub(r'[^0-9]+', '', title)[:8] or len(items))), ('title', title),
                                      ('image', src), ('info', info), ('end', end), ('ended_on_site', fin), ('body', body)]))
    items.sort(key=lambda e: e['end'], reverse=True)
    return items


def uniq_ids(items):
    seen = {}
    for it in items:
        b = it['id']
        if b in seen:
            seen[b] += 1
            it['id'] = '%s-x%d' % (b, seen[b])
        else:
            seen[b] = 1


def main():
    print('ページを集めています…')
    pages = discover()
    print('  集めたページ', len(pages))
    out = {}
    out['works'] = works(pages)
    out['voice'] = voice(pages, {w['url'] for w in out['works']})
    out['menu'] = menu(pages)
    out['blog'] = blog(pages)
    out['chirashi'] = chirashi(pages)
    out['events'] = events(pages)
    for k in ['works', 'voice', 'blog', 'events']:
        uniq_ids(out[k])
    out['works_categories'] = [{'slug': k, 'name': v} for k, v in WORK_CATS.items()]
    for k in ['works', 'voice', 'blog', 'events']:
        print(' ', k, len(out[k]))
    print('  menu', len(out['menu']['items']), 'chirashi', len(out['chirashi']['items']))
    for k, v in out.items():
        if k == 'works_categories':
            continue
        if k == 'works':
            v = {'categories': out['works_categories'], 'items': v}
        json.dump(v, open(os.path.join(DATA, k + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
