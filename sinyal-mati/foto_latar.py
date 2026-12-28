"""Foto latar A-G SINYAL MATI dari maps asli Godugu v5, 1920x1080, bersih tanpa teks.
+ lembar prop 2D (menara, rak buku, tikar, lampu, ikon sinyal, layar HP).
Jalankan dari root repo setelah pasang_sinyal.py."""
import http.server, pathlib, threading
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import numpy as np

root = pathlib.Path(__file__).parent.parent
out = root / 'sinyal-mati' / 'latar'
out.mkdir(parents=True, exist_ok=True)

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8124), lambda *a, **k: H(*a, directory=str(root), **k))
threading.Thread(target=srv.serve_forever, daemon=True).start()

VIEWS = ['contohJoglo', 'contohWarkop', 'bukuBalai', 'bukuBalaiMalam', 'bukuJalan', 'bukuPosRonda']
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    pg = br.new_page(viewport={'width': 1920, 'height': 1080})
    pg.goto('http://127.0.0.1:8124/maps-godugu/_sinyal.html')
    pg.wait_for_function('window.siapSinyal || window.galat', timeout=900000)
    galat = pg.evaluate('window.galat || null')
    assert not galat, galat
    for nama in VIEWS:
        pg.evaluate('n => window.sinyalView(n)', nama)
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(out / f'{nama}.png'), timeout=600000)
        # grade: kalem, sedikit terang, bayangan lembut, detail dihaluskan
        im = Image.open(out / f'{nama}.png').convert('RGB')
        a = np.asarray(im).astype(np.float32); abu = a.mean(axis=2, keepdims=True)
        a = np.clip((abu + (a - abu) * 1.08) * 1.06 + 6, 0, 255)
        im = ImageEnhance.Contrast(Image.fromarray(a.astype(np.uint8))).enhance(0.94)
        im = im.filter(ImageFilter.GaussianBlur(0.7))
        if nama == 'contohWarkop':
            from PIL import ImageFont
            d = ImageDraw.Draw(im)
            d.rectangle([90, 120, 1830, 500], fill=(90, 58, 46), outline=(217, 183, 124), width=8)
            try:
                fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 150)
                fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 72)
            except Exception:
                fb = fs = ImageFont.load_default()
            d.text((960, 230), 'WARKOP RUSDI', font=fb, fill=(243, 233, 210), anchor='mm')
            d.text((960, 400), 'kopi tubruk - gorengan - indomie', font=fs, fill=(243, 233, 210), anchor='mm')
        im.save(out / f'{nama}.png')
        print('jadi', nama, flush=True)
    br.close()

# ===== lembar prop 2D transparan =====
im = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 34)
except Exception: f = ImageFont.load_default()
def label(x, y, teks): d.text((x, y), teks, font=f, fill=(20, 30, 40, 255), anchor='mm')
# menara sinyal (lampu mati)
cx = 220
for dx in (-90, 90): d.line([cx + dx, 820, cx + dx * .25, 300], fill=(74, 80, 88, 255), width=12)
for i in range(6):
    y = 820 - i * 87; w = 90 - i * 11
    d.line([cx - w, y, cx + w, y - 87], fill=(91, 99, 110, 255), width=7)
    d.line([cx + w, y, cx - w, y - 87], fill=(91, 99, 110, 255), width=7)
d.rectangle([cx - 70, 270, cx + 70, 292], fill=(74, 80, 88, 255))
d.rectangle([cx - 42, 205, cx - 24, 270], fill=(57, 64, 72, 255))
d.rectangle([cx + 24, 205, cx + 42, 270], fill=(57, 64, 72, 255))
d.line([cx, 270, cx, 165], fill=(57, 64, 72, 255), width=9)
d.ellipse([cx - 17, 128, cx + 17, 162], fill=(138, 143, 150, 255), outline=(86, 93, 102, 255), width=5)
label(cx, 880, 'Menara sinyal')
# rak buku
x0, y0 = 480, 300
d.rectangle([x0, y0, x0 + 330, y0 + 520], fill=(122, 82, 48, 255))
warna = [(200, 70, 60), (60, 120, 200), (240, 180, 60), (80, 170, 90), (150, 90, 190), (230, 120, 50)]
for rak in range(3):
    yy = y0 + 30 + rak * 165
    d.rectangle([x0 + 18, yy, x0 + 312, yy + 128], fill=(90, 58, 32, 255))
    xx = x0 + 30
    for i in range(7):
        w = 30 + (i * 7 + rak * 3) % 14
        d.rectangle([xx, yy + 14, xx + w, yy + 128], fill=warna[(i + rak) % 6] + (255,))
        xx += w + 7
label(x0 + 165, 880, 'Rak buku')
# tikar
x0, y0 = 920, 520
d.polygon([(x0, y0 + 300), (x0 + 90, y0), (x0 + 430, y0), (x0 + 520, y0 + 300)], fill=(196, 164, 96, 255))
for i in range(9):
    d.line([x0 + 20 + i * 58, y0 + 300, x0 + 105 + i * 40, y0], fill=(160, 126, 66, 255), width=6)
for i in range(5):
    d.line([x0 + 12 + i * 4, y0 + 60 + i * 60, x0 + 508 - i * 4, y0 + 60 + i * 60], fill=(176, 140, 76, 255), width=6)
label(x0 + 260, 880, 'Tikar')
# lampu gantung menyala
cx = 1620
d.line([cx, 120, cx, 300], fill=(40, 40, 40, 255), width=8)
d.polygon([(cx - 95, 420), (cx + 95, 420), (cx + 45, 300), (cx - 45, 300)], fill=(52, 90, 70, 255))
d.ellipse([cx - 42, 400, cx + 42, 484], fill=(255, 226, 140, 255))
d.ellipse([cx - 95, 360, cx + 95, 540], outline=(255, 214, 110, 160), width=10)
label(cx, 600, 'Lampu')
# ikon sinyal disilang
cx, cy = 1560, 800
for i in range(4):
    h = 34 + i * 30
    d.rectangle([cx - 82 + i * 44, cy + 62 - h, cx - 54 + i * 44, cy + 62], fill=(120, 126, 134, 255))
d.line([cx - 105, cy + 95, cx + 105, cy - 95], fill=(220, 50, 47, 255), width=20)
label(cx, 960, 'Ikon sinyal')
# layar HP
x0, y0 = 1080, 120
d.rounded_rectangle([x0, y0, x0 + 190, y0 + 360], 26, fill=(20, 24, 29, 255))
d.rounded_rectangle([x0 + 14, y0 + 34, x0 + 176, y0 + 312], 10, fill=(168, 212, 240, 255))
for i in range(4):
    h = 16 + i * 13
    d.rectangle([x0 + 34 + i * 24, y0 + 92 - h, x0 + 50 + i * 24, y0 + 92], fill=(120, 126, 134, 255))
d.line([x0 + 26, y0 + 108, x0 + 128, y0 + 30], fill=(220, 50, 47, 255), width=11)
label(x0 + 95, y0 + 405, 'Layar HP')
im.save(out / 'prop-2d.png')
print('jadi prop-2d')
