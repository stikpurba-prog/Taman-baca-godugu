"""Render babak 1 v2 'Demi Hajatan, Pohon Mangga Tetangga Ditebang' 1280x720.

Perbaikan verdict Bos atas v1:
- Gerakan: setiap ucapan = kejadian bergerak di layar pada kata itu
  (jalan samping sungguhan kaki melangkah/lengan lawan kaki, menggergaji,
  tenda berdiri, pagar roboh per tiang, tungku dipindah sambil berjalan,
  pohon tumbang fisik, memetik & membagi keranjang, pintu ditutup pelan,
  matahari bergerak, daun bergoyang/jatuh, uap tungku naik).
- Pohon mangga detail: batang bertekstur kulit kayu + akar, cabang menyebar
  bertingkat, daun memanjang berlapis banyak helai, buah bertangkai jelas,
  bayangan kanopi berbintik di tanah. Bagian lain gaya tetap polos matte.
- Kamera berubah tiap shot ala RISATO/Pak Hendra: 22 potongan/61 dtk,
  wide/medium/close-up berganti, pan mengikuti yang berjalan, push-in
  kata penting, dialog potong langsung ke pembicara.
- Subtitle karaoke kata berjalan + musik latar lembut di bawah VO.
Karakter terkunci bangun.py, bangun.py tidak diubah. Tanpa papan nama/teks
selain subtitle. Pakai: python render_babak1_v2.py sheet | video
"""
import io, json, math, pathlib, random, subprocess, sys
ROOT = pathlib.Path(__file__).parent
for p in (ROOT, pathlib.Path.home() / "workspace/toonai-tes",
          pathlib.Path.home() / "workspace/naskah-hajatan-mangga/gambar",
          pathlib.Path.home() / "workspace/naskah-hajatan-mangga/render"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import animasi as A
import bangun as B
import buat_halaman as H
from buat_halaman import (rect, poly, ell, circ, line, path, rumah_kiri,
                          rumah_kanan, ruas, telapak, jari, sepatu, keranjang, GARIS)
from PIL import Image

W, Hh, FPS, DUR = 1280, 720, 25, 61.37
VO = ROOT / "vo-babak1-utuh-v2.mp3"
if not VO.exists():
    VO = pathlib.Path.home() / "workspace/naskah-hajatan-mangga/vo/vo-babak1-utuh-v2.mp3"
MUSIK = ROOT / "musik-lembut.mp3"
KATA_FILE = ROOT / "kata-babak1.json"
if not KATA_FILE.exists():
    KATA_FILE = pathlib.Path.home() / "workspace/naskah-hajatan-mangga/render/kata-babak1.json"

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ramp(t, a, b):
    u = clamp((t - a) / (b - a)) if b > a else (1.0 if t >= a else 0.0)
    return u * u * (3 - 2 * u)

def denyut(t, a, b):
    return math.sin(math.pi * clamp((t - a) / (b - a))) if a <= t <= b else 0.0

def campur(a, b, u):
    return a + (b - a) * u

def kunci(t, titik):
    """Interpolasi halus antar keyframe (waktu, nilai)."""
    if t <= titik[0][0]:
        return titik[0][1]
    for (t0, v0), (t1, v1) in zip(titik, titik[1:]):
        if t <= t1:
            return campur(v0, v1, ramp(t, t0, t1))
    return titik[-1][1]

def dalam(t, jendela):
    return any(a <= t < b for a, b in jendela)

# ---------- pohon mangga detail (hanya pohon yang diperbaiki) ----------
def daun_mangga(x, y, panjang, sudut, warna):
    """Sehelai daun mangga memanjang berujung runcing, tulang daun di tengah."""
    p = panjang
    d = (f"M0 0 Q{p*0.35:.0f} {-p*0.16:.0f} {p:.0f} 0 Q{p*0.35:.0f} {p*0.16:.0f} 0 0Z")
    s = f'<g transform="translate({x:.0f} {y:.0f}) rotate({sudut:.0f})">'
    s += path(d, warna)
    s += line(2, 0, p - 4, 0, "#14532d", 1.6, 'opacity=".45"')
    return s + "</g>"

def buah_mangga(x, y, skala=1.0, warna="#ffb703"):
    """Buah mangga bertangkai, bentuk ginjal, sorotan + ujung buah."""
    s = line(x, y - 30 * skala, x + 3 * skala, y - 12 * skala, "#5d3a20", 4)
    s += daun_mangga(x + 2, y - 30 * skala, 34 * skala, -38, "#2e9e4f")
    d = (f"M{x} {y-14*skala:.0f} C{x+17*skala:.0f} {y-14*skala:.0f} {x+21*skala:.0f} {y+4*skala:.0f} "
         f"{x+13*skala:.0f} {y+20*skala:.0f} C{x+6*skala:.0f} {y+30*skala:.0f} {x-8*skala:.0f} {y+28*skala:.0f} "
         f"{x-15*skala:.0f} {y+14*skala:.0f} C{x-20*skala:.0f} {y:.0f} {x-14*skala:.0f} {y-14*skala:.0f} {x} {y-14*skala:.0f}Z")
    s += path(d, warna, f'stroke="{GARIS}" stroke-width="1.6"')
    s += ell(x - 7 * skala, y - 2 * skala, 5 * skala, 10 * skala, "#ffffff", 'opacity=".45"')
    s += circ(x + 4 * skala, y + 24 * skala, 3 * skala, "#8a5a34")
    return s

def pohon_detail():
    rnd = random.Random(31)
    s = ""
    # bayangan kanopi berbintik cahaya di tanah
    s += ell(520, 516, 262, 36, "#1d5c33", 'opacity=".30"')
    for i in range(26):
        x = 520 + rnd.gauss(0, 150); y = 516 + rnd.gauss(0, 15)
        s += ell(x, y, rnd.uniform(10, 30), rnd.uniform(4, 8), "#8fd694", 'opacity=".35"')
    # akar menyebar di permukaan tanah
    for d, w in [("M504 508 C472 494 442 492 414 504", 15), ("M540 508 C572 494 604 492 634 504", 15),
                 ("M512 512 C492 504 470 506 452 516", 10), ("M532 512 C554 504 578 506 596 516", 10)]:
        s += f'<path d="{d}" fill="none" stroke="#5d3a20" stroke-width="{w}" stroke-linecap="round"/>'
    # batang besar bertekstur kulit kayu: bidang, alur vertikal, mata kayu, sorotan
    s += path("M488 510 C496 428 500 366 494 300 L546 294 C542 368 548 440 560 510 Z", "#6b4426",
              f'stroke="{GARIS}" stroke-width="2.4"')
    s += path("M512 510 C516 436 518 372 514 302 L530 300 C528 374 532 442 538 510 Z", "#845632")
    for x0, lengkung in [(500, -6), (510, 4), (522, -4), (534, 6), (546, -5)]:
        s += (f'<path d="M{x0} 506 C{x0+lengkung} 440 {x0-lengkung} 372 {x0+2} 306" fill="none" '
              f'stroke="#4e331f" stroke-width="3.4" opacity=".65"/>')
    for x, y, rx, ry in [(516, 408, 9, 14), (536, 452, 7, 11), (504, 356, 6, 10)]:
        s += ell(x, y, rx, ry, "#4e331f") + ell(x, y, rx * .55, ry * .55, "#845632")
    # cabang utama menyebar + ranting bertingkat mengecil
    cabang = [("M516 330 C462 286 418 256 366 238", 24), ("M524 318 C562 266 610 236 662 222", 22),
              ("M520 306 C512 250 518 210 536 170", 19), ("M508 348 C450 328 400 322 350 332", 16),
              ("M532 344 C588 322 638 316 686 324", 16), ("M514 322 C478 276 446 246 404 228", 13),
              ("M528 310 C556 262 592 232 634 214", 13)]
    for d, w in cabang:
        s += f'<path d="{d}" fill="none" stroke="#6b4426" stroke-width="{w}" stroke-linecap="round"/>'
        s += f'<path d="{d}" fill="none" stroke="#845632" stroke-width="{w*0.45:.0f}" stroke-linecap="round" opacity=".8"/>'
    ranting = [((366, 238), (322, 206)), ((366, 238), (338, 272)), ((662, 222), (706, 192)),
               ((662, 222), (700, 256)), ((536, 170), (508, 128)), ((536, 170), (574, 132)),
               ((350, 332), (308, 314)), ((686, 324), (728, 306)), ((404, 228), (372, 196)),
               ((634, 214), (668, 184)), ((452, 282), (420, 248)), ((590, 268), (624, 238))]
    for (x0, y0), (x1, y1) in ranting:
        s += line(x0, y0, x1, y1, "#5d3a20", 8)
    # kanopi: massa daun gelap di belakang, lalu ratusan helai memanjang berlapis
    for cx, cy, r, c in [(520, 168, 132, "#1e7a3c"), (396, 210, 98, "#1e7a3c"), (644, 208, 100, "#1e7a3c"),
                         (322, 278, 74, "#25934a"), (718, 280, 76, "#25934a"), (520, 244, 110, "#25934a")]:
        s += circ(cx, cy, r, c)
    pusat = [(520, 160, 150, 92), (400, 205, 105, 72), (645, 202, 108, 74),
             (330, 275, 78, 52), (715, 278, 80, 54), (520, 250, 118, 66)]
    warna_daun = ["#1e7a3c", "#25934a", "#2fa653", "#35b45c", "#46c46a"]
    for lapis in range(3):
        for cx, cy, rx, ry in pusat:
            for i in range(16):
                ang = rnd.uniform(0, 360)
                rr = math.sqrt(rnd.random())
                x = cx + math.cos(math.radians(ang)) * rx * rr
                y = cy + math.sin(math.radians(ang)) * ry * rr
                s += daun_mangga(x, y, rnd.uniform(42, 66), rnd.uniform(-160, 160),
                                 warna_daun[min(4, lapis + rnd.choice([0, 0, 1, 2]))])
    # daun menjuntai di tepi bawah kanopi
    for x in range(292, 760, 34):
        y = 330 + 26 * math.sin((x - 292) / 468 * math.pi) + rnd.uniform(-6, 6)
        s += daun_mangga(x, y, rnd.uniform(46, 60), rnd.uniform(55, 115), rnd.choice(warna_daun[1:]))
    # buah bergelantungan jelas di tepi & sela daun (digerakkan tumbuh saat berbuah)
    buah = [(352, 252), (420, 188), (486, 138), (556, 132), (628, 172), (692, 236), (726, 300),
            (322, 314), (404, 308), (472, 262), (550, 248), (622, 290), (670, 332), (454, 338),
            (586, 338), (514, 206), (388, 272), (658, 262), (438, 232), (600, 208)]
    warna_buah = ["#ffb703", "#ffd23f", "#8ac926", "#fb8500"]
    isi_buah = "".join(buah_mangga(x, y, rnd.uniform(.9, 1.12), warna_buah[i % 4])
                       for i, (x, y) in enumerate(buah))
    s += f'<g id="buah_pohon">{isi_buah}</g>'
    # keranjang mangga di bawah pohon + mangga jatuh
    s += ell(438, 540, 62, 12, "#000", 'opacity=".18"')
    for x, y, c in [(408, 502, "#ffb703"), (438, 494, "#ffd23f"), (468, 502, "#8ac926"),
                    (424, 512, "#fb8500"), (454, 512, "#ffb703")]:
        s += ell(x, y, 18, 22, c)
    s += poly([(392, 512), (486, 512), (470, 560), (408, 560)], "#b07a3f")
    for y in (526, 542):
        s += line(398, y, 480, y, "#7c4a26", 5)
    for x in (416, 439, 462):
        s += line(x, 514, x - 4, 558, "#7c4a26", 5)
    for x, y in [(330, 548), (604, 536), (648, 566)]:
        s += buah_mangga(x, y, .8, "#ffd23f")
    return s

# ---------- properti yang bergerak ----------
def tenda():
    s = ""
    for x in (742, 1236):
        s += rect(x, 330, 14, 190, "#8a5a34", 4)
    s += poly([(712, 336), (989, 238), (1266, 336)], "#f6ead2")
    for i in range(0, 6, 2):
        x0 = 712 + i * 92.3
        s += poly([(989, 238), (x0, 336), (x0 + 92.3, 336)], "#c0392b", 'opacity=".9"')
    s += poly([(712, 336), (1266, 336), (1266, 366), (712, 366)], "#c0392b")
    for i in range(9):
        s += circ(742 + i * 62, 366, 18, "#c0392b")
    # umbul-umbul segitiga warna-warni di tepi tenda
    for i in range(10):
        x = 730 + i * 56
        s += poly([(x, 372), (x + 30, 372), (x + 15, 404)],
                  ["#ffd23f", "#35a06b", "#ef6aa5", "#5ec8f2"][i % 4])
    for x in (790, 880, 1060, 1150):
        s += rect(x, 452, 16, 66, "#2e7d5b", 5) + rect(x - 4, 484, 52, 14, "#35a06b", 5)
        s += rect(x, 498, 11, 30, "#256b4c") + rect(x + 32, 498, 11, 30, "#256b4c")
    return f'<g id="tenda" opacity="0">{s}</g>'

def kursi_bawa():
    s = rect(-8, -118, 16, 66, "#2e7d5b", 5) + rect(-30, -66, 56, 14, "#35a06b", 5)
    s += rect(-26, -52, 11, 52, "#256b4c") + rect(14, -52, 11, 52, "#256b4c")
    return f'<g id="kursi_bawa" opacity="0">{s}</g>'

def tungku_satu(x, y):
    s = (poly([(x - 44, y), (x + 44, y), (x + 36, y - 62), (x - 36, y - 62)], "#b56545",
              f'stroke="{GARIS}" stroke-width="2.2"')
         + ell(x, y - 62, 38, 10, "#8a4630")
         + path(f"M{x-22} {y-8} Q{x} {y-44} {x+22} {y-8}Z", "#3a2a20")
         + path(f"M{x-13} {y-10} Q{x-4} {y-34} {x+2} {y-14} Q{x+10} {y-30} {x+13} {y-10}Z", "#fb8500")
         + ell(x, y - 78, 40, 13, "#5d6d7e") + rect(x - 40, y - 78, 80, 16, "#74879a", 6)
         + ell(x, y - 80, 34, 9, "#aebfd0") + circ(x, y - 92, 7, "#3a2a20"))
    for dx in (-18, 0, 18):
        s += (f'<path class="uap" d="M{x+dx} {y-100} q10 -22 0 -40 q-10 -18 0 -36" fill="none" '
              f'stroke="#ffffff" stroke-width="7" stroke-linecap="round" opacity=".65"/>')
    return s

def tungku():
    return "".join(f'<g id="tungku{i}" opacity="0">{tungku_satu(x, 668)}</g>'
                   for i, x in enumerate((788, 912, 1036, 1160)))

def keranjang_besar(x, y):
    s = ell(x, y + 52, 66, 12, "#000", 'opacity=".18"')
    isi = ""
    for dx, dy, c in [(-34, -14, "#ffb703"), (0, -24, "#ffd23f"), (34, -14, "#8ac926"),
                      (-17, -2, "#fb8500"), (18, -2, "#ffb703")]:
        isi += ell(x + dx, y + dy, 21, 26, c) + ell(x + dx - 7, y + dy - 9, 6, 10, "#fff", 'opacity=".4"')
    s += f'<g class="isi_keranjang">{isi}</g>'
    s += poly([(x - 58, y), (x + 58, y), (x + 44, y + 54), (x - 44, y + 54)], "#b07a3f",
              f'stroke="{GARIS}" stroke-width="2.2"')
    for dy in (18, 36):
        s += line(x - 54 + dy * .2, y + dy, x + 54 - dy * .2, y + dy, "#7c4a26", 5)
    for dx in (-28, 0, 28):
        s += line(x + dx, y + 2, x + dx * .8, y + 52, "#7c4a26", 5)
    return s

def keranjang_tiga():
    return "".join(f'<g id="keranjang{i}" opacity="0">{keranjang_besar(x, 612)}</g>'
                   for i, x in enumerate((430, 585, 740)))

def tangga():
    s = ""
    for dx in (0, 56):
        s += line(1010 + dx, 520, 1086 + dx, 268, "#a9743f", 15)
    for i in range(6):
        u = i / 5
        s += line(1018 + 70 * u, 492 - 202 * u, 1074 + 70 * u, 492 - 202 * u, "#c99a5b", 11)
    return f'<g id="tangga" opacity="0">{s}</g>'

def gergaji():
    s = (poly([(0, 0), (118, -16), (124, 4), (8, 22)], "#c7d0d8", f'stroke="{GARIS}" stroke-width="2"')
         + "".join(poly([(14 + i * 13, 20 - i * 1.6), (24 + i * 13, 20 - i * 1.6),
                         (19 + i * 13, 30 - i * 1.6)], "#9fb0bc") for i in range(8))
         + path("M-34 -8 L6 -4 L8 26 L-30 24 Q-42 8 -34 -8Z", "#8a5a34", f'stroke="{GARIS}" stroke-width="2.2"')
         + ell(-14, 9, 11, 8, "#5d3a20"))
    return f'<g id="gergaji" opacity="0">{s}</g>'

def tunggul_dan_log():
    rnd = random.Random(7)
    s = (path("M486 512 C492 478 494 452 492 428 L552 428 C550 456 554 484 560 512Z", "#6b4426",
              f'stroke="{GARIS}" stroke-width="2.2"')
         + ell(522, 428, 31, 10, "#e8cf9e") + ell(522, 428, 19, 6, "#c99a5b") + ell(522, 428, 8, 3, "#a9743f"))
    for x0 in (500, 514, 528, 542):
        s += f'<path d="M{x0} 508 C{x0-3} 480 {x0+3} 454 {x0} 432" fill="none" stroke="#4e331f" stroke-width="3" opacity=".6"/>'
    # batang roboh bertekstur + cabang patah + daun memanjang berserakan + buah
    s += (path("M548 486 C680 462 820 470 946 492 L940 524 C810 506 676 502 552 518Z", "#6b4426",
               f'stroke="{GARIS}" stroke-width="2.2"')
          + ell(946, 508, 12, 17, "#e8cf9e") + ell(946, 508, 7, 10, "#c99a5b"))
    for d in ["M600 486 C700 472 820 478 920 498", "M590 504 C700 492 820 496 925 512"]:
        s += f'<path d="{d}" fill="none" stroke="#4e331f" stroke-width="3.4" opacity=".6"/>'
    for (x0, y0), (x1, y1) in [((700, 478), (740, 430)), ((820, 482), (872, 440)), ((640, 484), (618, 442))]:
        s += line(x0, y0, x1, y1, "#5d3a20", 13)
    for cx, cy in [(640, 452), (760, 446), (880, 458), (700, 540), (850, 546), (600, 548)]:
        for i in range(14):
            s += daun_mangga(cx + rnd.gauss(0, 30), cy + rnd.gauss(0, 16),
                             rnd.uniform(38, 56), rnd.uniform(-170, 170),
                             rnd.choice(["#25934a", "#2fa653", "#35b45c"]))
    for x, y in [(660, 500), (800, 492), (905, 516), (720, 556)]:
        s += buah_mangga(x, y, .85, "#ffd23f")
    return f'<g id="roboh" opacity="0">{s}</g>'

def pagar_tiang():
    """Pagar batas per tiang supaya roboh satu-satu bergerak."""
    n = 10
    titik = []
    for i in range(n):
        u = i / (n - 1)
        titik.append((648 + 68 * u, 486 + 238 * u, 104 + 104 * u, 13 + 11 * u))
    s = ""
    for frac in (0.28, 0.68):
        pts = [(x, y - h * frac) for x, y, h, w in titik]
        d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
        s += f'<path id="rel{int(frac*100)}" d="{d}" fill="none" stroke="#a98a3f" stroke-width="13" stroke-linecap="round"/>'
    for i, (x, y, h, w) in enumerate(titik):
        isi = rect(x - w / 2, y - h, w, h, "#d9b45c", w / 2)
        isi += rect(x - w / 2, y - h, w * 0.38, h, "#eed488", w / 4)
        for frac in (0.25, 0.5, 0.75):
            isi += rect(x - w / 2, y - h * frac - 3, w, 6, "#b28c3a", 3)
        isi += ell(x, y + 4, w * 1.15, 7, "#000", 'opacity=".16"')
        s += f'<g id="tiang{i}">{isi}</g>'
    return s

def pintu_mbah():
    """Pintu rumah kiri yang bisa membuka/menutup pelan (engsel kiri)."""
    s = rect(268, 268, 92, 188, "#2e2018")                      # ruang gelap di dalam
    daun = rect(0, 0, 92, 188, "#7c4a26")
    daun += rect(13, 16, 66, 62, "#96633a", 4) + rect(13, 94, 66, 76, "#96633a", 4)
    daun += circ(74, 102, 7, "#f2c14e")
    s += f'<g id="pintu_mbah" transform="translate(268 268)">{daun}</g>'
    return s

def partikel():
    s = ""
    for i in range(14):   # daun jatuh memanjang berputar
        s += f'<g id="daun{i}" opacity="0">{daun_mangga(0, 0, 44, 0, "#35b45c" if i % 2 else "#ffd23f")}</g>'
    for i in range(10):   # serbuk gergaji
        s += circ(0, 0, 4, "#e8cf9e", f'id="serbuk{i}" opacity="0"')
    s += "".join(ell(x, 540, 76, 24, "#e8d9b0", 'class="debu" opacity="0"')
                 for x in (560, 720, 880))
    return s

# ---------- tokoh: depan (lengan/kaki digambar per frame) + samping (jalan) ----------
def badan_depan_mbah():
    return ('<g id="sepatu_mbah"></g><g id="rok_mbah"></g><g id="lengan_mbah"></g>')

def badan_depan_budi():
    s = '<g id="kaki_budi"></g>'
    s += path("M-62 -324 L62 -324 L68 -184 L20 -192 L2 -254 L-18 -192 L-64 -180Z",
              "#a99a6b", f'stroke="{GARIS}" stroke-width="2.4"')
    s += line(-62, -306, 62, -306, "#7d7049", 4, 'opacity=".6"')
    s += line(-48, -292, -34, -262, "#7d7049", 3.4, 'opacity=".6"')
    s += line(48, -292, 34, -262, "#7d7049", 3.4, 'opacity=".6"')
    s += '<g id="lengan_budi"></g>'
    return s

def lengan_samping(c, warna_baju):
    """Lengan bervolume tampak samping (tes jalan v2), ikut sendi rig."""
    kx, ky, _ = B.UKURAN[c['grup']]
    bawah = (
        B.P('M-17 -366 C-19 -330 -16 -300 -12 -276 L14 -276 C17 -305 18 -335 17 -366 '
            'Q0 -374 -17 -366Z', B.KU, 1.6)
        + B.N('M-17 -366 C-19 -330 -16 -300 -12 -276 L-2 -276 C-6 -305 -7 -338 -6 -370 '
              'Q-13 -372 -17 -366Z', '#8a5636', .38)
        + B.N('M9 -364 C11 -335 11 -305 9 -280 L14 -276 C17 -305 18 -335 17 -366 '
              'Q13 -368 9 -364Z', '#fff3d9', .5)
        + B.P('M-12 -278 L14 -278 C19 -266 19 -252 15 -243 Q12 -238 9 -244 Q7 -236 2 -241 '
              'Q0 -233 -5 -239 Q-9 -232 -12 -240 C-16 -252 -16 -266 -12 -278Z', B.KU, 1.6)
        + B.L('M9 -262 Q7 -252 9 -245 M2 -262 Q0 -252 2 -243 M-5 -262 Q-7 -252 -5 -244',
              '#9a653f', 1.7)
        + B.P('M13 -270 C20 -266 22 -258 18 -252 Q14 -248 12 -255 C11 -263 11 -268 13 -270Z', B.KU, 1.4))
    siku = B.sendi('siku', 0, -358, bawah)
    atas = (
        B.P('M-18 -410 L19 -410 C20 -392 19 -376 17 -362 Q0 -354 -17 -362 '
            'C-19 -378 -19 -394 -18 -410Z', B.KU, 1.6)
        + B.N('M-18 -410 L-7 -410 C-8 -392 -8 -376 -6 -364 Q-12 -361 -17 -362 '
              'C-19 -378 -19 -394 -18 -410Z', '#8a5636', .38)
        + B.P('M-24 -452 C-27 -430 -26 -412 -23 -396 Q0 -388 23 -396 '
              'C26 -416 25 -438 19 -454 Q0 -468 -24 -452Z', warna_baju, 1.7)
        + B.N('M-24 -452 C-27 -430 -26 -412 -23 -396 Q-13 -392 -6 -391 '
              'C-9 -414 -9 -438 -5 -460 Q-16 -462 -24 -452Z', '#000000', .22)
        + B.L('M-22 -402 Q0 -394 22 -402', '#000000', 2.2, .3))
    return (f'<g transform="scale({kx} {ky})">'
            + B.sendi('lengan', 0, -444, atas + siku) + '</g>')

def tokoh(i, kode, sudut):
    c = A.KARAKTER[kode]
    rig = B.rig(c, sudut, False, False).replace(' id="badan"', '')
    for n in ("bayangan", "rambut_belakang", "kepala", "wajah", "rambut_depan"):
        rig = rig.replace(f' id="{n}"', f' data-nama="{n}"')
    if sudut == "depan":
        for n in ("lengan_kanan", "lengan_kiri"):
            rig = rig.replace(f'<g data-bagian="{n}"', f'<g opacity="0" data-bagian="{n}"')
        lapisan = badan_depan_mbah() if kode == "16_tua" else badan_depan_budi()
    else:
        rig = rig.replace('<g data-bagian="lengan"',
                          '<g opacity="0" data-bagian="lengan_asli"', 1)
        warna = B.u("ungu") if kode == "16_tua" else "url(#p_garis)"
        lapisan = lengan_samping(c, warna)
    return f'<g id="luar{i}"><g id="p{i}">{rig}{lapisan}</g></g>'

PEMAIN = [
    {"karakter": "16_tua", "sudut": "depan", "x": 0, "aksi": [
        {"nama": "marah", "mulai": 0, "selesai": 5.95},
        {"nama": "kaget", "mulai": 14.78, "selesai": 16.7},
        {"nama": "kaget", "mulai": 22.08, "selesai": 24.2},
        {"nama": "senyum", "mulai": 24.2, "selesai": 40.3},
        {"nama": "marah", "mulai": 40.3, "selesai": 48.9},
        {"nama": "geleng", "mulai": 47.95, "selesai": 48.9},
        {"nama": "sedih", "mulai": 54.8, "selesai": 61.4}]},
    {"karakter": "34_bapak", "sudut": "depan", "x": 0, "aksi": [
        {"nama": "sedih", "mulai": 0, "selesai": 46.5},
        {"nama": "bicara", "mulai": 46.52, "selesai": 48.10},
        {"nama": "sedih", "mulai": 48.1, "selesai": 61.4}]},
    {"karakter": "16_tua", "sudut": "samping", "x": 0, "aksi": [
        {"nama": "sedih", "mulai": 48.9, "selesai": 61.4},
        {"nama": "senyum", "mulai": 24.2, "selesai": 40.3}]},
    {"karakter": "34_bapak", "sudut": "samping", "x": 0, "aksi": [
        {"nama": "sedih", "mulai": 40.3, "selesai": 46.5}]},
]

def halaman():
    s = rect(0, 0, W, Hh, "#5ec8f2") + rect(0, 0, W, 300, "#79d4f7")
    sinar = "".join(line(58, 0, 86, 0, "#ffd93b", 9,
                         f'transform="rotate({a} 0 0)" opacity=".8"') for a in range(0, 360, 30))
    s += ('<g id="matahari"><g id="sinar">' + sinar + "</g>"
          + circ(0, 0, 62, "#ffe873", 'opacity=".45"') + circ(0, 0, 46, "#ffd93b") + "</g>")
    s += '<g id="awan">'
    for cx, cy, sc in [(150, 84, 1), (1040, 150, .8), (620, 66, .65)]:
        for dx, dy, r in [(-58, 10, 34), (0, -8, 46), (58, 10, 36), (0, 16, 42)]:
            s += circ(cx + dx * sc, cy + dy * sc, r * sc, "#ffffff")
    s += "</g>"
    s += path("M0 470 C180 408 330 438 520 458 C760 482 980 420 1280 452 L1280 520 L0 520 Z", "#7cc46a")
    s += poly([(0, 478), (648, 478), (716, 720), (0, 720)], "#58b368")
    s += poly([(648, 478), (1280, 478), (1280, 720), (716, 720)], "#e8d9b0")
    for i in range(5):
        s += line(676 + i * 8, 516 + i * 48, 1280, 516 + i * 48, "#cdbb8d", 4, 'opacity=".6"')
    for i in range(6):
        s += line(800 + i * 92, 486, 770 + i * 92, 720, "#cdbb8d", 4, 'opacity=".6"')
    s += poly([(286, 478), (356, 478), (392, 720), (236, 720)], "#e6d7ae")
    for i in range(4):
        s += ell(318, 528 + i * 54, 44 - i * 3, 13, "#cbb98f")
    for x, y in [(70, 560), (150, 626), (96, 682), (520, 640), (576, 690), (180, 520)]:
        for dx in (-14, 0, 14):
            s += path(f"M{x+dx} {y} Q{x+dx+6} {y-30} {x+dx+16} {y-38} Q{x+dx+8} {y-14} {x+dx+8} {y} Z", "#2e9e4f")
    for x, y, c in [(120, 592, "#ef6aa5"), (206, 668, "#ffd23f"), (556, 604, "#ef6aa5"), (84, 646, "#ffffff")]:
        for dx, dy in [(-9, 0), (9, 0), (0, -9), (0, 9)]:
            s += circ(x + dx, y + dy, 8, c)
        s += circ(x, y, 6, "#ffb703")
    s += rumah_kiri() + rumah_kanan() + pintu_mbah()
    s += tenda() + tangga()
    s += f'<g id="pohon">{pohon_detail()}</g>'
    s += tunggul_dan_log()
    s += pagar_tiang()
    s += tungku() + keranjang_tiga() + kursi_bawa() + partikel()
    s += ell(360, 692, 104, 15, "#14532d", 'id="bayang0" opacity=".30"')
    s += ell(845, 698, 108, 15, "#7c5a2e", 'id="bayang1" opacity=".30"')
    s += (tokoh(2, "16_tua", "samping") + tokoh(3, "34_bapak", "samping")
          + tokoh(0, "16_tua", "depan") + tokoh(1, "34_bapak", "depan") + gergaji())
    s += rect(0, 0, W, Hh, "#ffb703", 'id="hangat" opacity="0"')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" width="{W}" height="{Hh}">'
           + B.defs + B.defs_c + B.defs_r + B.filt
           + f'<g id="kamera">{s}</g>'
           + '<g id="subtitle"></g></svg>')
    return '<body style="margin:0">' + svg + "</body>"

