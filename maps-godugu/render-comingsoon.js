const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader']});const p=await b.newPage({viewport:{width:1280,height:720}});
p.on('pageerror',e=>console.log('PAGEERROR',e.message));
await p.goto('http://127.0.0.1:8765/maps-godugu/comingsoon.html?still');
await p.waitForFunction(()=>window.siap2d&&window.siap2d(),null,{timeout:180000});
await p.evaluate(()=>window.gambar2d(180));
await p.screenshot({path:__dirname+'/cek-lambai-3baris.jpg',type:'jpeg',quality:92});
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','16',__dirname+'/coming-soon-godugu-v1.mp4'],{stdio:['pipe','inherit','inherit']});
for(let n=0;n<360;n++){await p.evaluate(n=>window.gambar2d(n),n);ff.stdin.write(await p.screenshot({type:'png'}));}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('jadi')})();
