"""Tes berkelahi kartun v4 EFEK BESAR (perintah Bos: "Kasih itu"):
speed lines menyapu layar, kilat putih, ledakan bintang lebih besar,
cincin gelombang kejut, percikan petir, dan screen shake saat pukulan
(detik ~2,02) dan tendangan salto (~6,22) kena. Isi adegan/gerakan = v3.
"""
"""Tes berkelahi kartun v2 LUWES (koreksi Bos: v1 terlalu kaku):
easing in-out kubik + overshoot, ancang-ancang besar, squash & stretch,
follow-through lengan/rambut, kepala tertinggal, reaksi bergetar mereda,
kuda-kuda memantul napas, jatuh duduk memantul. Isi adegan sama dengan v1.
"""  #
"""Tes berkelahi kartun (slapstick anak, tanpa darah/luka):
Galih vs Joko di jalan kampung — saling dorong, pukulan meleset kena angin,
menghindar jongkok, tendangan meleset, Joko terjatuh duduk, lalu Nadia
datang menengahi. Lengan bervolume v2 dipakai ulang dari render_jalan.py;
bangun.py tidak diubah. Kamera diam, latar jalan yang sama. Tanpa dialog.
"""
import base64, io, math, pathlib, subprocess, sys
import animasi as A
import bangun as B
from render_jalan import lengan_baru
from PIL import Image

ROOT = pathlib.Path(__file__).parent
FPS, DUR = 25, 11.0

# pemain: (karakter, balik, y tanah, skala)  balik 1=hadap kanan, -1=hadap kiri
PEMAIN = [("19_kecil", 1, 654, 0.98),    # Galih, kiri, hadap kanan
          ("23_muda", -1, 656, 0.82),    # Joko pemuda, kanan, hadap kiri
          ("01_kecil", 1, 650, 0.94)]    # Nadia, masuk belakangan menengahi
ADEGAN = {"durasi": DUR, "fps": FPS, "latar": False,
          "pemain": [{"karakter": k, "sudut": "samping", "x": 0, "aksi": []}
                     for k, *_ in PEMAIN]}

JS = A.JS.replace(
    "el.setAttribute('transform', `translate(${v.x} ${672 + v.y}) scale(${v.balik} 1)`);",
    "el.setAttribute('transform', `translate(${v.x} ${v.y0 + v.y}) rotate(${v.miring} 0 -300) scale(${v.balik * v.skala * v.sqx} ${v.skala * v.sqy})`);"
).replace(
    "el.querySelector('[data-nama=bayangan]').setAttribute('transform', `translate(0 ${-v.y})`);  // bayangan tetap di lantai",
    "el.querySelector('[data-nama=bayangan]').setAttribute('transform', `translate(0 ${-v.y}) scale(${v.bayangan} 1)`);"
    " el.querySelector('[data-nama=bayangan]').setAttribute('opacity', v.bayangan_op);"
    " ['rambut_depan','rambut_belakang'].forEach(n=>{const r=el.querySelector('[data-nama='+n+']');"
    " if(r) r.setAttribute('transform',`rotate(${v.rambut} 0 -60)`);});")

def halus(u): return 4*u*u*u if u < .5 else 1 - (-2*u + 2)**3 / 2  # easeInOutCubic
def lewat(u):  # easeOutBack: melampaui sedikit lalu menetap (overshoot)
    c = 1.35
    return 1 + (c + 1) * (u - 1)**3 + c * (u - 1)**2
def jepit(u): return max(0.0, min(1.0, u))

def jalur(titik, t):
    """interpolasi keyframe [(t, nilai), ...] dengan smoothstep antar titik"""
    if t <= titik[0][0]: return titik[0][1]
    for (t0, v0), (t1, v1) in zip(titik, titik[1:]):
        if t <= t1:
            if t1 <= t0: return v1
            u = jepit((t - t0) / (t1 - t0))
            # segmen cepat & jauh = ayunan serangan: overshoot lalu settle
            e = lewat(u) if (t1 - t0) <= 0.28 and 34 <= abs(v1 - v0) <= 90 else halus(u)
            return v0 + (v1 - v0) * e
    return titik[-1][1]

