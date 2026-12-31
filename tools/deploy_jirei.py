#!/usr/bin/env python3
"""/jirei/（施工事例の文章づくり・例文・アニメ動画の申し込み）を別Worker「turtle-ad-jirei」で公開する。
既存のWorker・ページは変えない。sitemap.xml は本体のものを読んで3行足して返す。
使い方: python3 tools/deploy_jirei.py [ルート…]（ルートは最初の1回だけ）
回数を見る: python3 tools/deploy_jirei.py --count
やめるとき: www.turtle-ad.com の /jirei・/jirei/*・/sitemap.xml のルート（turtle-ad-jirei）を消す。
/hp/* と /seo/* のルートは、本体のページにリンク1本（/hp/ は同業お断りの2文も）を足して返すだけ。消せば本体のままに戻る。"""
import base64,collections,json,mimetypes,os,subprocess,sys,tempfile
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','lp','jirei')
A='f454f40c78bac034334c7e50a82f6302';Z='fe88d28485d01025fc168501ac8ca04b';W='turtle-ad-jirei'
api='https://api.cloudflare.com/client/v4';KEY='a7c19e5d42f84b0c9d3e6f1b8072c4aa'  # IndexNowの公開鍵（秘密ではない）
def build():
    F={}
    for f in ('index.html','reibun/index.html','gaiheki/index.html','kitchen/index.html','kyoka/index.html','douga/index.html','media/poster.jpg','media/ogp.jpg'):
        t=mimetypes.guess_type(f)[0]
        F[f]=(t+('; charset=utf-8' if t.startswith('text') else ''),base64.b64encode(open(os.path.join(B,f),'rb').read()).decode())
    src=open(os.path.join(B,'worker.src.js'),encoding='utf-8').read()
    t=tempfile.mkdtemp();open(t+'/worker.js','w').write('const F='+json.dumps(F)+';const KEY='+json.dumps(KEY)+';\n'+src);return t
if '--dry' in sys.argv: print(build()+'/worker.js');raise SystemExit
def cf(*a):return json.loads(subprocess.run(['curl','-s',*a,'-H','Authorization: Bearer proxy-injected'],capture_output=True,text=True).stdout)
kv=f'{api}/accounts/{A}/storage/kv/namespaces'
ns={n['title']:n['id'] for n in cf(kv+'?per_page=100')['result']}
if W not in ns: ns[W]=cf('-X','POST',kv,'-H','Content-Type: application/json','-d',json.dumps({'title':W}))['result']['id']
if '--count' in sys.argv:
    c=collections.Counter();cur=''
    while True:
        r=cf(f'{kv}/{ns[W]}/keys?prefix=c/&limit=1000'+(f'&cursor={cur}' if cur else ''))
        for k in r['result']: c[tuple(k['name'].split('/')[1:3])]+=1
        cur=(r.get('result_info') or {}).get('cursor')
        if not cur: break
    for k,v in sorted(c.items()): print(*k,v)
    raise SystemExit
print('video',cf('-X','PUT',f'{kv}/{ns[W]}/values/mihon-kitchen.mp4','-H','Content-Type: application/octet-stream','--data-binary','@'+os.path.join(B,'media/mihon-kitchen.mp4'))['success'])
t=build()
open(t+'/meta.json','w').write(json.dumps({'main_module':'worker.js','compatibility_date':'2026-12-01','bindings':[{'type':'kv_namespace','name':'KV','namespace_id':ns[W]},{'type':'service','name':'SITE','service':'turtle-ad-site'}]}))
r=cf('-X','PUT',f'{api}/accounts/{A}/workers/scripts/{W}','-F',f'metadata=@{t}/meta.json;type=application/json','-F',f'worker.js=@{t}/worker.js;filename=worker.js;type=application/javascript+module')
print('upload',r.get('success'),r.get('errors'))
if not r.get('success'): raise SystemExit(1)
have={x['pattern']:x.get('script') for x in cf(f'{api}/zones/{Z}/workers/routes')['result']}
for q in [a for a in sys.argv[1:] if not a.startswith('--')]:
    if q in have: print('既にある',q,have[q]);continue
    r=cf('-X','POST',f'{api}/zones/{Z}/workers/routes','-H','Content-Type: application/json','-d',json.dumps({'pattern':q,'script':W}));print('route',q,r.get('success'),r.get('errors'))
