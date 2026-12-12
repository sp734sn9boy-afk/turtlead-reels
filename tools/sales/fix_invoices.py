"""日報の請求書シートを、同じ日報の正しい請求書（donor）に合わせて直す。画像などはそのまま。
使い方: python fix_invoices.py 元.xlsx 出力.xlsx [--mgmt I3=... P20=...]"""
import re, sys, zipfile, html
CIRC = '①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳㉑㉒㉓㉔㉕㉖㉗㉘㉙㉚㉛㉜㉝㉞㉟㊱㊲㊳㊴㊵㊶㊷㊸㊹㊺㊻㊼㊽㊾㊿'
S = '売上管理表!'

def num_of(sn):
    s = sn.replace('請求書', '').strip()
    if s and s[0] in CIRC: return CIRC.index(s[0]) + 1
    m = re.match(r'\d+', s); return int(m[0]) if m else None

def cell(xml, ref):
    m = re.search(r'<c r="%s"(?: [^>/]*)?(?:/>|>.*?</c>)' % ref, xml)
    return m

def fget(xml, ref):
    m = cell(xml, ref)
    if not m: return None
    f = re.search(r'<f>(.*?)</f>', m.group(0))
    if f: return '=' + html.unescape(f.group(1))
    v = re.search(r'<v>(.*?)</v>', m.group(0))
    return v.group(1) if v else None

def is_good(xml, r):
    return (fget(xml, 'O17') == f'={S}H{r}' and fget(xml, 'B17') == f'={S}F{r}' and fget(xml, 'O30') == '=M17'
            and fget(xml, 'M17') == '=O17/1.1' and fget(xml, 'B3') == f'={S}E{r}' and fget(xml, 'D17') == f'={S}B1'
            and fget(xml, 'D18') is None and fget(xml, 'O18') is None and fget(xml, 'L17') == '1')

def put(xml, ref, newcell):
    m = cell(xml, ref)
    if not m: raise SystemExit(f'{ref} not found')
    return xml[:m.start()] + newcell + xml[m.end():]

def shift(c, r0, r):
    c = re.sub(r'(売上管理表!\$?[A-Z]+\$?)%d\b' % r0, lambda m: m.group(1) + str(r), c)
    if '<f>' in c:  # 式のセルだけ、古い計算結果を消す（開いたときに計算し直す）
        c = re.sub(r'<v>[^<]*</v>', '', c).replace(' t="str"', '')
    return c

def set_formula(xml, ref, formula):
    m = cell(xml, ref)
    s = re.search(r' s="(\d+)"', m.group(0)) if m else None
    sattr = f' s="{s.group(1)}"' if s else ''
    new = f'<c r="{ref}"{sattr}><f>{html.escape(formula, quote=False)}</f></c>'
    if m: return xml[:m.start()] + new + xml[m.end():]
    # 行の中にセルがないときは、列の順番に入れる
    row = int(re.search(r'\d+', ref).group(0))
    rm = re.search(r'(<row r="%d"[^>]*>)(.*?)(</row>)' % row, xml)
    col = re.match(r'[A-Z]+', ref).group(0)
    key = lambda c: (len(c), c)
    cells = list(re.finditer(r'<c r="([A-Z]+)%d"(?: [^>/]*)?(?:/>|>.*?</c>)' % row, rm.group(2)))
    pos = len(rm.group(2))
    for cm in cells:
        if key(cm.group(1)) > key(col): pos = cm.start(); break
    body = rm.group(2)[:pos] + new + rm.group(2)[pos:]
    return xml[:rm.start(2)] + body + xml[rm.end(2):]

