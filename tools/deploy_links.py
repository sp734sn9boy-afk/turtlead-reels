#!/usr/bin/env python3
"""リンク集 /links/ を、別Worker「turtle-ad-links」として公開する（2026-12-15）。
中身は 資料/links/公開用/links/ 。このWorkerのルートを消せば、元の turtle-ad-site の動き（/hp/ へ転送）に戻る。"""
import base64, json, mimetypes, os, subprocess, tempfile
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '資料', 'links', '公開用', 'links')
A = 'f454f40c78bac034334c7e50a82f6302'; Z = 'fe88d28485d01025fc168501ac8ca04b'; script = 'turtle-ad-links'
files = {}
for f in os.listdir(root):
    ct = mimetypes.guess_type(f)[0] or 'application/octet-stream'
    if ct.startswith('text/'): ct += '; charset=utf-8'
    files[f] = (ct, base64.b64encode(open(os.path.join(root, f), 'rb').read()).decode())
js = 'const F=' + json.dumps(files) + ''';
function dec(b){const s=atob(b);const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u}
export default{async fetch(req){const u=new URL(req.url);
if(u.pathname==='/links')return Response.redirect(u.origin+'/links/'+u.search,301);
let p=u.pathname.slice('/links/'.length)||'index.html';const f=F[p];
if(!f)return new Response('Not Found',{status:404});
return new Response(dec(f[1]),{headers:{'Content-Type':f[0],'Cache-Control':p.endsWith('.html')?'public, max-age=300':'public, max-age=86400'}})}}'''
tmp = tempfile.mkdtemp()
open(os.path.join(tmp, 'worker.js'), 'w').write(js)
open(os.path.join(tmp, 'meta.json'), 'w').write(json.dumps({'main_module': 'worker.js', 'compatibility_date': '2026-12-01'}))
H = ['-H', 'Authorization: Bearer proxy-injected']; api = 'https://api.cloudflare.com/client/v4'
r = subprocess.run(['curl', '-s', '-X', 'PUT', f'{api}/accounts/{A}/workers/scripts/{script}', *H,
    '-F', f'metadata=@{tmp}/meta.json;type=application/json',
    '-F', f'worker.js=@{tmp}/worker.js;filename=worker.js;type=application/javascript+module'], capture_output=True, text=True)
print('upload:', json.loads(r.stdout).get('success'), json.loads(r.stdout).get('errors'))
have = {x['pattern'] for x in json.loads(subprocess.run(['curl', '-s', f'{api}/zones/{Z}/workers/routes', *H], capture_output=True, text=True).stdout)['result']}
for pat in ('www.turtle-ad.com/links', 'www.turtle-ad.com/links/*'):
    if pat in have: continue
    r = subprocess.run(['curl', '-s', '-X', 'POST', f'{api}/zones/{Z}/workers/routes', *H, '-H', 'Content-Type: application/json',
        '-d', json.dumps({'pattern': pat, 'script': script})], capture_output=True, text=True)
    print('route', pat, json.loads(r.stdout).get('success'))
