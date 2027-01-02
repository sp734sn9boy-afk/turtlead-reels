function dec(b){return Uint8Array.from(atob(b),c=>c.charCodeAt(0))}
async function video(req,env){
 const buf=await env.KV.get('mihon-kitchen.mp4',{type:'arrayBuffer',cacheTtl:86400});if(!buf)return new Response('Not Found',{status:404});
 const n=buf.byteLength,head=req.method==='HEAD',h={'Content-Type':'video/mp4','Accept-Ranges':'bytes','Cache-Control':'public, max-age=86400'};
 const m=/^bytes=(\d*)-(\d*)$/.exec(req.headers.get('Range')||'');
 if(m&&(m[1]||m[2])){
  const s=m[1]===''?Math.max(0,n-Number(m[2])):Number(m[1]),e=m[1]!==''&&m[2]!==''?Math.min(Number(m[2]),n-1):n-1;
  if(s>e||s>=n)return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+n}});
  return new Response(head?null:buf.slice(s,e+1),{status:206,headers:{...h,'Content-Range':`bytes ${s}-${e}/${n}`,'Content-Length':String(e-s+1)}})}
 return new Response(head?null:buf,{headers:{...h,'Content-Length':String(n)}})}
async function sitemap(req,env){
 const r=await env.SITE.fetch(req);if(req.method!=='GET'||r.status!==200)return r;
 const c=r.clone();
 try{const x=await r.text();if(!x.includes('</urlset>')||x.includes('/jirei/'))return c;
  const add=[['','2027-01-02'],['reibun/','2027-01-02'],['gaiheki/','2027-01-02'],['kitchen/','2027-01-02'],['kyoka/','2027-01-02'],['douga/','2027-01-02']].map(([k,D])=>`  <url><loc>https://www.turtle-ad.com/jirei/${k}</loc><lastmod>${D}</lastmod></url>\n`).join('');
  const h=new Headers(c.headers);['content-length','etag','content-encoding'].forEach(k=>h.delete(k));
  return new Response(x.replace('</urlset>',add+'</urlset>'),{headers:h})}catch(e){return c}}
// 2026-12-30 オーナー指示：/hp/ と /seo/ に無料ツールへのリンクを1本ずつ。/hp/ の「同業の方はご遠慮ください」（12/15 オーナー承認）もここで入れる。
// 本体（turtle-ad-site）を公開し直しても消えない。本体のページに同じ物が入ったら二重に出さない。
const HP_CSS='<style>.only-biz{display:inline-block;margin:10px 0 2px;padding:6px 12px;border-radius:8px;background:#fff3c4;color:#5a3a00;font-weight:700;font-size:14px;line-height:1.5}.only-biz-c{margin:10px 0 0;font-size:14px;font-weight:700;color:#ffd75a}</style>';
async function site(req,env,p){
 const r=await env.SITE.fetch(req);
 if(req.method!=='GET'||r.status!==200||!(r.headers.get('content-type')||'').includes('text/html'))return r;
 const c=r.clone();
 try{const x=await r.text(),note=!x.includes('同業'),link=!x.includes('/jirei/');let w=new HTMLRewriter(),once=false;const H={html:true};
  if(p==='/hp/'||p==='/hp/index.html'){
   if(note)w=w.on('head',{element(e){e.append(HP_CSS,H)}})
    .on('p.hero-badge',{element(e){e.after('<p class="only-biz">お店・会社の方への無料特典です（同業の制作会社さまはご遠慮ください）</p>',H)}})
    .on('#contact h2',{element(e){if(!once){once=true;e.after('<p class="only-biz-c">※同業（ホームページ制作会社さま）からの見本のご依頼は、お受けしておりません。</p>',H)}}});
   if(link)w=w.on('#works > .wrap',{element(e){e.append('<p style="margin-top:18px;font-size:14px;line-height:1.8">工務店・リフォーム会社の方へ：<a href="/jirei/" style="text-decoration:underline;display:inline-block;padding:6px 0">施工事例の文章を無料で作れるページ</a>もあります。</p>',H)}});
  }else if(link)w=w.on('#can .links',{element(e){e.append('<a class="lk" href="/jirei/">施工事例の文章を無料で作る<i aria-hidden="true">→</i></a>',H)}});
  const h=new Headers(c.headers);['content-length','etag','content-encoding'].forEach(k=>h.delete(k));
  return w.transform(new Response(x,{headers:h}))}catch(e){return c}}
export default{async fetch(req,env){
 const u=new URL(req.url),p=u.pathname;
 if(p.startsWith('/hp/')||p.startsWith('/seo/'))return ['/hp/','/hp/index.html','/seo/','/seo/index.html'].includes(p)?site(req,env,p):env.SITE.fetch(req);
 if(p==='/sitemap.xml')return sitemap(req,env);
 if(p==='/jirei/count'){ // 使われた回数だけ。入力した文字・IPは保存しない
  if(req.method!=='POST'||req.headers.get('Origin')!==u.origin)return new Response(null,{status:404});
  const e=u.searchParams.get('e');if(!['view_tool','view_reibun','view_gaiheki','view_kitchen','view_kyoka','copy_kyoka','view_douga','read_tool','read_reibun','read_gaiheki','read_kitchen','read_kyoka','read_douga','play','order','made','copy','test'].includes(e))return new Response(null,{status:400});
  const d=new Date(Date.now()+324e5).toISOString().slice(0,10);
  try{await env.KV.put(`c/${d}/${e}/${crypto.randomUUID()}`,'1',{expirationTtl:34560000})}catch(x){}
  return new Response(null,{status:204})}
 if(req.method!=='GET'&&req.method!=='HEAD')return new Response('Method Not Allowed',{status:405});
 if(p==='/jirei/'+KEY+'.txt')return new Response(KEY,{headers:{'Content-Type':'text/plain'}});
 if(p==='/jirei/media/mihon-kitchen.mp4')return video(req,env);
 for(const k of ['','/reibun','/gaiheki','/kitchen','/kyoka','/douga'])if(p==='/jirei'+k||p==='/jirei'+k+'/index.html')return Response.redirect(u.origin+'/jirei'+k+'/'+u.search,301);
 let k=p.slice(7);if(k===''||k==='reibun/'||k==='gaiheki/'||k==='kitchen/'||k==='kyoka/'||k==='douga/')k+='index.html';
 const f=Object.hasOwn(F,k)&&F[k];
 if(!f)return new Response('<!DOCTYPE html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>ページが見つかりません</title><p>ページが見つかりません。<a href="/jirei/">施工事例の文章づくりへ</a></p>',{status:404,headers:{'Content-Type':'text/html; charset=utf-8'}});
 return new Response(req.method==='HEAD'?null:dec(f[1]),{headers:{'Content-Type':f[0],'Cache-Control':k.endsWith('.html')?'public, max-age=300':'public, max-age=86400','X-Content-Type-Options':'nosniff'}})}}