# --- koreografi per tokoh: kanal -> keyframe ---
# lengan: 85 = lurus ke depan (pukulan/dorong), -45 = ancang ke belakang,
#         35 + siku 95 = kuda-kuda jaga. siku: 0 lurus, besar = menekuk ke atas.
# kaki_dekat: positif ke depan; tendangan 78 + lutut kecil.
# miring: positif = condong kanan layar. Galih hadap kanan -> positif = ke depan;
#         Joko hadap kiri -> negatif = ke depan, positif = terdorong ke belakang.
GALIH = {
    # 0-0.8 kuda-kuda; 1.1 terdorong Joko; 1.85 ancang; 2.02 LOMPAT PUKUL KENA
    # pipi Joko (impact hold 2.02-2.20); 2.7 mendarat; 3.45 jongkok hindar
    # pukulan Joko; 5.0-5.75 dorong-dorongan; 5.9 ancang jongkok;
    # 6.05-6.85 TENDANGAN SALTO belakang berputar penuh, kaki kena 6.45;
    # mendarat lutut menekuk; Nadia menengahi, Galih menunduk malu.
    'x':      [(0, 520), (0.8, 520), (1.15, 462), (1.45, 472), (1.85, 466),
               (2.02, 566), (2.20, 566), (2.45, 572), (2.75, 560), (3.15, 545),
               (3.45, 532), (3.9, 528), (4.3, 540), (5.0, 558), (5.75, 566),
               (5.9, 528), (6.05, 540), (6.22, 602), (6.45, 642), (6.65, 662),
               (6.85, 672), (7.1, 668), (8.0, 640), (11.0, 640)],
    'y':      [(0, 0), (1.15, -12), (1.45, 8), (1.85, 26), (2.02, -52),
               (2.20, -52), (2.45, -18), (2.75, 6), (3.15, 10), (3.45, 92),
               (3.9, 94), (4.3, 0), (5.0, 8), (5.75, 10), (5.9, 30),
               (6.05, 6), (6.22, -126), (6.45, -148), (6.65, -118),
               (6.85, 4), (7.05, 22), (7.3, 0), (11.0, 0)],
    'miring': [(0, 6), (0.8, 6), (1.15, -17), (1.45, -6), (1.85, -12),
               (2.02, 27), (2.20, 27), (2.45, 16), (2.75, 6), (3.45, 14),
               (3.9, 12), (4.3, -8), (5.0, 12), (5.75, 16), (5.9, -14),
               (6.05, -25), (6.22, -98), (6.45, -215), (6.65, -315),
               (6.85, -356), (7.05, -348), (7.3, -360), (8.0, -358),
               (9.6, -353), (11.0, -357)],
    'lengan': [(0, 35), (0.8, 35), (1.15, -38), (1.45, 20), (1.85, -78),
               (2.02, 104), (2.20, 104), (2.45, 88), (2.75, 40), (3.15, 35),
               (3.45, 58), (3.9, 58), (4.3, 30), (5.0, 78), (5.75, 80),
               (5.9, -55), (6.05, 60), (6.25, 120), (6.45, 40), (6.65, -60),
               (6.85, 55), (7.1, 30), (8.0, 14), (9.6, -10), (11.0, -6)],
    'siku':   [(0, 95), (0.8, 95), (1.15, 30), (1.45, 80), (1.85, 85),
               (2.02, 2), (2.20, 2), (2.45, 12), (2.75, 70), (3.45, 105),
               (3.9, 105), (4.3, 70), (5.0, 18), (5.75, 16), (5.9, 60),
               (6.05, 30), (6.25, 70), (6.45, 90), (6.65, 40), (6.85, 65),
               (7.1, 45), (11.0, 22)],
    'kaki_dekat': [(0, 16), (0.8, 16), (1.15, -24), (1.45, 8), (1.85, -16),
                   (2.02, 34), (2.45, 20), (2.75, 22), (3.45, 36), (3.9, 36),
                   (4.3, 18), (5.0, 26), (5.75, 28), (5.9, 38), (6.05, 55),
                   (6.25, 88), (6.45, 92), (6.65, 60), (6.85, 30), (7.05, 42),
                   (7.3, 18), (11.0, 12)],
    'lutut_dekat': [(0, 22), (1.15, 40), (1.85, 58), (2.02, 42), (2.75, 30),
                    (3.45, 80), (3.9, 80), (4.3, 30), (5.0, 34), (5.75, 36),
                    (5.9, 72), (6.05, 25), (6.25, 12), (6.45, 6), (6.65, 48),
                    (6.85, 38), (7.05, 66), (7.3, 24), (11.0, 14)],
    'kaki_jauh': [(0, -16), (1.15, 18), (1.85, 16), (2.02, -38), (2.75, -14),
                  (3.45, -6), (3.9, -6), (4.3, -14), (5.0, -20), (5.75, -22),
                  (5.9, -20), (6.05, -35), (6.25, 30), (6.45, 55), (6.65, 20),
                  (6.85, -16), (7.05, -8), (7.3, -14), (11.0, -12)],
    'lutut_jauh': [(0, 18), (1.85, 34), (2.02, 70), (2.75, 28), (3.45, 74),
                   (3.9, 74), (4.3, 30), (5.0, 30), (5.75, 32), (5.9, 66),
                   (6.05, 40), (6.25, 85), (6.45, 95), (6.65, 60), (6.85, 34),
                   (7.05, 58), (7.3, 22), (11.0, 12)],
    'kepala': [(0, -4), (1.15, 10), (1.85, -8), (2.02, -14), (2.45, 4),
               (3.45, 12), (4.3, -6), (5.75, -4), (5.9, 8), (6.45, 0),
               (7.3, 0), (9.6, 14), (11.0, 10)],
}
JOKO = {
    # 1.1 mendorong Galih; 1.85 menunduk mengejek mendekat -> KENA PUKUL 2.02,
    # kepala menoleh, terhuyung mundur 2.2-2.9; 3.45 balas pukulan meleset;
    # 5.0-5.75 dorong-dorongan; 6.45 KENA TENDANGAN SALTO, terdorong,
    # terjatuh duduk 7.15 memantul, bintang pusing.
    'x':      [(0, 762), (0.8, 762), (1.1, 700), (1.45, 714), (1.85, 706),
               (2.02, 724), (2.20, 730), (2.45, 772), (2.7, 806), (2.95, 812),
               (3.15, 782), (3.45, 738), (3.9, 786), (4.3, 792), (5.0, 772),
               (5.75, 758), (5.9, 756), (6.2, 764), (6.32, 806), (6.55, 846),
               (6.85, 855), (7.15, 862), (11.0, 862)],
    'y':      [(0, 0), (1.1, 4), (1.45, 10), (1.85, 52), (2.02, 34),
               (2.20, 30), (2.45, -16), (2.7, 8), (2.95, 4), (3.15, 10),
               (3.45, 6), (3.9, 8), (4.3, 4), (5.0, 8), (5.75, 10),
               (5.9, 6), (6.2, 4), (6.32, -22), (6.55, 6), (6.85, 34),
               (7.15, 152), (7.29, 130), (7.43, 150), (7.57, 140),
               (7.71, 147), (11.0, 146)],
    'miring': [(0, -6), (0.8, -6), (1.1, -18), (1.45, -10), (1.85, -24),
               (2.02, 26), (2.20, 30), (2.45, 20), (2.7, 8), (2.95, -2),
               (3.15, 18), (3.45, -28), (3.9, -8), (4.3, -6), (5.0, -12),
               (5.75, -18), (5.9, -10), (6.2, -14), (6.32, 30), (6.55, 34),
               (6.85, 28), (7.15, 20), (7.7, 14), (9.0, 10), (11.0, 8)],
    'lengan': [(0, 35), (0.8, 35), (0.95, -34), (1.1, 74), (1.45, 50),
               (1.85, 40), (2.02, -58), (2.20, -64), (2.45, -30), (2.7, 30),
               (2.95, 35), (3.15, -78), (3.45, 94), (3.9, 86), (4.3, 30),
               (5.0, 78), (5.75, 80), (5.9, 45), (6.2, 70), (6.32, -72),
               (6.85, -40), (7.15, 30), (7.7, 18), (9.2, 95), (10.0, 92),
               (11.0, 88)],
    'siku':   [(0, 95), (0.8, 95), (0.95, 70), (1.1, 4), (1.45, 45),
               (1.85, 90), (2.02, 35), (2.45, 55), (2.7, 85), (3.15, 80),
               (3.45, 3), (3.9, 8), (4.3, 70), (5.0, 18), (5.75, 16),
               (5.9, 60), (6.2, 25), (6.32, 30), (6.85, 45), (7.15, 55),
               (7.7, 40), (9.2, 128), (11.0, 128)],
    'kaki_dekat': [(0, 16), (0.8, 16), (1.1, 26), (1.45, 20), (1.85, 30),
                   (2.02, -18), (2.45, -30), (2.7, 24), (2.95, 18),
                   (3.45, 28), (3.9, 20), (4.3, 18), (5.0, 24), (5.75, 28),
                   (5.9, 22), (6.2, 30), (6.32, -26), (6.85, -28),
                   (7.15, 68), (7.7, 70), (11.0, 70)],
    'lutut_dekat': [(0, 22), (1.1, 20), (1.85, 48), (2.02, 40), (2.45, 52),
                    (2.7, 34), (2.95, 24), (3.45, 18), (3.9, 26), (4.3, 24),
                    (5.0, 34), (5.75, 36), (5.9, 30), (6.2, 26), (6.32, 50),
                    (6.85, 55), (7.15, 14), (11.0, 14)],
    'kaki_jauh': [(0, -16), (1.1, -24), (1.85, -10), (2.02, 26), (2.45, 34),
                  (2.7, -22), (2.95, -16), (3.45, -20), (3.9, -16),
                  (4.3, -14), (5.0, -20), (5.75, -22), (5.9, -16),
                  (6.2, -22), (6.32, 32), (6.85, 34), (7.15, 60), (11.0, 62)],
    'lutut_jauh': [(0, 18), (1.85, 42), (2.02, 36), (2.45, 48), (2.7, 30),
                   (2.95, 20), (3.45, 20), (4.3, 22), (5.0, 30), (5.75, 32),
                   (5.9, 26), (6.2, 24), (6.32, 46), (6.85, 50),
                   (7.15, 18), (11.0, 18)],
    'kepala': [(0, -4), (1.1, -8), (1.85, -16), (2.02, 34), (2.20, 38),
               (2.45, 24), (2.7, 8), (2.95, -4), (3.45, -10), (4.3, -4),
               (5.75, -4), (6.2, -10), (6.32, 32), (6.85, 18), (7.15, 8),
               (9.2, 18), (11.0, 16)],
}
NADIA = {   # masuk dari kiri 7.6-9.0 sambil jalan, lalu menengahi
    'x':      [(0, -90), (7.6, -90), (9.0, 430), (11.0, 430)],
    'y':      [(0, 0), (11.0, 0)],
    'miring': [(0, 4), (9.0, 4), (9.6, 0), (11.0, 0)],
    'lengan': [(0, 10), (7.6, 10), (9.0, 10), (9.4, 96), (9.9, 92), (11.0, 88)],
    'siku':   [(0, 30), (9.0, 30), (9.4, 12), (11.0, 16)],
    'kaki_dekat': [(0, 0), (11.0, 0)],
    'lutut_dekat': [(0, 0), (11.0, 0)],
    'kaki_jauh': [(0, 0), (11.0, 0)],
    'lutut_jauh': [(0, 0), (11.0, 0)],
    'kepala': [(0, 0), (9.6, -4), (11.0, -2)],
}
KOREO = [GALIH, JOKO, NADIA]

