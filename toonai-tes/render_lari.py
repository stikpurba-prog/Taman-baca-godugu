"""Tes lari lalu loncat: Galih di depan, Nadia menyusul di belakang.
Keduanya lari di jalan kampung pagi, loncat melewati genangan yang sama,
mendarat lutut menekuk, lalu jalan lagi. Lengan bervolume v2 dipakai ulang
dari render_jalan.py; bangun.py tidak diubah. Tanpa dialog (fokus gerakan).
Kamera mengikuti dari samping; genangan diam di dunia, bergerak relatif kamera.
"""
import base64, io, math, pathlib, subprocess, sys
import animasi as A
import bangun as B
from render_jalan import lengan_baru
from PIL import Image

ROOT = pathlib.Path(__file__).parent
FPS, DUR = 25, 9.2

# pemain: (karakter, x layar, y tanah, skala, geser fase loncat)
PEMAIN = [("19_kecil", 690, 654, 0.98, 0.0),    # Galih di depan
          ("01_kecil", 455, 636, 0.94, 0.62)]   # Nadia di belakang
ADEGAN = {"durasi": DUR, "fps": FPS, "latar": False,
          "pemain": [{"karakter": k, "sudut": "samping", "x": x, "aksi": []}
                     for k, x, *_ in PEMAIN]}

JS = A.JS.replace(
    "el.setAttribute('transform', `translate(${v.x} ${672 + v.y}) scale(${v.balik} 1)`);",
    "el.setAttribute('transform', `translate(${v.x} ${v.y0 + v.y}) rotate(${v.miring} 0 -300) scale(${v.balik * v.skala} ${v.skala})`);"
).replace(
    "el.querySelector('[data-nama=bayangan]').setAttribute('transform', `translate(0 ${-v.y})`);  // bayangan tetap di lantai",
    "el.querySelector('[data-nama=bayangan]').setAttribute('transform', `translate(0 ${-v.y}) scale(${v.bayangan} 1)`);"
    " el.querySelector('[data-nama=bayangan]').setAttribute('opacity', v.bayangan_op);")

def halus(u): return u * u * (3 - 2 * u)
def jepit(u): return max(0.0, min(1.0, u))
def campur(a, b, u): return a + (b - a) * halus(jepit(u))

def kecepatan(t):
    """kecepatan kamera/dunia px/detik mengikuti fase Galih"""
    if t < 0.8: return campur(150, 330, t / 0.8)          # jalan -> lari
    if t < 4.15: return 330.0                              # lari
    if t < 4.65: return campur(330, 300, (t - 4.15) / 0.5)  # ancang-ancang
    if t < 5.65: return 335.0                              # di udara
    if t < 6.15: return campur(300, 320, (t - 5.65) / 0.5)  # mendarat
    if t < 7.3: return campur(320, 165, (t - 6.15) / 1.15)  # melambat
    return 155.0                                           # jalan lagi

# offset dunia terintegrasi numerik (deterministik)
_OFFSET = [0.0]
for _n in range(1, round(DUR * 200) + 1):
    _OFFSET.append(_OFFSET[-1] + kecepatan((_n - 0.5) / 200) / 200)
def offset(t):
    i = min(len(_OFFSET) - 1, max(0, round(t * 200)))
    return _OFFSET[i]

# genangan: tepat di bawah Galih saat puncak loncat (t=5.15)
GENANGAN_DUNIA = offset(5.15) + PEMAIN[0][1]

