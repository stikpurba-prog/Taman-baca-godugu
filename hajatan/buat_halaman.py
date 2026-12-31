"""Gambar contoh lokasi utama hajatan mangga: halaman dua rumah bertetangga.
Tokoh memakai rig terkunci bangun.py (16_tua=Mbah Painem, 34_bapak=Pak Budi),
bangun.py tidak diubah. Latar digambar polos matte warna cerah gaya referensi Bos.
Keluar: halaman-mangga-v3.jpg 1280x720 (tanpa papan nama; pose berakting,
lengan asli rig disembunyikan dan diganti lapisan lengan bervolume di skrip ini)
"""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path.home() / "workspace/toonai-tes"))
import animasi as A
import bangun as B
from PIL import Image
import io

OUT = pathlib.Path(__file__).parent / "halaman-mangga-v3.jpg"
W, H = 1280, 720

def rect(x, y, w, h, f, rx=0, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" {extra}/>'
def poly(pts, f, extra=""):
    p = " ".join(f"{x},{y}" for x, y in pts)
    return f'<polygon points="{p}" fill="{f}" {extra}/>'
def ell(cx, cy, rx, ry, f, extra=""):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{f}" {extra}/>'
def circ(cx, cy, r, f, extra=""):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{f}" {extra}/>'
def line(x1, y1, x2, y2, c, w, extra=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" {extra}/>'
def path(d, f, extra=""):
    return f'<path d="{d}" fill="{f}" {extra}/>'
def text(x, y, s, size=20, fill="#4a2f1d", anchor="middle", weight="700"):
    return (f'<text x="{x}" y="{y}" font-family="DejaVu Sans, Noto Sans, sans-serif" '
            f'font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>')

def jendela(x, y, w=86, h=104, kusen="#8a5a34", kaca="#33566b"):
    s = rect(x-7, y-7, w+14, h+14, kusen, 4)
    s += rect(x, y, w, h, kaca)
    s += poly([(x+8, y+h-8), (x+w*0.45, y+8), (x+w*0.68, y+8), (x+30, y+h-8)], "#7fb6cf", 'opacity=".55"')
    s += line(x+w/2, y, x+w/2, y+h, kusen, 7) + line(x, y+h/2, x+w, y+h/2, kusen, 7)
    s += rect(x-12, y+h+7, w+24, 10, "#a9743f", 3)
    return s

def pintu(x, y, w=92, h=188, warna="#7c4a26"):
    s = rect(x-8, y-8, w+16, h+8, "#5d3a20", 4)
    s += rect(x, y, w, h, warna)
    s += rect(x+13, y+16, w-26, 62, "#96633a", 4) + rect(x+13, y+94, w-26, 76, "#96633a", 4)
    s += circ(x+w-18, y+h/2+8, 7, "#f2c14e")
    s += rect(x-18, y+h, w+36, 14, "#cfc4ae", 3)  # undakan
    return s

def rumah_kiri():
    s = ""
    # dinding + sisi
    s += poly([(52, 478), (52, 238), (590, 238), (590, 478)], "#f6ead2")
    s += poly([(590, 238), (632, 268), (632, 478), (590, 478)], "#e7d6b4")
    # atap teal gelap gaya referensi
    s += poly([(18, 248), (128, 138), (512, 138), (626, 248)], "#14555c")
    s += poly([(128, 138), (512, 138), (548, 112), (168, 112)], "#1d6a72")
    s += poly([(512, 138), (626, 248), (660, 272), (548, 112)], "#0f454d")
    for i in range(6):  # garis genteng, di dalam bidang atap
        y = 158 + i * 16
        s += line(282 - y, y, 502 + (y - 138), y, "#0d3d44", 4, 'opacity=".45"')
    s += rect(18, 240, 608, 16, "#6b4426")  # lisplang kayu
    # teras
    s += rect(52, 452, 538, 26, "#d9c9a6")
    s += rect(84, 262, 20, 192, "#a9743f") + rect(528, 262, 20, 192, "#a9743f")
    s += pintu(268, 268)
    s += jendela(118, 292) + jendela(420, 292)
    # pot tanaman di teras
    for x, c in [(96, "#c65a35"), (470, "#2e7d5b")]:
        s += poly([(x, 430), (x+52, 430), (x+44, 472), (x+8, 472)], c)
        for dx, dy, r in [(10, -14, 20), (28, -26, 24), (44, -12, 18)]:
            s += circ(x+dx, 430+dy, r, "#3f9e4d")
        s += circ(x+22, 408, 6, "#ef6aa5") + circ(x+38, 420, 5, "#ffd23f")
    return s

def rumah_kanan():
    s = ""
    s += poly([(690, 478), (690, 232), (1228, 232), (1228, 478)], "#fdf3dc")
    s += poly([(690, 232), (650, 262), (650, 478), (690, 478)], "#ecd9b8")
    s += poly([(656, 242), (772, 128), (1156, 128), (1262, 242)], "#9c4a2f")
    s += poly([(772, 128), (1156, 128), (1192, 102), (812, 102)], "#b45a38")
    s += poly([(1156, 128), (1262, 242), (1296, 266), (1192, 102)], "#7e3a24")
    for i in range(6):
        y = 148 + i * 16
        s += line(668 + (242 - y), y, 1146 + (y - 128), y, "#6e301d", 4, 'opacity=".45"')
    s += rect(656, 234, 606, 16, "#6b4426")
    s += rect(690, 452, 538, 26, "#e2d2ae")
    s += rect(722, 256, 20, 198, "#a9743f") + rect(1166, 256, 20, 198, "#a9743f")
    s += pintu(908, 262, warna="#8a5a2b")
    s += jendela(758, 286) + jendela(1060, 286)
    # kursi + meja kecil teras kanan, tanda halaman hajatan yang sempit
    s += rect(1064, 424, 104, 14, "#8a5a34", 4)
    s += rect(1076, 438, 12, 36, "#6b4426") + rect(1144, 438, 12, 36, "#6b4426")
    for x in (1032, 1184):
        s += rect(x, 410, 14, 64, "#2e7d5b", 4) + rect(x-4, 438, 42, 12, "#35a06b", 4)
        s += rect(x, 450, 10, 26, "#256b4c") + rect(x+26, 450, 10, 26, "#256b4c")
    return s

def pohon_mangga():
    s = ""
    # bayangan pohon di tanah
    s += ell(520, 512, 250, 34, "#1d5c33", 'opacity=".28"')
    # batang besar sebesar pelukan orang dewasa + cabang
    s += path("M492 508 C500 430 504 372 498 306 L540 300 C538 372 544 438 556 508 Z", "#6b4426")
    s += path("M512 508 C516 438 518 378 514 310 L528 308 C526 380 530 442 536 508 Z", "#845632")
    for d, w in [("M516 330 C462 286 420 258 372 240", 22), ("M524 318 C560 268 606 238 656 224", 20),
                 ("M520 306 C512 252 516 214 532 176", 18), ("M510 344 C452 326 404 322 356 330", 15),
                 ("M530 340 C584 320 632 314 676 320", 15)]:
        s += f'<path d="{d}" fill="none" stroke="#6b4426" stroke-width="{w}" stroke-linecap="round"/>'
    # akar
    for d in ["M500 508 C478 496 458 494 440 502", "M548 508 C570 496 592 494 610 502"]:
        s += f'<path d="{d}" fill="none" stroke="#5d3a20" stroke-width="13" stroke-linecap="round"/>'
    # kanopi berlapis polos matte
    daun = [(520, 150, 128, "#1e7a3c"), (398, 198, 96, "#25934a"), (642, 196, 98, "#25934a"),
            (318, 268, 72, "#2fa653"), (716, 272, 74, "#2fa653"), (452, 112, 84, "#2fa653"),
            (592, 108, 82, "#35b45c"), (520, 224, 108, "#35b45c"), (392, 292, 62, "#35b45c"),
            (652, 294, 64, "#35b45c"), (478, 168, 70, "#46c46a"), (574, 176, 66, "#46c46a")]
    for cx, cy, r, c in daun:
        s += circ(cx, cy, r, c)
    # daun menjuntai tepi kanopi
    for x, y in [(286, 316), (348, 344), (430, 356), (620, 356), (700, 340), (756, 308)]:
        s += ell(x, y, 34, 46, "#25934a")
    # mangga berbuah banyak: hijau, kuning, oranye, bertangkai
    buah = [(352, 238), (420, 176), (486, 128), (556, 122), (626, 162), (690, 226), (724, 292),
            (318, 306), (402, 300), (470, 252), (548, 238), (620, 282), (668, 326), (452, 330),
            (584, 330), (512, 196), (386, 262), (656, 252)]
    warna = ["#ffb703", "#ffd23f", "#8ac926", "#fb8500"]
    for i, (x, y) in enumerate(buah):
        s += line(x, y-24, x, y-8, "#5d3a20", 4)
        s += ell(x, y+8, 17, 23, warna[i % 4])
        s += ell(x-6, y, 6, 10, "#ffffff", 'opacity=".35"')
    # keranjang mangga di bawah pohon
    s += ell(438, 540, 62, 12, "#000", 'opacity=".18"')
    for x, y, c in [(408, 502, "#ffb703"), (438, 494, "#ffd23f"), (468, 502, "#8ac926"), (424, 512, "#fb8500"), (454, 512, "#ffb703")]:
        s += ell(x, y, 18, 22, c)
    s += poly([(392, 512), (486, 512), (470, 560), (408, 560)], "#b07a3f")
    for y in (526, 542):
        s += line(398, y, 480, y, "#7c4a26", 5)
    for x in (416, 439, 462):
        s += line(x, 514, x-4, 558, "#7c4a26", 5)
    # mangga jatuh di rumput
    for x, y in [(330, 548), (604, 536), (648, 566)]:
        s += ell(x, y, 15, 19, "#ffd23f") + ell(x-5, y-6, 5, 8, "#fff", 'opacity=".4"')
    return s

def pagar_bambu():
    """Pagar batas dari tengah-belakang menuju kamera, di antara dua halaman."""
    s = ""
    # titik dasar pagar: belakang (648,486) -> depan (716,724)
    n = 10
    titik = []
    for i in range(n):
        t = i / (n - 1)
        x = 648 + 68 * t
        y = 486 + 238 * t
        h = 104 + 104 * t          # makin dekat makin tinggi
        w = 13 + 11 * t
        titik.append((x, y, h, w))
    # rel diagonal di belakang tiang
    for frac in (0.28, 0.68):
        pts = [(x, y - h * frac) for x, y, h, w in titik]
        d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
        s += f'<path d="{d}" fill="none" stroke="#a98a3f" stroke-width="13" stroke-linecap="round"/>'
    # tiang bambu tegak + ruas
    for x, y, h, w in titik:
        s += rect(x - w/2, y - h, w, h, "#d9b45c", w/2)
        s += rect(x - w/2, y - h, w*0.38, h, "#eed488", w/4)
        for frac in (0.25, 0.5, 0.75):
            s += rect(x - w/2, y - h*frac - 3, w, 6, "#b28c3a", 3)
        s += ell(x, y + 4, w*1.15, 7, "#000", 'opacity=".16"')
    return s

def latar():
    s = ""
    # langit cerah
    s += rect(0, 0, W, H, "#5ec8f2")
    s += rect(0, 0, W, 300, "#79d4f7")
    s += circ(1148, 86, 46, "#ffd93b") + circ(1148, 86, 62, "#ffe873", 'opacity=".45"')
    for cx, cy, sc in [(150, 84, 1), (1040, 150, .8)]:
        for dx, dy, r in [(-58, 10, 34), (0, -8, 46), (58, 10, 36), (0, 16, 42)]:
            s += circ(cx + dx*sc, cy + dy*sc, r*sc, "#ffffff")
    # bukit + pohon jauh
    s += path("M0 470 C180 408 330 438 520 458 C760 482 980 420 1280 452 L1280 520 L0 520 Z", "#7cc46a")
    # tanah: kiri rumput halaman Mbah, kanan paving/dirt halaman Pak Budi
    s += poly([(0, 478), (648, 478), (716, 720), (0, 720)], "#58b368")
    s += poly([(648, 478), (1280, 478), (1280, 720), (716, 720)], "#e8d9b0")
    # paving kanan
    for i in range(5):
        y = 516 + i * 48
        s += line(676 + i*8, y, 1280, y, "#cdbb8d", 4, 'opacity=".6"')
    for i in range(6):
        x = 800 + i * 92
        s += line(x, 486, x - 30, 720, "#cdbb8d", 4, 'opacity=".6"')
    # jalan setapak kiri ke pintu Mbah
    s += poly([(286, 478), (356, 478), (392, 720), (236, 720)], "#e6d7ae")
    for i in range(4):
        y = 528 + i * 54
        s += ell(318, y, 44 - i*3, 13, "#cbb98f")
    # rumput + bunga kiri
    for x, y in [(70, 560), (150, 626), (96, 682), (520, 640), (576, 690), (180, 520)]:
        for dx in (-14, 0, 14):
            s += path(f"M{x+dx} {y} Q{x+dx+6} {y-30} {x+dx+16} {y-38} Q{x+dx+8} {y-14} {x+dx+8} {y} Z", "#2e9e4f")
    for x, y, c in [(120, 592, "#ef6aa5"), (206, 668, "#ffd23f"), (556, 604, "#ef6aa5"), (84, 646, "#ffffff")]:
        for dx, dy in [(-9, 0), (9, 0), (0, -9), (0, 9)]:
            s += circ(x+dx, y+dy, 8, c)
        s += circ(x, y, 6, "#ffb703")
    s += rumah_kiri() + rumah_kanan()
    s += pohon_mangga()
    s += pagar_bambu()
    return s

# ---------- lapisan pose berakting (koreksi Bos: karakter jangan kaku) ----------
# Lengan asli rig disembunyikan; lengan bervolume digambar di sini dengan
# sendi bahu-siku-pergelangan eksplisit, bayangan sisi belakang + sorotan
# sisi depan seperti tes tangan bervolume. bangun.py tidak diubah.
GARIS = "#43302a"

def _garis_tebal(p, q, w, isi, op=1):
    return (f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" '
            f'stroke="{isi}" stroke-width="{w:.1f}" stroke-linecap="round" opacity="{op}"/>')

def ruas(p, q, r1, r2, isi, sisi=1, garis=GARIS):
    """Ruas lengan/kaki bervolume: tebal di pangkal, mengecil ke ujung."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    d = math.hypot(dx, dy) or 1
    nx, ny = -dy / d * sisi, dx / d * sisi
    mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    rm = (r1 + r2) / 2
    s = circ(p[0], p[1], r1 + 2.6, garis) + circ(q[0], q[1], r2 + 2.6, garis)
    s += _garis_tebal(p, mid, r1 + rm + 5, garis) + _garis_tebal(mid, q, rm + r2 + 5, garis)
    s += circ(p[0], p[1], r1, isi) + circ(q[0], q[1], r2, isi)
    s += _garis_tebal(p, mid, r1 + rm, isi) + _garis_tebal(mid, q, rm + r2, isi)
    # bayangan sisi belakang/bawah, sorotan sisi depan
    for geser, lebar, warna, op in ((0.42, 0.85, "#5a3421", .20), (-0.48, 0.45, "#ffffff", .38)):
        pp = (p[0] + nx * r1 * geser, p[1] + ny * r1 * geser)
        qq = (q[0] + nx * r2 * geser, q[1] + ny * r2 * geser)
        s += _garis_tebal(pp, qq, rm * lebar, warna, op)
    return s

def telapak(p, rx=15, ry=17, putar=0):
    return (f'<g transform="translate({p[0]} {p[1]}) rotate({putar})">'
            + ell(0, 0, rx + 2.4, ry + 2.4, GARIS) + ell(0, 0, rx, ry, B.KU)
            + ell(-rx * .38, 2, rx * .42, ry * .72, "#8a5636", 'opacity=".28"')
            + ell(rx * .45, -3, rx * .3, ry * .55, "#fff3d9", 'opacity=".5"') + "</g>")

def jari(p, q, r=6):
    return ruas(p, q, r, r - 1.5, B.KU, sisi=1)

def sepatu(p, arah=1, putar=0, skala=1):
    return (f'<g transform="translate({p[0]} {p[1]}) rotate({putar}) scale({arah * skala} {skala})">'
            + path("M-26 0 L16 0 Q36 -1 35 -13 Q30 -25 8 -26 L-14 -24 Q-27 -20 -26 0Z", "#f8f6f0",
                   f'stroke="{GARIS}" stroke-width="2.4"')
            + line(-24, -6, 33, -6, "#cfc8ba", 3) + "</g>")

def keranjang(p):
    """Keranjang mangga kecil yang dipegang Mbah, gagang melengkung ke tangan."""
    x, y = p
    s = f'<path d="M{x-34} {y-6} Q{x} {y-74} {x+34} {y-6}" fill="none" stroke="#7c4a26" stroke-width="7" stroke-linecap="round"/>'
    for dx, dy, c in [(-26, -16, "#ffb703"), (0, -24, "#ffd23f"), (26, -16, "#8ac926"), (-12, -6, "#fb8500"), (14, -6, "#ffb703")]:
        s += ell(x + dx, y + dy, 17, 20, c) + ell(x + dx - 5, y + dy - 7, 5, 8, "#fff", 'opacity=".4"')
    s += poly([(x - 48, y), (x + 48, y), (x + 38, y + 52), (x - 38, y + 52)], "#b07a3f",
              f'stroke="{GARIS}" stroke-width="2.2"')
    for dy in (16, 34):
        s += line(x - 45 + dy * .18, y + dy, x + 45 - dy * .18, y + dy, "#7c4a26", 5)
    for dx in (-24, 0, 24):
        s += line(x + dx, y + 2, x + dx * .8, y + 50, "#7c4a26", 5)
    s += f'<path d="M{x-36} {y-2} Q{x} {y-118} {x+36} {y-2}" fill="none" stroke="#4e331f" stroke-width="9" stroke-linecap="round"/>'
    s += f'<path d="M{x-36} {y-2} Q{x} {y-118} {x+36} {y-2}" fill="none" stroke="#c99a5b" stroke-width="3" stroke-linecap="round"/>'
    return s

def pose_mbah():
    """Mbah Painem berakting: badan condong ke pohon/Pak Budi, tangan kanan
    menunjuk mangga, tangan kiri memegang keranjang, rok berayun, kaki melangkah."""
    ungu = B.u("ungu")
    s = ""
    # kelim rok berayun asimetris menutup sepatu asli yang sejajar kaku
    s += path("M-60 -84 C-34 -66 24 -62 60 -78 L66 -20 C42 -4 -38 -2 -62 -18Z", "#73502f")
    s += f'<path d="M-62 -18 C-38 -2 42 -4 66 -20" fill="none" stroke="{GARIS}" stroke-width="2.2"/>' 
    s += line(-38, -74, -44, -22, "#4e331f", 3, 'opacity=".55"')
    s += line(2, -68, 0, -16, "#4e331f", 3, 'opacity=".55"')
    s += line(40, -72, 46, -22, "#8a6238", 3, 'opacity=".6"')
    # kaki melangkah: kiri di belakang, kanan maju ke arah pohon
    s += sepatu((-44, 1), arah=-1) + sepatu((54, 3), arah=1)
    # keranjang di tangan kiri (di depan rok)
    s += keranjang((-70, -218))
    # lengan kiri: bahu -> siku keluar -> pergelangan menggenggam gagang
    s += ruas((-40, -420), (-80, -350), 19, 15, ungu, sisi=-1)
    s += ruas((-80, -350), (-69, -300), 15, 11, ungu, sisi=-1)
    s += telapak((-70, -294), 13, 15, putar=-18)
    for dx in (-9, -3, 3, 9):   # jari melilit gagang
        s += line(-70 + dx, -306, -70 + dx, -286, "#9a653f", 3.4)
    # lengan kanan menunjuk pohon: bahu -> siku -> pergelangan naik diagonal
    s += ruas((40, -420), (94, -454), 19, 15, ungu, sisi=1)
    s += ruas((94, -454), (140, -514), 15, 11, ungu, sisi=1)
    # tangan menunjuk: telapak, telunjuk lurus ke mangga, jari lain melipat
    s += telapak((148, -524), 14, 16, putar=38)
    s += jari((154, -534), (186, -566), 6.5)
    for dx, dy in [(138, -512), (150, -508), (162, -514)]:
        s += circ(dx, dy, 7, B.KU) + circ(dx, dy, 7, "none", f'stroke="{GARIS}" stroke-width="1.6"')
    s += jari((136, -530), (124, -512), 5.5)   # jempol
    return s

def pose_pak_budi():
    """Pak Budi berakting bersalah: tangan kiri di pinggang siku keluar,
    tangan kanan menggaruk kepala, kaki kanan menekuk ujung jari menapak."""
    s = ""
    # tambal paving di antara kaki supaya kaki asli yang sejajar tertutup
    s += poly([(-16, -180), (46, -180), (54, 4), (-8, 4)], "#e8d9b0")
    s += line(-14, -110, 50, -110, "#cdbb8d", 4, 'opacity=".6"')
    s += line(-10, -44, 53, -44, "#cdbb8d", 4, 'opacity=".6"')
    s += line(38, -180, 48, 4, "#cdbb8d", 4, 'opacity=".5"')
    # kaki kiri menahan berat, kaki kanan menekuk menyilang ujung jari menapak
    s += ruas((-26, -196), (-31, -106), 18, 14, B.KU, sisi=-1, garis='#8a6a4f')
    s += ruas((-31, -106), (-35, -30), 14, 11, B.KU, sisi=-1, garis='#8a6a4f')
    s += ruas((24, -196), (60, -120), 18, 14, B.KU, sisi=1, garis='#8a6a4f')
    s += ruas((60, -120), (40, -38), 14, 11, B.KU, sisi=1, garis='#8a6a4f')
    s += sepatu((-40, 1), arah=-1)
    s += sepatu((46, -4), arah=1, putar=32, skala=.92)   # ujung jari menapak
    # celana pendek asimetris menutup pangkal kaki asli
    s += path("M-62 -324 L62 -324 L68 -184 L20 -192 L2 -254 L-18 -192 L-64 -180Z",
              "#a99a6b", f'stroke="{GARIS}" stroke-width="2.4"')
    s += line(-62, -306, 62, -306, "#7d7049", 4, 'opacity=".6"')
    s += line(-48, -292, -34, -262, "#7d7049", 3.4, 'opacity=".6"')
    s += line(48, -292, 34, -262, "#7d7049", 3.4, 'opacity=".6"')
    s += line(0, -322, 0, -246, "#7d7049", 3, 'opacity=".5"')
    # lengan kiri tangan di pinggang: lengan baju garis, siku keluar jauh
    s += ruas((-56, -442), (-88, -404), 21, 17, "url(#p_garis)", sisi=-1)
    s += ruas((-88, -404), (-106, -370), 15, 13, B.KU, sisi=-1)
    s += ruas((-106, -370), (-60, -320), 13, 10, B.KU, sisi=-1)
    s += telapak((-52, -312), 14, 16, putar=24)
    for dx in (-10, -3, 4, 11):   # jari menekan pinggang
        s += line(-52 + dx, -322, -50 + dx, -300, "#9a653f", 3.4)
    # lengan kanan menggaruk kepala: siku keluar ke atas, tangan di sisi kepala
    s += ruas((56, -442), (88, -470), 21, 17, "url(#p_garis)", sisi=1)
    s += ruas((88, -470), (114, -492), 15, 13, B.KU, sisi=1)
    s += ruas((114, -492), (66, -558), 13, 10, B.KU, sisi=1)
    s += telapak((58, -566), 14, 16, putar=-30)
    for d in ("M50 -578 Q38 -592 26 -590", "M58 -582 Q50 -598 38 -600", "M66 -578 Q62 -594 52 -600"):
        s += f'<path d="{d}" fill="none" stroke="{B.KU}" stroke-width="9" stroke-linecap="round"/>'
        s += f'<path d="{d}" fill="none" stroke="#9a653f" stroke-width="2" stroke-linecap="round" opacity=".7"/>'
    return s

POSE = {"16_tua": pose_mbah, "34_bapak": pose_pak_budi}

def tokoh(kode, x, kaki_y, skala):
    c = A.KARAKTER[kode]
    rig = B.rig(c, "depan", False, False).replace(' id="badan"', '')
    for n in ("bayangan", "rambut_belakang", "kepala", "wajah", "rambut_depan"):
        rig = rig.replace(f' id="{n}"', f' data-nama="{n}"')
    # lengan asli yang lurus kaku disembunyikan, diganti lapisan pose
    for n in ("lengan_kanan", "lengan_kiri"):
        rig = rig.replace(f'<g data-bagian="{n}"', f'<g opacity="0" data-bagian="{n}"')
    # JS pose menaruh kaki di y=672 lokal; bungkus luar menggeser+menskalakan
    oy = kaki_y - 672 * skala
    return (f'<g transform="translate({x} {oy:.1f}) scale({skala})">'
            f'<g id="p{tokoh.i}">{rig}{POSE[kode]()}</g></g>')
tokoh.i = 0

# JS sama seperti animasi.py, ditambah condong badan berputar di telapak kaki
JS = A.JS.replace(
    "el.setAttribute('transform', `translate(${v.x} ${672 + v.y}) scale(${v.balik} 1)`);",
    "el.setAttribute('transform', `translate(${v.x} ${672 + v.y}) rotate(${v.condong || 0}) scale(${v.balik} 1)`);")

def main():
    pemain = [
        # Mbah Painem: tegas bicara sambil menunjuk pohon, badan condong ke kanan,
        # kepala menoleh ke Pak Budi/pohon
        {"karakter": "16_tua", "sudut": "depan", "x": 0, "aksi": [
            {"nama": "marah", "mulai": 0, "selesai": 3},
            {"nama": "bicara", "mulai": 0, "selesai": 3}]},
        # Pak Budi: bersalah, kepala menunduk menoleh ke Mbah, garuk kepala
        {"karakter": "34_bapak", "sudut": "depan", "x": 0, "aksi": [
            {"nama": "sedih", "mulai": 0, "selesai": 3}]},
    ]
    isi = latar()
    isi += ell(360, 692, 104, 15, "#14532d", 'opacity=".30"')
    isi += ell(845, 698, 108, 15, "#7c5a2e", 'opacity=".30"')
    tokoh.i = 0; isi += tokoh("16_tua", 360, 686, 0.70)
    tokoh.i = 1; isi += tokoh("34_bapak", 845, 692, 0.73)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
           + B.defs + B.defs_c + B.defs_r + B.filt + isi + "</svg>")
    html = '<body style="margin:0">' + svg + "</body>"
    with B.sync_playwright() as pw:
        br = pw.chromium.launch()
        page = br.new_page(viewport={"width": W, "height": H})
        page.set_content(html)
        semua = []
        for i, p in enumerate(pemain):
            v = dict(A.pose(p, i, 1.0, 3), balik=1)
            if i == 0:   # Mbah: condong ke pohon, kepala menoleh kanan, mata ke kanan
                v.update(condong=2.6, kepala=4.5, toleh=1.3, tunduk=0.05, mata=1.05, mulut=1)
            else:        # Pak Budi: condong ke Mbah, kepala miring+menunduk, mata ke kiri
                v.update(condong=-2.4, kepala=-5, toleh=-1.3, tunduk=0.45)
            semua.append(v)
        page.evaluate(JS, semua)
        shot = page.screenshot()
        br.close()
    im = Image.open(io.BytesIO(shot)).convert("RGB")
    assert im.size == (W, H), im.size
    im.save(OUT, quality=92)
    print("jadi:", OUT, im.size)

if __name__ == "__main__":
    main()