# ---------- pose lengan berakting, berganti tiap kalimat ----------
# (siku_kanan, pergelangan_kanan, siku_kiri, pergelangan_kiri) koordinat lokal
POSE_MBAH = {
    "tunjuk":   ((94, -454), (140, -514), (-80, -350), (-69, -300)),
    "pinggang": ((96, -360), (52, -306), (-96, -360), (-52, -306)),
    "tutup_mulut": ((70, -390), (22, -516), (-70, -390), (-22, -516)),
    "tangan_atas": ((104, -500), (136, -616), (-104, -500), (-136, -616)),
    "ukur_batang": ((124, -428), (196, -438), (-124, -428), (-196, -438)),
    "raih":     ((92, -502), (116, -624), (-80, -350), (-69, -300)),
    "masuk_keranjang": ((66, -362), (-28, -302), (-80, -350), (-69, -300)),
    "hitung":   ((92, -424), (124, -524), (-80, -350), (-69, -300)),
    "dada":     ((84, -352), (8, -432), (-80, -350), (-69, -300)),
    "bawah":    ((82, -352), (72, -258), (-82, -352), (-72, -258)),
    "sentuh":   ((92, -344), (136, -176), (-82, -352), (-72, -258)),
}
POSE_BUDI = {
    "gergaji":  ((4, -402), (-92, -386), (-102, -392), (-154, -380)),
    "bawa":     ((92, -362), (114, -278), (-92, -362), (-114, -278)),
    "dorong":   ((18, -432), (-84, -442), (-64, -432), (-146, -442)),
    "lap_keringat": ((112, -502), (42, -592), (-82, -352), (-72, -258)),
    "angkat_bahu": ((122, -424), (154, -504), (-122, -424), (-154, -504)),
    "dada":     ((92, -352), (2, -434), (-82, -352), (-72, -258)),
    "garuk":    ((114, -492), (66, -558), (-106, -370), (-60, -320)),
    "genggam":  ((82, -352), (12, -282), (-82, -352), (-12, -282)),
    "pegang_tangga": ((102, -482), (124, -584), (-24, -402), (-92, -362)),
    "tunjuk_tenda": ((112, -472), (176, -524), (-82, -352), (-72, -258)),
    "bawah":    ((82, -352), (72, -258), (-82, -352), (-72, -258)),
}
# (waktu mulai pose, nama pose); blend 0,4 dtk sebelum waktu itu
LINI_MBAH = [(0, "tunjuk"), (6.0, "pinggang"), (10.8, "bawah"), (14.78, "tutup_mulut"),
             (16.76, "pinggang"), (18.78, "tunjuk"), (22.08, "tangan_atas"),
             (24.26, "ukur_batang"), (28.44, "ukur_batang"), (30.0, "raih"),
             (32.86, "hitung"), (34.44, "bawah"), (40.38, "tunjuk"), (43.68, "dada"),
             (45.34, "tunjuk"), (47.95, "bawah"), (54.8, "bawah"), (58.74, "sentuh")]
