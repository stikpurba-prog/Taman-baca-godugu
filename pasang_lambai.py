"""Buat maps-godugu/_lambai.html + .js dari maps asli. File asli tidak diubah."""
import pathlib, re
d = pathlib.Path(__file__).parent / 'maps-godugu'
js = (d / 'scene-map-godugu-v5.js').read_text()
lama = 'await loadActors(); resetActors();'   # tokoh 3D Kampung Kita tidak dipakai
assert lama in js, 'maps berubah: baris loadActors tidak ditemukan'
js = js.replace(lama, '')
akhir = 'window.ready = true;'
assert akhir in js
js = js.replace(akhir, akhir + '\n  window.mulaiLambai();', 1)
tambah = (d / 'lambai-rumah.js').read_text().replace("siapkanLambai().catch(e => { window.galat = String(e && e.stack || e); });",
    "window.mulaiLambai = () => siapkanLambai().catch(e => { window.galat = String(e && e.stack || e); });")
# taruh fungsi tambahan sebelum blok startup supaya sudah terdefinisi saat dipanggil
i = js.index('(async () => {\n  await treeBelt();')
js = js[:i] + tambah + '\n' + js[i:]
(d / '_lambai.js').write_text(js)
html = (d / 'scene-map-godugu-v5.html').read_text()
html = html.replace('../trailer/three.module.js', '../node_modules/three/build/three.module.js').replace('../trailer/addons/', '../node_modules/three/examples/jsm/')
html = html.replace('./scene-map-godugu-v5.js', './_lambai.js')
(d / '_lambai.html').write_text(html)
print('siap: maps-godugu/_lambai.html')
