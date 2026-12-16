"""標準ライブラリだけの小さなHTMLツリー（抽出用）"""
import re
from html.parser import HTMLParser

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
AUTOCLOSE = {'p': {'p', 'div', 'table', 'ul', 'ol', 'h1', 'h2', 'h3', 'h4', 'h5', 'dl'},
             'li': {'li'}, 'dt': {'dt', 'dd'}, 'dd': {'dt', 'dd'}, 'tr': {'tr'}, 'td': {'td', 'th', 'tr'}, 'th': {'td', 'th', 'tr'},
             'option': {'option'}}


class Node:
    __slots__ = ('tag', 'attrs', 'children', 'parent')

    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag
        self.attrs = dict(attrs or {})
        self.children = []
        self.parent = parent

    def get(self, k, d=''):
        v = self.attrs.get(k)
        return d if v is None else v

    def has_class(self, c):
        return c in self.get('class').split()

    def iter(self):
        for ch in self.children:
            if isinstance(ch, Node):
                yield ch
                yield from ch.iter()

    def find_all(self, tag=None, cls=None, **attrs):
        out = []
        for n in self.iter():
            if tag and n.tag != tag:
                continue
            if cls and not n.has_class(cls):
                continue
            if any(n.get(k) != v for k, v in attrs.items()):
                continue
            out.append(n)
        return out

    def find(self, tag=None, cls=None, **attrs):
        r = self.find_all(tag, cls, **attrs)
        return r[0] if r else None

    def ancestors(self):
        p = self.parent
        while p is not None:
            yield p
            p = p.parent


class _P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node('#root')
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in AUTOCLOSE:
            pass
        # 自動で閉じるタグ
        for i in range(len(self.stack) - 1, 0, -1):
            t = self.stack[i].tag
            if t in AUTOCLOSE and tag in AUTOCLOSE[t]:
                # 間に table などが挟まっていたら閉じない
                if any(self.stack[j].tag in ('table', 'ul', 'ol', 'dl') for j in range(i + 1, len(self.stack))):
                    break
                del self.stack[i:]
                break
            if t in ('table', 'ul', 'ol', 'dl', 'div', 'body'):
                break
        n = Node(tag, attrs, self.stack[-1])
        self.stack[-1].children.append(n)
        if tag not in VOID:
            self.stack.append(n)

    def handle_startendtag(self, tag, attrs):
        tag = tag.lower()
        n = Node(tag, attrs, self.stack[-1])
        self.stack[-1].children.append(n)

    def handle_endtag(self, tag):
        tag = tag.lower()
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def parse(html):
    html = re.sub(r'<!--.*?-->', '', html, flags=re.S)
    html = re.sub(r'<(script|style|noscript)\b.*?</\1>', '', html, flags=re.S | re.I)
    p = _P()
    p.feed(html)
    p.close()
    return p.root


BLOCK = {'p', 'div', 'li', 'tr', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'dt', 'dd', 'table', 'ul', 'ol', 'dl', 'hr'}


def text(node, keep_br=True):
    """文字だけを取り出す。<br>とブロックは改行に。全角スペースはそのまま残す。"""
    out = []

    def rec(n):
        for ch in n.children:
            if isinstance(ch, str):
                out.append(re.sub(r'[ \t\r\n\f\v]+', ' ', ch))
            else:
                if ch.tag == 'br':
                    out.append('\n' if keep_br else ' ')
                    continue
                if ch.tag in BLOCK:
                    out.append('\n')
                rec(ch)
                if ch.tag in BLOCK:
                    out.append('\n')
    if isinstance(node, str):
        return node.strip()
    rec(node)
    s = ''.join(out)
    lines = [l.strip(' ') for l in s.split('\n')]
    # 連続する空行は1つに
    res = []
    for l in lines:
        if l == '' and (not res or res[-1] == ''):
            continue
        res.append(l)
    return '\n'.join(res).strip('\n').strip()
