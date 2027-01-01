#!/usr/bin/env python3
"""Render Shorts semut dapur ala InfoEkspress v3 arah jalan diperbaiki: three.js, 720x1280, 30 fps.
Mode: sheet | chunk <i> | strip (strip gerak 0,1 dtk dari hasil lokal/GH tidak dipakai di sini)
Frame analitik dari t -> gerakan kontinu, tanpa jitter."""
import io, json, os, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent
W, H, FPS = 720, 1280, 30
TIMING = json.loads((ROOT / "timing-v3.json").read_text())
DUR = TIMING["dur"]

def halaman():
    html = (ROOT / "scene-v3.html").read_text(encoding="utf-8")
    three = "../hajatan/three.module.js"
    if (ROOT / "three.module.js").exists():
        three = "./three.module.js"
    return html.replace("__THREE__", three).replace("__TIMING__", json.dumps(TIMING))

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "sheet"
    from playwright.sync_api import sync_playwright
    scene_html = ROOT / "scene-render-v3.html"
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
                im.save(ROOT / f"cek-v3-frame-{t:05.1f}.png")
                imgs.append(im.resize((288, 512)))
                print("frame sheet", t, flush=True)
            cols = 4
            rows = -(-len(imgs) // cols)
            sheet = Image.new("RGB", (288 * cols, 512 * rows), "white")
            for i, im in enumerate(imgs):
                sheet.paste(im, ((i % cols) * 288, (i // cols) * 512))
            sheet.save(ROOT / "sheet-semut-dapur-v3-cek.jpg", quality=90)
            print("sheet jadi")
            br.close(); return
        if mode == "chunk":
            idx = int(sys.argv[2]); nch = int(sys.argv[3]) if len(sys.argv) > 3 else 6
            n_total = round(DUR * FPS)
            per = -(-n_total // nch)
            mulai, selesai = idx * per, min(n_total, (idx + 1) * per)
            keluar = ROOT / f"semut-dapur-v3-chunk{idx}.mp4"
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
