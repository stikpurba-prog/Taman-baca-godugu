"""Render babak 1 'Demi Hajatan, Pohon Mangga Tetangga Ditebang' 1280x720.
Karakter terkunci bangun.py (16_tua=Mbah Painem, 34_bapak=Pak Budi), bangun.py
tidak diubah. Latar polos matte gaya halaman-mangga-v3 (buat_halaman.py),
tanpa papan nama/teks. Gestur & properti dikunci ke kata VO (timing whisper):
ditebang 4.54, hajatan/jam sembilan 6.84/8.88, pagar dirobohkan 15.34,
tungku dipindahkan 17.36, tumbang 22.54, batang besar 28.44-29.06,
tiga keranjang 32.86, satu disimpan 34.44, dua dibagikan 37.12,
menebangnya 41.68, dialog Pak Budi 46.52-48.10, tangga 53.86,
nggak dikembalikan 59.26-59.90.
Pakai: python render_babak1.py sheet | video
"""
import io, math, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).parent
for p in (ROOT, pathlib.Path.home() / "workspace/toonai-tes",
          pathlib.Path.home() / "workspace/naskah-hajatan-mangga/gambar"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
import animasi as A
import bangun as B
import buat_halaman as H
from buat_halaman import (rect, poly, ell, circ, line, path, rumah_kiri,
                          rumah_kanan, pohon_mangga, pagar_bambu, ruas,
                          telapak, jari, sepatu, keranjang, GARIS)
from PIL import Image

W, Hh, FPS, DUR = 1280, 720, 25, 61.37
VO = ROOT / "vo-babak1-utuh-v2.mp3"
if not VO.exists():
    VO = pathlib.Path.home() / "workspace/naskah-hajatan-mangga/vo/vo-babak1-utuh-v2.mp3"

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ramp(t, a, b):
    """0 sebelum a, 1 sesudah b, halus di antaranya."""
    u = clamp((t - a) / (b - a)) if b > a else (1.0 if t >= a else 0.0)
    return u * u * (3 - 2 * u)

def denyut(t, a, b):
    """Gerak sekali naik-turun antara a..b (gestur satu kali per kata)."""
    return math.sin(math.pi * clamp((t - a) / (b - a))) if a <= t <= b else 0.0

def campur(a, b, u):
    return a + (b - a) * u

# ---------- properti babak 1 ----------
def tenda():
    s = ""
    # tiang
    for x in (742, 1236):
        s += rect(x, 330, 14, 190, "#8a5a34", 4)
    # atap tenda bergaris merah-putih polos matte
    s += poly([(712, 336), (989, 238), (1266, 336)], "#f6ead2")
    for i in range(0, 6, 2):
        x0 = 712 + i * 92.3
        s += poly([(989, 238), (x0, 336), (x0 + 92.3, 336)], "#c0392b", 'opacity=".9"')
    s += poly([(712, 336), (1266, 336), (1266, 366), (712, 366)], "#c0392b")
    for i in range(9):  # renda bawah atap
        s += circ(742 + i * 62, 366, 18, "#c0392b")
    # kursi hajatan berderet
    for x in (790, 880, 1060, 1150):
        s += rect(x, 452, 16, 66, "#2e7d5b", 5) + rect(x - 4, 484, 52, 14, "#35a06b", 5)
        s += rect(x, 498, 11, 30, "#256b4c") + rect(x + 32, 498, 11, 30, "#256b4c")
    return f'<g id="tenda" opacity="0">{s}</g>'

def tungku_satu(x, y, skala=1.0):
    s = (poly([(x - 44, y), (x + 44, y), (x + 36, y - 62), (x - 36, y - 62)], "#b56545",
              f'stroke="{GARIS}" stroke-width="2.2"')
         + ell(x, y - 62, 38, 10, "#8a4630")
         + path(f"M{x-22} {y-8} Q{x} {y-44} {x+22} {y-8}Z", "#3a2a20")       # mulut api
         + path(f"M{x-13} {y-10} Q{x-4} {y-34} {x+2} {y-14} Q{x+10} {y-30} {x+13} {y-10}Z", "#fb8500")
         + ell(x, y - 78, 40, 13, "#5d6d7e") + rect(x - 40, y - 78, 80, 16, "#74879a", 6)  # panci
         + ell(x, y - 80, 34, 9, "#aebfd0") + circ(x, y - 92, 7, "#3a2a20"))
    for dx in (-18, 0, 18):  # uap naik (digerakkan JS)
        s += (f'<path class="uap" d="M{x+dx} {y-100} q10 -22 0 -40 q-10 -18 0 -36" fill="none" '
              f'stroke="#ffffff" stroke-width="7" stroke-linecap="round" opacity=".65"/>')
    return s

def tungku():
    s = "".join(tungku_satu(x, 668) for x in (788, 912, 1036, 1160))
    return f'<g id="tungku" opacity="0">{s}</g>'

def keranjang_besar(x, y):
    s = ell(x, y + 52, 66, 12, "#000", 'opacity=".18"')
    for dx, dy, c in [(-34, -14, "#ffb703"), (0, -24, "#ffd23f"), (34, -14, "#8ac926"),
                      (-17, -2, "#fb8500"), (18, -2, "#ffb703")]:
        s += ell(x + dx, y + dy, 21, 26, c) + ell(x + dx - 7, y + dy - 9, 6, 10, "#fff", 'opacity=".4"')
    s += poly([(x - 58, y), (x + 58, y), (x + 44, y + 54), (x - 44, y + 54)], "#b07a3f",
              f'stroke="{GARIS}" stroke-width="2.2"')
    for dy in (18, 36):
        s += line(x - 54 + dy * .2, y + dy, x + 54 - dy * .2, y + dy, "#7c4a26", 5)
    for dx in (-28, 0, 28):
        s += line(x + dx, y + 2, x + dx * .8, y + 52, "#7c4a26", 5)
    return s

def keranjang_tiga():
    s = "".join(f'<g id="keranjang{i}">{keranjang_besar(x, 612)}</g>'
                for i, x in enumerate((430, 585, 740)))
    return s

def tangga():
    s = ""
    for dx in (0, 56):
        s += line(1010 + dx, 520, 1086 + dx, 268, "#a9743f", 15)
    for i in range(6):
        u = i / 5
        s += line(1018 + 70 * u, 492 - 202 * u, 1074 + 70 * u, 492 - 202 * u, "#c99a5b", 11)
    return f'<g id="tangga" opacity="0">{s}</g>'

def gergaji():
    # di tangan kiri Pak Budi (scene ~807,464 saat ia di x=845 skala .73)
    s = (poly([(0, 0), (118, -16), (124, 4), (8, 22)], "#c7d0d8", f'stroke="{GARIS}" stroke-width="2"')
         + "".join(poly([(14 + i * 13, 20 - i * 1.6), (24 + i * 13, 20 - i * 1.6),
                         (19 + i * 13, 30 - i * 1.6)], "#9fb0bc") for i in range(8))
         + path("M-34 -8 L6 -4 L8 26 L-30 24 Q-42 8 -34 -8Z", "#8a5a34", f'stroke="{GARIS}" stroke-width="2.2"')
         + ell(-14, 9, 11, 8, "#5d3a20"))
    return f'<g id="gergaji" opacity="0" transform="translate(792 452) rotate(18)">{s}</g>'

def tunggul_dan_log():
    s = (path("M486 512 C492 478 494 452 492 428 L552 428 C550 456 554 484 560 512Z", "#6b4426",
              f'stroke="{GARIS}" stroke-width="2.2"')
         + ell(522, 428, 31, 10, "#e8cf9e") + ell(522, 428, 19, 6, "#c99a5b") + ell(522, 428, 8, 3, "#a9743f"))
    # batang roboh memanjang ke kanan di tanah + daun berserakan
    s += (path("M548 486 C680 462 820 470 946 492 L940 524 C810 506 676 502 552 518Z", "#6b4426",
               f'stroke="{GARIS}" stroke-width="2.2"')
          + ell(946, 508, 12, 17, "#e8cf9e"))
    for x, y, r, c in [(640, 452, 44, "#25934a"), (760, 446, 52, "#2fa653"), (880, 458, 46, "#25934a"),
                       (700, 540, 30, "#35b45c"), (850, 546, 34, "#35b45c"), (600, 548, 26, "#2fa653")]:
        s += circ(x, y, r, c)
    for x, y in [(660, 500), (800, 492), (905, 516), (720, 556)]:
        s += ell(x, y, 15, 19, "#ffd23f")
    return f'<g id="roboh" opacity="0">{s}</g>'

def pagar_roboh():
    s = ""
    for i in range(7):
        x = 640 + i * 58
        s += rect(x, 636 + (i % 2) * 16, 128, 17, "#d9b45c", 8,
                  f'transform="rotate({-7 + i * 2} {x} 644)"')
        s += rect(x + 30, 632 + (i % 2) * 16, 9, 24, "#b28c3a", 4)
    return f'<g id="pagar_roboh" opacity="0">{s}</g>'

def daun_jatuh():
    s = ""
    for i in range(7):
        s += ell(0, 0, 13, 18, "#35b45c" if i % 2 else "#ffd23f", f'id="daun{i}" opacity="0"')
    return s

def debu():
    s = "".join(ell(x, 540, 70, 22, "#e8d9b0", f'class="debu" opacity="0"')
                for x in (560, 720, 880))
    return s

# ---------- pose berakting (salinan buat_halaman, lengan berkode id) ----------
def pose_mbah():
    ungu = B.u("ungu")
    s = path("M-60 -84 C-34 -66 24 -62 60 -78 L66 -20 C42 -4 -38 -2 -62 -18Z", "#73502f")
    s += f'<path d="M-62 -18 C-38 -2 42 -4 66 -20" fill="none" stroke="{GARIS}" stroke-width="2.2"/>'
    s += line(-38, -74, -44, -22, "#4e331f", 3, 'opacity=".55"')
    s += line(2, -68, 0, -16, "#4e331f", 3, 'opacity=".55"')
    s += line(40, -72, 46, -22, "#8a6238", 3, 'opacity=".6"')
    s += f'<g id="mbah_sepatu_kiri">{sepatu((-44, 1), arah=-1)}</g>'
    s += f'<g id="mbah_sepatu_kanan">{sepatu((54, 3), arah=1)}</g>'
    kiri = keranjang((-70, -218))
    kiri += ruas((-40, -420), (-80, -350), 19, 15, ungu, sisi=-1)
    kiri += ruas((-80, -350), (-69, -300), 15, 11, ungu, sisi=-1)
    kiri += telapak((-70, -294), 13, 15, putar=-18)
    for dx in (-9, -3, 3, 9):
        kiri += line(-70 + dx, -306, -70 + dx, -286, "#9a653f", 3.4)
    s += f'<g id="mbah_kiri">{kiri}</g>'
    kanan = ruas((40, -420), (94, -454), 19, 15, ungu, sisi=1)
    kanan += ruas((94, -454), (140, -514), 15, 11, ungu, sisi=1)
    kanan += telapak((148, -524), 14, 16, putar=38)
    kanan += jari((154, -534), (186, -566), 6.5)
    for dx, dy in [(138, -512), (150, -508), (162, -514)]:
        kanan += circ(dx, dy, 7, B.KU)
    kanan += jari((136, -530), (124, -512), 5.5)
    s += f'<g id="mbah_kanan">{kanan}</g>'
    return s

def pose_pak_budi():
    s = poly([(-16, -180), (46, -180), (54, 4), (-8, 4)], "#e8d9b0")
    s += line(-14, -110, 50, -110, "#cdbb8d", 4, 'opacity=".6"')
    s += line(-10, -44, 53, -44, "#cdbb8d", 4, 'opacity=".6"')
    s += ruas((-26, -196), (-31, -106), 18, 14, B.KU, sisi=-1, garis='#8a6a4f')
    s += ruas((-31, -106), (-35, -30), 14, 11, B.KU, sisi=-1, garis='#8a6a4f')
    s += ruas((24, -196), (60, -120), 18, 14, B.KU, sisi=1, garis='#8a6a4f')
    s += ruas((60, -120), (40, -38), 14, 11, B.KU, sisi=1, garis='#8a6a4f')
    s += f'<g id="budi_sepatu_kiri">{sepatu((-40, 1), arah=-1)}</g>'
    s += f'<g id="budi_sepatu_kanan">{sepatu((46, -4), arah=1, putar=32, skala=.92)}</g>'
    s += path("M-62 -324 L62 -324 L68 -184 L20 -192 L2 -254 L-18 -192 L-64 -180Z",
              "#a99a6b", f'stroke="{GARIS}" stroke-width="2.4"')
    s += line(-62, -306, 62, -306, "#7d7049", 4, 'opacity=".6"')
    s += line(-48, -292, -34, -262, "#7d7049", 3.4, 'opacity=".6"')
    s += line(48, -292, 34, -262, "#7d7049", 3.4, 'opacity=".6"')
    kiri = ruas((-56, -442), (-88, -404), 21, 17, "url(#p_garis)", sisi=-1)
    kiri += ruas((-88, -404), (-106, -370), 15, 13, B.KU, sisi=-1)
    kiri += ruas((-106, -370), (-60, -320), 13, 10, B.KU, sisi=-1)
    kiri += telapak((-52, -312), 14, 16, putar=24)
    for dx in (-10, -3, 4, 11):
        kiri += line(-52 + dx, -322, -50 + dx, -300, "#9a653f", 3.4)
    s += f'<g id="budi_kiri">{kiri}</g>'
    kanan = ruas((56, -442), (88, -470), 21, 17, "url(#p_garis)", sisi=1)
    kanan += ruas((88, -470), (114, -492), 15, 13, B.KU, sisi=1)
    kanan += ruas((114, -492), (66, -558), 13, 10, B.KU, sisi=1)
    kanan += telapak((58, -566), 14, 16, putar=-30)
    for d in ("M50 -578 Q38 -592 26 -590", "M58 -582 Q50 -598 38 -600", "M66 -578 Q62 -594 52 -600"):
        kanan += f'<path d="{d}" fill="none" stroke="{B.KU}" stroke-width="9" stroke-linecap="round"/>'
    s += f'<g id="budi_kanan">{kanan}</g>'
    return s

POSE = {"16_tua": pose_mbah, "34_bapak": pose_pak_budi}
PEMAIN = [
    {"karakter": "16_tua", "sudut": "depan", "x": 0, "aksi": [
        {"nama": "marah", "mulai": 0, "selesai": 5.95},
        {"nama": "kaget", "mulai": 22.0, "selesai": 24.2},
        {"nama": "senyum", "mulai": 24.2, "selesai": 40.3},
        {"nama": "angguk", "mulai": 35.4, "selesai": 36.9},
        {"nama": "marah", "mulai": 45.3, "selesai": 54.8},
        {"nama": "geleng", "mulai": 51.8, "selesai": 54.8},
        {"nama": "sedih", "mulai": 54.8, "selesai": 61.4}]},
    {"karakter": "34_bapak", "sudut": "depan", "x": 0, "aksi": [
        {"nama": "sedih", "mulai": 0, "selesai": 46.5},
        {"nama": "bicara", "mulai": 46.52, "selesai": 48.10},
        {"nama": "sedih", "mulai": 48.1, "selesai": 61.4}]},
]

def tokoh(i, kode):
    c = A.KARAKTER[kode]
    rig = B.rig(c, "depan", False, False).replace(' id="badan"', '')
    for n in ("bayangan", "rambut_belakang", "kepala", "wajah", "rambut_depan"):
        rig = rig.replace(f' id="{n}"', f' data-nama="{n}"')
    for n in ("lengan_kanan", "lengan_kiri"):
        rig = rig.replace(f'<g data-bagian="{n}"', f'<g opacity="0" data-bagian="{n}"')
    return f'<g id="luar{i}"><g id="p{i}">{rig}{POSE[kode]()}</g></g>'

def halaman():
    s = rect(0, 0, W, Hh, "#5ec8f2") + rect(0, 0, W, 300, "#79d4f7")
    s += '<g id="matahari">' + circ(0, 0, 62, "#ffe873", 'opacity=".45"') + circ(0, 0, 46, "#ffd93b") + "</g>"
    for cx, cy, sc in [(150, 84, 1), (1040, 150, .8)]:
        for dx, dy, r in [(-58, 10, 34), (0, -8, 46), (58, 10, 36), (0, 16, 42)]:
            s += circ(cx + dx * sc, cy + dy * sc, r * sc, "#ffffff")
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
    s += rumah_kiri() + rumah_kanan()
    s += tenda() + tangga()
    s += f'<g id="pohon">{pohon_mangga()}</g>'
    s += ell(438, 534, 72, 38, "#58b368", 'id="tutup_keranjang" opacity="0"')
    s += tunggul_dan_log()
    s += f'<g id="pagar">{pagar_bambu()}</g>' + pagar_roboh()
    s += tungku() + keranjang_tiga() + debu() + daun_jatuh()
    s += ell(360, 692, 104, 15, "#14532d", 'id="bayang0" opacity=".30"')
    s += ell(845, 698, 108, 15, "#7c5a2e", 'id="bayang1" opacity=".30"')
    s += tokoh(0, "16_tua") + tokoh(1, "34_bapak") + gergaji()
    s += rect(0, 0, W, Hh, "#ffb703", 'id="hangat" opacity="0"')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" width="{W}" height="{Hh}">'
           + B.defs + B.defs_c + B.defs_r + B.filt
           + f'<g id="kamera">{s}</g></svg>')
    return '<body style="margin:0">' + svg + "</body>"

