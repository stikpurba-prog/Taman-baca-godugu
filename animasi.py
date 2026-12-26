"""Render adegan/*.json menjadi video/*.mp4.

    python animasi.py                     # semua adegan
    python animasi.py adegan/contoh.json  # satu adegan
    python animasi.py --cek               # periksa JSON saja, tanpa render
"""
import json, math, pathlib, subprocess, sys
import bangun as B

SUDUT = ('depan', 'samping', 'belakang', 'pojok')
KANAL = {'x': None, 'y': 0, 'lengan_kiri': 0, 'lengan_kanan': 0, 'lengan': 0,
         'siku_kiri': 0, 'siku_kanan': 0, 'siku': 0,
         'kaki_dekat': 0, 'kaki_jauh': 0, 'kepala': 0, 'mulut': 0,
         'lutut_dekat': 0, 'lutut_jauh': 0, 'tunduk': 0, 'toleh': 0}
DS = ('depan', 'samping')
AKSI = {'lambai': 'depan', 'bicara': None, 'angguk': None, 'lompat': None, 'jalan': 'samping', 'geleng': 'depan',
        'senyum': None, 'sedih': None, 'marah': None, 'kaget': None,
        'duduk': DS, 'bawa_buku': DS, 'pegang_hp': DS, 'menunjuk': DS, 'tepuk_tangan': 'depan'}
TANGAN = ('bawa_buku', 'pegang_hp', 'menunjuk', 'tepuk_tangan')   # satu saja pada satu waktu
# ekspresi: (sudut alis, naik-turun alis, bukaan mata, tunduk)
EKSPRESI = {'senyum': (0, -2, .72, 0), 'sedih': (16, 0, .8, .7), 'marah': (-17, 3, .78, .2), 'kaget': (0, -8, 1.25, 0)}
KARAKTER = {f"{c['id']}_{c['grup']}": c for c in B.KAR}

def periksa(a, nama):
    def salah(pesan): sys.exit(f'{nama}: {pesan}')
    for k in a:
        if k not in ('durasi', 'fps', 'latar', 'pemain'): salah(f'kunci tidak dikenal "{k}"')
    if not 0 < a.get('durasi', 0) <= 60: salah('"durasi" wajib, 0-60 detik')
    if not a.get('pemain'): salah('"pemain" wajib diisi')
    for p in a['pemain']:
        for k in p:
            if k not in ('karakter', 'sudut', 'x', 'balik', 'aksi', 'gerak'): salah(f'kunci pemain tidak dikenal "{k}"')
        if p.get('karakter') not in KARAKTER: salah(f'karakter tidak ada: {p.get("karakter")}. Pilihan: {", ".join(KARAKTER)}')
        sudut = p.get('sudut', 'depan')
        if sudut not in SUDUT: salah(f'sudut harus salah satu dari {SUDUT}')
        for s in p.get('aksi', []):
            n = s.get('nama')
            if n not in AKSI: salah(f'aksi tidak dikenal "{n}". Pilihan: {", ".join(AKSI)}')
            boleh = (AKSI[n],) if isinstance(AKSI[n], str) else AKSI[n]
            if boleh and sudut not in boleh: salah(f'aksi "{n}" hanya untuk sudut {" / ".join(boleh)}')
            if s.get('arah', 'kanan') not in ('kanan', 'kiri'): salah('"arah" harus "kanan" atau "kiri"')
            if not 0 <= s.get('mulai', -1) < s.get('selesai', -1): salah(f'aksi "{n}" perlu 0 <= mulai < selesai')
        tangan = sorted((s['mulai'], s['selesai'], s['nama']) for s in p.get('aksi', []) if s['nama'] in TANGAN + ('lambai',))
        for (_, akhir, n1), (awal, _, n2) in zip(tangan, tangan[1:]):
            if awal < akhir and (n1 in TANGAN or n2 in TANGAN): salah(f'aksi "{n1}" dan "{n2}" tidak boleh bersamaan')
        for f in p.get('gerak', []):
            if 't' not in f: salah('setiap isi "gerak" perlu "t" (detik)')
            for k in f:
                if k != 't' and k not in KANAL: salah(f'kanal tidak dikenal "{k}". Pilihan: {", ".join(KANAL)}')

