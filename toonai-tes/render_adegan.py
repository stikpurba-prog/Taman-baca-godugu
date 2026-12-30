"""Tes cara ToonAI: gestur dikunci ke kata dialog.
Dialog (VO terkunci yang sudah ada, tanpa narator):
  Nadia 0.40-4.43 "Kalau bukunya itu-itu saja, nanti tidak ada yang datang. Terus tutup."
        menunjuk tumpukan buku tepat di kata "bukunya" (0.77)
  Galih 4.70-6.79 "Tuyulnya punya utang?"
        menoleh + kaget tepat di kata "Tuyulnya" (4.70)
  Nadia 7.10-8.42 "Tuyulnya nggak ada."
        geleng tepat di kata "nggak" (7.54)
Kamera diam, potong langsung ke yang bicara (crop medium).
"""
import base64, io, pathlib, subprocess, sys
import animasi as A
import bangun as B
from PIL import Image

ROOT = pathlib.Path(__file__).parent
FPS, DUR = 25, 9.2
ADEGAN = {
    "durasi": DUR, "fps": FPS, "latar": False,
    "pemain": [
        {"karakter": "01_kecil", "sudut": "depan", "x": 560, "aksi": [
            {"nama": "bicara", "mulai": 0.40, "selesai": 4.43},
            {"nama": "menunjuk", "arah": "kanan", "mulai": 0.77, "selesai": 2.60},
            {"nama": "bicara", "mulai": 7.10, "selesai": 8.42},
            {"nama": "geleng", "mulai": 7.54, "selesai": 8.60},
        ]},
        {"karakter": "19_kecil", "sudut": "depan", "x": 1060, "aksi": [
            {"nama": "kaget", "mulai": 4.70, "selesai": 6.79},
            {"nama": "bicara", "mulai": 4.70, "selesai": 6.79},
        ], "gerak": [
            {"t": 0, "toleh": -0.9}, {"t": 4.55, "toleh": -0.9},
            {"t": 4.85, "toleh": 0.9}, {"t": 6.79, "toleh": 0.9},
            {"t": 7.10, "toleh": -0.9}, {"t": DUR, "toleh": -0.9},
        ]},
    ],
}
# crop kamera per shot (koordinat kanvas 1600x720): (mulai, x0, lebar)
SHOTS = [(0.0, 200, 1200), (4.70, 560, 1000), (7.10, 60, 1000)]

def halaman():
    b64 = base64.b64encode((ROOT / "latar.png").read_bytes()).decode()
    isi = f'<image href="data:image/png;base64,{b64}" x="0" y="0" width="1600" height="720" preserveAspectRatio="xMidYMid slice"/>'
    # tumpukan buku di teras antara Nadia dan Galih, yang ditunjuk Nadia
    isi += ('<g>' + B.E(800, 668, 70, 10, '#000', 0, 'opacity=".22"')
            + B.buku(800, 640, 92, 26) + B.buku(806, 614, 82, 24) + B.buku(796, 590, 72, 22) + '</g>')
    for i, p in enumerate(ADEGAN["pemain"]):
        c = A.KARAKTER[p["karakter"]]
        nama = {s["nama"] for s in p.get("aksi", [])}
        rig = B.rig(c, "depan", False, bool(nama & set(A.TANGAN))).replace(' id="badan"', '')
        for n in ("bayangan", "rambut_belakang", "kepala", "wajah", "rambut_depan"):
            rig = rig.replace(f' id="{n}"', f' data-nama="{n}"')
        isi += f'<g id="p{i}">{rig}</g>'
    return '<body style="margin:0">' + B.bungkus(isi)

def crop_box(t):
    x0, w = [(s[1], s[2]) for s in SHOTS if t >= s[0]][-1]
    h = w * 9 // 16
    return (x0, 720 - h, x0 + w, 720)

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "video"
    with B.sync_playwright() as pw:
        br = pw.chromium.launch()
        page = br.new_page(viewport={"width": 1600, "height": 720})
        page.set_content(halaman())
        if mode == "sheet":
            times = [0.5, 1.2, 3.0, 4.9, 6.0, 7.8, 8.8]
            imgs = []
            for t in times:
                semua = [dict(A.pose(p, i, t, DUR), balik=1) for i, p in enumerate(ADEGAN["pemain"])]
                page.evaluate(A.JS, semua)
                im = Image.open(io.BytesIO(page.screenshot())).crop(crop_box(t)).resize((640, 360))
                imgs.append(im)
            sheet = Image.new("RGB", (640 * 4, 360 * 2), "white")
            for i, im in enumerate(imgs):
                sheet.paste(im, ((i % 4) * 640, (i // 4) * 360))
            sheet.save(ROOT / "sheet-cek.jpg", quality=88)
            print("sheet jadi")
            return
        ff = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
             "-i", str(ROOT / "nadia1.mp3"), "-i", str(ROOT / "galih.mp3"), "-i", str(ROOT / "nadia2.mp3"),
             "-filter_complex",
             "[1]adelay=400|400[a1];[2]adelay=4700|4700[a2];[3]adelay=7100|7100[a3];"
             "[a1][a2][a3]amix=inputs=3:normalize=0,apad=whole_dur=9.2[a]",
             "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
             "-c:a", "aac", "-t", str(DUR), str(ROOT / "adegan-dialog-kata-v1.mp4")],
            stdin=subprocess.PIPE)
        for n in range(round(DUR * FPS)):
            t = n / FPS
            semua = [dict(A.pose(p, i, t, DUR), balik=1) for i, p in enumerate(ADEGAN["pemain"])]
            page.evaluate(A.JS, semua)
            im = Image.open(io.BytesIO(page.screenshot())).crop(crop_box(t)).resize((1280, 720))
            buf = io.BytesIO(); im.save(buf, "PNG")
            ff.stdin.write(buf.getvalue())
        ff.stdin.close()
        if ff.wait():
            sys.exit("ffmpeg gagal")
        br.close()
    print("video jadi")

if __name__ == "__main__":
    main()