def halaman():
    b64 = base64.b64encode((ROOT / "latar-jalan.png").read_bytes()).decode()
    isi = (f'<image href="data:image/png;base64,{b64}" x="0" y="0" width="1280" '
           'height="720" preserveAspectRatio="none"/>')
    for i, p in enumerate(ADEGAN["pemain"]):
        c = A.KARAKTER[p["karakter"]]
        rig = B.rig(c, "samping", False, True).replace(' id="badan"', '')
        for n in ("bayangan", "rambut_belakang", "kepala", "wajah", "rambut_depan"):
            rig = rig.replace(f' id="{n}"', f' data-nama="{n}"')
        rig = rig.replace('<g data-bagian="lengan"',
                          '<g opacity="0" data-bagian="lengan_asli"', 1)
        isi += f'<g id="p{i}">{rig}{lengan_baru(c)}</g>'
    # efek kartun: garis angin pukulan/tendangan meleset, debu jatuh, bintang pusing
    angin = ''.join(
        f'<path d="M{x} {y} q70 -14 150 -4" stroke="#ffffff" stroke-width="7" '
        f'fill="none" stroke-linecap="round" opacity=".85"/>' for x, y in
        [(600, 268), (612, 300), (596, 332)])
    isi += f'<g id="angin" opacity="0">{angin}</g>'
    angin2 = ''.join(
        f'<path d="M{x} {y} q-70 -14 -150 -4" stroke="#ffffff" stroke-width="7" '
        f'fill="none" stroke-linecap="round" opacity=".85"/>' for x, y in
        [(668, 262), (656, 294), (672, 326)])
    isi += f'<g id="angin2" opacity="0">{angin2}</g>'
    debu = ''.join(f'<ellipse cx="{x}" cy="652" rx="{r}" ry="{r // 2}" '
                   f'fill="#e8dcc4" opacity=".8"/>'
                   for x, r in [(790, 42), (862, 58), (934, 42)])
    isi += f'<g id="debu" opacity="0">{debu}</g>'
    bintang = ''
    for a in range(3):
        bx, by = 862 + 54 * math.cos(a * 2.1), 300 + 20 * math.sin(a * 2.1)
        bintang += (f'<path d="M{bx} {by - 17} L{bx + 5} {by - 5} L{bx + 17} {by} '
                    f'L{bx + 5} {by + 5} L{bx} {by + 17} L{bx - 5} {by + 5} '
                    f'L{bx - 17} {by} L{bx - 5} {by - 5}Z" fill="#ffd83d" '
                    f'stroke="#e09a00" stroke-width="2"/>')
    isi += f'<g id="bintang" opacity="0">{bintang}</g>'
    def ledakan(cx, cy, r, warna="#ffd83d"):
        pts = []
        for a in range(16):
            rr = r if a % 2 == 0 else r * 0.45
            pts.append(f"{cx + rr * math.cos(a * math.pi / 8):.0f},{cy + rr * math.sin(a * math.pi / 8):.0f}")
        return (f'<polygon points="{" ".join(pts)}" fill="{warna}" '
                f'stroke="#e09a00" stroke-width="3" stroke-linejoin="round"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{r * 0.30:.0f}" fill="#fff3d9"/>')
    # pukulan kena pipi Joko +- (700, 262); garis kecepatan di belakang tinju
    garis1 = ''.join(f'<path d="M{x} {y} h-92" stroke="#ffffff" stroke-width="6" '
                     f'stroke-linecap="round" opacity=".9"/>' for x, y in
                     [(648, 238), (656, 266), (646, 294)])
    isi += f'<g id="kena1" opacity="0">{garis1}{ledakan(702, 262, 58)}</g>'
    # tendangan salto kena Joko +- (768, 318)
    garis2 = ''.join(f'<path d="M{x} {y} q-64 26 -118 22" stroke="#ffffff" '
                     f'stroke-width="6" fill="none" stroke-linecap="round" opacity=".9"/>'
                     for x, y in [(726, 262), (714, 300), (726, 340)])
    isi += f'<g id="kena2" opacity="0">{garis2}{ledakan(778, 212, 62, "#ffb03d")}</g>'
    def efek_besar(cx, cy, nama, benih):
        """speed lines radial panjang + cincin gelombang kejut + percikan petir"""
        garis = ''
        for a in range(30):
            ang = a * 2 * math.pi / 30 + 0.11 * math.sin(benih + a * 2.7)
            ragam = 0.5 + 0.5 * math.sin(benih * 3 + a * 4.3)
            r0 = 74 + 34 * ragam
            r1 = 350 + 300 * (0.5 + 0.5 * math.cos(benih + a * 1.9))
            warna = ("#ffffff", "#ffe45e", "#ffffff", "#ffb03d")[a % 4]
            garis += (f'<line x1="{cx + r0 * math.cos(ang):.0f}" y1="{cy + r0 * math.sin(ang):.0f}" '
                      f'x2="{cx + r1 * math.cos(ang):.0f}" y2="{cy + r1 * math.sin(ang):.0f}" '
                      f'stroke="{warna}" stroke-width="{3.5 + 4.5 * ragam:.1f}" stroke-linecap="round"/>')
        petir = ''
        for a in range(7):
            ang = benih + a * 2 * math.pi / 7 + 0.35
            pts = []
            for s in range(5):
                r = 42 + s * 40
                goyang = 0 if s in (0, 4) else (16 if s % 2 else -16)
                px = cx + r * math.cos(ang) - goyang * math.sin(ang)
                py = cy + r * math.sin(ang) + goyang * math.cos(ang)
                pts.append(f"{px:.0f},{py:.0f}")
            petir += (f'<polyline points="{" ".join(pts)}" fill="none" stroke="#ffe45e" '
                      f'stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>'
                      f'<polyline points="{" ".join(pts)}" fill="none" stroke="#ffffff" '
                      f'stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>')
        return (f'<g id="{nama}garis" opacity="0">{garis}</g>'
                f'<g id="{nama}cincinA" opacity="0"><circle cx="{cx}" cy="{cy}" r="62" '
                f'fill="none" stroke="#ffffff" stroke-width="11"/></g>'
                f'<g id="{nama}cincinB" opacity="0"><circle cx="{cx}" cy="{cy}" r="62" '
                f'fill="none" stroke="#ffe45e" stroke-width="6"/></g>'
                f'<g id="{nama}petir" opacity="0">{petir}</g>')
    isi += efek_besar(702, 262, "ledak1", 0.7)    # pukulan kena pipi
    isi += efek_besar(778, 212, "ledak2", 2.4)    # tendangan salto kena
    # debu mendarat Galih sesudah salto
    debu2 = ''.join(f'<ellipse cx="{x}" cy="652" rx="{r}" ry="{r // 2}" '
                    f'fill="#e8dcc4" opacity=".85"/>' for x, r in [(596, 40), (672, 56), (748, 40)])
    isi += f'<g id="debu2" opacity="0">{debu2}</g>'
    # dunia digetarkan (screen shake) saat kena; kilat putih di luar getaran
    isi = (f'<g id="dunia">{isi}</g>'
           '<rect id="kilat" x="-20" y="-20" width="1320" height="760" '
           'fill="#ffffff" opacity="0"/>')
    return '<body style="margin:0">' + B.bungkus(isi, 1280, 720)

