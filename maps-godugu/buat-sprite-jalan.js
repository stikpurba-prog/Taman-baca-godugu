const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const d=JSON.parse(fs.readFileSync(__dirname+'/sprite-jalan-sendiri.json'));const b=await chromium.launch();const p=await b.newPage({viewport:{width:1600,height:720}});
for(const [id,suduts] of Object.entries(d.karakter))for(const [sudut,k] of Object.entries(suduts)){
fs.mkdirSync(`${__dirname}/sprite-jalan/${id}/${sudut}`,{recursive:true});await p.setContent(k.html);
for(let n=0;n<k.poses.length;n++){await p.evaluate(([js,v])=>eval(js)([v]),[d.js,k.poses[n]]);
await p.screenshot({path:`${__dirname}/sprite-jalan/${id}/${sudut}/${n}.png`,omitBackground:true,clip:{x:650,y:20,width:300,height:670}});}}
await b.close();console.log('sprite jalan sendiri ok')})();
