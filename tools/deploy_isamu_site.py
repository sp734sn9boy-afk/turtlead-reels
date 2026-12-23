#!/usr/bin/env python3
"""イサムカーショップの本番サイトを isamu-carshop.com に公開する。
使い方: python3 tools/deploy_isamu_site.py        （公開する）
        python3 tools/deploy_isamu_site.py --dry  （公開せず、中身だけ確かめる）
- 中身は 資料/hp_worker/isamu_site/（見本 /demo/isamu/ の最新＋安心車検＋重留展示場の実写）。
- 見本用の表示（noindex・「見本です」）を外し、検索対策（canonical・og・会社情報・robots.txt・sitemap.xml・IndexNow・GA4）を入れる。
"""
import base64, datetime, json, mimetypes, os, re, subprocess, sys, tempfile
SRC = os.path.join(os.path.dirname(__file__), '..', '資料', 'hp_worker', 'isamu_site')
A = 'f454f40c78bac034334c7e50a82f6302'; Z = '7ec6ca2b1503cad0a7279967e189aef5'
HOSTS = ('isamu-carshop.com', 'www.isamu-carshop.com')
BASE = 'https://isamu-carshop.com/'
PAGES = ['', 'service', 'shop', 'faq', 'company']
SCRIPT = 'isamu-carshop-site'
INDEXNOW = '6f3d2a9c41b84e57a0c3e9d1b7f25a68'  # IndexNow の鍵（公開してよい値）
GA = "<script async src=\"https://www.googletagmanager.com/gtag/js?id=G-GMV9JL9JLK\"></script><script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-GMV9JL9JLK');</script>"
OG_IMG = BASE + 'img/web/r-honsha.jpg'
api = 'https://api.cloudflare.com/client/v4'; H = ['-H', 'Authorization: Bearer proxy-injected']


def cf(method, path, data=None, files=None):
    cmd = ['curl', '-s', '-X', method, api + path, *H]
    if data is not None: cmd += ['-H', 'Content-Type: application/json', '-d', json.dumps(data)]
    for f in files or []: cmd += ['-F', f]
    return json.loads(subprocess.run(cmd, capture_output=True, text=True).stdout)


def prod(text, name):
    text = re.sub(r'<meta name="robots" content="noindex[^"]*">\n?', '', text)
    text = text.replace('<p>※このページはホームページの見本です。</p>', '<p>制作：turtle ad</p>')
    assert 'noindex' not in text and '見本' not in text and '一日' not in text, name
    text = text.replace('"#honsha"', f'"{BASE}#honsha"').replace('"#tenjijo"', f'"{BASE}#tenjijo"')
    text = text.replace(f'"@id": "{BASE}#honsha", "name": "株式会社イサムカーショップ",',
                        f'"@id": "{BASE}#honsha", "name": "株式会社イサムカーショップ", "url": "{BASE}", "logo": "{BASE}img/logo-blue.png", "image": "{OG_IMG}",', 1)
    page = '' if name == 'index' else name; url = BASE + page
    title = re.search(r'<title>(.*?)</title>', text).group(1)
    desc = re.search(r'<meta name="description" content="(.*?)">', text).group(1)
    tags = [f'<link rel="canonical" href="{url}">', '<meta property="og:type" content="website">',
            '<meta property="og:locale" content="ja_JP">', '<meta property="og:site_name" content="株式会社イサムカーショップ">',
            f'<meta property="og:title" content="{title}">', f'<meta property="og:description" content="{desc}">',
            f'<meta property="og:url" content="{url}">', f'<meta property="og:image" content="{OG_IMG}">',
            '<meta name="twitter:card" content="summary_large_image">']
    text = text.replace('<head>', '<head>\n' + GA, 1)
    return text.replace('</head>', '\n'.join(tags) + '\n</head>', 1)


