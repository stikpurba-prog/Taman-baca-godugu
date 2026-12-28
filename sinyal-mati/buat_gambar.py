"""Gambar contoh adegan 1 dan 2 SINYAL MATI, 1920x1080.
Karakter asli dari bangun.py (27_ibu Bu Lastri), latar 2D berlapis digambar kode.
Jalankan dari root repo: python sinyal-mati/buat_gambar.py
Hasil: sinyal-mati/gambar/adegan-1.png dan adegan-2.png
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import bangun as B
from playwright.sync_api import sync_playwright

W, H = 1920, 1080
OUT = pathlib.Path(__file__).parent / 'gambar'
OUT.mkdir(exist_ok=True)

DEFS = '''<defs>
<linearGradient id="langit1" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#7fb6e8"/><stop offset=".55" stop-color="#f6c98b"/><stop offset="1" stop-color="#ffe3ae"/>
</linearGradient>
<linearGradient id="langit2" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#a8d4f0"/><stop offset="1" stop-color="#ffe9c4"/>
</linearGradient>
<radialGradient id="matahari"><stop offset="0" stop-color="#fff6d8"/><stop offset=".55" stop-color="#ffd873"/><stop offset="1" stop-color="#ffb84d" stop-opacity="0"/></radialGradient>
<filter id="buram"><feGaussianBlur stdDeviation="3"/></filter>
<filter id="buram2"><feGaussianBlur stdDeviation="1.6"/></filter>
</defs>'''

def teks(baris):
    """Teks bawah tengah, maksimal 2 baris, pita gelap tembus pandang."""
    isi = ''.join(
        f'<text x="960" y="{1006 + i * 46}" text-anchor="middle" font-family="DejaVu Sans, sans-serif" '
        f'font-size="37" font-weight="600" fill="#ffffff">{b}</text>' for i, b in enumerate(baris))
    return f'<rect x="0" y="948" width="1920" height="132" fill="#10202e" opacity=".62"/>' + isi

def rumah(x, y, s, dinding, atap):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<rect x="-90" y="-95" width="180" height="95" fill="{dinding}"/>'
            f'<path d="M-112 -92 L0 -158 L112 -92 L88 -92 L0 -136 L-88 -92Z" fill="{atap}"/>'
            f'<rect x="-18" y="-62" width="36" height="62" fill="#5a3d28"/>'
            f'<rect x="-68" y="-66" width="34" height="34" fill="#ffe9a8" stroke="#5a3d28" stroke-width="4"/>'
            f'<rect x="36" y="-66" width="34" height="34" fill="#ffe9a8" stroke="#5a3d28" stroke-width="4"/></g>')

def pohon(x, y, s, warna='#3e7d3a'):
    daun = ''.join(f'<circle cx="{dx}" cy="{dy}" r="{r}" fill="{warna}"/>'
                   for dx, dy, r in ((0, -120, 58), (-48, -88, 42), (48, -88, 42), (-24, -142, 40), (28, -140, 38)))
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M-9 0 L-5 -92 L5 -92 L10 0Z" fill="#5a3d28"/>{daun}</g>')

def menara(x, y, s):
    """Menara sinyal di bukit, lampu puncak MATI (abu, tanpa cahaya)."""
    kaki = ''.join(f'<path d="M{dx} 0 L{dx * .28:.0f} -300" stroke="#4a5058" stroke-width="9"/>' for dx in (-72, 72))
    silang = ''.join(f'<path d="M{-72 + i * 12} {-i * 50} L{72 - i * 12} {-50 - i * 50} M{72 - i * 12} {-i * 50} L{-72 + i * 12} {-50 - i * 50}" stroke="#5b636e" stroke-width="5"/>'
                     for i in range(6))
    return (f'<g transform="translate({x} {y}) scale({s})">{kaki}{silang}'
            f'<rect x="-58" y="-352" width="116" height="18" fill="#4a5058"/>'
            f'<rect x="-34" y="-398" width="14" height="48" fill="#394048"/><rect x="20" y="-398" width="14" height="48" fill="#394048"/>'
            f'<path d="M0 -352 L0 -428" stroke="#394048" stroke-width="7"/>'
            f'<circle cx="0" cy="-440" r="13" fill="#8a8f96" stroke="#565d66" stroke-width="4"/></g>')

def adegan1():
    jauh = (f'<rect width="1920" height="1080" fill="url(#langit1)"/>'
            f'<circle cx="430" cy="430" r="270" fill="url(#matahari)"/><circle cx="430" cy="430" r="74" fill="#ffdf8a"/>'
            '<path d="M0 560 Q360 430 760 520 T1920 500 V1080 H0Z" fill="#8fb573"/>'
            '<path d="M1050 1080 L1280 470 Q1560 350 1920 430 V1080Z" fill="#6f9a58"/>')
    tengah = (rumah(300, 700, 1.15, '#f3e2c2', '#a84f35') + rumah(620, 730, 1.35, '#e8d8b8', '#8f4430')
              + rumah(960, 705, 1.1, '#f6ead0', '#b35a3a') + pohon(130, 730, 1.25) + pohon(800, 745, 1.0)
              + pohon(1120, 720, 1.15) + menara(1545, 520, 1.05))
    dekat = ('<path d="M0 1080 L0 830 Q700 760 1300 820 L1920 900 V1080Z" fill="#5d8a4c"/>'
             '<path d="M-40 1080 L760 838 L980 838 L620 1080Z" fill="#7a7f85"/>'
             '<path d="M430 1080 L855 842" stroke="#f4f1e4" stroke-width="10" stroke-dasharray="46 34"/>'
             + pohon(1760, 950, 1.9, '#356b32') + pohon(90, 960, 1.6, '#356b32')
             + rumah(240, 880, 1.7, '#f8ecd2', '#9c4a32'))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{DEFS}'
            f'<g filter="url(#buram)">{jauh}</g><g filter="url(#buram2)">{tengah}</g>{dekat}'
            + teks(['Di Kampung Godugu, ayam bukan lagi yang pertama membangunkan orang.']) + '</svg>')

def bu_lastri():
    c = [x for x in B.KAR if x['id'] == '27'][0]
    rig = B.rig(c, 'depan', tangan=True)
    # lengan kanan asli disembunyikan, diganti lengan terangkat memegang HP tinggi-tinggi
    kx, ky, _ = B.UKURAN[c['grup']]
    sh, el, wr = (50, -440), (108, -512), (128, -612)
    lengan = (f'<g transform="scale({kx} {ky})">'
              + B.lengan_atas(c, sh, el) + B.lengan_bawah(c, el, wr) + B.telapak(wr[0], wr[1], 14, False)
              + f'<g transform="translate(138 -652) rotate(10)">'
              + B.R(-27, -52, 54, 104, '#22252e', 10, f'stroke="{B.T}" stroke-width="3"')
              + B.R(-20, -44, 40, 76, '#39424f', 5)
              + '<path d="M-12 18 h7 v-12 h-7Z M-2 18 h7 v-22 h-7Z M8 18 h7 v-32 h-7Z" fill="#6b7684"/>'
              + '<path d="M-17 -34 L17 26 M17 -34 L-17 26" stroke="#e2483d" stroke-width="7" stroke-linecap="round"/>'
              + '</g></g>')
    return rig + lengan

def adegan2():
    latar = ('<rect width="1920" height="1080" fill="url(#langit2)"/>'
             '<rect x="0" y="120" width="1920" height="700" fill="#f2dfba"/>'
             '<path d="M0 150 L1920 60 V0 H0Z" fill="#9c4a32"/>'
             '<path d="M0 150 L1920 60 L1920 118 L0 208Z" fill="#7e3a28"/>'
             '<rect x="150" y="300" width="300" height="520" fill="#6b4429"/>'
             '<rect x="182" y="332" width="236" height="456" fill="#7d5233"/>'
             '<circle cx="402" cy="570" r="13" fill="#e8c255"/>'
             '<rect x="560" y="300" width="330" height="300" fill="#bfe0f2" stroke="#6b4429" stroke-width="16"/>'
             '<path d="M560 450 H890 M725 300 V600" stroke="#6b4429" stroke-width="12"/>'
             '<rect x="1180" y="280" width="300" height="320" fill="#bfe0f2" stroke="#6b4429" stroke-width="16"/>'
             '<path d="M1180 440 H1480 M1330 280 V600" stroke="#6b4429" stroke-width="12"/>'
             '<rect x="70" y="190" width="46" height="660" fill="#8a5a34"/><rect x="1804" y="160" width="46" height="690" fill="#8a5a34"/>'
             '<rect x="0" y="820" width="1920" height="260" fill="#c9a06b"/>'
             + ''.join(f'<path d="M{x} 820 L{x - 120} 1080" stroke="#a97f4e" stroke-width="6"/>' for x in range(160, 2100, 240))
             + '<path d="M0 905 H1920 M0 995 H1920" stroke="#a97f4e" stroke-width="6"/>')
    pot = (pohon(1620, 880, .8) + '<path d="M1568 880 h104 l-14 92 h-76Z" fill="#b35a3a"/>'
           + pohon(300, 900, .62) + '<path d="M258 900 h84 l-11 74 h-62Z" fill="#9c4a32"/>')
    # close-up ikon sinyal disilang, lingkaran sisipan kanan atas
    inset = ('<circle cx="1565" cy="355" r="218" fill="#fdf8ec" stroke="#6b4429" stroke-width="10"/>'
             '<g transform="translate(1565 355) rotate(8)">'
             '<rect x="-92" y="-168" width="184" height="336" rx="30" fill="#22252e"/>'
             '<rect x="-72" y="-140" width="144" height="252" rx="14" fill="#39424f"/>'
             '<path d="M-48 62 h20 v-34 h-20Z M-18 62 h20 v-62 h-20Z M12 62 h20 v-90 h-20Z M42 62 h20 v-118 h-20Z" fill="#7d8794"/>'
             '<path d="M-62 -108 L62 92 M62 -108 L-62 92" stroke="#e2483d" stroke-width="17" stroke-linecap="round"/>'
             '<circle cx="0" cy="140" r="13" fill="#565d66"/></g>')
    karakter = f'<g id="bu" transform="translate(790 918) scale(1.12)">{bu_lastri()}</g>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{DEFS}'
            f'{B.defs}{B.defs_c}{B.filt}'
            f'<g filter="url(#buram2)">{latar}</g>{pot}{karakter}{inset}'
            + teks(['Bu Lastri yang pertama sadar.']) + '</svg>')

def main():
    halaman = {'adegan-1': adegan1(), 'adegan-2': adegan2()}
    with sync_playwright() as p:
        br = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = br.new_page(viewport={'width': W, 'height': H})
        for nama, svg in halaman.items():
            pg.set_content(f'<body style="margin:0">{svg}</body>')
            if nama == 'adegan-2':
                pg.evaluate("""() => {
                  document.querySelectorAll('#bu [data-bagian=lengan_kanan], #bu [data-bagian=siku_kanan]')
                    .forEach(e => e.setAttribute('opacity', '0'));
                }""")
            pg.screenshot(path=str(OUT / f'{nama}.png'))
            print('jadi:', nama)
        br.close()

if __name__ == '__main__':
    main()
