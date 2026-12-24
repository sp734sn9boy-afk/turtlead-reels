#!/usr/bin/env python3
"""一栄工務店の本番サイトを ichiei-koumuten.com に公開する（中身は demo/ichiei/ を使う）。
使い方: python3 tools/deploy_ichiei_site.py
- 見本用の表示（見本サイト・noindex）を外して出す。
- 画像（img/）は容量のため別Workerに分ける。
"""
import base64, json, mimetypes, os, subprocess, tempfile
SRC = os.path.join(os.path.dirname(__file__), '..', 'demo', 'ichiei')
A = 'f454f40c78bac034334c7e50a82f6302'; Z = '44fdab70634e74bd38306d4dad28b938'
HOSTS = ('ichiei-koumuten.com', 'www.ichiei-koumuten.com')
api = 'https://api.cloudflare.com/client/v4'; H = ['-H', 'Authorization: Bearer proxy-injected']
def cf(method, path, data=None, files=None):
    cmd = ['curl', '-s', '-X', method, api + path, *H]
    if data is not None: cmd += ['-H', 'Content-Type: application/json', '-d', json.dumps(data)]
    for f in files or []: cmd += ['-F', f]
    return json.loads(subprocess.run(cmd, capture_output=True, text=True).stdout)
BASE = 'https://ichiei-koumuten.com/'
PAGES = ['', 'service', 'works', 'recruit', 'company', 'group']  # 公開するページ（サイトマップの順）
LD = {'@context': 'https://schema.org', '@type': 'GeneralContractor', 'name': '株式会社一栄工務店',
      'url': BASE, 'logo': BASE + 'img/logo-full-ink.png', 'image': BASE + 'img/katawaku-curve.jpg',
      'telephone': '+81-995-26-2154', 'faxNumber': '+81-995-26-2157',
      'address': {'@type': 'PostalAddress', 'postalCode': '895-2701', 'addressRegion': '鹿児島県',
                  'addressLocality': '伊佐市', 'streetAddress': '菱刈前目2800-2', 'addressCountry': 'JP'},
      'areaServed': ['伊佐市', '霧島市', '鹿児島県'],
      'description': '鹿児島県伊佐市の型枠工事・土木工事の会社。公共工事を中心に型枠工事・土木工事全般を手がけています。'}
def seo(text, name):
    """本番だけに入れる検索対策（正式なURL・SNSで共有したときの表示・会社情報）"""
    import re
    page = '' if name == 'index' else name
    url = BASE + page
    title = re.search(r'<title>(.*?)</title>', text).group(1)
    desc = re.search(r'<meta name="description" content="(.*?)">', text).group(1)
    tags = [f'<link rel="canonical" href="{url}">',
            '<meta property="og:type" content="website">', '<meta property="og:locale" content="ja_JP">',
            '<meta property="og:site_name" content="株式会社一栄工務店">',
            f'<meta property="og:title" content="{title}">', f'<meta property="og:description" content="{desc}">',
            f'<meta property="og:url" content="{url}">', f'<meta property="og:image" content="{BASE}img/katawaku-curve.jpg">',
            '<meta name="twitter:card" content="summary_large_image">',
            '<link rel="apple-touch-icon" href="img/favicon.png">']
    if name == 'index':
        tags.append('<script type="application/ld+json">' + json.dumps(LD, ensure_ascii=False) + '</script>')
    return text.replace('</head>', '\n'.join(tags) + '\n</head>', 1)
def prod(text, name=''):
    text = text.replace('<meta name="robots" content="noindex, nofollow">\n', '').replace('<meta name="robots" content="noindex, nofollow">', '')
    text = text.replace('<span>見本サイト（制作：turtle ad）</span>', '<span>制作：turtle ad</span>')
    return seo(text, name) if name else text
def collect(root, skip):
    files = {}
    for d, _, fs in os.walk(root):
        rel_d = os.path.relpath(d, root).replace(os.sep, '/')
        if rel_d != '.' and (rel_d.split('/')[0] in skip or any(x.startswith('_') for x in rel_d.split('/'))): continue
        for f in fs:
            if f.endswith(('.md', '.txt', '.py')): continue
            p = os.path.join(d, f); rel = os.path.relpath(p, root).replace(os.sep, '/')
            ct = mimetypes.guess_type(f)[0] or 'application/octet-stream'
            if ct.startswith('text/') or ct == 'application/javascript': ct += '; charset=utf-8'
            raw = open(p, 'rb').read()
            if ct.startswith(('text/', 'application/javascript', 'image/svg', 'application/json')):
                t = raw.decode('utf-8'); files[rel] = (ct, 't', prod(t, rel[:-5]) if f.endswith('.html') else t)
            else: files[rel] = (ct, 'b', base64.b64encode(raw).decode())
    return files