# ---------- keadaan per waktu ----------
# (mulai, selesai, cx0, cy0, s0, cx1, cy1, s1)
SHOT = [
    (0,     5.95, 640, 385, 1.00, 640, 385, 1.07),
    (5.95, 10.75, 905, 430, 1.24, 905, 430, 1.32),
    (10.75, 14.70, 520, 400, 1.06, 770, 400, 1.06),
    (14.70, 18.70, 830, 520, 1.28, 830, 520, 1.36),
    (18.70, 24.20, 560, 400, 1.12, 560, 400, 1.20),
    (24.20, 29.95, 450, 385, 1.24, 515, 425, 1.44),
    (29.95, 34.35, 530, 520, 1.28, 530, 520, 1.34),
    (34.35, 37.05, 385, 455, 1.34, 385, 455, 1.40),
    (37.05, 40.30, 700, 520, 1.24, 760, 520, 1.28),
    (40.30, 46.50, 845, 425, 1.46, 845, 425, 1.56),
    (46.50, 47.95, 845, 425, 1.52, 845, 425, 1.58),
    (47.95, 48.90, 365, 440, 1.44, 365, 440, 1.50),
    (48.90, 54.80, 905, 435, 1.28, 905, 435, 1.34),
    (54.80, 61.40, 600, 420, 1.10, 600, 420, 1.00),
]