LINI_BUDI = [(0, "gergaji"), (5.95, "bawa"), (8.3, "tunjuk_tenda"), (10.8, "bawa"),
             (14.78, "dorong"), (16.76, "bawa"), (18.4, "lap_keringat"),
             (18.78, "gergaji"), (22.54, "tangan_atas_budi"), (24.2, "bawah"),
             (40.38, "bawah"), (43.68, "garuk"), (45.34, "dada"),
             (46.52, "angkat_bahu"), (48.94, "pegang_tangga"), (54.8, "genggam")]
POSE_BUDI["tangan_atas_budi"] = ((104, -500), (136, -616), (-104, -500), (-136, -616))

def pose_lini(t, lini, poses):
    kini = lini[0][1]
    for i, (waktu, nama) in enumerate(lini):
        if t >= waktu:
            kini = nama
            if i + 1 < len(lini) and lini[i + 1][0] - 0.4 <= t < lini[i + 1][0]:
                u = ramp(t, lini[i + 1][0] - 0.4, lini[i + 1][0])
                a, b = poses[nama], poses[lini[i + 1][1]]
                return tuple((campur(a[j][0], b[j][0], u), campur(a[j][1], b[j][1], u))
                             for j in range(4))
    return poses[kini]

def gambar_lengan(pose, bahu_r, bahu_l, warna_atas, warna_bawah, keranjang_kiri=False):
    """Dua lengan bervolume dari sendi bahu-siku-pergelangan + telapak berjari."""
    s = ""
    for bahu, siku, gelang, sisi in [(bahu_r, pose[0], pose[1], 1), (bahu_l, pose[2], pose[3], -1)]:
        if keranjang_kiri and sisi < 0:
            s += keranjang((gelang[0], gelang[1] + 96))
        s += ruas(bahu, siku, 20, 15, warna_atas, sisi=sisi)
        s += ruas(siku, gelang, 15, 11, warna_bawah, sisi=sisi)
        s += telapak(gelang, 14, 16, putar=sisi * 24)
        for dx in (-9, -3, 3, 9):
            s += line(gelang[0] + dx, gelang[1] + 8, gelang[0] + dx, gelang[1] + 26, "#9a653f", 3.4)
    return s

