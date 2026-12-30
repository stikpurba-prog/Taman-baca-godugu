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
FPS, DUR = 25, 10.4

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
            e = lewat(u) if (t1 - t0) <= 0.28 and abs(v1 - v0) >= 34 else halus(u)
            return v0 + (v1 - v0) * e
    return titik[-1][1]

# --- koreografi per tokoh: kanal -> keyframe ---
# lengan: 85 = lurus ke depan (pukulan/dorong), -45 = ancang ke belakang,
#         35 + siku 95 = kuda-kuda jaga. siku: 0 lurus, besar = menekuk ke atas.
# kaki_dekat: positif ke depan; tendangan 78 + lutut kecil.
# miring: positif = condong kanan layar. Galih hadap kanan -> positif = ke depan;
#         Joko hadap kiri -> negatif = ke depan, positif = terdorong ke belakang.
GALIH = {
    'x':      [(0, 520), (0.8, 520), (1.15, 462), (1.45, 470), (1.85, 458),
               (2.05, 548), (2.45, 552), (2.9, 520), (3.3, 505), (3.75, 500),
               (4.0, 512), (4.55, 520), (5.0, 545), (5.75, 560), (5.9, 538), (6.05, 604),
               (6.45, 585), (7.2, 575), (8.6, 560), (10.4, 560)],
    'y':      [(0, 0), (1.15, -14), (1.45, 6), (1.85, 20), (2.05, -6),
               (2.45, 8), (3.3, 90), (3.75, 92), (4.0, 0), (4.55, 4),
               (5.0, 8), (5.75, 10), (6.05, 0), (6.45, 6), (10.4, 0)],
    'miring': [(0, 6), (0.8, 6), (1.15, -17), (1.45, -6), (1.85, -10),
               (2.05, 24), (2.45, 24), (2.9, 8), (3.3, 14), (3.75, 12),
               (4.0, -10), (4.55, -4), (5.0, 10), (5.75, 16), (5.9, -6), (6.05, 26),
               (6.45, 8), (7.2, 2), (8.6, 0), (9.4, 7), (10.4, 3)],
    'lengan': [(0, 35), (0.8, 35), (1.15, -38), (1.45, 20), (1.85, -72),
               (2.05, 92), (2.45, 84), (2.9, 35), (3.3, 55), (3.75, 55),
               (4.0, -78), (4.55, 30), (5.0, 78), (5.75, 80), (5.9, -30), (6.05, 92),
               (6.45, 40), (7.2, 18), (8.6, 6), (9.4, -12), (10.4, -6)],
    'siku':   [(0, 95), (0.8, 95), (1.15, 30), (1.45, 80), (1.85, 78),
               (2.05, 3), (2.45, 10), (2.9, 95), (3.3, 105), (3.75, 105),
               (4.0, 40), (4.55, 70), (5.0, 18), (5.75, 16), (6.05, 4),
               (6.45, 60), (7.2, 45), (8.6, 25), (10.4, 22)],
    'kaki_dekat': [(0, 16), (0.8, 16), (1.15, -24), (1.45, 8), (1.85, -14),
                   (2.05, 26), (2.9, 16), (3.3, 34), (3.75, 34), (4.0, 80),
                   (4.3, 78), (4.55, 18), (5.0, 24), (5.75, 28), (6.05, 30),
                   (6.45, 16), (10.4, 12)],
    'lutut_dekat': [(0, 22), (0.8, 22), (1.15, 40), (1.85, 55), (2.05, 18),
                    (3.3, 78), (3.75, 78), (4.0, 6), (4.3, 8), (4.55, 30),
                    (5.0, 34), (5.75, 36), (6.05, 20), (10.4, 14)],
    'kaki_jauh': [(0, -16), (1.15, 18), (1.85, 14), (2.05, -22), (2.9, -16),
                  (3.3, -6), (3.75, -6), (4.0, -18), (4.55, -14),
                  (5.0, -20), (5.75, -22), (6.05, -18), (10.4, -12)],
    'lutut_jauh': [(0, 18), (1.85, 30), (2.05, 26), (3.3, 72), (3.75, 72),
                   (4.0, 16), (5.0, 30), (5.75, 32), (10.4, 12)],
    'kepala': [(0, -4), (1.15, 10), (1.85, -6), (2.45, 8), (3.3, 12),
               (4.0, -8), (5.75, -4), (7.2, 0), (9.4, 14), (10.4, 10)],
}
JOKO = {
    'x':      [(0, 762), (0.8, 762), (1.1, 700), (1.45, 712), (1.85, 720),
               (2.05, 724), (2.45, 724), (2.9, 716), (3.15, 738),
               (3.45, 706), (3.9, 752), (4.3, 812), (4.65, 806),
               (5.0, 772), (5.75, 758), (6.05, 800), (6.45, 852),
               (6.8, 862), (7.2, 862), (10.4, 862)],
    'y':      [(0, 0), (1.1, 4), (1.85, 6), (2.05, 96), (2.45, 98),
               (2.9, 0), (3.15, 10), (3.45, 4), (3.9, 6), (4.3, -46),
               (4.65, 8), (5.0, 8), (5.75, 10), (6.05, -10), (6.45, 26),
               (6.8, 152), (6.94, 130), (7.08, 150), (7.2, 140), (7.34, 147), (10.4, 146)],
    'miring': [(0, -6), (0.8, -6), (1.1, -18), (1.45, -8), (1.85, -4),
               (2.05, -14), (2.45, -14), (2.9, -6), (3.15, 24),
               (3.45, -28), (3.9, -8), (4.3, 12), (4.65, 4), (5.0, -12),
               (5.75, -18), (6.05, 14), (6.45, 26), (6.8, 20), (7.3, 14),
               (8.6, 10), (10.4, 8)],
    'lengan': [(0, 35), (0.8, 35), (0.95, -34), (1.1, 74), (1.45, 52), (1.85, 35),
               (2.05, 55), (2.45, 55), (2.9, 30), (3.15, -78),
               (3.45, 94), (3.9, 86), (4.3, -40), (4.65, 25), (5.0, 78),
               (5.75, 80), (6.05, -45), (6.45, -70), (6.8, 30),
               (7.3, 18), (8.8, 95), (9.6, 92), (10.4, 88)],
    'siku':   [(0, 95), (0.8, 95), (0.95, 70), (1.1, 4), (1.45, 40), (1.85, 95),
               (2.05, 110), (2.45, 110), (2.9, 90), (3.15, 80),
               (3.45, 3), (3.9, 8), (4.3, 35), (4.65, 70), (5.0, 18),
               (5.75, 16), (6.05, 30), (6.45, 25), (6.8, 55), (7.3, 40),
               (8.8, 128), (9.6, 132), (10.4, 128)],
    'kaki_dekat': [(0, 16), (0.8, 16), (1.1, 26), (1.45, 18), (2.05, 36),
                   (2.45, 36), (2.9, 16), (3.45, 28), (3.9, 20),
                   (4.3, 30), (4.65, 20), (5.0, 24), (5.75, 28),
                   (6.05, -20), (6.45, -30), (6.8, 68), (7.3, 70), (10.4, 70)],
    'lutut_dekat': [(0, 22), (1.1, 20), (2.05, 82), (2.45, 82), (2.9, 24),
                    (3.45, 18), (4.3, 55), (4.65, 34), (5.0, 34),
                    (5.75, 36), (6.05, 45), (6.45, 50), (6.8, 14),
                    (10.4, 14)],
    'kaki_jauh': [(0, -16), (1.1, -24), (2.05, -4), (2.45, -4), (2.9, -16),
                  (3.45, -20), (4.3, -26), (4.65, -16), (5.0, -20),
                  (5.75, -22), (6.05, 22), (6.45, 30), (6.8, 60),
                  (7.3, 62), (10.4, 62)],
    'lutut_jauh': [(0, 18), (2.05, 76), (2.45, 76), (2.9, 20), (4.3, 60),
                   (4.65, 30), (5.0, 30), (5.75, 32), (6.05, 40),
                   (6.8, 18), (10.4, 18)],
    'kepala': [(0, -4), (1.1, -8), (2.05, 16), (2.45, 16), (2.9, -4),
               (3.45, -10), (4.3, 10), (5.75, -4), (6.45, 12), (6.8, 8),
               (8.8, 18), (10.4, 16)],
}
NADIA = {   # masuk dari kiri 7.2-8.6 sambil jalan, lalu menengahi
    'x':      [(0, -90), (7.2, -90), (8.6, 372), (10.4, 372)],
    'y':      [(0, 0), (10.4, 0)],
    'miring': [(0, 4), (8.6, 4), (9.2, 0), (10.4, 0)],
    'lengan': [(0, 10), (7.2, 10), (8.6, 10), (9.0, 96), (9.5, 92), (10.4, 88)],
    'siku':   [(0, 30), (8.6, 30), (9.0, 12), (10.4, 16)],
    'kaki_dekat': [(0, 0), (10.4, 0)],
    'lutut_dekat': [(0, 0), (10.4, 0)],
    'kaki_jauh': [(0, 0), (10.4, 0)],
    'lutut_jauh': [(0, 0), (10.4, 0)],
    'kepala': [(0, 0), (9.2, -4), (10.4, -2)],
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
    return '<body style="margin:0">' + B.bungkus(isi, 1280, 720)

def pose_berkelahi(p, i, t):
    _, balik, y0, skala = PEMAIN[i]
    v = dict(A.pose(p, i, t, DUR), balik=balik, y0=y0, skala=skala, prop='')
    k = KOREO[i]
    for kanal, titik in k.items():
        v[kanal] = jalur(titik, t)
    # kepala tertinggal sepersekian detik dari badan (tidak satu balok)
    v['kepala'] = jalur(k['kepala'], max(0, t - 0.10)) + 0.35 * (jalur(k['miring'], max(0, t - 0.10)) - v['miring'])
    # lengan follow-through: tertinggal dari badan + ayun menyusul sesudah serangan
    v['lengan'] = jalur(k['lengan'], max(0, t - 0.045))
    v['siku'] = jalur(k['siku'], max(0, t - 0.045))
    for t0, amp in ((1.1, 9), (2.05, 13), (3.45, 13), (4.0, 11), (6.05, 12)):
        if t > t0:
            v['lengan'] += amp * math.exp(-4.5 * (t - t0)) * math.sin((t - t0) * 2 * math.pi * 3.2)
            v['siku'] += amp * 0.7 * math.exp(-4.5 * (t - t0)) * math.sin((t - t0) * 2 * math.pi * 3.2 - 0.9)
    # reaksi terdorong: getar mereda (overshoot lalu settle) sesudah kena dorong/pukul angin
    goyang = {0: [(1.15, 9), (3.45, 6)], 1: [(2.05, 7), (4.0, 8), (6.05, 14)], 2: []}[i]
    for t0, amp in goyang:
        if t > t0:
            d = math.exp(-3.6 * (t - t0)) * math.sin((t - t0) * 2 * math.pi * 2.6)
            v['miring'] += amp * d
            v['x'] += amp * 0.8 * d * (1 if i == 0 else -1)
    # rambut follow-through: berayun menyusul gerakan badan
    v['rambut'] = 0.30 * (jalur(k['miring'], max(0, t - 0.14)) - v['miring']) \
        + 2.2 * math.sin(t * 2 * math.pi * 1.7 + i * 2.0) * (1 if t < 7.2 else 0.3)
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
    if i == 1 and 6.05 <= t <= 6.8:
        v['lengan'] += 55 * math.sin((t - 6.05) * 2 * math.pi * 2.6)
    # Nadia berjalan masuk 7.2-8.6: langkah + ayun lengan lawan kaki
    if i == 2 and 7.2 <= t <= 8.6:
        ph = 2 * math.pi * 1.15 * (t - 7.2)
        ayun, maju = math.sin(ph), math.cos(ph)
        v['kaki_dekat'] = 24 * ayun
        v['kaki_jauh'] = -24 * ayun
        v['lutut_dekat'] = 44 * max(0, maju)
        v['lutut_jauh'] = 44 * max(0, -maju)
        v['lengan'] = -20 * ayun
        v['siku'] = 24 - 10 * ayun
        v['y'] = -4 * abs(maju)
    # ekspresi: marah saat berkelahi, kaget saat pukulan meleset / jatuh
    if i < 2 and t < 7.2:
        v.update(wajah='marah', alis=-17, alis_y=3, mata=0.82)
    if (i == 1 and 2.0 <= t <= 2.6) or (i == 0 and 3.4 <= t <= 4.0):
        v.update(wajah='kaget', alis=0, alis_y=-8, mata=1.22)
    if i == 1 and t >= 6.8:      # Joko duduk pusing, mata menyipit
        v.update(wajah='sedih', alis=14, alis_y=0, mata=0.72)
    if i == 0 and t >= 8.6:      # Galih menunduk malu ditengahi
        v.update(wajah='sedih', alis=14, alis_y=0, mata=0.8)
    if i == 2 and t >= 8.6:      # Nadia menegur
        v.update(wajah='marah', alis=-15, alis_y=3, mata=0.85)
    # squash & stretch: jongkok/terdorong = gepeng melebar, melayang = memanjang
    jongkok = jepit(v['y'] / 95) if not (i == 1 and t > 6.6) else 0
    melayang = jepit(-v['y'] / 45) if v['y'] < 0 else 0
    sq = -0.085 * jongkok + 0.055 * melayang
    for t0, amp in ((1.45, .10), (2.9, .09), (4.65, .09), (6.8, .13), (7.08, .06)):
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
        'angin': max(jendela(2.02, 2.5), jendela(3.98, 4.35)),    # pukulan & tendangan Galih meleset
        'angin2': jendela(3.42, 3.95),                            # pukulan Joko meleset
        'debu': jendela(6.72, 7.5),                               # Joko jatuh duduk
        'bintang': jendela(6.9, 10.4),                            # bintang pusing Joko
    }
    # bintang berputar pelan di atas kepala Joko
    putar = 18 * math.sin(t * 2 * math.pi * 0.7)
    js = ''.join(f"document.getElementById('{k}').setAttribute('opacity',{v:.2f});"
                 for k, v in efek.items())
    js += (f"document.getElementById('bintang').setAttribute('transform',"
           f"'rotate({putar:.1f} 862 300)');")
    page.evaluate(js)

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "video"
    with B.sync_playwright() as pw:
        br = pw.chromium.launch()
        page = br.new_page(viewport={"width": 1280, "height": 720})
        page.set_content(halaman())
        if mode == "sheet":
            times = [0.4, 1.1, 1.85, 2.2, 3.15, 3.6, 4.1, 4.45, 5.4, 6.1,
                     6.6, 7.0, 8.0, 9.2, 10.2]
            imgs = []
            for t in times:
                atur_efek(page, t)
                page.evaluate(JS, [pose_berkelahi(p, i, t)
                                   for i, p in enumerate(ADEGAN["pemain"])])
                imgs.append(Image.open(io.BytesIO(page.screenshot())).resize((512, 288)))
            sheet = Image.new("RGB", (512 * 5, 288 * 3), "white")
            for i, im in enumerate(imgs):
                sheet.paste(im, ((i % 5) * 512, (i // 5) * 288))
            sheet.save(ROOT / "sheet-berkelahi-v2-cek.jpg", quality=88)
            print("sheet jadi")
            return
        ff = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
             "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
             "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
             "-c:a", "aac", "-t", str(DUR), str(ROOT / "adegan-berkelahi-v2.mp4")],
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