def fix_merge(x, special):
    def cnt(x, d):
        return re.sub(r'<mergeCells count="(\d+)"', lambda m: f'<mergeCells count="{int(m.group(1)) + d}"', x)
    if not special and '<mergeCell ref="D17:K17"/>' in x:
        x = x.replace('<mergeCell ref="D17:K17"/>', '<mergeCell ref="D17:E17"/><mergeCell ref="G17:K17"/>')
        x = cnt(x, 1)
    if special and '<mergeCell ref="D17:E17"/>' in x and '<mergeCell ref="G17:K17"/>' in x:
        x = x.replace('<mergeCell ref="D17:E17"/>', '<mergeCell ref="D17:K17"/>').replace('<mergeCell ref="G17:K17"/>', '')
        x = cnt(x, -1)
    return x

def main(src, dst, *args):
    special = '--hp' in args
    mg = [a for a in args if '=' in a and not a.startswith('--')]
    z = zipfile.ZipFile(src)
    wb = z.read('xl/workbook.xml').decode()
    rels = z.read('xl/_rels/workbook.xml.rels').decode()
    rid2t = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="([^"]+)"', rels)) | {a: b for b, a in re.findall(r'Target="([^"]+)"[^>]*Id="(rId\d+)"', rels)}
    sheets = [(html.unescape(n), 'xl/' + rid2t[rid]) for n, rid in re.findall(r'<sheet name="([^"]+)" sheetId="\d+" r:id="(rId\d+)"', wb)]
    data = {it.filename: z.read(it.filename) for it in z.infolist()}
    inv = {num_of(n): p for n, p in sheets[1:] if num_of(n)}
    donor = next(k for k in sorted(inv) if is_good(data[inv[k]].decode(), 8 + k))
    dx = data[inv[donor]].decode(); r0 = 8 + donor
    dcells = {ref: cell(dx, ref).group(0) for ref in
              ['B3'] + [f'{c}{r}' for r in (17, 18) for c in 'BCDEFGHIJKLMNOP'] + ['O30', 'O31', 'O32', 'E11']}
    fixed = []
    for k, p in sorted(inv.items()):
        r = 8 + k
        x = data[p].decode()
        if is_good(x, r) and not special: continue
        for ref, c in dcells.items():
            nc = shift(c.replace(f'r="{ref}"', f'r="{ref}"'), r0, r)
            x = put(x, ref, nc)
        if special:
            x = set_formula(x, 'D17', f'{S}C3')
            x = put(x, 'F17', re.sub(r'(<c r="F17"[^>]*?)(?: t="\w+")?>.*?</c>', r'\1/>', cell(x, 'F17').group(0)) if '</c>' in cell(x, 'F17').group(0) else cell(x, 'F17').group(0))
            x = put(x, 'G17', re.sub(r'(<c r="G17"[^>]*?)(?: t="\w+")?>.*?</c>', r'\1/>', cell(x, 'G17').group(0)) if '</c>' in cell(x, 'G17').group(0) else cell(x, 'G17').group(0))
        x = fix_merge(x, special)
        data[p] = x.encode(); fixed.append(k)
    if mg:
        p = sheets[0][1]; x = data[p].decode()
        for a in mg:
            ref, f = a.split('=', 1); x = set_formula(x, ref, f)
        data[p] = x.encode()
    # 計算し直してもらう
    w = data['xl/workbook.xml'].decode()
    if '<calcPr' in w:
        w = re.sub(r'<calcPr([^>]*?)/>', lambda m: '<calcPr' + re.sub(r' fullCalcOnLoad="\w+"', '', m.group(1)) + ' fullCalcOnLoad="1"/>', w)
    data['xl/workbook.xml'] = w.encode()
    if 'xl/calcChain.xml' in data:
        del data['xl/calcChain.xml']
        data['xl/_rels/workbook.xml.rels'] = re.sub(r'<Relationship [^>]*calcChain[^>]*/>', '', data['xl/_rels/workbook.xml.rels'].decode()).encode()
        data['[Content_Types].xml'] = re.sub(r'<Override [^>]*calcChain[^>]*/>', '', data['[Content_Types].xml'].decode()).encode()
    out = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
    for it in z.infolist():
        if it.filename in data: out.writestr(it, data[it.filename])
    out.close()
    print('donor', donor, 'fixed', fixed)

if __name__ == '__main__':
    main(*sys.argv[1:])
