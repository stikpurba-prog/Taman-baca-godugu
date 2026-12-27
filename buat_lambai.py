"""Lembar lambai 2D (8 frame, tampak depan) untuk 28 karakter aktif: lembar-lambai/<id>.png"""
import json, math, pathlib
from PIL import Image
import animasi as A, buat_lembar as L

out = pathlib.Path('lembar-lambai'); out.mkdir(exist_ok=True)
tinggi = {}
with L.B.sync_playwright() as pw:
    br = pw.chromium.launch(); page = br.new_page(viewport={'width': 1600, 'height': 720})
    for k in A.KARAKTER:
        if k in L.MATI: continue
        p = {'karakter': k, 'sudut': 'depan', 'x': 800, 'aksi': [{'nama': 'lambai', 'mulai': 0, 'selesai': 20}, {'nama': 'senyum', 'mulai': 0, 'selesai': 20}]}
        page.set_content(A.halaman({'latar': False, 'pemain': [p]}))
        sheet = Image.new('RGBA', (L.W * 8, L.H)); atas = L.DASAR
        for i in range(8):
            v = A.pose(p, 0, 2 + i / 8 * 0.625, 20); v.update(balik=1, y=0, napas=0, kedip=1)
            # satu siklus ayunan penuh dalam 8 frame supaya berulang mulus
            v['siku'] = 75 + 22 * math.sin(2 * math.pi * i / 8)
            page.evaluate(A.JS, [v]); g = L.tapak(L.foto(page, 'semua'))
            atas = min(atas, g.getbbox()[1]); sheet.paste(g, (i * L.W, 0))
        sheet.save(out / f'{k}.png', optimize=True); tinggi[k] = L.DASAR - atas
    br.close()
(out / 'tinggi.json').write_text(json.dumps(tinggi))
print('jadi', len(tinggi))
