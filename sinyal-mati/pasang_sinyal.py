"""Buat maps-godugu/_sinyal.html + .js dari maps asli Godugu v5. File asli tidak diubah.
Jalankan dari root repo: python sinyal-mati/pasang_sinyal.py"""
import pathlib
root = pathlib.Path(__file__).parent.parent
d = root / 'maps-godugu'
js = (d / 'scene-map-godugu-v5.js').read_text()
lama = 'await loadActors(); resetActors();'   # tokoh 3D Kampung Kita tidak dipakai
assert lama in js, 'maps berubah: baris loadActors tidak ditemukan'
js = js.replace(lama, '')
akhir = 'window.ready = true;'
assert akhir in js
js = js.replace(akhir, akhir + '\n  window.mulaiSinyal();', 1)
tambah = (root / 'sinyal-mati' / 'sinyal-scene.js').read_text().replace(
    "siapkanSinyal().catch(e => { window.galat = String(e && e.stack || e); });",
    "window.mulaiSinyal = () => siapkanSinyal().catch(e => { window.galat = String(e && e.stack || e); });")
i = js.index('(async () => {\n  await treeBelt();')
js = js[:i] + tambah + '\n' + js[i:]
(d / '_sinyal.js').write_text(js)
html = (d / 'scene-map-godugu-v5.html').read_text()
html = html.replace('../trailer/three.module.js', '../node_modules/three/build/three.module.js').replace('../trailer/addons/', '../node_modules/three/examples/jsm/')
html = html.replace('./scene-map-godugu-v5.js', './_sinyal.js')
(d / '_sinyal.html').write_text(html)
print('siap: maps-godugu/_sinyal.html')
