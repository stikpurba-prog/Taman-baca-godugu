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
outdir = ROOT / f'frames-claude-savana-{chunk}'
outdir.mkdir(exist_ok=True)
print(f'chunk {chunk}: frame {f0}-{f1-1} dari {TOTAL}', flush=True)
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--allow-file-access-from-files',
        '--use-gl=swiftshader', '--enable-unsafe-swiftshader'])
    page = br.new_page(viewport={'width': 540, 'height': 960})
    page.set_default_timeout(600000)
    page.on('pageerror', lambda e: print('pageerror:', e, flush=True))
    page.on('console', lambda m: print('console:', m.type, m.text[:200], flush=True))
    page.on('requestfailed', lambda q: print('requestfailed:', q.url, q.failure, flush=True))
    page.goto((ROOT / 'render-scene-sarang-uji-kamera-v7-claude-savana.html').as_uri())
    import time as _t
    for _i in range(60):
        try:
            st = page.evaluate("() => [window.siap===true, window.tahap||'belum']")
        except Exception as e:
            st = ['eval-gagal', str(e)[:160]]
        print('tunggu siap', _i, st, flush=True)
        if st[0]:
            break
        _t.sleep(5)
    else:
        raise SystemExit('halaman tidak siap')
    for f in range(f0, f1):
        page.evaluate(f'window.setTime({f / FPS:.4f})')
        page.screenshot(path=str(outdir / f'f{f:05d}.jpg'), type='jpeg', quality=90)
        if f % 20 == 0:
            print('frame', f, flush=True)
    br.close()
out = ROOT / f'sarang-claude-savana-chunk{chunk}.mp4'
subprocess.run(['ffmpeg', '-y', '-framerate', str(FPS), '-start_number', str(f0),
    '-i', str(outdir / 'f%05d.jpg'), '-vf', 'scale=720:1280:flags=lanczos',
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium',
    '-r', str(FPS), str(out)], check=True)
print('chunk ok', out, out.stat().st_size, flush=True)
