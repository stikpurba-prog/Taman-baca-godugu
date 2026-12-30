"""Tes jalan: Nadia & Galih berjalan di jalan kampung pagi, dialog sambil jalan.
Kamera mengikuti dari samping (latar pan + tile cermin), langkah dikunci ke
kecepatan jalan supaya kaki tidak meluncur. Gestur dikunci kata seperti tes
sebelumnya. VO dialog terkunci yang sama (Nadia Rina, Galih Galih).
"""
import base64, io, math, pathlib, subprocess, sys
import animasi as A
import bangun as B
from PIL import Image

ROOT = pathlib.Path(__file__).parent
FPS, DUR = 25, 9.6
KECEPATAN = 150.0          # px/detik di layar 1280x720
FREQ = 0.72                # siklus jalan per detik (2 langkah)
ADEGAN = {
    "durasi": DUR, "fps": FPS, "latar": False,
    "pemain": [
        {"karakter": "01_kecil", "sudut": "samping", "x": 470, "aksi": [
            {"nama": "bicara", "mulai": 0.40, "selesai": 4.43},
            {"nama": "menunjuk", "arah": "kanan", "mulai": 0.77, "selesai": 2.60},
            {"nama": "bicara", "mulai": 7.10, "selesai": 8.42},
            {"nama": "geleng", "mulai": 7.54, "selesai": 8.60},
        ]},
        {"karakter": "19_kecil", "sudut": "samping", "x": 700, "aksi": [
            {"nama": "kaget", "mulai": 4.70, "selesai": 6.79},
            {"nama": "bicara", "mulai": 4.70, "selesai": 6.79},
        ]},
    ],
}
# posisi layar tetap (kamera mengikuti), Galih sedikit di belakang/atas
LAYAR = [(470, 652, 1.0), (700, 634, 0.94)]

JS = A.JS.replace(
    "el.setAttribute('transform', `translate(${v.x} ${672 + v.y}) scale(${v.balik} 1)`);",
    "el.setAttribute('transform', `translate(${v.x} ${v.y0 + v.y}) scale(${v.balik * v.skala} ${v.skala})`);")

def halaman():
    b64 = base64.b64encode((ROOT / "latar-jalan.png").read_bytes()).decode()
    tiles = ""
    for i in range(3):
        cermin = f'transform="translate({1280 * (i + 1)} 0) scale(-1 1)"' if i == 1 else f'transform="translate({1280 * i} 0)"'
        tiles += f'<image href="data:image/png;base64,{b64}" x="0" y="0" width="1280" height="720" preserveAspectRatio="none" {cermin}/>'
    isi = f'<g id="latar">{tiles}</g>'
    for i, p in enumerate(ADEGAN["pemain"]):
        c = A.KARAKTER[p["karakter"]]
        nama = {s["nama"] for s in p.get("aksi", [])}
        rig = B.rig(c, "samping", False, bool(nama & set(A.TANGAN))).replace(' id="badan"', '')
        for n in ("bayangan", "rambut_belakang", "kepala", "wajah", "rambut_depan"):
            rig = rig.replace(f' id="{n}"', f' data-nama="{n}"')
        isi += f'<g id="p{i}">{rig}</g>'
    return '<body style="margin:0">' + B.bungkus(isi, 1280, 720)

def pose_jalan(p, i, t):
    v = dict(A.pose(p, i, t, DUR), balik=1)
    x, y0, skala = LAYAR[i]
    v.update(x=x, y0=y0, skala=skala)
    # langkah sendiri: fase sama untuk kedua tokoh tapi digeser sedikit
    u = t + i * 0.35
    ayun = math.sin(u * 2 * math.pi * FREQ)
    maju = math.cos(u * 2 * math.pi * FREQ)
    v['kaki_dekat'] = 23 * ayun
    v['kaki_jauh'] = -23 * ayun
    v['lutut_dekat'] = 42 * max(0, maju)
    v['lutut_jauh'] = 42 * max(0, -maju)
    v['y'] = v.get('y', 0) - 3.5 * abs(maju)
    # lengan ayun lawan kaki, kecuali sedang menunjuk (prop aktif)
    if v.get('prop') != 'menunjuk':
        v['lengan'] = -19 * ayun
        v['siku'] = 12 - 8 * ayun
    return v

def geser_latar(page, t):
    off = -((KECEPATAN * t) % 2560)
    page.evaluate(f"document.getElementById('latar').setAttribute('transform','translate({off} 0)')")

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "video"
    with B.sync_playwright() as pw:
        br = pw.chromium.launch()
        page = br.new_page(viewport={"width": 1280, "height": 720})
        page.set_content(halaman())
        if mode == "sheet":
            times = [0.2, 0.9, 1.6, 2.3, 3.4, 5.0, 6.2, 7.8, 9.2]
            imgs = []
            for t in times:
                geser_latar(page, t)
                page.evaluate(JS, [pose_jalan(p, i, t) for i, p in enumerate(ADEGAN["pemain"])])
                imgs.append(Image.open(io.BytesIO(page.screenshot())).resize((640, 360)))
            sheet = Image.new("RGB", (640 * 3, 360 * 3), "white")
            for i, im in enumerate(imgs):
                sheet.paste(im, ((i % 3) * 640, (i // 3) * 360))
            sheet.save(ROOT / "sheet-jalan-cek.jpg", quality=88)
            print("sheet jadi")
            return
        ff = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
             "-i", str(ROOT / "nadia1.mp3"), "-i", str(ROOT / "galih.mp3"), "-i", str(ROOT / "nadia2.mp3"),
             "-filter_complex",
             "[1]adelay=400|400[a1];[2]adelay=4700|4700[a2];[3]adelay=7100|7100[a3];"
             "[a1][a2][a3]amix=inputs=3:normalize=0,apad=whole_dur=9.6[a]",
             "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
             "-c:a", "aac", "-t", str(DUR), str(ROOT / "adegan-jalan-v1.mp4")],
            stdin=subprocess.PIPE)
        for n in range(round(DUR * FPS)):
            t = n / FPS
            geser_latar(page, t)
            page.evaluate(JS, [pose_jalan(p, i, t) for i, p in enumerate(ADEGAN["pemain"])])
            ff.stdin.write(page.screenshot())
        ff.stdin.close()
        if ff.wait():
            sys.exit("ffmpeg gagal")
        br.close()
    print("video jadi")

if __name__ == "__main__":
    main()
