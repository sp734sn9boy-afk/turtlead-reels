const {chromium}=require(require('child_process').execSync('npm root -g').toString().trim()+'/playwright');
(async()=>{const [src,out,w,mode]=process.argv.slice(2);
const b=await chromium.launch();const pg=await b.newPage({viewport:{width:+w,height:800},deviceScaleFactor:mode==='a4'?(1654/794):1});
await pg.goto('file://'+src,{waitUntil:'networkidle'});await pg.evaluate(()=>document.fonts.ready);await pg.waitForTimeout(800);
if(mode==='a4'){await pg.setViewportSize({width:794,height:1123});await pg.screenshot({path:out+'.png',clip:{x:0,y:0,width:793.7,height:1122.5}});
 await pg.pdf({path:out+'.pdf',width:'210mm',height:'297mm',printBackground:true,pageRanges:'1'});}
else await pg.screenshot({path:out,fullPage:true});await b.close();})();
