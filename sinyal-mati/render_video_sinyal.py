"""Render video adegan 1-2 SINYAL MATI dari maps asli, 1280x720 24fps + narator.
Durasi mengikuti narator + jeda visual antaradegan (31,10 detik).
Jalankan dari root repo setelah pasang_sinyal.py."""
import http.server, pathlib, subprocess, threading
from playwright.sync_api import sync_playwright

root = pathlib.Path(__file__).parent.parent
out = root / 'sinyal-mati' / 'video'
frames = out / 'frame'
frames.mkdir(parents=True, exist_ok=True)
FPS = 24

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8124), lambda *a, **k: H(*a, directory=str(root), **k))
threading.Thread(target=srv.serve_forever, daemon=True).start()

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = br.new_page(viewport={'width': 1280, 'height': 720})
    pg.goto('http://127.0.0.1:8124/maps-godugu/_sinyal.html')
    pg.wait_for_function('window.siapSinyal || window.galat', timeout=900000)
    galat = pg.evaluate('window.galat || null')
    assert not galat, galat
    dur = pg.evaluate('window.DUR_ANIM')
    total = int(dur * FPS)
    print('durasi', dur, 'frame', total, flush=True)
    for i in range(total):
        pg.evaluate('t => window.sinyalAnim(t)', i / FPS)
        pg.screenshot(path=str(frames / f'f{i:04d}.jpg'), type='jpeg', quality=92, timeout=600000)
        if i % 96 == 0: print('frame', i, '/', total, flush=True)
    br.close()

vo = root / 'sinyal-mati' / 'vo'
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', str(frames / 'f%04d.jpg'),
                '-i', str(vo / 'narator-adegan-1.mp3'), '-i', str(vo / 'narator-adegan-2.mp3'),
                '-filter_complex',
                '[1:a]adelay=2000|2000[a1];[2:a]adelay=17394|17394[a2];[a1][a2]amix=inputs=2:duration=longest:normalize=0[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', str(FPS),
                '-c:a', 'aac', '-b:a', '160k', '-shortest', str(out / 'sinyal-mati-adegan1-2-v1.mp4')], check=True)
print('jadi', out / 'sinyal-mati-adegan1-2-v1.mp4')