def upload(script, files, prefix):
    js = 'const F=' + json.dumps(files) + ';const P=' + json.dumps(prefix) + r''';
function dec(b){const s=atob(b);const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u}
export default{async fetch(req){const u=new URL(req.url);
if(u.protocol==='http:'||u.hostname.startsWith('www.'))return Response.redirect('https://'+u.hostname.replace(/^www\./,'')+u.pathname+u.search,301);
let p=u.pathname.slice(1+P.length);if(p===''||p.endsWith('/'))p+='index.html';
let f=F[p]||F[p+'.html'];if(!f&&F[p+'/index.html'])return Response.redirect(u.origin+u.pathname+'/',301);
const h={'Cache-Control':'public, max-age=300'};
if(!f)return new Response('ページが見つかりません',{status:404,headers:{...h,'Content-Type':'text/plain; charset=utf-8'}});
h['Content-Type']=f[0];return new Response(f[1]==='t'?f[2]:dec(f[2]),{headers:h})}}'''
    tmp = tempfile.mkdtemp()
    open(tmp + '/worker.js', 'w').write(js)
    open(tmp + '/meta.json', 'w').write(json.dumps({'main_module': 'worker.js', 'compatibility_date': '2025-01-01'}))
    r = cf('PUT', f'/accounts/{A}/workers/scripts/{script}', files=[f'metadata=@{tmp}/meta.json;type=application/json', f'worker.js=@{tmp}/worker.js;type=application/javascript+module'])
    print(script, 'files', len(files), 'MB', round(len(js) / 1e6, 2), 'upload', r.get('success'), '' if r.get('success') else r.get('errors'))
upload('ichiei-koumuten-img', collect(os.path.join(SRC, 'img'), ()), 'img/')
site = collect(SRC, ('img',))
import datetime; today = datetime.date.today().isoformat()
site['robots.txt'] = ('text/plain; charset=utf-8', 't', f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
site['sitemap.xml'] = ('application/xml; charset=utf-8', 't', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'<url><loc>{BASE}{p}</loc><lastmod>{today}</lastmod></url>\n' for p in PAGES) + '</urlset>\n')
INDEXNOW = '43d6584114a6bf94e5462e3145454657'  # Bing などに新しいページを知らせる IndexNow の鍵（公開してよい値）
site[INDEXNOW + '.txt'] = ('text/plain; charset=utf-8', 't', INDEXNOW)
upload('ichiei-koumuten-site', site, '')
# DNS（Workerだけで出すので、中身のない記録を「プロキシあり」で置く）
recs = cf('GET', f'/zones/{Z}/dns_records')['result']
have = {r['name'] for r in recs}
for h in HOSTS:
    if h not in have:
        r = cf('POST', f'/zones/{Z}/dns_records', {'type': 'AAAA', 'name': h, 'content': '100::', 'proxied': True, 'comment': 'Workerで公開（turtle ad）'})
        print('dns', h, r.get('success'), '' if r.get('success') else r.get('errors'))
routes = {r['pattern']: r for r in cf('GET', f'/zones/{Z}/workers/routes')['result']}
for pat, sc in [(f'{h}/*', 'ichiei-koumuten-site') for h in HOSTS] + [(f'{HOSTS[0]}/img/*', 'ichiei-koumuten-img')]:
    if pat in routes: continue
    r = cf('POST', f'/zones/{Z}/workers/routes', {'pattern': pat, 'script': sc})
    print('route', pat, r.get('success'), '' if r.get('success') else r.get('errors'))
r = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code}', '-X', 'POST', 'https://api.indexnow.org/indexnow', '-H', 'Content-Type: application/json; charset=utf-8',
    '-d', json.dumps({'host': HOSTS[0], 'key': INDEXNOW, 'keyLocation': f'{BASE}{INDEXNOW}.txt', 'urlList': [BASE + p for p in PAGES]})], capture_output=True, text=True)
print('indexnow', r.stdout)
print('https://ichiei-koumuten.com/')