def rok_mbah_svg(ayun):
    s = path(f"M-60 -84 C-34 -66 24 -62 60 -78 L{66+ayun:.0f} -20 C{42+ayun:.0f} -4 {-38+ayun:.0f} -2 {-62+ayun:.0f} -18Z", "#73502f")
    s += f'<path d="M{-62+ayun:.0f} -18 C{-38+ayun:.0f} -2 {42+ayun:.0f} -4 {66+ayun:.0f} -20" fill="none" stroke="{GARIS}" stroke-width="2.2"/>'
    s += line(-38, -74, -44 + ayun, -22, "#4e331f", 3, 'opacity=".55"')
    s += line(2, -68, ayun, -16, "#4e331f", 3, 'opacity=".55"')
    s += line(40, -72, 46 + ayun, -22, "#8a6238", 3, 'opacity=".6"')
    return s

def kaki_budi_svg(angkat_kiri, angkat_kanan, lebar=0):
    """Kaki depan melangkah: paha-betis-sepatu, angkat bergantian."""
    s = ""
    for hip, angkat, sisi in [((-26, -196), angkat_kiri, -1), ((24, -196), angkat_kanan, 1)]:
        lutut = (hip[0] + sisi * (6 + lebar) + angkat * 26, -106 - angkat * 34)
        tumit = (hip[0] + sisi * (12 + lebar) + angkat * 10, -26 - angkat * 62)
        s += ruas(hip, lutut, 18, 14, B.KU, sisi=sisi, garis='#8a6a4f')
        s += ruas(lutut, tumit, 14, 11, B.KU, sisi=sisi, garis='#8a6a4f')
        s += sepatu((tumit[0] + 4, tumit[1] + 26), arah=sisi, putar=angkat * 26 * sisi)
    return s

