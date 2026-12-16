"""今のサイトの本文HTMLを、見本用のすっきりしたHTMLに直す（固定ページ用）。
タグは h2-h4/p/ul/ol/li/dl/dt/dd/table/tr/th/td/img/a/br/strong だけ残す。画像は絶対URL。"""
import re, html as H
from html.parser import HTMLParser

BASE = 'https://www.livingkamezawa.com'
KEEP = {'h2', 'h3', 'h4', 'h5', 'p', 'ul', 'ol', 'li', 'dl', 'dt', 'dd', 'table', 'thead', 'tbody', 'tr', 'th', 'td', 'img', 'a', 'br', 'strong', 'b', 'caption', 'figure', 'figcaption'}
BLOCK = {'div', 'section', 'article', 'header', 'footer', 'aside'}
VOID = {'img', 'br', 'hr', 'input', 'meta', 'link', 'area', 'col', 'source', 'wbr'}

# 今のサイトのURL → 見本のファイル（ROOTからの相対）
LINKMAP = [
    (r'^/hajimeni/?', 'reason.html'), (r'^/tosou_hajimeni/?', 'gaiheki.html'), (r'^/company/?', 'about.html'),
    (r'^/data/?', 'about.html#data'), (r'^/message/?', 'message.html'), (r'^/history/?', 'history.html'),
    (r'^/access/?', 'access.html'), (r'^/staff/?', 'staff.html'), (r'^/line/?', 'line-soudan.html'),
    (r'^/qa/?', 'qa.html'), (r'^/flow/?', 'flow.html'), (r'^/shindan/?', 'shindan.html'), (r'^/amamori/?', 'amamori.html'),
    (r'^/jutakushoene/?', 'hojo.html'), (r'^/madorenova/?', 'hojo-mado.html'), (r'^/miraieco/?', 'hojo-mirai.html'),
    (r'^/kyutoshoene/?', 'hojo-kyuto.html'), (r'^/privacy/?', 'privacy.html'),
    (r'^/ffex/index\.php\?form=showroom', 'showroom.html'), (r'^/ffex/index\.php\?form=quotation', 'contact.html#quotation'),
    (r'^/ffex/index\.php\?form=inquiry', 'contact.html#inquiry'),
    (r'^/works/?$', 'works/index.html'), (r'^/voice/?$', 'voice/index.html'), (r'^/menu/?$', 'menu/index.html'),
    (r'^/blog/?$', 'blog/index.html'), (r'^/chirashi/?', 'chirashi/index.html'), (r'^/events/?', 'events/index.html'),
    (r'^/works/', 'works/index.html'), (r'^/voice/', 'voice/index.html'), (r'^/menu/', 'menu/index.html'), (r'^/blog/', 'blog/index.html'),
    (r'^/?$', 'index.html'),
]


def maplink(href, root='{{ROOT}}'):
    if not href:
        return None
    h = href.strip()
    if h.startswith('#') or h.startswith('tel:') or h.startswith('mailto:'):
        return h
    for pre in (BASE, 'http://www.livingkamezawa.com'):
        if h.startswith(pre):
            h = h[len(pre):] or '/'
    if re.match(r'^[a-z]+:', h) or h.startswith('//'):
        return h  # 外部（公式サイトなど）
    if h.startswith('../'):
        h = '/' + h[3:]
    for pat, to in LINKMAP:
        if re.match(pat, h):
            return root + to
    return BASE + (h if h.startswith('/') else '/' + h)


def absimg(src):
    if not src:
        return ''
    s = src.strip()
    if s.startswith('//'):
        return 'https:' + s
    if re.match(r'^https?://', s):
        return re.sub(r'(livingkamezawa\.com)//', r'\1/', s)
    if s.startswith('../'):
        s = '/' + s[3:]
    return BASE + (s if s.startswith('/') else '/' + s)


class Cleaner(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []
        self.skip = 0
        self.stack = []

    def handle_starttag(self, t, a):
        a = dict(a)
        if t in ('script', 'style', 'noscript', 'iframe', 'form', 'button', 'select', 'textarea'):
            self.skip += 1
            return
        if self.skip:
            return
        if t in BLOCK:
            self.out.append('\n')
            return
        if t not in KEEP:
            return
        if t == 'img':
            self.out.append('<img src="%s" alt="%s" loading="lazy">' % (absimg(a.get('src')), H.escape(a.get('alt') or '' if a.get('alt') != 'None' else '')))
            return
        if t == 'br':
            self.out.append('<br>')
            return
        if t == 'a':
            href = maplink(a.get('href'))
            attrs = ' href="%s"' % H.escape(href) if href else ''
            if href and href.startswith('http') and 'livingkamezawa.com' not in href:
                attrs += ' target="_blank" rel="noopener"'
            self.out.append('<a%s>' % attrs)
            self.stack.append(t)
            return
        tt = {'b': 'strong', 'h5': 'h4'}.get(t, t)
        attrs = ''
        if t in ('td', 'th'):
            for k in ('colspan', 'rowspan'):
                if a.get(k):
                    attrs += ' %s="%s"' % (k, a[k])
        if a.get('id') and t in ('h2', 'h3', 'h4', 'dt'):
            attrs += ' id="%s"' % a['id']
        self.out.append('<%s%s>' % (tt, attrs))

    def handle_endtag(self, t):
        if t in ('script', 'style', 'noscript', 'iframe', 'form', 'button', 'select', 'textarea'):
            self.skip = max(0, self.skip - 1)
            return
        if self.skip:
            return
        if t in BLOCK:
            self.out.append('\n')
            return
        if t not in KEEP or t in VOID:
            return
        tt = {'b': 'strong', 'h5': 'h4'}.get(t, t)
        self.out.append('</%s>' % tt)

    def handle_data(self, d):
        if self.skip:
            return
        d = re.sub(r'\s*\n\s*', '', d) if d.strip() else ' '
        self.out.append(H.escape(d, quote=False))


def clean(fragment):
    c = Cleaner()
    c.feed(fragment)
    s = ''.join(c.out)
    s = re.sub(r'[ \t\r\f\v]+', ' ', s)
    s = re.sub(r'\n\s*', '\n', s)
    # 段落にくるまれていない文字列を <p> に
    lines = []
    for ln in s.split('\n'):
        ln = ln.strip()
        if not ln:
            continue
        if not ln.startswith('<') or re.match(r'^<(a|strong|br|img)\b', ln):
            if re.sub(r'<[^>]+>', '', ln).strip() or '<img' in ln:
                ln = '<p>' + ln + '</p>'
        lines.append(ln)
    s = '\n'.join(lines)
    s = re.sub(r'<p>\s*(<br>\s*)*</p>', '', s)
    s = re.sub(r'(<br>\s*){3,}', '<br><br>', s)
    s = re.sub(r'<(strong|a)[^>]*>\s*</\1>', '', s)
    s = re.sub(r'<p>\s*(<img[^>]*>)\s*</p>', r'\1', s)
    return s


def region(src, start_marker='RCrumb1', end_markers=("img/bnr/side_reason.jpg", "id='layout04'", 'id="layout04"')):
    i = src.find(start_marker)
    i = src.find('</ul>', i) + 5 if i >= 0 else 0
    j = len(src)
    for m in end_markers:
        k = src.find(m, i)
        if 0 < k < j:
            j = k
    seg = src[i:j]
    k = seg.rfind('<a', 0, len(seg)) if end_markers[0] in src[j:j + len(end_markers[0])] else -1
    if k > 0 and len(seg) - k < 400:
        seg = seg[:k]
    return seg
