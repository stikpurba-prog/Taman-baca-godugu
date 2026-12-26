const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{const b=await chromium.launch({args:['--use-gl=swiftshader']});const p=await b.newPage({viewport:{width:1280,height:720}});
p.on('pageerror',e=>console.log('PAGEERROR',e.message));
await p.goto('http://127.0.0.1:8765/maps-godugu/keliling.html?still');
await p.waitForFunction(()=>window.siap2d&&window.siap2d(),null,{timeout:180000});
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','16',__dirname+'/joko-keliling-kampung-v1.mp4'],{stdio:['pipe','inherit','inherit']});
for(let n=0;n<1080;n++){await p.evaluate(n=>window.gambar2d(n),n);ff.stdin.write(await p.screenshot({type:'png'}));}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('jadi')})();