def kamera(t):
    for a, b, cx0, cy0, s0, cx1, cy1, s1 in SHOT:
        if a <= t < b or (t >= SHOT[-1][1] and b == SHOT[-1][1]):
            u = clamp((t - a) / (b - a))
            u = u * u * (3 - 2 * u) * 0.85 + u * 0.15
            cx, cy, sk = campur(cx0, cx1, u), campur(cy0, cy1, u), campur(s0, s1, u)
            cx = max(640 / sk, min(1280 - 640 / sk, cx))   # jangan keluar latar
            cy = max(360 / sk, min(720 - 360 / sk, cy))
            return cx, cy, sk
    return 640, 400, 1.0

def keadaan(t):
    """Semua transform/opasitas properti + pose tokoh pada waktu t."""
    memori = 24.2 <= t < 40.3                      # kilas balik pohon masih berdiri
    roboh_pohon = ramp(t, 22.08, 23.05) if t < 24.2 else (0.0 if memori else 1.0)
    pagar_jatuh = ramp(t, 15.34, 15.95) if t < 24.2 else (0.0 if memori else 1.0)
    st = {}
    cx, cy, sk = kamera(t)
    st["kamera"] = f"translate(640 360) scale({sk:.3f}) translate({-cx:.1f} {-cy:.1f})"
    # matahari naik jam enam -> jam sembilan
    u = ramp(t, 0, 10.7)
    st["matahari"] = f"translate({campur(150, 1148, u):.0f} {campur(150, 86, u):.0f})"
    # tenda berdiri pada kata hajatan, hilang di kilas balik & penutup
    tenda_u = ramp(t, 6.84, 7.5) * (1 - ramp(t, 23.6, 24.2)) * (1 - ramp(t, 40.0, 40.3)) if t < 48.9 else 0
    st["tenda"] = [round(tenda_u, 3),
                   f"translate(989 520) scale({0.6 + 0.4 * tenda_u:.3f}) translate(-989 -520)"]
    # tungku dipindahkan masuk pada kata dipindahkan
    tungku_u = ramp(t, 16.76, 17.6) * (1 - ramp(t, 23.6, 24.2))
    st["tungku"] = [round(tungku_u, 3), f"translate({(1 - tungku_u) * 420:.0f} 0)"]
    st["uap"] = -((t * 26) % 34)
    # pohon roboh pada kata tumbang; kilas balik berdiri lagi; sesudahnya tunggul+log
    goyang = math.sin(t * 9) * 1.6 * denyut(t, 4.4, 5.6) + math.sin(t * 7) * 2.2 * denyut(t, 21.2, 22.1)
    st["pohon"] = [round(1 - ramp(roboh_pohon, 0.30, 0.72), 3),
                   f"rotate({roboh_pohon * 40 + goyang:.2f} 520 508)"]
    st["roboh"] = [round(ramp(roboh_pohon, 0.45, 0.95), 3), ""]
    st["pagar"] = [round(1 - pagar_jatuh, 3),
                   f"translate(0 {pagar_jatuh * 46:.0f}) rotate({pagar_jatuh * 7:.2f} 680 560)"]
    st["pagar_roboh"] = [round(pagar_jatuh, 3), ""]
    st["hangat"] = [round(0.13 * ramp(t, 24.2, 25.0) * (1 - ramp(t, 39.6, 40.3)), 3), ""]
    st["tutup_keranjang"] = [1 if 29.95 <= t < 40.3 else 0, ""]
    # tiga keranjang muncul pada kata tiga keranjang; satu ke Mbah, dua dibagikan
    for i in range(3):
        muncul = ramp(t, 32.86 + i * 0.28, 33.3 + i * 0.28)
        dx = dy = 0.0
        if i == 0:
            u2 = ramp(t, 34.44, 35.6)
            dx, dy = -150 * u2, 26 * u2
            muncul *= 1 - ramp(t, 35.9, 36.6)
        else:
            u2 = ramp(t, 37.66, 39.2)
            dx = (330 + (i - 1) * 150) * u2
        if t >= 40.3:
            muncul = 0
        st[f"keranjang{i}"] = [round(muncul, 3),
                               f"translate({dx:.0f} {dy + (1 - muncul) * 30:.0f})"]
    st["gergaji"] = [round(ramp(t, 41.68, 42.1) * (1 - ramp(t, 45.9, 46.4)), 3), ""]
    st["tangga"] = [round(ramp(t, 52.96, 53.86) * (1 - ramp(t, 54.4, 54.8)), 3), ""]
    st["debu"] = round(0.55 * denyut(t, 22.9, 24.2), 3)
    # daun jatuh saat pohon tumbang & penutup
    daun = []
    for i in range(7):
        if 22.3 <= t < 25.5:
            u3 = (t - 22.3) / 3.2
            daun.append([round(1 - u3, 2), 430 + i * 62 + math.sin(t * 3 + i) * 26, 210 + u3 * 330])
        elif t >= 56.5:
            u3 = ((t - 56.5) / 4.6 + i * 0.13) % 1.0
            daun.append([round(0.9 * (1 - u3), 2), 470 + i * 48 + math.sin(t * 2.4 + i) * 30, 300 + u3 * 320])
        else:
            daun.append([0, 0, 0])
    st["daun"] = daun
    # ----- tokoh -----
    jalan_mbah = ramp(t, 55.6, 59.6)               # Mbah melangkah ke tunggul
    x_mbah = campur(360, 452, jalan_mbah)
    langkah_m = math.sin(t * 2 * math.pi * 1.35) if 55.6 < t < 59.6 else 0
    bob_m = -5 * abs(math.cos(t * 2 * math.pi * 1.35)) if 55.6 < t < 59.6 else 0
    jalan_budi = ramp(t, 6.6, 8.6) * (1 - ramp(t, 10.4, 11.2))
    x_budi = campur(845, 918, jalan_budi)
    langkah_b = math.sin(t * 2 * math.pi * 1.35) if (6.6 < t < 8.6 or 10.4 < t < 11.2) else 0
    bob_b = -5 * abs(math.cos(t * 2 * math.pi * 1.35)) if langkah_b else 0
    st["luar0"] = f"translate({x_mbah:.0f} {686 - 672 * 0.70 + bob_m:.1f}) scale(0.70)"
    st["luar1"] = f"translate({x_budi:.0f} {692 - 672 * 0.73 + bob_b:.1f}) scale(0.73)"
    st["bayang0"] = x_mbah
    st["bayang1"] = x_budi
    # lengan: gestur sekali per kata pemicu, bukan ayun terus
    st["mbah_kanan"] = (-9 * denyut(t, 4.4, 5.4)            # menunjuk ditebang
                        - 7 * denyut(t, 28.44, 29.6)          # batang besar
                        - 8 * denyut(t, 32.86, 34.0)          # tiga keranjang
                        - 6 * denyut(t, 37.66, 38.8)          # dibagikan
                        + 62 * ramp(t, 59.26, 60.2))          # tangan turun menyentuh tunggul
    st["mbah_kiri"] = 4 * denyut(t, 34.44, 35.8) + 3 * langkah_m
    st["budi_kanan"] = (7 * denyut(t, 41.68, 43.0)            # garuk kepala menebangnya
                        + 13 * denyut(t, 46.52, 47.6)         # shrug ringan dialog
                        + 5 * denyut(t, 53.24, 54.2))         # pinjam tangga santai
    st["budi_kiri"] = -11 * denyut(t, 46.52, 47.8) - 3 * langkah_b
    st["mbah_sepatu_kiri"] = 15 * langkah_m
    st["mbah_sepatu_kanan"] = -15 * langkah_m
    st["budi_sepatu_kiri"] = 15 * langkah_b
    st["budi_sepatu_kanan"] = -15 * langkah_b
    # pose rig (wajah/mulut/kedip/napas) + arah pandang per adegan
    poses = []
    for i, p in enumerate(PEMAIN):
        v = dict(A.pose(p, i, t, DUR), balik=1, x=0)
        if i == 0:
            v.update(condong=2.6 + 1.4 * jalan_mbah * (1 - jalan_mbah) * 4 * 0.25,
                     kepala=4.5, toleh=1.3, tunduk=0.05, mata=1.05)
            if memori:
                v.update(condong=1.2, kepala=2.0, toleh=0.7, tunduk=0.0)
            if t >= 54.8:
                v.update(condong=3.4, kepala=3.0, toleh=0.9, tunduk=0.55)
        else:
            v.update(condong=-2.4, kepala=-5, toleh=-1.3, tunduk=0.45)
            if 46.5 <= t < 48.9:
                v.update(condong=-1.2, kepala=-2.5, tunduk=0.12)   # santai meremehkan
            if t >= 54.8:
                v.update(condong=-3.2, kepala=-6, tunduk=0.75)
        poses.append(v)
    st["poses"] = poses
    return st

