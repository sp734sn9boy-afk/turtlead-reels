const {chromium}=require('playwright');
(async()=>{const [,,html,png,pdf]=process.argv;const b=await chromium.launch();
const p=await b.newPage({viewport:{width:794,height:1123},deviceScaleFactor:2});
await p.goto('file://'+process.cwd()+'/'+html);await p.waitForSelector('body[data-ok]',{timeout:15000}).catch(()=>{});await p.waitForTimeout(300);
const h=await p.evaluate(()=>({fine:document.querySelector('.fine').getBoundingClientRect().bottom,ph:document.querySelector('.ph').scrollWidth,in:document.querySelector('.in').clientWidth}));console.log(JSON.stringify(h));
await p.screenshot({path:png,clip:{x:0,y:0,width:793.7,height:1122.5}});
await p.pdf({path:pdf,preferCSSPageSize:true,printBackground:true});await b.close();})();
