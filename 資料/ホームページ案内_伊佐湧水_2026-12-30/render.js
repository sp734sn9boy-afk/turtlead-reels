const {chromium}=require('playwright');const D=__dirname;(async()=>{const b=await chromium.launch();
await Promise.all(['正徳林業','嘉和山業','杉優鹿児島','リビング亀沢','髙山自動車板金塗装'].map(async n=>{
const p=await b.newPage({viewport:{width:794,height:1123},deviceScaleFactor:2});
await p.goto('file://'+D+'/'+encodeURIComponent(n)+'/index.html',{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
console.log(n,await p.evaluate(()=>JSON.stringify({notes:document.querySelector('.notes').getBoundingClientRect().bottom,lead:document.querySelector('.lead').getBoundingClientRect().bottom,go:document.querySelector('.go').getBoundingClientRect().top,font:document.fonts.check('16px "Shippori Mincho"')})));
const f=D+'/'+n+'/ホームページ案内_'+n+'_いかがでしたか版';
await p.screenshot({path:f+'.png',clip:{x:0,y:0,width:793,height:1122}});await p.pdf({path:f+'.pdf',preferCSSPageSize:true,printBackground:true});}));await b.close()})()