# ---------- posisi tokoh per waktu ----------
def posisi(t):
    """x, terlihat, arah hadap untuk depan/samping kedua tokoh."""
    mbah_depan_x = kunci(t, [(0, 360), (24.2, 400), (29.95, 430), (34.35, 430),
                             (40.3, 360), (48.9, 360), (61.4, 360)])
    mbah_depan = dalam(t, [(0, 10.75), (14.7, 34.35), (40.3, 48.9)])
    mbah_samping_x = kunci(t, [(10.75, 430), (13.2, 348), (34.35, 430), (36.6, 352),
                               (37.05, 430), (39.8, 742), (48.9, 392), (51.5, 348),
                               (54.8, 352), (58.6, 452), (61.4, 452)])
    mbah_samping = dalam(t, [(10.75, 14.7), (34.35, 40.3), (48.9, 61.4)])
    mbah_arah = -1 if dalam(t, [(10.75, 14.7), (34.35, 37.05), (48.9, 54.8)]) else 1
    budi_depan_x = kunci(t, [(0, 648), (14.78, 762), (18.78, 648), (40.3, 762),
                             (54.8, 845), (61.4, 845)])
    budi_depan = dalam(t, [(3.3, 5.95), (14.7, 16.76), (18.78, 24.2),
                           (40.3, 48.9), (54.8, 61.4)])
    budi_samping_x = kunci(t, [(0, 806), (3.3, 656), (5.95, 752), (8.3, 952),
                               (10.75, 952), (12.5, 762), (14.7, 706),
                               (16.76, 1130), (18.7, 928), (40.3, 902), (43.26, 764),
                               (48.9, 824), (51.84, 982), (54.8, 982)])
    budi_samping = dalam(t, [(0, 3.3), (5.95, 14.7), (16.76, 18.78),
                             (40.3, 43.26), (48.9, 54.8)])
    budi_arah = -1 if dalam(t, [(0, 3.3), (10.75, 14.7), (16.76, 18.78), (40.3, 43.26)]) else 1
    # sedang berjalan? (untuk langkah kaki + ayun lengan + bob)
    jalan_m = dalam(t, [(10.75, 13.2), (34.35, 36.6), (37.05, 39.8), (48.9, 51.5), (54.8, 58.6)])
    jalan_b = dalam(t, [(0, 3.3), (5.95, 8.3), (10.75, 14.7), (16.76, 18.7),
                        (40.3, 43.26), (48.9, 51.84)])
    return dict(mbah_depan_x=mbah_depan_x, mbah_depan=mbah_depan,
                mbah_samping_x=mbah_samping_x, mbah_samping=mbah_samping, mbah_arah=mbah_arah,
                budi_depan_x=budi_depan_x, budi_depan=budi_depan,
                budi_samping_x=budi_samping_x, budi_samping=budi_samping, budi_arah=budi_arah,
                jalan_m=jalan_m, jalan_b=jalan_b)

# ---------- kamera: 22 potongan, sudut/jarak berubah, pan ikut jalan ----------
# (mulai, selesai, cx0, cy0, skala0, cx1, cy1, skala1, ikut) ikut: m/b/None
SHOT = [
    (0,     3.3,   760, 420, 1.08, 640, 420, 1.08, "b"),    # wide pan ikut Budi ke pohon
    (3.3,   5.95,  560, 430, 1.85, 545, 425, 2.00, None),   # close-up gergaji+batang
    (5.95,  8.3,   930, 430, 1.28, 950, 425, 1.38, None),   # medium tenda berdiri
    (8.3,   10.75, 952, 420, 1.55, 952, 405, 1.68, None),   # medium-close Budi jam sembilan
    (10.75, 14.7,  430, 420, 1.02, 760, 420, 1.02, None),   # wide montage tiga jam pan
    (14.7,  16.76, 700, 515, 1.45, 695, 525, 1.55, None),   # medium pagar roboh
    (16.76, 18.78, 1080, 540, 1.35, 920, 540, 1.35, "b"),   # pan ikut tungku dipindah
    (18.78, 22.08, 560, 435, 1.95, 548, 428, 2.10, None),   # close-up gergaji lagi
    (22.08, 24.2,  640, 405, 1.04, 650, 410, 1.10, None),   # wide pohon tumbang
    (24.2,  26.6,  470, 380, 1.35, 478, 385, 1.44, None),   # medium kilas balik pohon+Mbah
    (26.6,  29.95, 500, 430, 1.65, 508, 435, 1.78, None),   # close batang diukur tangan
    (29.95, 34.35, 520, 400, 1.38, 525, 455, 1.42, None),   # tilt kanopi -> keranjang
    (34.35, 37.05, 430, 470, 1.45, 380, 470, 1.45, "m"),    # pan ikut keranjang disimpan
    (37.05, 40.3,  560, 480, 1.32, 700, 480, 1.32, "m"),    # pan ikut dibagikan ke tetangga
    (40.3,  43.26, 820, 440, 1.40, 760, 440, 1.40, "b"),    # pan ikut Budi masuk bawa gergaji
    (43.26, 46.5,  560, 430, 1.06, 565, 428, 1.14, None),   # two-shot keponakan
    (46.5,  47.95, 762, 365, 1.95, 762, 360, 2.08, None),   # close-up dialog Pak Budi
    (47.95, 48.9,  360, 365, 1.95, 360, 360, 2.08, None),   # close-up reaksi Mbah
    (48.9,  51.84, 430, 450, 1.22, 400, 450, 1.30, "m"),    # medium Mbah ke pintu
    (51.84, 54.8,  950, 440, 1.42, 958, 432, 1.52, None),   # medium tangga dipinjam
    (54.8,  58.7,  430, 470, 1.40, 470, 470, 1.40, "m"),    # pan ikut Mbah ke tunggul
    (58.7,  61.4,  500, 465, 1.80, 600, 425, 1.06, None),   # close tunggul -> tarik wide
]

