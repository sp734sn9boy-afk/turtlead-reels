#!/usr/bin/env python3
"""新しい号の電子ブックを作る：PNG → webp（通常・拡大・サムネ・表紙）→ KV へ上げる → dist/worker.js を作る
使い方: python3 build.py <PNGのあるフォルダ> [--no-upload]
PNG は <src>/<book>/pNN-*.png（pdftoppm -r 200 の出力）"""
import glob, io, json, os, re, subprocess, sys, tempfile
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ACCOUNT = 'f454f40c78bac034334c7e50a82f6302'
KV_ID = '84cfd527ef424ef79f0ff6524104001e'
A4W, A4H = 1654, 2339  # 200dpi の A4 仕上がり

BOOKS = json.load(open(os.path.join(HERE, 'books.json'), encoding='utf-8'))


def pages_of(folder):
    files = sorted(glob.glob(os.path.join(folder, 'p*.png')),
                   key=lambda f: [int(x) for x in re.findall(r'\d+', os.path.basename(f))])
    out = []
    for f in files:
        im = Image.open(f).convert('RGB')
        w, h = im.size
        if w > h:  # 見開き → 左右に分ける
            tw = A4W * 2
            if w >= tw and h >= A4H:
                l, t = (w - tw) // 2, (h - A4H) // 2
                im = im.crop((l, t, l + tw, t + A4H))
            w, h = im.size
            out += [(f + '#L', im.crop((0, 0, w // 2, h))), (f + '#R', im.crop((w // 2, 0, w, h)))]
            continue
        if w > A4W + 4 and h > A4H + 4:  # 塗り足し・トンボ → 仕上がりで切る
            l, t = (w - A4W) // 2, (h - A4H) // 2
            im = im.crop((l, t, l + A4W, t + A4H))
        out.append((f, im))
    return out


def webp(im, width, q):
    r = im.resize((width, round(im.size[1] * width / im.size[0])), Image.LANCZOS)
    b = io.BytesIO(); r.save(b, 'WEBP', quality=q, method=6); return b.getvalue()


def kv_put(key, data):
    with tempfile.NamedTemporaryFile(delete=False) as t:
        t.write(data); name = t.name
    url = f'https://api.cloudflare.com/client/v4/accounts/{ACCOUNT}/storage/kv/namespaces/{KV_ID}/values/{key}'
    for _ in range(4):
        r = subprocess.run(['curl', '-s', '-X', 'PUT', '-H', 'Authorization: Bearer proxy-injected',
                            '--data-binary', '@' + name, url], capture_output=True, text=True)
        if '"success":true' in r.stdout.replace(' ', ''):
            os.unlink(name); return
    raise SystemExit(f'KV upload failed {key}: {r.stdout[:300]}')


def main():
    src = sys.argv[1]; upload = '--no-upload' not in sys.argv
    preview = os.path.join(HERE, 'preview'); os.makedirs(preview, exist_ok=True)
    data = {'books': [], 'static': {}, 'myhomeRules': [], 'mytownRules': []}
    data['static']['reader.js'] = ['application/javascript; charset=utf-8', open(os.path.join(HERE, 'src/reader.js'), encoding='utf-8').read()]
    data['static']['reader.css'] = ['text/css; charset=utf-8', open(os.path.join(HERE, 'src/reader.css'), encoding='utf-8').read()]
    for b in BOOKS:
        pgs = pages_of(os.path.join(src, b['src']))
        n = len(pgs); print(b['key'], n, 'pages')
        manifest_pages = []
        for i, (f, im) in enumerate(pgs, 1):
            nn = f'{i:02d}'
            files = {f'{nn}.webp': webp(im, 1100, 82), f'{nn}-zoom.webp': webp(im, 2200, 80), f'{nn}-thumb.webp': webp(im, 180, 75)}
            if i == 1:
                files['cover.webp'] = webp(im, 400, 82)
            for name, d in files.items():
                if name.endswith('thumb.webp') or name == f'{nn}.webp':
                    open(os.path.join(preview, f"{b['key']}-{name}"), 'wb').write(d)
                if upload:
                    kv_put(f"{b['key']}/{name}", d)
            pre = b['assets'] if b['type'] == 'myhome' else ''
            manifest_pages.append({'page': i, 'image': f'{pre}{nn}.webp', 'zoom': f'{pre}{nn}-zoom.webp', 'thumb': f'{pre}{nn}-thumb.webp'})
        cover = b['assets'] + 'cover.webp'
        if b['type'] == 'mytown':
            t = open(os.path.join(HERE, 'src/tpl-mytown.html'), encoding='utf-8').read()
            t = re.sub(r'<base href="[^"]*">', f'<base href="{b["assets"]}">', t)
            t = t.replace('/ebooks/isa-2026/', b['page']).replace('伊佐', b['area']).replace('2026', b['issue'])
            t = re.sub(r'全\d+ページ', f'全{n}ページ', t)
            m = {'title': f"マイタウンガイド {b['area']}版", 'area': b['area'], 'issue': b['issue'], 'binding': 'ltr', 'publicApproved': True, 'pages': manifest_pages}
        else:
            t = open(os.path.join(HERE, 'src/tpl-myhome.html'), encoding='utf-8').read()
            t = t.replace('vol.5', b['issue'])
            t = re.sub(r'全\d+ページ', f'全{n}ページ', t)
            m = {'title': f"マイホームガイド {b['issue']}", 'area': 'マイホームガイド', 'issue': b['issue'], 'binding': 'ltr', 'publicApproved': True, 'pages': manifest_pages}
        t = re.sub(r'(<script id="manifest" type="application/json">).*?(</script>)',
                   lambda mm: mm.group(1) + json.dumps(m, ensure_ascii=False) + mm.group(2), t, flags=re.S)
        data['books'].append({'key': b['key'], 'page': b['page'], 'pageAlt': b.get('pageAlt'), 'pageNoSlash': b.get('pageNoSlash'), 'assets': b['assets'], 'html': t})
        for rule in b.get('rules', []):
            to = rule['to'].replace('{cover}', cover).replace('{n}', str(n))
            data[b['type'] + 'Rules'].append([rule['from'], to])
    os.makedirs(os.path.join(HERE, 'dist'), exist_ok=True)
    tpl = open(os.path.join(HERE, 'src/worker.tpl.js'), encoding='utf-8').read()
    open(os.path.join(HERE, 'dist/worker.js'), 'w', encoding='utf-8').write(tpl.replace('__DATA__', json.dumps(data, ensure_ascii=False)))
    print('dist/worker.js written')


if __name__ == '__main__':
    main()
