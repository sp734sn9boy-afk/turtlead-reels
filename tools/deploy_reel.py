#!/usr/bin/env python3
"""AI動画制作ページ /reel/ とトップの「AI動画制作」部分を、別Worker「turtle-ad-reel」で公開する（2026-12-16 オーナー承認）。
- /reel/・/reel/index.html・tokushoho.html・order/・ogp-reel-2026.png・media/ のサムネ → このWorkerに埋め込み
- media/*.mp4 → KV「turtle-ad-reel」から配信（Range対応）
- それ以外の /reel/ 配下（logo.svg・line-qr.png・privacy.html・旧サンプル動画など）→ 元の turtle-ad-site に渡す（サービスバインディング）
- トップ（/ と /index.html）→ turtle-ad-site の表示に、#reel の部分だけ差し替え（HTMLRewriter）。パソコン側でトップを更新しても他の部分はそのまま反映される
元に戻すとき：このWorkerのルート（www.turtle-ad.com/reel・/reel/*・/・/index.html）を消す。"""
import base64, json, mimetypes, os, subprocess, tempfile
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '資料', 'reel_renewal', 'preview')
A = 'f454f40c78bac034334c7e50a82f6302'; Z = 'fe88d28485d01025fc168501ac8ca04b'; script = 'turtle-ad-reel'
H = ['-H', 'Authorization: Bearer proxy-injected']; api = 'https://api.cloudflare.com/client/v4'
def cf(*args):
    r = subprocess.run(['curl', '-s', *args, *H], capture_output=True, text=True); return json.loads(r.stdout)

# 1) KV に動画
ns = {n['title']: n['id'] for n in cf(f'{api}/accounts/{A}/storage/kv/namespaces?per_page=100')['result']}
if 'turtle-ad-reel' not in ns:
    ns['turtle-ad-reel'] = cf('-X', 'POST', f'{api}/accounts/{A}/storage/kv/namespaces', '-H', 'Content-Type: application/json', '-d', json.dumps({'title': 'turtle-ad-reel'}))['result']['id']
KV = ns['turtle-ad-reel']
for f in ('seiko-anime.mp4', 'seiko-live.mp4'):
    r = cf('-X', 'PUT', f'{api}/accounts/{A}/storage/kv/namespaces/{KV}/values/media%2F{f}', '-H', 'Content-Type: application/octet-stream', '--data-binary', '@' + os.path.join(base, 'reel', 'media', f))
    print('kv', f, r.get('success'), r.get('errors'))

# 2) 埋め込むファイル
emb = {}
for rel in ('index.html', 'tokushoho.html', 'order/index.html', 'ogp-reel-2026.png', 'media/seiko-anime-poster.jpg', 'media/seiko-anime-poster.webp', 'media/seiko-live-poster.jpg', 'media/seiko-live-poster.webp'):
    ct = mimetypes.guess_type(rel)[0] or ('image/webp' if rel.endswith('.webp') else 'application/octet-stream')
    if ct.startswith('text/'): ct += '; charset=utf-8'
    emb[rel] = (ct, base64.b64encode(open(os.path.join(base, 'reel', rel), 'rb').read()).decode())
top = open(os.path.join(base, 'index.html'), encoding='utf-8').read()
a = top.index('<!-- ② AI動画制作（リール・ショート動画） -->'); b = top.index('<!-- ② ホームページ制作 -->')
art = top[top.index('<article', a):b].rstrip()
DESC = '鹿児島市の広告代理店、合同会社turtle ad（タートルアド）。ホームページ制作（55,000円〜＋月額5,500円・税込）、AI動画制作（アニメーション・実写AIのリール動画）、AI活用サポート、SEO・MEO・AIO対策、チラシなどの印刷物、地域情報誌マイタウンガイド・求人媒体マイタウンジョブの広告で、鹿児島の会社の「伝える」をお手伝いします。'

