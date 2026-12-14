#!/usr/bin/env python3
"""見本サイトを turtle-ad.com/demo/<name>/ に別Workerとして公開する。
使い方: python3 tools/deploy_demo.py <name>   (demo/<name>/ の中身を埋め込む。_research と .md は除く)
"""
import base64, json, mimetypes, os, subprocess, sys, tempfile
name = sys.argv[1]
root = os.path.join(os.path.dirname(__file__), '..', 'demo', name)
A = 'f454f40c78bac034334c7e50a82f6302'; Z = 'fe88d28485d01025fc168501ac8ca04b'
script = f'turtle-ad-demo-{name}'
files = {}
for d, _, fs in os.walk(root):
    if '_research' in d: continue
    for f in fs:
        if f.endswith(('.md', '.txt', '.py')): continue
        p = os.path.join(d, f); rel = os.path.relpath(p, root).replace(os.sep, '/')
        ct = mimetypes.guess_type(f)[0] or 'application/octet-stream'
        if ct.startswith('text/') or ct in ('application/javascript',): ct += '; charset=utf-8'
        files[rel] = (ct, base64.b64encode(open(p, 'rb').read()).decode())
base = f'/demo/{name}'
js = 'const F=' + json.dumps(files) + ''';
const B=''' + json.dumps(base) + ''';
function dec(b){const s=atob(b);const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u}
export default{async fetch(req){const u=new URL(req.url);let p=u.pathname;
if(p===B)return Response.redirect(u.origin+B+'/',301);
p=p.slice(B.length+1);if(p===''||p.endsWith('/'))p+='index.html';
let f=F[p];if(!f&&F[p+'/index.html']){return Response.redirect(u.origin+u.pathname+'/',301)}
const h={'X-Robots-Tag':'noindex, nofollow','Cache-Control':'public, max-age=300'};
if(!f){return new Response('Not Found',{status:404,headers:h})}
h['Content-Type']=f[0];return new Response(dec(f[1]),{headers:h})}}''';
tmp = tempfile.mkdtemp()
open(os.path.join(tmp, 'worker.js'), 'w').write(js)
open(os.path.join(tmp, 'meta.json'), 'w').write(json.dumps({'main_module': 'worker.js', 'compatibility_date': '2025-01-01'}))
print('files:', len(files), 'size MB:', round(len(js)/1e6, 2))
H = ['-H', 'Authorization: Bearer proxy-injected']
api = 'https://api.cloudflare.com/client/v4'
r = subprocess.run(['curl', '-s', '-X', 'PUT', f'{api}/accounts/{A}/workers/scripts/{script}', *H,
    '-F', f'metadata=@{tmp}/meta.json;type=application/json',
    '-F', f'worker.js=@{tmp}/worker.js;type=application/javascript+module'], capture_output=True, text=True)
print('upload:', json.loads(r.stdout).get('success'), r.stdout[:300] if '"success":false' in r.stdout else '')
routes = json.loads(subprocess.run(['curl', '-s', f'{api}/zones/{Z}/workers/routes', *H], capture_output=True, text=True).stdout)['result']
have = {x['pattern'] for x in routes}
for host in ('www.turtle-ad.com', 'turtle-ad.com'):
    for pat in (f'{host}{base}', f'{host}{base}/*'):
        if pat in have: continue
        r = subprocess.run(['curl', '-s', '-X', 'POST', f'{api}/zones/{Z}/workers/routes', *H, '-H', 'Content-Type: application/json',
            '-d', json.dumps({'pattern': pat, 'script': script})], capture_output=True, text=True)
        print('route', pat, json.loads(r.stdout).get('success'))
print(f'https://www.turtle-ad.com{base}/')
