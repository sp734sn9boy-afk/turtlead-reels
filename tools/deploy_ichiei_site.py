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
def prod(text):
    text = text.replace('<meta name="robots" content="noindex, nofollow">\n', '').replace('<meta name="robots" content="noindex, nofollow">', '')
    text = text.replace('<span>見本サイト（制作：turtle ad）</span>', '<span>制作：turtle ad</span>')
    return text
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
                t = raw.decode('utf-8'); files[rel] = (ct, 't', prod(t) if f.endswith('.html') else t)
            else: files[rel] = (ct, 'b', base64.b64encode(raw).decode())
    return files
def upload(script, files, prefix):
    js = 'const F=' + json.dumps(files) + ';const P=' + json.dumps(prefix) + r''';
function dec(b){const s=atob(b);const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u}
export default{async fetch(req){const u=new URL(req.url);
if(u.hostname.startsWith('www.'))return Response.redirect('https://'+u.hostname.slice(4)+u.pathname+u.search,301);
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
upload('ichiei-koumuten-site', collect(SRC, ('img',)), '')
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
print('https://ichiei-koumuten.com/')
