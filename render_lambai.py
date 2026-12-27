"""python render_lambai.py gambar  -> 3 gambar contoh | python render_lambai.py video -> video 15 detik"""
import functools, http.server, pathlib, subprocess, sys, threading
from playwright.sync_api import sync_playwright
mode = sys.argv[1] if len(sys.argv) > 1 else 'gambar'
akar = pathlib.Path(__file__).parent.resolve(); out = akar / 'hasil-lambai'; (out / 'frame').mkdir(parents=True, exist_ok=True)
H = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(akar))
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8123), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    br = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    pg = br.new_page(viewport={'width': 960, 'height': 540})
    pg.on('console', lambda m: print('browser:', m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: print('ERROR:', e))
    pg.goto('http://127.0.0.1:8123/maps-godugu/_lambai.html?still=1')
    pg.wait_for_function('window.siapLambai || window.galat', timeout=900000)
    if pg.evaluate('window.galat'): sys.exit(pg.evaluate('window.galat'))
    print('karakter di maps:', pg.evaluate('window.siapLambai'))
    dur = pg.evaluate('window.DURASI')
    def foto(t, nama):
        pg.evaluate('t => window.lambai(t)', t); pg.screenshot(path=str(out / nama), timeout=600000)
    if mode == 'gambar':
        for i, t in enumerate((0, dur / 2, dur)): foto(t, f'contoh-{i + 1}.png')
    elif mode == 'kamera':
        for nama in ('melengkung', 'dekat', 'rendah', 'tinggi', 'geser', 'dorong', 'tarik'):
            pg.evaluate('m => window.setKamera(m)', nama)
            foto(dur / 2, f'kamera-{nama}.png')
    elif mode == 'semua':
        pg.evaluate("window.setKamera('semua')")
        dur = pg.evaluate('window.DURASI_SEMUA')
        for i in range(int(dur * 24)):
            foto(i / 24, f'frame/{i:04d}.png')
            if i % 24 == 0: print('detik', i // 24, flush=True)
    else:
        for i in range(int(dur * 24)):
            foto(i / 24, f'frame/{i:04d}.png')
            if i % 24 == 0: print('detik', i // 24, flush=True)
    br.close()
srv.shutdown()
if mode in ('video', 'semua'):
    nama = 'lambai-semua-kamera.mp4' if mode == 'semua' else 'lambai-depan-rumah.mp4'
    subprocess.run(['ffmpeg', '-y', '-framerate', '24', '-i', str(out / 'frame/%04d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', str(out / nama)], check=True)