def kamera(t, pos):
    for a, b, cx0, cy0, s0, cx1, cy1, s1, ikut in SHOT:
        if a <= t < b or (t >= SHOT[-1][1] and b == SHOT[-1][1]):
            u = clamp((t - a) / (b - a))
            ue = u * u * (3 - 2 * u) * 0.8 + u * 0.2
            cx, cy, sk = campur(cx0, cx1, ue), campur(cy0, cy1, ue), campur(s0, s1, ue)
            if ikut == "m":
                cx = campur(cx, pos["mbah_samping_x"] + 40, 0.75)
            elif ikut == "b":
                cx = campur(cx, pos["budi_samping_x"], 0.7)
            cx = max(640 / sk, min(1280 - 640 / sk, cx))
            cy = max(360 / sk, min(720 - 360 / sk, cy))
            return cx, cy, sk
    return 640, 400, 1.0

# ---------- keadaan per waktu: setiap ucapan = kejadian bergerak ----------
def keadaan(t):
    pos = posisi(t)
    memori = 24.2 <= t < 40.3
    st = {}
    cx, cy, sk = kamera(t, pos)
    st["kamera"] = f"translate(640 360) scale({sk:.3f}) translate({-cx:.1f} {-cy:.1f})"
    # matahari bergerak jam enam -> sembilan, lanjut montage tiga jam, sinar berputar
    u_sun = kunci(t, [(0, 0), (10.75, 0.72), (14.7, 1.0), (61.4, 1.0)])
    st["matahari"] = f"translate({campur(150, 1148, u_sun):.0f} {campur(168, 86, math.sin(u_sun * math.pi / 2)):.0f})"
    st["sinar"] = f"rotate({t * 14 % 360:.0f})"
    st["awan"] = f"translate({(t * 9) % 90 - 45:.0f} 0)"
    # tenda berdiri pada kata hajatan (tiang naik), hilang kilas balik & sesudahnya
    tenda_u = ramp(t, 6.84, 7.6) * (1 - ramp(t, 23.6, 24.2)) * (1 - ramp(t, 40.0, 40.3)) if t < 48.9 else 0
    goyang_tenda = math.sin(t * 2.2) * 0.6
    st["tenda"] = [round(tenda_u, 3),
                   f"translate(989 520) rotate({goyang_tenda:.2f}) scale({0.55 + 0.45 * tenda_u:.3f} {0.25 + 0.75 * tenda_u:.3f}) translate(-989 -520)"]
    # kursi dibawa Budi berjalan ke tenda
    kursi = dalam(t, [(5.95, 8.3)])
    st["kursi_bawa"] = [1 if kursi else 0,
                        f"translate({pos['budi_samping_x'] + 66:.0f} {612 + math.sin(t * 2 * math.pi * 1.4) * 5:.0f})"]
    # empat tungku dipindahkan satu-satu bergerak masuk, uap naik berputar
    for i in range(4):
        masuk = ramp(t, 16.76 + i * 0.42, 18.1 + i * 0.42)
        tetap = 1 - ramp(t, 23.6, 24.2)
        bob = math.sin(t * 9 + i) * 4 * masuk * (1 - masuk) * 4
        st[f"tungku{i}"] = [round(masuk * tetap, 3),
                            f"translate({(1 - masuk) * 460:.0f} {bob:.0f})"]
    st["uap"] = t
    # pagar roboh per tiang berurutan pada kata dirobohkan, kilas balik tegak lagi
    for i in range(10):
        jatuh = ramp(t, 15.34 + i * 0.11, 15.95 + i * 0.11) if t < 24.2 else (0.0 if memori else 1.0)
        u = i / 9
        bx, by = 648 + 68 * u, 486 + 238 * u
        pantul = math.sin(clamp(jatuh) * math.pi) * -4 if 0 < jatuh < 1 else 0
        st[f"tiang{i}"] = f"rotate({jatuh * 80 + pantul:.1f} {bx:.0f} {by:.0f})"
    rel = 0 if (15.34 <= t < 24.2 or t >= 40.3) else 1
    if memori:
        rel = 1
    st["rel"] = rel
    # pohon: digergaji bergetar, miring, tumbang fisik berakselerasi + pantul
    gergaji_aktif = dalam(t, [(3.3, 5.95), (18.78, 22.08)])
    getar = math.sin(t * 34) * 1.1 if gergaji_aktif else 0
    goyang_daun = math.sin(t * 1.7) * 0.55 + math.sin(t * 2.9) * 0.25
    if t < 22.08:
        miring = 3.5 * ramp(t, 4.54, 5.95) * (1 - ramp(t, 5.95, 6.84)) + 5 * ramp(t, 21.2, 22.08)
        roboh_pohon = 0.0
    elif t < 24.2:
        u = clamp((t - 22.08) / 1.25)
        miring = 5 + 76 * u * u
        if u >= 1:
            miring -= 3.5 * math.exp(-(t - 23.33) * 5) * abs(math.sin((t - 23.33) * 14))
        roboh_pohon = ramp(t, 23.3, 24.0)
    elif memori:
        miring, roboh_pohon = 0.0, 0.0
    else:
        miring, roboh_pohon = 81.0, 1.0
    st["pohon"] = [round(1 - roboh_pohon, 3),
                   f"rotate({miring + getar + goyang_daun:.2f} 520 508)"]
    st["roboh"] = [round(roboh_pohon, 3), ""]
    # buah tumbuh membesar pada kata berbuah
    buah_sk = 0.55 + 0.45 * ramp(t, 30.38, 31.64) if memori else 1.0
    st["buah_pohon"] = f"translate(520 250) scale({buah_sk:.3f}) translate(-520 -250)"
    st["hangat"] = [round(0.13 * ramp(t, 24.2, 25.0) * (1 - ramp(t, 39.6, 40.3)), 3), ""]
    # pintu Mbah: terbuka, ditutup pelan (montage & sesudah dialog), dibuka lagi penutup
    pintu = kunci(t, [(0, 0.16), (12.9, 0.16), (14.7, 1.0), (24.2, 1.0), (34.35, 0.16),
                      (36.6, 0.16), (37.4, 1.0), (48.9, 0.16), (52.2, 0.16),
                      (54.8, 1.0), (55.5, 0.16), (61.4, 0.16)])
    st["pintu_mbah"] = f"translate(268 268) scale({pintu:.3f} 1)"
    # tiga keranjang: terisi saat memetik, satu disimpan ke pintu, dua dibagikan
    for i in range(3):
        muncul = ramp(t, 32.0 + i * 0.55, 32.5 + i * 0.55)
        dx = dy = 0.0
        if i == 0 and t >= 34.35:      # dibawa Mbah berjalan ke pintu rumahnya
            dx = pos["mbah_samping_x"] + 66 - 430
            dy = -34 + math.sin(t * 2 * math.pi * 1.35) * 5
            muncul *= 1 - ramp(t, 36.3, 36.9)
        elif i == 1 and t >= 37.05:    # dibawa Mbah berjalan ke tetangga
            dx = pos["mbah_samping_x"] + 70 - 585
            dy = -34 + math.sin(t * 2 * math.pi * 1.35) * 5
        elif i == 2 and t >= 37.66:    # digeser menyusul ke halaman tetangga
            dx = 330 * ramp(t, 37.66, 39.4)
        if t >= 40.3:
            muncul = 0
        st[f"keranjang{i}"] = [round(muncul, 3), f"translate({dx:.0f} {dy:.0f})"]
    st["isi_keranjang"] = round(ramp(t, 30.0, 33.6), 3)
    # gergaji di tangan Pak Budi: berjalan, menggergaji maju-mundur, dibawa masuk
    if gergaji_aktif:
        ayun = math.sin(t * 2 * math.pi * 2.6) * 26
        st["gergaji"] = [1, f"translate({560 + ayun:.0f} 452) rotate(172)"]
    elif dalam(t, [(0, 3.3)]):
        st["gergaji"] = [1, f"translate({pos['budi_samping_x'] - 96:.0f} 500) rotate(196)"]
    elif dalam(t, [(40.3, 43.26)]):
        st["gergaji"] = [1, f"translate({pos['budi_samping_x'] - 96:.0f} 500) rotate(196)"]
    elif dalam(t, [(43.26, 46.5)]):
        st["gergaji"] = [round(1 - ramp(t, 45.6, 46.2), 3), "translate(660 560) rotate(178)"]
    else:
        st["gergaji"] = [0, ""]
    # tangga dipinjam: dibawa berjalan lalu disandarkan, Budi naik selangkah
    if dalam(t, [(48.9, 51.84)]):
        st["tangga"] = [1, f"translate({pos['budi_samping_x'] - 1040:.0f} 96) rotate(64 1040 400)"]
    elif dalam(t, [(51.84, 54.8)]):
        sandar = ramp(t, 51.84, 52.6)
        st["tangga"] = [1, f"translate({(1 - sandar) * -60:.0f} {(1 - sandar) * 60:.0f}) rotate({(1 - sandar) * 30:.0f} 1040 400)"]
    else:
        st["tangga"] = [0, ""]
    st["debu"] = round(0.55 * max(denyut(t, 15.6, 16.9), denyut(t, 23.1, 24.4)), 3)
    # daun jatuh: saat digergaji, saat tumbang, memetik, penutup
    daun = []
    for i in range(14):
        op, x, y, putar = 0, 0, 0, 0
        for a, b, x0, y0 in [(4.54, 7.0, 470, 300), (22.3, 25.6, 430, 220),
                             (30.0, 33.6, 450, 300), (56.5, 61.4, 470, 320)]:
            if a <= t < b:
                u = ((t - a) / (b - a) + i * 0.09) % 1.0
                op = round(0.95 * (1 - u), 2)
                x = x0 + i * 34 + math.sin(t * 3 + i * 1.7) * 30
                y = y0 + u * 300
                putar = (t * 160 + i * 47) % 360
        daun.append([op, round(x), round(y), round(putar)])
    st["daun"] = daun
    # serbuk gergaji beterbangan di titik potong batang
    serbuk = []
    for i in range(10):
        if gergaji_aktif:
            u = (t * 2.2 + i * 0.13) % 1.0
            serbuk.append([round(0.9 * (1 - u), 2), round(548 + u * 66 + math.sin(i * 7) * 10),
                           round(452 + u * 74)])
        else:
            serbuk.append([0, 0, 0])
    st["serbuk"] = serbuk
    # ----- tokoh depan: pose lengan per kalimat + osilasi kejadian -----
    pose_m = [list(p) for p in pose_lini(t, LINI_MBAH, POSE_MBAH)]
    if dalam(t, [(30.0, 32.86)]):      # memetik: raih-turun berulang ke keranjang
        u = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 0.85)
        pose_m[0] = [campur(66, 92, u), campur(-362, -502, u)]
        pose_m[1] = [campur(-28, 116, u), campur(-302, -624, u)]
    pose_m[1][1] += math.sin(t * 2 * math.pi * 1.6) * 7 * denyut(t, 4.54, 5.95)   # jab menunjuk
    pose_m[1][1] += math.sin(t * 2 * math.pi * 1.4) * 6 * denyut(t, 32.86, 34.0)   # menghitung
    st["lengan_mbah"] = gambar_lengan(pose_m, (40, -420), (-40, -420),
                                      B.u("ungu"), B.u("ungu"),
                                      keranjang_kiri=dalam(t, [(0, 10.75), (24.2, 34.35), (40.3, 48.9)]))
    ayun_rok = math.sin(t * 2 * math.pi * 1.35) * 7 if pos["jalan_m"] else math.sin(t * 1.8) * 2.5
    st["rok_mbah"] = rok_mbah_svg(ayun_rok)
    langkah_m = math.sin(t * 2 * math.pi * 1.35)
    st["sepatu_mbah"] = (sepatu((-44 + langkah_m * 8, 1 - max(0, langkah_m) * 14), arah=-1)
                         + sepatu((54 - langkah_m * 8, 3 - max(0, -langkah_m) * 14), arah=1))
    pose_b = [list(p) for p in pose_lini(t, LINI_BUDI, POSE_BUDI)]
    if gergaji_aktif:                  # lengan menggergaji maju-mundur
        ayun = math.sin(t * 2 * math.pi * 2.6) * 30
        pose_b[0][0] += ayun * 0.5; pose_b[1][0] += ayun
        pose_b[2][0] += ayun * 0.5; pose_b[3][0] += ayun
    if dalam(t, [(46.52, 47.95)]):     # shrug dialog berdenyut
        pose_b[1][1] += math.sin(t * 2 * math.pi * 1.8) * 9
        pose_b[3][1] += math.sin(t * 2 * math.pi * 1.8) * 9
    st["lengan_budi"] = gambar_lengan(pose_b, (56, -442), (-56, -442),
                                      "url(#p_garis)", B.KU)
    lompat_mundur = denyut(t, 22.54, 23.3)
    angkat_l = max(0, math.sin(t * 2 * math.pi * 1.35)) * (0.85 if pos["jalan_b"] else 0)
    angkat_r = max(0, -math.sin(t * 2 * math.pi * 1.35)) * (0.85 if pos["jalan_b"] else 0)
    if dalam(t, [(14.7, 16.76)]):      # kuda-kuda mendorong pagar
        angkat_l, angkat_r = 0.25, 0.0
    st["kaki_budi"] = kaki_budi_svg(angkat_l + lompat_mundur * 0.7,
                                    angkat_r + lompat_mundur * 0.7,
                                    lebar=16 if dalam(t, [(14.7, 16.76)]) else 0)
    # ----- transform tokoh + bayangan mengikuti -----
    bob_m = -5 * abs(math.cos(t * 2 * math.pi * 1.35)) if pos["jalan_m"] else 0
    bob_b = -5 * abs(math.cos(t * 2 * math.pi * 1.35)) if pos["jalan_b"] else 0
    masuk_pintu_m = 1 - 0.85 * max(ramp(t, 13.2, 13.9) * (1 - ramp(t, 14.4, 14.7)),
                                   ramp(t, 51.5, 52.2) * (1 - ramp(t, 54.8, 55.5)))
    st["luar0"] = [1 if pos["mbah_depan"] else 0,
                   f"translate({pos['mbah_depan_x']:.0f} {686 - 672 * 0.70:.1f}) scale(0.70)"]
    st["luar2"] = [round(masuk_pintu_m, 3) if pos["mbah_samping"] else 0,
                   f"translate({pos['mbah_samping_x']:.0f} {686 - 672 * 0.70 + bob_m:.1f}) scale({0.70 * pos['mbah_arah']} 0.70)"]
    naik_tangga = -34 * ramp(t, 52.96, 53.86) * (1 - ramp(t, 54.2, 54.8))
    st["luar1"] = [1 if pos["budi_depan"] else 0,
                   f"translate({pos['budi_depan_x'] + lompat_mundur * 46:.0f} {692 - 672 * 0.73 - lompat_mundur * 26:.1f}) scale(0.73)"]
    st["luar3"] = [1 if pos["budi_samping"] else 0,
                   f"translate({pos['budi_samping_x']:.0f} {692 - 672 * 0.73 + bob_b + naik_tangga:.1f}) scale({0.73 * pos['budi_arah']} 0.73)"]
    st["bayang0"] = pos["mbah_depan_x"] if pos["mbah_depan"] else pos["mbah_samping_x"]
    st["bayang1"] = pos["budi_depan_x"] if pos["budi_depan"] else pos["budi_samping_x"]
    # ----- pose rig wajah/kepala + langkah samping -----
    poses = []
    for i, p in enumerate(PEMAIN):
        v = dict(A.pose(p, i, t, DUR), balik=1, x=0)
        if i == 0:
            v.update(condong=2.6, kepala=4.5, toleh=1.3, tunduk=0.05, mata=1.05)
            if memori:
                v.update(condong=1.2, kepala=2.0, toleh=0.7, tunduk=0.0)
            if t >= 54.8:
                v.update(condong=3.4, kepala=3.0, toleh=0.9, tunduk=0.55)
        elif i == 1:
            v.update(condong=-2.4, kepala=-5, toleh=-1.3, tunduk=0.45)
            if 46.5 <= t < 48.9:
                v.update(condong=-1.2, kepala=-2.5, tunduk=0.12)
            if t >= 54.8:
                v.update(condong=-3.2, kepala=-6, tunduk=0.75)
        else:
            jalan = pos["jalan_m"] if i == 2 else pos["jalan_b"]
            if jalan:
                u = t + i * 0.35
                ayun = math.sin(u * 2 * math.pi * 1.35)
                maju = math.cos(u * 2 * math.pi * 1.35)
                v["kaki_dekat"] = 24 * ayun
                v["kaki_jauh"] = -24 * ayun
                v["lutut_dekat"] = 44 * max(0, maju)
                v["lutut_jauh"] = 44 * max(0, -maju)
                v["lengan"] = -20 * ayun          # lengan lawan kaki
                v["siku"] = 22 - 12 * ayun
                v["y"] = v.get("y", 0) - 3.5 * abs(maju)
            if i == 2 and t >= 58.7:              # membungkuk menyentuh tunggul
                v.update(condong=9, kepala=8, tunduk=0.8, lengan=52, siku=6)
            if i == 3 and dalam(t, [(51.84, 54.8)]):
                v.update(lengan=64, siku=18)      # memegang tangga
        poses.append(v)
    st["poses"] = poses
    st["subtitle"] = subtitle(t)
    return st