JS_POSE = A.JS.replace(
    "el.setAttribute('transform', `translate(${v.x} ${672 + v.y}) scale(${v.balik} 1)`);",
    "el.setAttribute('transform', `translate(${v.x} ${672 + v.y}) rotate(${v.condong || 0}) scale(${v.balik} 1)`);")
JS_EXTRA = """(st) => {
  const set = (id, op, tr) => { const e = document.getElementById(id);
    if (!e) return; if (op !== null && op !== undefined) e.setAttribute('opacity', op);
    if (tr) e.setAttribute('transform', tr); };
  set('kamera', null, st.kamera);
  set('matahari', null, st.matahari);
  for (const id of ['tenda','tungku','pohon','roboh','pagar','pagar_roboh','hangat',
                    'tutup_keranjang','keranjang0','keranjang1','keranjang2','gergaji','tangga'])
    set(id, st[id][0], st[id][1]);
  document.querySelectorAll('.uap').forEach(e => e.setAttribute('transform', `translate(0 ${st.uap})`));
  document.querySelectorAll('.debu').forEach(e => e.setAttribute('opacity', st.debu));
  st.daun.forEach((d, i) => { const e = document.getElementById('daun' + i);
    e.setAttribute('opacity', d[0]); e.setAttribute('cx', d[1]); e.setAttribute('cy', d[2]); });
  set('luar0', null, st.luar0); set('luar1', null, st.luar1);
  document.getElementById('bayang0').setAttribute('cx', st.bayang0);
  document.getElementById('bayang1').setAttribute('cx', st.bayang1);
  const rot = (id, deg, px, py) => set(id, null, `rotate(${deg} ${px} ${py})`);
  rot('mbah_kanan', st.mbah_kanan, 40, -420);
  rot('mbah_kiri', st.mbah_kiri, -40, -420);
  rot('budi_kanan', st.budi_kanan, 56, -442);
  rot('budi_kiri', st.budi_kiri, -56, -442);
  rot('mbah_sepatu_kiri', st.mbah_sepatu_kiri, -44, -60);
  rot('mbah_sepatu_kanan', st.mbah_sepatu_kanan, 54, -60);
  rot('budi_sepatu_kiri', st.budi_sepatu_kiri, -40, -60);
  rot('budi_sepatu_kanan', st.budi_sepatu_kanan, 46, -60);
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
            times = [2.0, 8.8, 12.3, 16.2, 22.8, 28.7, 33.2, 35.8, 38.6, 45.9, 47.3, 60.0]
            imgs = []
            for t in times:
                im = Image.open(io.BytesIO(gambar_frame(page, t))).convert("RGB")
                im.save(ROOT / f"cek-frame-{t:05.1f}.png")
                imgs.append(im.resize((640, 360)))
            sheet = Image.new("RGB", (640 * 4, 360 * 3), "white")
            for i, im in enumerate(imgs):
                sheet.paste(im, ((i % 4) * 640, (i // 4) * 360))
            sheet.save(ROOT / "sheet-babak1-cek.jpg", quality=90)
            print("sheet jadi:", ROOT / "sheet-babak1-cek.jpg")
            br.close()
            return
        keluar = ROOT / "babak1-v1.mp4"
        ff = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS),
             "-i", "-", "-i", str(VO), "-map", "0:v", "-map", "1:a",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
             "-c:a", "aac", "-b:a", "160k", "-t", str(DUR), str(keluar)],
            stdin=subprocess.PIPE)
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