def halus(t): return t * t * (3 - 2 * t)

def nilai(gerak, kanal, t, bawaan):
    titik = sorted((f['t'], f[kanal]) for f in gerak if kanal in f)
    if not titik: return bawaan
    if t <= titik[0][0]: return titik[0][1]
    for (t0, v0), (t1, v1) in zip(titik, titik[1:]):
        if t <= t1: return v0 + (v1 - v0) * halus((t - t0) / (t1 - t0)) if t1 > t0 else v1
    return titik[-1][1]

def turun_duduk(p, m):
    """seberapa jauh badan turun saat duduk (m: 0 berdiri, 1 duduk)"""
    ky = B.UKURAN[KARAKTER[p['karakter']]['grup']][1]
    if p.get('sudut', 'depan') == 'samping': return 155 * ky * (1 - math.cos(math.radians(88 * m)))
    return 135 * ky if m > .5 else 0

def pose(p, i, t, durasi=None):
    g = p.get('gerak', [])
    v = {k: nilai(g, k, t, d) for k, d in KANAL.items() if k != 'x'}
    v['x'] = nilai(g, 'x', t, p.get('x', 800))
    v.update(wajah='netral', alis=0, alis_y=0, mata=1, duduk=0, prop='', tunjuk=0, tepuk=1, jempol=0)
    samping = p.get('sudut', 'depan') == 'samping'
    # gerakan tangan dihitung terakhir supaya menggantikan ayunan lengan saat jalan
    for s in sorted(p.get('aksi', []), key=lambda s: s['nama'] in TANGAN):
        a, b = s['mulai'], s['selesai']
        if not a <= t <= b: continue
        u = t - a
        masuk = halus(min(1, u / .3, (b - t) / .3))   # transisi halus di awal dan akhir
        n = s['nama']
        if n == 'lambai':
            v['lengan_kanan'] += masuk * 75
            v['siku_kanan'] += masuk * (95 + 25 * math.sin(u * 2 * math.pi * 2))
        elif n == 'bicara': v['mulut'] = 1 if math.sin(u * 23) + math.sin(u * 13) > .1 else 0
        elif n == 'angguk': v['tunduk'] += masuk * max(0, math.sin(u * 2 * math.pi * 1.6))
        elif n == 'geleng': v['toleh'] += masuk * math.sin(u * 2 * math.pi * 1.8)
        elif n in EKSPRESI:
            sudut_alis, naik, mata, tunduk = EKSPRESI[n]
            v['alis'] = sudut_alis * masuk; v['alis_y'] = naik * masuk
            v['mata'] = 1 + (mata - 1) * masuk; v['tunduk'] += tunduk * masuk
            if masuk > .5: v['wajah'] = n
        elif n == 'lompat': v['y'] -= 80 * abs(math.sin(math.pi * u / (b - a) * max(1, round((b - a) / .6))))
        elif n == 'jalan':
            ayun = masuk * math.sin(u * 2 * math.pi * 1.4)
            v['kaki_dekat'] += 22 * ayun; v['kaki_jauh'] -= 22 * ayun
            maju = math.cos(u * 2 * math.pi * 1.4)          # lutut menekuk saat kaki diayun ke depan
            v['lutut_dekat'] += masuk * 45 * max(0, maju); v['lutut_jauh'] += masuk * 45 * max(0, -maju)
            v['lengan'] -= 20 * ayun; v['siku'] += masuk * 15 - 10 * ayun; v['y'] -= masuk * 4 * abs(math.cos(u * 2 * math.pi * 1.4))
        elif n == 'duduk':
            # tidak berdiri lagi bila duduk berlangsung sampai akhir adegan
            keluar = 1 if durasi and b >= durasi else (b - t) / .6
            m = halus(max(0, min(1, u / .6, keluar)))
            v['duduk'] = m; v['y'] += turun_duduk(p, m)
            if samping:
                for k, sudut_akhir in (('kaki_dekat', 88), ('kaki_jauh', 85), ('lutut_dekat', 88), ('lutut_jauh', 85)):
                    v[k] = v[k] * (1 - m) + sudut_akhir * m
        elif n in TANGAN:
            v['prop'] = n
            if samping:
                bahu, siku = B.LENGAN_SAMPING[n]
                v['lengan'] = v['lengan'] * (1 - masuk) + bahu * masuk
                v['siku'] = v['siku'] * (1 - masuk) + siku * masuk
            if n == 'pegang_hp':
                v['tunduk'] += masuk; v['jempol'] = math.sin(u * 11)
                v['mata'] *= 1 - .4 * masuk
                if samping: v['kepala'] += 12 * masuk
            elif n == 'menunjuk':
                v['tunjuk'] = masuk
                if not samping: v['prop'] = 'menunjuk_' + s.get('arah', 'kanan')
            elif n == 'tepuk_tangan':
                v['tepuk'] = abs(math.sin(u * math.pi * 2.6))     # 0 = telapak bertemu
    fase = (t + i * 1.3) % 4
    v['kedip'] = max(.08, abs(fase - 3.85) / .1) if 3.75 < fase < 3.95 else 1
    v['napas'] = -1.5 * (1 - math.cos(t * 2 * math.pi / 3))
    return v

