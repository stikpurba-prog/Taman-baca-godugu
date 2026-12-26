const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const d=JSON.parse(fs.readFileSync(__dirname+'/sprite.json'));const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:720}});
await p.setContent(d.html);
for(let n=0;n<d.poses.length;n++){await p.evaluate(([js,v])=>eval(js)([v]),[d.js,d.poses[n]]);
await p.screenshot({path:`${__dirname}/sprite/${String(n).padStart(2,'0')}.png`,omitBackground:true,clip:{x:650,y:20,width:300,height:670}});}
await b.close();console.log('sprite ok')})();
