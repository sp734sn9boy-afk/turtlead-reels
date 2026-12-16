import { chromium } from '/opt/node22/lib/node_modules/playwright/index.mjs';
const [,,src,out]=process.argv;
const b=await chromium.launch();
const p=await b.newPage({viewport:{width:794,height:1123},deviceScaleFactor:1654/793.7});
await p.goto('file://'+src,{waitUntil:'networkidle'}); await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(800);
await p.screenshot({path:out+'.png'});
await p.pdf({path:out+'.pdf',width:'210mm',height:'297mm',printBackground:true,preferCSSPageSize:true});
await b.close();
