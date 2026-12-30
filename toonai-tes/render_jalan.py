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

def lengan_baru(c):
    """Lengan bervolume (koreksi Bos: tangan terlalu datar): lebih tebal,
    bayangan sisi belakang + sorotan sisi depan, telapak dan jari terbaca.
    Hanya lapisan gambar di skrip render; bangun.py tidak diubah."""
    kx, ky, _ = B.UKURAN[c['grup']]
    baju = B.u(c['atasan'][1])
    # lengan bawah + tangan (ikut sendi siku)
    bawah = (
        # bentuk utama: tebal di siku, mengecil ke pergelangan
        B.P('M-17 -366 C-19 -330 -16 -300 -12 -276 L14 -276 C17 -305 18 -335 17 -366 '
            'Q0 -374 -17 -366Z', B.KU, 1.6)
        # bayangan sisi belakang/bawah lengan
        + B.N('M-17 -366 C-19 -330 -16 -300 -12 -276 L-2 -276 C-6 -305 -7 -338 -6 -370 '
              'Q-13 -372 -17 -366Z', '#8a5636', .38)
        # sorotan sisi depan
        + B.N('M9 -364 C11 -335 11 -305 9 -280 L14 -276 C17 -305 18 -335 17 -366 '
              'Q13 -368 9 -364Z', '#fff3d9', .5)
        # tangan santai: telapak + jari melengkung terbaca
        + '<g data-prop="">'
        + B.P('M-12 -278 L14 -278 C19 -266 19 -252 15 -243 Q12 -238 9 -244 Q7 -236 2 -241 '
              'Q0 -233 -5 -239 Q-9 -232 -12 -240 C-16 -252 -16 -266 -12 -278Z', B.KU, 1.6)
        + B.N('M-12 -278 L-3 -278 C-5 -262 -5 -250 -3 -240 Q-7 -234 -11 -241 '
              'C-15 -253 -15 -266 -12 -278Z', '#8a5636', .35)
        + B.L('M9 -262 Q7 -252 9 -245 M2 -262 Q0 -252 2 -243 M-5 -262 Q-7 -252 -5 -244',
              '#9a653f', 1.7)
        # jempol di sisi depan
        + B.P('M13 -270 C20 -266 22 -258 18 -252 Q14 -248 12 -255 C11 -261 11 -266 13 -270Z', B.KU, 1.4)
        + '</g>'
        # tangan menunjuk: telunjuk lurus memanjang, jari lain melipat
        + '<g data-prop="menunjuk" opacity="0">'
        + B.P('M-12 -278 L14 -278 C18 -268 18 -258 15 -250 L8 -250 L7 -214 Q7 -206 2 -206 '
              'Q-3 -206 -3 -214 L-4 -248 Q-10 -243 -12 -252 C-15 -262 -15 -270 -12 -278Z', B.KU, 1.6)
        + B.N('M-12 -278 L-4 -278 L-4 -248 Q-10 -243 -12 -252 C-15 -262 -15 -270 -12 -278Z',
              '#8a5636', .35)
        + B.L('M14 -262 Q9 -258 5 -260 M13 -253 Q8 -250 4 -251', '#9a653f', 1.7)
        + B.P('M13 -272 C20 -268 22 -260 18 -254 Q14 -250 12 -257 C11 -263 11 -268 13 -272Z', B.KU, 1.4)
        + '</g>')
    siku = B.sendi('siku', 0, -358, bawah)
    atas = (
        # kulit lengan atas di bawah lengan baju
        B.P('M-18 -410 L19 -410 C20 -392 19 -376 17 -362 Q0 -354 -17 -362 '
            'C-19 -378 -19 -394 -18 -410Z', B.KU, 1.6)
        + B.N('M-18 -410 L-7 -410 C-8 -392 -8 -376 -6 -364 Q-12 -361 -17 -362 '
              'C-19 -378 -19 -394 -18 -410Z', '#8a5636', .38)
        + B.N('M10 -410 L19 -410 C20 -392 19 -376 17 -362 Q13 -359 10 -361 '
              'C11 -378 11 -394 10 -410Z', '#fff3d9', .5)
        # lengan baju tebal menyatu bahu, ada lipatan dan bayangan bawah
        + B.P('M-24 -452 C-27 -430 -26 -412 -23 -396 Q0 -388 23 -396 '
              'C26 -416 25 -438 19 -454 Q0 -468 -24 -452Z', baju, 1.7)
        + B.N('M-24 -452 C-27 -430 -26 -412 -23 -396 Q-13 -392 -6 -391 '
              'C-9 -414 -9 -438 -5 -460 Q-16 -462 -24 -452Z', '#000000', .22)
        + B.N('M12 -458 C17 -438 18 -416 16 -398 Q20 -397 23 -396 '
              'C26 -416 25 -438 19 -454 Q16 -457 12 -458Z', '#ffffff', .28)
        + B.L('M-22 -402 Q0 -394 22 -402', '#000000', 2.2, .3))
    return (f'<g transform="scale({kx} {ky})">'
            + B.sendi('lengan', 0, -444, atas + siku) + '</g>')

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
        # lengan asli disembunyikan, diganti lapisan lengan bervolume
        rig = rig.replace('<g data-bagian="lengan"',
                          '<g opacity="0" data-bagian="lengan_asli"', 1)
        isi += f'<g id="p{i}">{rig}{lengan_baru(c)}</g>'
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
        v['siku'] = 20 - 11 * ayun   # siku menekuk alami saat ayun
    else:
        v['siku'] += 9 * v.get('tunjuk', 0)   # menunjuk tidak kaku lurus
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
            sheet.save(ROOT / "sheet-jalan-v2-cek.jpg", quality=88)
            print("sheet jadi")
            return
        ff = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
             "-i", str(ROOT / "nadia1.mp3"), "-i", str(ROOT / "galih.mp3"), "-i", str(ROOT / "nadia2.mp3"),
             "-filter_complex",
             "[1]adelay=400|400[a1];[2]adelay=4700|4700[a2];[3]adelay=7100|7100[a3];"
             "[a1][a2][a3]amix=inputs=3:normalize=0,apad=whole_dur=9.6[a]",
             "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "19",
             "-c:a", "aac", "-t", str(DUR), str(ROOT / "adegan-jalan-v2.mp4")],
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