def bangku(p):
    """bangku kayu di tempat pemain duduk; diam walau pemain berjalan sebelumnya"""
    c = KARAKTER[p['karakter']]; kx, ky, _ = B.UKURAN[c['grup']]; Hi = c['badan'][2]
    samping = p.get('sudut', 'depan') == 'samping'
    mulai = min(s['mulai'] for s in p['aksi'] if s['nama'] == 'duduk')
    x = nilai(p.get('gerak', []), 'x', mulai + .6, p.get('x', 800))
    if samping: kiri, kanan, tinggi = -55 * kx, 100 * kx, 138 * ky
    else: kiri, kanan, tinggi = -(Hi + 55) * kx, (Hi + 55) * kx, 132 * ky
    balik = -1 if p.get('balik') else 1
    kaki = ''.join(B.R(k, -tinggi + 12, 14, tinggi - 12, '#5a3521', 2, f'stroke="{B.T}" stroke-width="1.5"') for k in (kiri + 8, kanan - 22))
    papan = B.R(kiri, -tinggi, kanan - kiri, 18, '#8a5a34', 4, f'stroke="{B.T}" stroke-width="1.8"')
    return f'<g transform="translate({x} 672) scale({balik} 1)">{kaki}{papan}</g>'

def halaman(a):
    isi = f'<g filter="url(#blur)">{B.latar()}</g>' if a.get('latar', True) else ''
    isi += ''.join(bangku(p) for p in a['pemain'] if any(s['nama'] == 'duduk' for s in p.get('aksi', [])))
    for i, p in enumerate(a['pemain']):
        c = KARAKTER[p['karakter']]
        nama = {s['nama'] for s in p.get('aksi', [])}
        rig = B.rig(c, p.get('sudut', 'depan'), 'duduk' in nama, bool(nama & set(TANGAN))).replace(' id="badan"', '')
        for n in ('bayangan', 'rambut_belakang', 'kepala', 'wajah', 'rambut_depan'):
            rig = rig.replace(f' id="{n}"', f' data-nama="{n}"')
        isi += f'<g id="p{i}">{rig}</g>'
    return '<body style="margin:0">' + B.bungkus(isi)

