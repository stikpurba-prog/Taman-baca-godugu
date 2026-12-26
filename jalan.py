# Uji jalan dari code karakter: samping(c) digeser + naik-turun, render frame -> mp4
import math, os, subprocess
import bangun as B
from playwright.sync_api import sync_playwright
c=[x for x in B.KAR if x['id']=='14'][0]
svg=B.berkas(B.samping(c))
os.makedirs('frames-jalan',exist_ok=True)
with sync_playwright() as pw:
    br=pw.chromium.launch(); pg=br.new_page(viewport={'width':960,'height':540})
    for f in range(150):
        t=f/30; ph=t*7; x=60+t*150; bob=abs(math.sin(ph))*8
        html=f'''<body style="margin:0;background:#87ceeb">
        <div style="position:absolute;left:0;top:430px;width:960px;height:110px;background:#5aa046"></div>
        <div style="position:absolute;left:0;top:460px;width:960px;height:80px;background:#464646"></div>
        <div style="position:absolute;left:{x}px;top:{430-500-bob}px;width:300px;height:500px">{svg}</div>
        </body>'''
        pg.set_content(html); pg.screenshot(path=f'frames-jalan/{f:04d}.png')
    br.close()
subprocess.check_call(['ffmpeg','-y','-loglevel','error','-framerate','30','-i','frames-jalan/%04d.png','-c:v','libx264','-pix_fmt','yuv420p','uji-jalan.mp4'])
print('ok')