js = 'const F=' + json.dumps(emb) + ';\nconst ART=' + json.dumps(art) + ';\nconst DESC=' + json.dumps(DESC) + ''';
function dec(b){const s=atob(b);const u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return u}
async function video(req,env,key){
  const buf=await env.KV.get(key,{type:'arrayBuffer',cacheTtl:86400});
  if(!buf)return new Response('Not Found',{status:404});
  const size=buf.byteLength;const h={'Content-Type':'video/mp4','Accept-Ranges':'bytes','Cache-Control':'public, max-age=604800'};
  const r=req.headers.get('Range');const m=r&&/bytes=(\\d*)-(\\d*)/.exec(r);
  if(m){let s=m[1]===''?size-parseInt(m[2]):parseInt(m[1]);let e=m[1]!==''&&m[2]!==''?parseInt(m[2]):size-1;
    if(isNaN(s)||s<0)s=0;if(e>=size)e=size-1;if(s>e||s>=size)return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+size}});
    return new Response(req.method==='HEAD'?null:buf.slice(s,e+1),{status:206,headers:{...h,'Content-Range':`bytes ${s}-${e}/${size}`,'Content-Length':String(e-s+1)}})}
  return new Response(req.method==='HEAD'?null:buf,{headers:{...h,'Content-Length':String(size)}})}
export default{async fetch(req,env){const u=new URL(req.url);const p=u.pathname;
 if(req.method!=='GET'&&req.method!=='HEAD')return env.SITE.fetch(req);
 if(p==='/'||p==='/index.html'){
   const res=await env.SITE.fetch(req);
   if(!(res.headers.get('content-type')||'').includes('text/html'))return res;
   return new HTMLRewriter()
    .on('article#reel',{element(e){e.replace(ART,{html:true})}})
    .on('meta[name="description"]',{element(e){e.setAttribute('content',DESC)}})
    .on('meta[property="og:description"]',{element(e){e.setAttribute('content',DESC)}})
    .on('#company li',{text(t){if(t.text.includes('AI動画作成（リール動画）'))t.replace(t.text.replace('AI動画作成（リール動画）','AI動画制作（リール・ショート動画）'))}})
    .transform(res)}
 if(p==='/reel')return Response.redirect(u.origin+'/reel/'+u.search,301);
 if(p==='/reel/order')return Response.redirect(u.origin+'/reel/order/'+u.search,301);
 let k=p.slice('/reel/'.length);if(k===''||k==='order/')k+='index.html';if(k==='tokushoho'||k==='index'||k==='order/index')k+='.html';
 if(k==='media/seiko-anime.mp4'||k==='media/seiko-live.mp4')return video(req,env,k);
 const f=F[k];if(!f)return env.SITE.fetch(req);
 return new Response(req.method==='HEAD'?null:dec(f[1]),{headers:{'Content-Type':f[0],'Cache-Control':k.endsWith('.html')?'public, max-age=300':'public, max-age=86400'}})}}'''
tmp = tempfile.mkdtemp()
open(os.path.join(tmp, 'worker.js'), 'w').write(js)
meta = {'main_module': 'worker.js', 'compatibility_date': '2026-12-01',
        'bindings': [{'type': 'kv_namespace', 'name': 'KV', 'namespace_id': KV}, {'type': 'service', 'name': 'SITE', 'service': 'turtle-ad-site'}]}
open(os.path.join(tmp, 'meta.json'), 'w').write(json.dumps(meta))
print('script size', os.path.getsize(os.path.join(tmp, 'worker.js')))
r = cf('-X', 'PUT', f'{api}/accounts/{A}/workers/scripts/{script}', '-F', f'metadata=@{tmp}/meta.json;type=application/json',
       '-F', f'worker.js=@{tmp}/worker.js;filename=worker.js;type=application/javascript+module')
print('upload:', r.get('success'), r.get('errors'))
if not r.get('success'): raise SystemExit(1)
have = {x['pattern'] for x in cf(f'{api}/zones/{Z}/workers/routes')['result']}
import sys
for pat in sys.argv[1:] or ():
    if pat in have: continue
    r = cf('-X', 'POST', f'{api}/zones/{Z}/workers/routes', '-H', 'Content-Type: application/json', '-d', json.dumps({'pattern': pat, 'script': script}))
    print('route', pat, r.get('success'), r.get('errors'))