JS = '''(semua) => semua.forEach((v, i) => {
  const el = document.getElementById('p' + i);
  el.setAttribute('transform', `translate(${v.x} ${672 + v.y}) scale(${v.balik} 1)`);
  // lengan/kaki tampak samping: sudut positif = ke depan
  const arah = {lengan_kiri:-1, lengan_kanan:-1, lengan:-1, siku_kiri:-1, siku_kanan:-1, siku:-1, kaki_dekat:-1, kaki_jauh:-1, lutut_dekat:1, lutut_jauh:1, kepala:1};
  el.querySelector('[data-nama=bayangan]').setAttribute('transform', `translate(0 ${-v.y})`);  // bayangan tetap di lantai
  el.querySelectorAll('[data-bagian]').forEach(b => {
    const n = b.dataset.bagian;
    if (n === 'fitur') { b.setAttribute('transform', `translate(${5 * v.toleh} ${6 * v.tunduk})`); return; }
    if (n === 'alis') {
      const s = +(b.dataset.arah || 1);
      b.setAttribute('transform', `translate(0 ${v.alis_y}) rotate(${s * v.alis} ${b.dataset.px} ${b.dataset.py})`); return;
    }
    let t = `rotate(${arah[n] * v[n]} ${b.dataset.px} ${b.dataset.py})`;
    if (n === 'kepala') t = `translate(0 ${v.napas + 4 * v.tunduk}) ` + t;
    b.setAttribute('transform', t);
  });
  // gerakan tambahan
  el.querySelectorAll('[data-kaki]').forEach(k => k.setAttribute('opacity', (k.dataset.kaki === 'duduk') === (v.duduk > .5) ? 1 : 0));
  el.querySelectorAll('[data-prop]').forEach(g => g.setAttribute('opacity', g.dataset.prop === v.prop ? 1 : 0));
  // tampak depan: lengan asli disembunyikan bila diganti pose baru (kanan = sisi kanan layar)
  const ganti = {bawa_buku:['lengan_kanan','lengan_kiri'], tepuk_tangan:['lengan_kanan','lengan_kiri'],
                 pegang_hp:['lengan_kanan'], menunjuk_kanan:['lengan_kanan'], menunjuk_kiri:['lengan_kiri']};
  if (el.querySelector('[data-tepuk]')) ['lengan_kanan','lengan_kiri'].forEach(n => el.querySelectorAll(`[data-bagian=${n}]`)
    .forEach(b => b.setAttribute('opacity', (ganti[v.prop] || []).includes(n) ? 0 : 1)));
  el.querySelectorAll('[data-tunjuk]').forEach(g => g.setAttribute('transform', `rotate(${-86 * v.tunjuk} ${g.dataset.tunjuk})`));
  el.querySelectorAll('[data-tepuk]').forEach(g => g.setAttribute('transform', `rotate(${16 * v.tepuk} ${g.dataset.tepuk})`));
  el.querySelectorAll('[data-kilat]').forEach(g => g.setAttribute('opacity', v.tepuk < .3 ? 1 : 0));
  el.querySelectorAll('[data-jempol]').forEach(g => g.setAttribute('transform', `rotate(${14 * v.jempol})`));
  const bentuk = v.mulut > .5 ? 'buka' : v.wajah;
  el.querySelectorAll('[data-mulut]').forEach(m => {
    const n = m.dataset.mulut;   // mulut buka ditumpuk di atas bibir netral
    m.setAttribute('opacity', n === bentuk || (n === 'netral' && bentuk === 'buka') ? 1 : 0);
  });
  el.querySelectorAll('.mata').forEach(m => {
    const c = +m.dataset.cy;
    m.setAttribute('transform', `translate(0 ${c}) scale(1 ${v.kedip * v.mata}) translate(0 ${-c})`);
  });
})'''

def render(a, keluar, page):
    fps = a.get('fps', 24)
    page.set_content(halaman(a))
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(fps), '-i', '-',
                           '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', str(keluar)], stdin=subprocess.PIPE)
    for n in range(round(a['durasi'] * fps)):
        t = n / fps
        semua = [dict(pose(p, i, t, a['durasi']), balik=-1 if p.get('balik') else 1) for i, p in enumerate(a['pemain'])]
        page.evaluate(JS, semua)
        ff.stdin.write(page.screenshot())
    ff.stdin.close()
    if ff.wait(): sys.exit('ffmpeg gagal')
    print('jadi:', keluar)

def main():
    arg = [x for x in sys.argv[1:] if x != '--cek']
    berkas = [pathlib.Path(x) for x in arg] or sorted(pathlib.Path('adegan').glob('*.json'))
    adegan = []
    for f in berkas:
        a = json.loads(f.read_text(encoding='utf-8')); periksa(a, f.name); adegan.append((f, a))
    if '--cek' in sys.argv: return print(f'{len(adegan)} adegan OK')
    pathlib.Path('video').mkdir(exist_ok=True)
    with B.sync_playwright() as pw:
        br = pw.chromium.launch(); page = br.new_page(viewport={'width': 1600, 'height': 720})
        for f, a in adegan: render(a, pathlib.Path('video') / (f.stem + '.mp4'), page)
        br.close()

if __name__ == '__main__': main()