def pose_berkelahi(p, i, t):
    _, balik, y0, skala = PEMAIN[i]
    v = dict(A.pose(p, i, t, DUR), balik=balik, y0=y0, skala=skala, prop='')
    k = KOREO[i]
    for kanal, titik in k.items():
        v[kanal] = jalur(titik, t)
    # kepala tertinggal sepersekian detik dari badan (tidak satu balok)
    v['kepala'] = jalur(k['kepala'], max(0, t - 0.10)) + 0.35 * max(-28, min(28, jalur(k['miring'], max(0, t - 0.10)) - v['miring']))
    # lengan follow-through: tertinggal dari badan + ayun menyusul sesudah serangan
    v['lengan'] = jalur(k['lengan'], max(0, t - 0.045))
    v['siku'] = jalur(k['siku'], max(0, t - 0.045))
    for t0, amp in ((1.1, 9), (2.20, 15), (3.45, 13), (5.9, 10), (6.85, 12)):
        if t > t0:
            v['lengan'] += amp * math.exp(-4.5 * (t - t0)) * math.sin((t - t0) * 2 * math.pi * 3.2)
            v['siku'] += amp * 0.7 * math.exp(-4.5 * (t - t0)) * math.sin((t - t0) * 2 * math.pi * 3.2 - 0.9)
    # reaksi terdorong: getar mereda (overshoot lalu settle) sesudah kena dorong/pukul angin
    goyang = {0: [(1.15, 9), (3.45, 6)], 1: [(2.20, 12), (6.32, 15)], 2: []}[i]
    for t0, amp in goyang:
        if t > t0:
            d = math.exp(-3.6 * (t - t0)) * math.sin((t - t0) * 2 * math.pi * 2.6)
            v['miring'] += amp * d
            v['x'] += amp * 0.8 * d * (1 if i == 0 else -1)
    # rambut follow-through: berayun menyusul gerakan badan
    v['rambut'] = 0.30 * max(-30, min(30, jalur(k['miring'], max(0, t - 0.14)) - v['miring'])) \
        + 2.2 * math.sin(t * 2 * math.pi * 1.7 + i * 2.0) * (1 if t < 7.6 else 0.3)
    # kuda-kuda memantul mengikuti napas + jaga lengan naik-turun berlawanan fase
    if t < 0.9 and i < 2:
        ph = t * 2 * math.pi * 2.0 + i * math.pi
        v['y'] += -7 * abs(math.sin(ph))
        v['miring'] += 2.5 * math.sin(ph)
        v['lengan'] += 7 * math.sin(ph + 1.2)
        v['siku'] += 9 * math.sin(ph)
        v['kepala'] += 2 * math.sin(ph - 0.8)
    # pergulatan dorong-dorongan 5.0-5.75: badan bergetar
    if 5.0 <= t <= 5.75 and i < 2:
        v['x'] += (5 if i == 0 else -5) * math.sin(t * 2 * math.pi * 7)
        v['y'] += -3 * abs(math.sin(t * 2 * math.pi * 7 + i))
    # Joko melambai-lambai kehilangan keseimbangan 6.05-6.8
    if i == 1 and 6.32 <= t <= 7.15:
        v['lengan'] += 55 * math.sin((t - 6.32) * 2 * math.pi * 2.6)
    # Nadia berjalan masuk 7.2-8.6: langkah + ayun lengan lawan kaki
    if i == 2 and 7.6 <= t <= 9.0:
        ph = 2 * math.pi * 1.15 * (t - 7.6)
        ayun, maju = math.sin(ph), math.cos(ph)
        v['kaki_dekat'] = 24 * ayun
        v['kaki_jauh'] = -24 * ayun
        v['lutut_dekat'] = 44 * max(0, maju)
        v['lutut_jauh'] = 44 * max(0, -maju)
        v['lengan'] = -20 * ayun
        v['siku'] = 24 - 10 * ayun
        v['y'] = -4 * abs(maju)
    # ekspresi: marah saat berkelahi, kaget saat pukulan meleset / jatuh
    if i < 2 and t < 7.6:
        v.update(wajah='marah', alis=-17, alis_y=3, mata=0.82)
    if (i == 1 and 1.95 <= t <= 2.9) or (i == 0 and 3.4 <= t <= 4.0) or (i == 1 and 6.25 <= t <= 7.2):
        v.update(wajah='kaget', alis=0, alis_y=-8, mata=1.22)
    if i == 1 and t >= 7.15:      # Joko duduk pusing, mata menyipit
        v.update(wajah='sedih', alis=14, alis_y=0, mata=0.72)
    if i == 0 and t >= 9.0:      # Galih menunduk malu ditengahi
        v.update(wajah='sedih', alis=14, alis_y=0, mata=0.8)
    if i == 2 and t >= 9.0:      # Nadia menegur
        v.update(wajah='marah', alis=-15, alis_y=3, mata=0.85)
    # squash & stretch: jongkok/terdorong = gepeng melebar, melayang = memanjang
    jongkok = jepit(v['y'] / 95) if not (i == 1 and t > 7.0) else 0
    melayang = jepit(-v['y'] / 45) if v['y'] < 0 else 0
    sq = -0.085 * jongkok + 0.055 * melayang
    for t0, amp in ((1.45, .10), (2.75, .11), (4.3, .09), (6.85, .12), (7.15, .14), (7.43, .06)):
        if t > t0:  # impuls mendarat/jatuh: gepeng lalu memantul mereda
            sq += -amp * math.exp(-5.0 * (t - t0)) * math.cos((t - t0) * 2 * math.pi * 3.4)
    if t < 0.9 and i < 2:  # squash mengikuti pantulan kuda-kuda
        sq += -0.03 * abs(math.sin(t * 2 * math.pi * 2.0 + i * math.pi))
    v['sqy'] = 1 + sq
    v['sqx'] = 1 - 0.75 * sq
    udara = jepit(-v['y'] / 60) if v['y'] < 0 else 0
    v['bayangan'] = 1 - 0.35 * udara
    v['bayangan_op'] = 1 - 0.35 * udara
    return v