def halaman():
    b64 = base64.b64encode((ROOT / "latar-jalan.png").read_bytes()).decode()
    tiles = ""
    for i in range(4):
        cermin = f'transform="translate({1280 * (i + 1)} 0) scale(-1 1)"' if i % 2 else f'transform="translate({1280 * i} 0)"'
        tiles += f'<image href="data:image/png;base64,{b64}" x="0" y="0" width="1280" height="720" preserveAspectRatio="none" {cermin}/>'
    genangan = (
        '<g id="genangan">'
        '<ellipse cx="0" cy="664" rx="215" ry="21" fill="#7fc4e8" opacity="0.85"/>'
        '<ellipse cx="-30" cy="660" rx="160" ry="14" fill="#a8dcf5" opacity="0.8"/>'
        '<ellipse cx="60" cy="668" rx="90" ry="8" fill="#5aa8d8" opacity="0.55"/>'
        '<path d="M-150 658 Q-90 652 -30 658 M40 654 Q100 649 150 655" stroke="#eaf7ff" '
        'stroke-width="3" fill="none" stroke-linecap="round" opacity="0.9"/>'
        '</g>'
        '<g id="cipratan" opacity="0" fill="#a8dcf5">'
        + ''.join(f'<circle cx="{dx}" cy="{664 - h}" r="{r}"/>' for dx, h, r in
                  [(-70, 16, 5), (-40, 30, 6), (-12, 40, 5), (18, 34, 6), (48, 22, 5), (76, 12, 4)])
        + '</g>')
    isi = f'<g id="latar">{tiles}</g>' + genangan
    for i, p in enumerate(ADEGAN["pemain"]):
        c = A.KARAKTER[p["karakter"]]
        rig = B.rig(c, "samping", False, True).replace(' id="badan"', '')
        for n in ("bayangan", "rambut_belakang", "kepala", "wajah", "rambut_depan"):
            rig = rig.replace(f' id="{n}"', f' data-nama="{n}"')
        rig = rig.replace('<g data-bagian="lengan"',
                          '<g opacity="0" data-bagian="lengan_asli"', 1)
        isi += f'<g id="p{i}">{rig}{lengan_baru(c)}</g>'
    return '<body style="margin:0">' + B.bungkus(isi, 1280, 720)

def pose_lari(p, i, t):
    """fase per tokoh: jalan->lari (0-0.8), lari, ancang jongkok 4.15-4.65,
    loncat 4.65-5.65, mendarat 5.65-6.15, melambat, jalan lagi. Nadia +0.62 dtk."""
    _, x, y0, skala, geser = PEMAIN[i]
    u = t - geser
    v = dict(A.pose(p, i, t, DUR), balik=1, x=x, y0=y0, skala=skala, prop='')
    # siklus langkah: jalan 0.72 -> lari 1.55 siklus/detik, fase terintegrasi kasar
    def fase(tt):
        if tt < 0: return 0.72 * tt
        if tt < 0.8: return 0.72 * tt + (1.55 - 0.72) * tt * tt / (2 * 0.8)
        return 0.72 * 0.8 + (1.55 - 0.72) * 0.4 + 1.55 * (tt - 0.8)
    ph = 2 * math.pi * (fase(u) + i * 0.31)
    ayun, maju = math.sin(ph), math.cos(ph)
    # bobot lari 0..1 (naik di awal, turun setelah mendarat)
    if u < 0.8: lari = halus(jepit(u / 0.8))
    elif u < 6.15: lari = 1.0
    elif u < 7.3: lari = 1 - halus((u - 6.15) / 1.15)
    else: lari = 0.0
    amp = campur(23, 44, lari)                      # ayunan kaki
    v['kaki_dekat'] = amp * ayun
    v['kaki_jauh'] = -amp * ayun
    tekuk = campur(42, 88, lari)                    # lutut saat kaki diayun depan
    v['lutut_dekat'] = tekuk * max(0, maju) + campur(0, 26, lari) * max(0, -maju)
    v['lutut_jauh'] = tekuk * max(0, -maju) + campur(0, 26, lari) * max(0, maju)
    v['lengan'] = -campur(19, 40, lari) * ayun      # lengan lawan kaki, kuat saat lari
    v['siku'] = campur(20, 58, lari) - campur(11, 22, lari) * ayun
    v['miring'] = campur(2, 16, lari)               # badan condong ke depan
    v['kepala'] = campur(0, -8, lari)               # kepala tetap menatap depan
    # pantulan badan + fase melayang lari (kedua kaki lepas tanah sesaat)
    v['y'] = -campur(3.5, 9, lari) * abs(maju) - 13 * lari * max(0, math.sin(ph * 2)) ** 2
    tinggi = 0.0
    if 4.15 <= u < 4.65:                            # ancang-ancang jongkok
        w = halus((u - 4.15) / 0.5)
        v['y'] = campur(v['y'], 56, w)
        v['kaki_dekat'] = campur(v['kaki_dekat'], 44, w)
        v['kaki_jauh'] = campur(v['kaki_jauh'], 26, w)
        v['lutut_dekat'] = campur(v['lutut_dekat'], 80, w)
        v['lutut_jauh'] = campur(v['lutut_jauh'], 62, w)
        v['lengan'] = campur(v['lengan'], -52, w)   # lengan ke belakang
        v['siku'] = campur(v['siku'], 24, w)
        v['miring'] = campur(v['miring'], 18, w)
    elif 4.65 <= u < 5.65:                          # loncat: parabola 1 detik
        s = (u - 4.65) / 1.0
        tinggi = 165 * 4 * s * (1 - s)
        v['y'] = 56 * (1 - halus(min(1, s * 3))) - tinggi
        naik = math.sin(math.pi * s)
        # kaki: tolakan lurus di awal, menekuk di udara, siap mendarat di akhir
        v['kaki_dekat'] = campur(-8, 38, s) + 14 * naik
        v['kaki_jauh'] = campur(-20, 16, s) - 6 * naik
        v['lutut_dekat'] = 42 + 58 * naik
        v['lutut_jauh'] = 48 + 44 * naik
        v['lengan'] = campur(52, -34, s)            # lengan terangkat lalu turun
        v['siku'] = 34 + 26 * naik
        v['miring'] = campur(16, 6, s)
        v['kepala'] = -6
        v['mata'] = 1.12                            # mata melebar senang/kaget
    elif 5.65 <= u < 6.15:                          # mendarat: lutut menekuk menyerap
        w = math.sin(math.pi * (u - 5.65) / 0.5)
        v['y'] = 42 * w
        v['kaki_dekat'] = campur(38, v['kaki_dekat'], (u - 5.65) / 0.5) + 6 * w
        v['kaki_jauh'] = campur(16, v['kaki_jauh'], (u - 5.65) / 0.5)
        v['lutut_dekat'] = campur(30, v['lutut_dekat'], (u - 5.65) / 0.5) + 34 * w
        v['lutut_jauh'] = campur(28, v['lutut_jauh'], (u - 5.65) / 0.5) + 26 * w
        v['lengan'] = campur(-34, v['lengan'], (u - 5.65) / 0.5)
        v['miring'] = campur(8, v['miring'], (u - 5.65) / 0.5) + 5 * w
    # bayangan mengecil & memudar saat di udara
    udara = jepit(tinggi / 165)
    v['bayangan'] = 1 - 0.45 * udara
    v['bayangan_op'] = 1 - 0.45 * udara
    return v