files = {}
for d, _, fs in os.walk(SRC):
    for f in fs:
        if f.endswith(('.md', '.py')): continue
        p = os.path.join(d, f); rel = os.path.relpath(p, SRC).replace(os.sep, '/')
        ct = mimetypes.guess_type(f)[0] or 'application/octet-stream'
        if ct.startswith('text/') or ct in ('application/javascript', 'image/svg+xml'): ct += '; charset=utf-8'
        raw = open(p, 'rb').read()
        if f.endswith('.html'): files[rel] = (ct, 't', prod(raw.decode('utf-8'), rel[:-5]))
        elif ct.startswith(('text/', 'application/javascript', 'image/svg')): files[rel] = (ct, 't', raw.decode('utf-8'))
        else: files[rel] = (ct, 'b', base64.b64encode(raw).decode())
today = datetime.date.today().isoformat()
files['robots.txt'] = ('text/plain; charset=utf-8', 't', f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
files['sitemap.xml'] = ('application/xml; charset=utf-8', 't', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'<url><loc>{BASE}{p}</loc><lastmod>{today}</lastmod></url>\n' for p in PAGES) + '</urlset>\n')
files[INDEXNOW + '.txt'] = ('text/plain; charset=utf-8', 't', INDEXNOW)
js = 'const F=' + json.dumps(files) + r''';
function dec(b){const s=atob(b);const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u}
export default{async fetch(req){const u=new URL(req.url);
if(u.hostname.startsWith('www.'))return Response.redirect('https://'+u.hostname.slice(4)+u.pathname+u.search,301);
let p=u.pathname.slice(1);if(p===''||p.endsWith('/'))p+='index.html';
if(p.endsWith('.html')&&F[p]){const c=p==='index.html'?'/':'/'+p.slice(0,-5);if(c!==u.pathname)return Response.redirect(u.origin+c,301)}
let f=F[p]||F[p+'.html'];
const h={'Cache-Control':'public, max-age=300'};
if(!f)return new Response('ページが見つかりません',{status:404,headers:{...h,'Content-Type':'text/plain; charset=utf-8'}});
h['Content-Type']=f[0];return new Response(f[1]==='t'?f[2]:dec(f[2]),{headers:h})}}'''
print('files', len(files), 'MB', round(len(js) / 1e6, 2))
if '--dry' in sys.argv:
    sys.exit(0)
tmp = tempfile.mkdtemp()
open(tmp + '/worker.js', 'w').write(js)
open(tmp + '/meta.json', 'w').write(json.dumps({'main_module': 'worker.js', 'compatibility_date': '2025-01-01'}))
r = cf('PUT', f'/accounts/{A}/workers/scripts/{SCRIPT}', files=[f'metadata=@{tmp}/meta.json;type=application/json', f'worker.js=@{tmp}/worker.js;type=application/javascript+module'])
print(SCRIPT, 'upload', r.get('success'), '' if r.get('success') else r.get('errors'))
have = {x['name'] for x in cf('GET', f'/zones/{Z}/dns_records')['result']}
for h in HOSTS:
    if h not in have:
        r = cf('POST', f'/zones/{Z}/dns_records', {'type': 'AAAA', 'name': h, 'content': '100::', 'proxied': True, 'comment': 'Workerで公開（turtle ad）'})
        print('dns', h, r.get('success'), '' if r.get('success') else r.get('errors'))
routes = {x['pattern'] for x in cf('GET', f'/zones/{Z}/workers/routes')['result']}
for h in HOSTS:
    if f'{h}/*' not in routes:
        r = cf('POST', f'/zones/{Z}/workers/routes', {'pattern': f'{h}/*', 'script': SCRIPT})
        print('route', h, r.get('success'), '' if r.get('success') else r.get('errors'))
r = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', '-X', 'POST', 'https://api.indexnow.org/indexnow', '-H', 'Content-Type: application/json; charset=utf-8',
    '-d', json.dumps({'host': HOSTS[0], 'key': INDEXNOW, 'keyLocation': f'{BASE}{INDEXNOW}.txt', 'urlList': [BASE + p for p in PAGES]})], capture_output=True, text=True)
print('indexnow', r.stdout, '(鍵ファイルがまだ届かないうちは 403 のことがある。少し待って再送)')
print(BASE)
