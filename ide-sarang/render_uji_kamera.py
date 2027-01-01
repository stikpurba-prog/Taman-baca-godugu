#!/usr/bin/env python3
"""Render uji kamera bergerak sarang pintu palsu, per chunk (GitHub Actions)."""
import pathlib, subprocess, sys, math
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent
FPS = 24
DURASI = 28.4
TOTAL = math.ceil(DURASI * FPS)
chunk, nchunks = int(sys.argv[1]), int(sys.argv[2])
per = math.ceil(TOTAL / nchunks)
f0, f1 = chunk * per, min(TOTAL, (chunk + 1) * per)
outdir = ROOT / f'frames-uji-kamera-{chunk}'
outdir.mkdir(exist_ok=True)
print(f'chunk {chunk}: frame {f0}-{f1-1} dari {TOTAL}', flush=True)
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--allow-file-access-from-files',
        '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    page = br.new_page(viewport={'width': 540, 'height': 960})
    page.set_default_timeout(600000)
    page.on('pageerror', lambda e: print('pageerror:', e, flush=True))
    page.goto((ROOT / 'render-scene-sarang-uji-kamera-v1.html').as_uri())
    page.wait_for_function('window.siap===true', timeout=600000)
    for f in range(f0, f1):
        page.evaluate(f'window.setTime({f / FPS:.4f})')
        page.screenshot(path=str(outdir / f'f{f:05d}.jpg'), type='jpeg', quality=90)
        if f % 20 == 0:
            print('frame', f, flush=True)
    br.close()
out = ROOT / f'sarang-uji-kamera-v1-chunk{chunk}.mp4'
subprocess.run(['ffmpeg', '-y', '-framerate', str(FPS), '-start_number', str(f0),
    '-i', str(outdir / 'f%05d.jpg'), '-vf', 'scale=720:1280:flags=lanczos',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium',
    '-r', str(FPS), str(out)], check=True)
print('chunk ok', out, out.stat().st_size, flush=True)