# ---------- subtitle karaoke kata berjalan ala RISATO/Pak Hendra ----------
KOREKSI = {"Tagi": "Pagi", "direbohkan,": "dirobohkan,", "9.": "sembilan.",
           "27": "27", "-olah": "-olah"}
def muat_baris():
    kata = json.loads(KATA_FILE.read_text(encoding="utf-8"))
    bersih = []
    for k in kata:
        k = dict(k, w=KOREKSI.get(k["w"], k["w"]))
        if k["w"].startswith("-") and bersih:
            bersih[-1]["w"] += k["w"]
            bersih[-1]["e"] = k["e"]
        else:
            bersih.append(k)
    kalimat, kini = [], []
    for k in bersih:
        kini.append(k)
        if k["w"].endswith("."):
            kalimat.append(kini); kini = []
    if kini:
        kalimat.append(kini)
    baris = []
    for kal in kalimat:
        kini = []
        for k in kal:
            kini.append(k)
            if len(kini) >= 8 or (k["w"].endswith(",") and len(kini) >= 5):
                baris.append(kini); kini = []
        if kini:
            baris.append(kini)
    return baris

BARIS = muat_baris()

def subtitle(t):
    for baris in BARIS:
        if baris[0]["s"] - 0.15 <= t <= baris[-1]["e"] + 0.35:
            return [[k["w"], 1 if k["s"] <= t <= k["e"] + 0.08 else 0] for k in baris]
    return []