def atur_dunia(page, t):
    off = offset(t)
    page.evaluate(f"document.getElementById('latar').setAttribute('transform','translate({-(off % 2560)} 0)')")
    gx = GENANGAN_DUNIA - off
    page.evaluate(f"document.getElementById('genangan').setAttribute('transform','translate({gx} 0)')")
    # cipratan saat Galih/Nadia mendarat di tepi genangan
    cip = 0.0
    for geser in (0.0, 0.62):
        d = abs(t - (5.68 + geser))
        if d < 0.22: cip = max(cip, 1 - d / 0.22)
    page.evaluate(f"const c=document.getElementById('cipratan');"
                  f"c.setAttribute('transform','translate({gx + 120} 0)');c.setAttribute('opacity',{cip:.2f})")

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "video"
    with B.sync_playwright() as pw:
        br = pw.chromium.launch()
        page = br.new_page(viewport={"width": 1280, "height": 720})
        page.set_content(halaman())
        if mode == "sheet":
            times = [0.4, 1.6, 2.8, 4.0, 4.5, 4.95, 5.35, 5.85, 7.0, 8.6]
            imgs = []
            for t in times:
                atur_dunia(page, t)
                page.evaluate(JS, [pose_lari(p, i, t) for i, p in enumerate(ADEGAN["pemain"])])
                imgs.append(Image.open(io.BytesIO(page.screenshot())).resize((512, 288)))
            sheet = Image.new("RGB", (512 * 5, 288 * 2), "white")
            for i, im in enumerate(imgs):
                sheet.paste(im, ((i % 5) * 512, (i // 5) * 288))
            sheet.save(ROOT / "sheet-lari-loncat-cek.jpg", quality=88)
            print("sheet jadi")
            return
        ff = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
             "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
             "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
             "-c:a", "aac", "-t", str(DUR), str(ROOT / "adegan-lari-loncat-v1.mp4")],
            stdin=subprocess.PIPE)
        for n in range(round(DUR * FPS)):
            t = n / FPS
            atur_dunia(page, t)
            page.evaluate(JS, [pose_lari(p, i, t) for i, p in enumerate(ADEGAN["pemain"])])
            ff.stdin.write(page.screenshot())
        ff.stdin.close()
        if ff.wait():
            sys.exit("ffmpeg gagal")
        br.close()
    print("video jadi")

if __name__ == "__main__":
    main()
