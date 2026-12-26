const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader']});const p=await b.newPage({viewport:{width:960,height:540}});
await p.goto('http://127.0.0.1:8765/uji-peta3d/index.html');await p.waitForFunction(()=>window.siap);await p.waitForTimeout(1500);
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','20',__dirname+'/uji-jalan-peta3d-v2.mp4'],{stdio:['pipe','inherit','inherit']});
for(let n=0;n<144;n++){await p.evaluate(n=>window.gambar(n),n);ff.stdin.write(await p.screenshot({type:'jpeg',quality:88}));}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('jadi')})();
