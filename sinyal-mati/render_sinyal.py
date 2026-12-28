"""Render kandidat gambar adegan 1-2 SINYAL MATI dari maps asli Godugu v5, 1920x1080.
Jalankan dari root repo setelah pasang_sinyal.py: python sinyal-mati/render_sinyal.py"""
import http.server, pathlib, threading
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

root = pathlib.Path(__file__).parent.parent
out = root / 'sinyal-mati' / 'gambar'
out.mkdir(parents=True, exist_ok=True)

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8124), lambda *a, **k: H(*a, directory=str(root), **k))
threading.Thread(target=srv.serve_forever, daemon=True).start()

TEKS = {
    'a1': ['Di kampung Godugu, ayam bukan lagi yang pertama membangunkan orang.'],
    'a2': ['Bu Lastri yang pertama sadar.'],
}
def font(ukuran):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',):
        if pathlib.Path(p).exists(): return ImageFont.truetype(p, ukuran)
    return ImageFont.load_default()

def beri_teks(path, baris, inset=False):
    im = Image.open(path).convert('RGB'); d = ImageDraw.Draw(im, 'RGBA')
    d.rectangle([0, 948, 1920, 1080], fill=(16, 32, 46, 158))
    f = font(37)
    for i, b in enumerate(baris):
        d.text((960, 1006 + i * 46), b, font=f, fill='white', anchor='mm')
    if inset:  # close-up ikon sinyal disilang, kanan atas
        cx, cy, r = 1690, 215, 150
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(16, 32, 46, 215), outline='white', width=6)
        for i in range(4):  # batang sinyal abu
            h = 34 + i * 30
            d.rectangle([cx - 82 + i * 44, cy + 62 - h, cx - 54 + i * 44, cy + 62], fill=(138, 143, 150, 255))
        d.line([cx - 105, cy + 95, cx + 105, cy - 95], fill=(220, 50, 47, 255), width=20)
    im.save(path)

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = br.new_page(viewport={'width': 1920, 'height': 1080})
    pg.goto('http://127.0.0.1:8124/maps-godugu/_sinyal.html')
    pg.wait_for_function('window.siapSinyal || window.galat', timeout=900000)
    galat = pg.evaluate('window.galat || null')
    assert not galat, galat
    print('kandidat:', pg.evaluate('window.siapSinyal'))
    for nama in ('a1a', 'a1b', 'a1c', 'a1d', 'a2a', 'a2b'):
        pg.evaluate('n => window.sinyalView(n)', nama)
        pg.wait_for_timeout(400)
        p = out / f'kandidat-{nama}.png'
        pg.screenshot(path=str(p), timeout=600000)
        beri_teks(p, TEKS[nama[:2]], inset=nama.startswith('a2'))
        print('jadi', p.name)
    br.close()
print('selesai')
