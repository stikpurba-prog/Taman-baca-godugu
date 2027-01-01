#!/usr/bin/env python3
"""Render Shorts kecoak dapur pola InfoEkspress: three.js, 720x1280, 30 fps.
Mode: sheet | chunk <i> <n> | strip <t0> <t1> <nama>"""
import io, json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent
W, H, FPS = 720, 1280, 30
TIMING = json.loads((ROOT / "timing-v2.json").read_text())
DUR = TIMING["dur"]

def halaman():
    html = (ROOT / "scene-v6.html").read_text(encoding="utf-8")
    three = "./three.module.js" if (ROOT/"three.module.js").exists() else "../hajatan/three.module.js"
    return html.replace("__THREE__", three).replace("__TIMING__", json.dumps(TIMING))

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    from playwright.sync_api import sync_playwright
    scene_html = ROOT / "scene-render-v6.html"
    scene_html.write_text(halaman(), encoding="utf-8")
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--allow-file-access-from-files",
                                      "--use-gl=swiftshader",
                                      "--enable-unsafe-swiftshader"])
        page = br.new_page(viewport={"width": W, "height": H})
        page.on("pageerror", lambda e: print("pageerror:", e, flush=True))
        page.goto(scene_html.as_uri())
        page.wait_for_function("window.siap===true", timeout=60000)
        def frame(t):
            page.evaluate(f"window.setTime({t:.4f})")
            return page.screenshot()
        if mode == "sheet":
            from PIL import Image
            times = [round(s["s"] + (s["e"] - s["s"]) * 0.62, 2) for s in TIMING["shots"]]
            imgs = []
            for t in times:
                im = Image.open(io.BytesIO(frame(t))).convert("RGB")
                im.save(ROOT / f"v6-frame-{len(imgs)+1:02d}-{t:05.1f}.png")
                imgs.append(im.resize((288, 512)))
                print("frame sheet", t, flush=True)
            from PIL import ImageDraw
            for i2, im2 in enumerate(imgs):
                d = ImageDraw.Draw(im2)
                d.rectangle([0, 0, 52, 42], fill=(0, 0, 0))
                d.text((10, 8), str(i2 + 1), fill=(255, 255, 0), font_size=26)
            cols = 5
            rows = -(-len(imgs) // cols)
            sheet = Image.new("RGB", (288 * cols, 512 * rows), "white")
            for i, im in enumerate(imgs):
                sheet.paste(im, ((i % cols) * 288, (i // cols) * 512))
            sheet.save(ROOT / "sheet-gambar-dulu-v6.jpg", quality=90)
            print("sheet jadi")
            br.close(); return
        if mode == "zoom":
            from PIL import Image
            t = (TIMING["shots"][1]["s"] + TIMING["shots"][1]["e"]) / 2
            im = Image.open(io.BytesIO(frame(t))).convert("RGB")
            im.save(ROOT / "sampel-kecoak-v6.jpg", quality=92)
            print("zoom jadi t=", t)
            br.close(); return
        if mode == "strip":
            from PIL import Image
            t0, t1, nama = float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
            imgs = []
            t = t0
            while t <= t1 + 1e-6:
                imgs.append(Image.open(io.BytesIO(frame(t))).convert("RGB").resize((240, 427)))
                t += 0.1
            sheet = Image.new("RGB", (240 * len(imgs), 427), "white")
            for i, im in enumerate(imgs):
                sheet.paste(im, (i * 240, 0))
            sheet.save(ROOT / nama, quality=90)
            print("strip jadi", nama)
            br.close(); return
        if mode == "chunk":
            idx = int(sys.argv[2]); nch = int(sys.argv[3]) if len(sys.argv) > 3 else 6
            n_total = round(DUR * FPS)
            per = -(-n_total // nch)
            mulai, selesai = idx * per, min(n_total, (idx + 1) * per)
            keluar = ROOT / f"kecoak-v2-chunk{idx}.mp4"
            ff = subprocess.Popen(
                ["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe",
                 "-framerate", str(FPS), "-i", "-", "-an",
                 "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17",
                 "-preset", "medium", str(keluar)], stdin=subprocess.PIPE)
            for k in range(mulai, selesai):
                ff.stdin.write(frame(k / FPS))
                if k % 100 == 0:
                    print(f"chunk{idx} frame {k}/{selesai}", flush=True)
            ff.stdin.close()
            if ff.wait():
                sys.exit("ffmpeg chunk gagal")
            br.close()
            print("chunk jadi:", keluar)
            return
        sys.exit(f"mode tidak dikenal {mode}")

if __name__ == "__main__":
    main()