JS_POSE = A.JS.replace(
    "el.setAttribute('transform', `translate(${v.x} ${672 + v.y}) scale(${v.balik} 1)`);",
    "el.setAttribute('transform', `translate(${v.x} ${672 + v.y}) rotate(${v.condong || 0}) scale(${v.balik} 1)`);")
JS_EXTRA = """(st) => {
  const set = (id, op, tr) => { const e = document.getElementById(id);
    if (!e) return; if (op !== null && op !== undefined) e.setAttribute('opacity', op);
    if (tr) e.setAttribute('transform', tr); };
  set('kamera', null, st.kamera);
  set('matahari', null, st.matahari);
  set('sinar', null, st.sinar);
  set('awan', null, st.awan);
  for (const id of ['tenda','kursi_bawa','tungku0','tungku1','tungku2','tungku3',
                    'pohon','roboh','hangat','keranjang0','keranjang1','keranjang2',
                    'gergaji','tangga','luar0','luar1','luar2','luar3'])
    set(id, st[id][0], st[id][1]);
  set('buah_pohon', null, st.buah_pohon);
  set('pintu_mbah', null, st.pintu_mbah);
  for (let i = 0; i < 10; i++) set('tiang' + i, null, st['tiang' + i]);
  for (const id of ['rel28','rel68']) set(id, st.rel, null);
  document.querySelectorAll('.uap').forEach((e, i) => {
    const u = (st.uap * 0.55 + i * 0.17) % 1;
    e.setAttribute('transform', `translate(0 ${-u * 36})`);
    e.setAttribute('opacity', 0.75 * (1 - u));
  });
  document.querySelectorAll('.isi_keranjang').forEach(e =>
    e.setAttribute('opacity', st.isi_keranjang));
  document.querySelectorAll('.debu').forEach(e => e.setAttribute('opacity', st.debu));
  st.daun.forEach((d, i) => { const e = document.getElementById('daun' + i);
    e.setAttribute('opacity', d[0]);
    e.setAttribute('transform', `translate(${d[1]} ${d[2]}) rotate(${d[3]})`); });
  st.serbuk.forEach((d, i) => { const e = document.getElementById('serbuk' + i);
    e.setAttribute('opacity', d[0]); e.setAttribute('cx', d[1]); e.setAttribute('cy', d[2]); });
  document.getElementById('bayang0').setAttribute('cx', st.bayang0);
  document.getElementById('bayang1').setAttribute('cx', st.bayang1);
  document.getElementById('lengan_mbah').innerHTML = st.lengan_mbah;
  document.getElementById('rok_mbah').innerHTML = st.rok_mbah;
  document.getElementById('sepatu_mbah').innerHTML = st.sepatu_mbah;
  document.getElementById('lengan_budi').innerHTML = st.lengan_budi;
  document.getElementById('kaki_budi').innerHTML = st.kaki_budi;
  const sub = document.getElementById('subtitle');
  if (!st.subtitle.length) { sub.innerHTML = ''; }
  else {
    const teks = st.subtitle.map(k =>
      `<tspan fill="${k[1] ? '#ffe600' : '#ffffff'}">${k[0]}</tspan>`).join('<tspan> </tspan>');
    sub.innerHTML =
      `<rect x="140" y="648" width="1000" height="56" rx="14" fill="#000000" opacity="0.45"/>` +
      `<text x="640" y="688" text-anchor="middle" font-family="DejaVu Sans, Noto Sans, sans-serif" ` +
      `font-size="34" font-weight="800" stroke="#000000" stroke-width="5" paint-order="stroke">${teks}</text>`;
  }
}"""

def gambar_frame(page, t):
    st = keadaan(t)
    page.evaluate(JS_POSE, st.pop("poses"))
    page.evaluate(JS_EXTRA, st)
    return page.screenshot()

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "video"
    with B.sync_playwright() as pw:
        br = pw.chromium.launch()
        page = br.new_page(viewport={"width": W, "height": Hh})
        page.set_content(halaman())
        page.wait_for_timeout(300)
        if mode == "sheet":
            times = [1.8, 4.8, 7.4, 9.4, 12.6, 15.9, 17.9, 20.6,
                     23.0, 25.6, 28.8, 33.2, 35.8, 38.8, 42.2, 44.8,
                     47.3, 48.4, 50.6, 53.4, 57.2, 60.2]
            imgs = []
            for t in times:
                im = Image.open(io.BytesIO(gambar_frame(page, t))).convert("RGB")
                im.save(ROOT / f"cek-v2-frame-{t:05.1f}.png")
                imgs.append(im.resize((640, 360)))
            sheet = Image.new("RGB", (640 * 4, 360 * 6), "white")
            for i, im in enumerate(imgs):
                sheet.paste(im, ((i % 4) * 640, (i // 4) * 360))
            sheet = sheet.crop((0, 0, 2560, 360 * 6 - 180))
            sheet.save(ROOT / "sheet-babak1-v2-cek.jpg", quality=90)
            print("sheet jadi:", ROOT / "sheet-babak1-v2-cek.jpg")
            br.close()
            return
        keluar = ROOT / "babak1-v2.mp4"
        perintah = ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe",
                    "-framerate", str(FPS), "-i", "-", "-i", str(VO)]
        if MUSIK.exists():
            perintah += ["-i", str(MUSIK), "-filter_complex",
                         "[1:a]volume=1.0[vo];[2:a]volume=0.14,afade=t=out:st=58:d=3[m];"
                         "[vo][m]amix=inputs=2:duration=first:normalize=0[a]",
                         "-map", "0:v", "-map", "[a]"]
        else:
            perintah += ["-map", "0:v", "-map", "1:a"]
        perintah += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                     "-preset", "medium", "-c:a", "aac", "-b:a", "160k",
                     "-t", str(DUR), str(keluar)]
        ff = subprocess.Popen(perintah, stdin=subprocess.PIPE)
        n = round(DUR * FPS)
        for k in range(n):
            ff.stdin.write(gambar_frame(page, k / FPS))
            if k % 250 == 0:
                print(f"frame {k}/{n}", flush=True)
        ff.stdin.close()
        if ff.wait():
            sys.exit("ffmpeg gagal")
        br.close()
    print("video jadi:", keluar)

if __name__ == "__main__":
    main()