def atur_efek(page, t):
    def jendela(a, b):
        return jepit(min((t - a) / 0.08, (b - t) / 0.12, 1)) if a <= t <= b else 0
    efek = {
        'angin2': jendela(3.42, 3.95),                            # pukulan Joko meleset
        'kena1': jendela(2.0, 2.52),                              # pukulan Galih KENA pipi
        'kena2': jendela(6.20, 6.58),                             # tendangan salto KENA
        'debu2': jendela(6.8, 7.5),                               # Galih mendarat salto
        'debu': jendela(7.08, 7.9),                               # Joko jatuh duduk
        'bintang': jendela(7.3, 11.0),                            # bintang pusing Joko
    }
    # bintang berputar pelan di atas kepala Joko
    putar = 18 * math.sin(t * 2 * math.pi * 0.7)
    js = ''.join(f"document.getElementById('{k}').setAttribute('opacity',{v:.2f});"
                 for k, v in efek.items())
    js += (f"document.getElementById('bintang').setAttribute('transform',"
           f"'rotate({putar:.1f} 862 300)');")
    for nama, (cx, cy, t0) in (('kena1', (702, 262, 2.0)), ('kena2', (778, 212, 6.20))):
        sk = 0.70 + 0.95 * jepit((t - t0) / 0.10) if t >= t0 else 0.70  # ledakan lebih besar
        js += (f"document.getElementById('{nama}').setAttribute('transform',"
               f"'translate({cx} {cy}) scale({sk:.2f}) translate({-cx} {-cy})');")
    # --- efek besar v4: speed lines, cincin kejut, petir, kilat, screen shake ---
    kilat, geser_x, geser_y = 0.0, 0.0, 0.0
    for nama, cx, cy, t0, amp in (('ledak1', 702, 262, 2.02, 10),
                                   ('ledak2', 778, 212, 6.22, 13)):
        dt = t - t0
        # speed lines: muncul sesaat sebelum kena, menyapu keluar, lalu pudar
        op_garis = jendela(t0 - 0.14, t0 + 0.44)
        sk_garis = 0.55 + 0.65 * jepit((t - (t0 - 0.14)) / 0.20)
        # cincin gelombang kejut mengembang dan memudar (dua lapis, jeda 0,08 dtk)
        cincin = []
        for jeda, jauh in ((0.0, 3.4), (0.08, 2.7)):
            d = dt - jeda
            if 0 <= d <= 0.45:
                cincin.append((0.92 * (1 - d / 0.45), 0.30 + jauh * jepit(d / 0.45)))
            else:
                cincin.append((0.0, 0.30))
        # percikan petir berkedip cepat lalu pudar
        if 0 <= dt <= 0.36:
            op_petir = (1.0 if int(dt * FPS) % 2 == 0 else 0.30) * (1 - dt / 0.55)
        else:
            op_petir = 0.0
        sk_petir = 1 + 0.35 * jepit(dt / 0.36) if dt > 0 else 1
        for akhir, op, sk in (('garis', op_garis, sk_garis),
                              ('cincinA', cincin[0][0], cincin[0][1]),
                              ('cincinB', cincin[1][0], cincin[1][1]),
                              ('petir', op_petir, sk_petir)):
            js += (f"document.getElementById('{nama}{akhir}').setAttribute('opacity',{op:.2f});"
                   f"document.getElementById('{nama}{akhir}').setAttribute('transform',"
                   f"'translate({cx} {cy}) scale({sk:.2f}) translate({-cx} {-cy})');")
        # kilat putih 2-3 frame saat kena
        if 0 <= dt < 0.04:
            kilat = max(kilat, 0.78)
        elif 0.04 <= dt < 0.08:
            kilat = max(kilat, 0.42)
        elif 0.08 <= dt < 0.12:
            kilat = max(kilat, 0.18)
        # screen shake kecil lalu reda
        if 0 <= dt <= 0.40:
            reda = amp * math.exp(-11 * dt)
            geser_x += reda * math.sin(dt * 2 * math.pi * 17)
            geser_y += reda * 0.7 * math.cos(dt * 2 * math.pi * 15)
    js += (f"document.getElementById('kilat').setAttribute('opacity',{kilat:.2f});"
           f"document.getElementById('dunia').setAttribute('transform',"
           f"'translate({geser_x:.1f} {geser_y:.1f})');")
    page.evaluate(js)

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "video"
    with B.sync_playwright() as pw:
        br = pw.chromium.launch()
        page = br.new_page(viewport={"width": 1280, "height": 720})
        page.set_content(halaman())
        if mode == "sheet":
            times = [0.4, 1.1, 1.85, 2.04, 2.16, 2.6, 3.6, 5.4, 5.9, 6.14,
                     6.24, 6.36, 6.95, 7.4, 9.8]
            imgs = []
            for t in times:
                atur_efek(page, t)
                page.evaluate(JS, [pose_berkelahi(p, i, t)
                                   for i, p in enumerate(ADEGAN["pemain"])])
                imgs.append(Image.open(io.BytesIO(page.screenshot())).resize((512, 288)))
            sheet = Image.new("RGB", (512 * 5, 288 * 3), "white")
            for i, im in enumerate(imgs):
                sheet.paste(im, ((i % 5) * 512, (i // 5) * 288))
            sheet.save(ROOT / "sheet-berkelahi-v4-cek.jpg", quality=88)
            print("sheet jadi")
            return
        ff = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
             "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
             "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
             "-c:a", "aac", "-t", str(DUR), str(ROOT / "adegan-berkelahi-v4.mp4")],
            stdin=subprocess.PIPE)
        for n in range(round(DUR * FPS)):
            t = n / FPS
            atur_efek(page, t)
            page.evaluate(JS, [pose_berkelahi(p, i, t)
                               for i, p in enumerate(ADEGAN["pemain"])])
            ff.stdin.write(page.screenshot())
        ff.stdin.close()
        if ff.wait():
            sys.exit("ffmpeg gagal")
        br.close()
    print("video jadi")

if __name__ == "__main__":
    main()
