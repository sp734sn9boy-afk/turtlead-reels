import base64,json
L='../live/'
R=[('民間車検工場・一日車検、','民間車検工場の安心車検、'),
   ('<span class="ib">民間車検工場・</span><span class="ib">一日車検</span>','<span class="ib">民間車検工場・</span><span class="ib">安心車検</span>'),
   ('民間車検工場・一日車検','民間車検工場・安心車検'),
   ('<span class="ib">お忙しい方に、<span class="nb">一日車検</span>もあります。</span>','<span class="ib"><span class="nb">代車</span>は無料です。</span>'),
   ('<span class="ib">民間車検工場です。</span><span class="ib"><span class="nb">一日車検</span>もあります。</span></p><p class="rv">','<span class="ib">民間車検工場の</span><span class="ib"><span class="nb">安心車検</span>です。</span></p><p class="rv">'),
   ('<span class="ib">民間車検工場です。</span><span class="ib"><span class="nb">一日車検</span>もあります。</span>','<span class="ib">民間車検工場の</span><span class="ib"><span class="nb">安心車検</span>です。</span><span class="ib"><span class="nb">代車</span>は無料です。</span>'),
   ('alt="重留展示場に新しい青と白の看板をつけたイメージ"','alt="重留展示場の外観（白い建物に青い看板）"')]
pages={}
for n,path in [('index','/demo/isamu/'),('service','/demo/isamu/service'),('company','/demo/isamu/company'),('faq','/demo/isamu/faq'),('shop','/demo/isamu/shop')]:
    s=open(L+n+'.html',encoding='utf-8').read()
    for a,b in R: s=s.replace(a,b)
    assert '一日' not in s, n
    pages[path]=s; open(n+'.html','w',encoding='utf-8').write(s)
files={p:('text/html; charset=utf-8',s.encode()) for p,s in pages.items()}
for n in ['r-tenjijo-new','r-tenji-cars','r-tenji-front']:
    files['/demo/isamu/img/web/'+n+'.jpg']=('image/jpeg',open('../out/'+n+'.jpg','rb').read())
js='const F={'+','.join(f'{json.dumps(k)}:[{json.dumps(t)},"{base64.b64encode(v).decode()}"]' for k,(t,v) in files.items())+'};\n'
js+='''const cache={};
export default {async fetch(req){const u=new URL(req.url);let p=u.pathname;
if(p==='/demo/isamu/index.html'||p==='/demo/isamu/index')return Response.redirect(u.origin+'/demo/isamu/'+u.search,307);
for(const n of ['service','company','faq','shop']){const b='/demo/isamu/'+n;if(p.startsWith(b)&&p!==b)return Response.redirect(u.origin+b+u.search,307);}
const f=F[p];if(!f)return new Response('Not found',{status:404});
if(!cache[p]){const s=atob(f[1]);const b=new Uint8Array(s.length);for(let i=0;i<s.length;i++)b[i]=s.charCodeAt(i);cache[p]=b;}
const h={'content-type':f[0],'cache-control':'public, max-age=0, must-revalidate'};
if(f[0].startsWith('text/html'))h['x-robots-tag']='noindex, nofollow';
return new Response(cache[p],{headers:h});}};
'''
open('index.js','w').write(js)
pats=['/demo/isamu/','/demo/isamu/index*']+[f'/demo/isamu/{n}*' for n in ['service','company','faq','shop']]+[f'/demo/isamu/img/web/{n}.jpg*' for n in ['r-tenjijo-new','r-tenji-cars','r-tenji-front']]
rt=',\n'.join(f'  {{ pattern = "{h}{p}", zone_id = "fe88d28485d01025fc168501ac8ca04b" }}' for h in ['www.turtle-ad.com','turtle-ad.com'] for p in pats)
open('wrangler.toml','w').write(f'name = "turtle-ad-demo-isamu-photos"\nmain = "index.js"\ncompatibility_date = "2024-11-01"\naccount_id = "f454f40c78bac034334c7e50a82f6302"\nworkers_dev = false\nroutes = [\n{rt}\n]\n')
print(len(js))
