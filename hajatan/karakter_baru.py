"""Karakter BARU hajatan-mangga (perintah Bos 2027-01-01: aturan diubah,
karakter yang dibutuhkan cerita dibuatkan khusus sesuai umur/perannya,
tidak lagi sprite terkunci diskala).

Dasar gaya rig terkunci bangun.py (file asli TIDAK diubah); definisi tokoh
baru ada di file ini supaya bisa dipakai render babak berikutnya.
Tokoh terkunci yang sudah cocok (Mbah Painem tua 16_tua, Pak Budi dewasa
34_bapak) tidak digambar ulang, hanya dirujuk sebagai pembanding skala.
"""
import pathlib, re, sys
sys.path.insert(0, str(pathlib.Path.home() / "workspace/toonai-tes"))
import bangun as B


def _span_grup(svg, mulai):
    """indeks akhir (sesudah </g>) grup <g> yang mulai di `mulai`"""
    kedalaman = 0
    for m in re.finditer(r'<g[\s>]|</g>', svg[mulai:]):
        kedalaman += -1 if m.group(0).startswith('</') else 1
        if kedalaman == 0:
            return mulai + m.end()
    raise ValueError('grup tidak seimbang')


def _gabung_grup(svg, nama):
    """Gabung grup data-bagian bernama sama jadi satu grup.

    bangun.py menggambar lengan kulit dan lengan baju sebagai dua grup
    terpisah bernama sama (lengan_kanan/kiri, siku_kanan/kiri, siku):
    kulit di belakang badan, baju di depan badan. Pemutar pose yang
    hanya memutar grup pertama (count=1, dipakai sheet dan render
    babak) membuat tangan berputar lepas dari lengan bajunya yang
    tertinggal menggantung — baju dan tangan terlihat terpisah
    (koreksi Bos 2027-01-01 07:02). Di sini isi grup pertama (kulit)
    dipindah ke grup berikutnya (baju, lapisan depan badan), jadi
    satu putaran menggerakkan kulit + baju + tangan bersama-sama dan
    tangan selalu keluar menyatu dari ujung lengan baju. Urutan gambar
    tetap kulit dulu lalu baju menimpanya.
    """
    pola = re.compile(rf'<g data-bagian="{nama}" data-px="(-?[\d.]+)" '
                      rf'data-py="(-?[\d.]+)">')
    while True:
        semua = list(pola.finditer(svg))
        if len(semua) < 2:
            return svg
        m1 = semua[0]
        e1 = _span_grup(svg, m1.start())
        isi1 = svg[m1.end():e1 - 4]
        svg = svg[:m1.start()] + svg[e1:]
        m2 = pola.search(svg)
        svg = svg[:m2.end()] + isi1 + svg[m2.end():]


def rig(c, sudut='depan', *args, **kwargs):
    """Rig tokoh baru TANPA garis potongan sambungan (perintah Bos
    2027-01-01: "Jangan sampai ada yang terlihat potongan nya"), plus
    perbaikan screenshot Bos 2027-01-01 06:11: leher masih terlihat
    langkah potongannya ke rahang dan badan samping kaku lurus.

    bangun.py menggambar tiap bagian (lengan atas, lengan bawah, leher,
    kepala, kaki, lengan baju) sebagai bentuk terpisah bergaris tepi,
    sehingga sambungan bahu/siku/pergelangan/leher/pinggul/lutut terlihat
    sebagai garis potong dan lingkaran sendi. Di sini garis tepi semua
    bentuk terisi dihilangkan (gaya tetap polos matte warna rata, fitur
    wajah/garis lipatan yang fill=none tetap ada) dan pita bayangan leher
    di bawah rahang dibuang, jadi bagian-bagian menyatu mulus termasuk
    saat pose diputar lewat data-bagian.

    Leher bangun.py berupa kolom sempit panjang di bawah rahang lebar,
    jadi langkahnya tetap terlihat walau garis tepinya hilang. Di sini
    kepala diturunkan sampai duduk di bahu (jarak rahang-kerah tinggal
    beberapa piksel, leher depan jadi pendek mengikuti lebar rahang)
    dan leher samping diganti trapezius miring menyatu dari belakang
    rahang ke punggung, kepala digeser sedikit ke depan.
    Badan samping bangun.py tipis dan lurus seperti papan; di sini
    torso samping diperdalam dan dilengkungkan alami (punggung
    melengkung, pinggang masuk, perut/dada maju, bahu condong ke
    depan dari pinggul) dan lengan baju samping dilebarkan mengikuti.
    bangun.py asli tidak diubah; pakai fungsi ini (bukan B.rig) untuk
    tokoh KARAKTER_BARU.
    """
    svg = B.rig(c, sudut, *args, **kwargs)
    kx, ky, hk = B.UKURAN[c['grup']]
    S_, Wa, Hi, K = c['badan']
    # --- leher trapezius menyatu ke rahang dan bahu ---
    if sudut == 'samping':
        leher = ('M-26 -530 L20 -530 C20 -505 22 -484 27 -464 L30 -452 '
                 'L-42 -452 C-38 -480 -32 -505 -26 -530Z')
        lama = ('M-12 -524 L13 -524 L12 -478 L18 -462 L-20 -462 L-14 -480Z',
                'M-16 -524 L16 -524 L15 -478 L21 -462 L-23 -462 L-18 -480Z')
    else:
        t = max(17.0, min(24.0, c['wajah'][3] * hk / kx))
        leher = (f'M{-t:.0f} -532 L{t:.0f} -532 C{t + 2:.0f} -508 {t + 4:.0f} -486 '
                 f'{t + 5:.0f} -462 Q0 -450 {-t - 5:.0f} -462 C{-t - 4:.0f} -486 '
                 f'{-t - 2:.0f} -508 {-t:.0f} -532Z')
        lama = ('M-13 -522 L13 -522 L15 -478 L19 -462 Q0 -450 -19 -462 L-15 -478Z',
                'M-17 -522 L17 -522 L19 -478 L23 -462 Q0 -450 -23 -462 L-19 -478Z')
    for d in lama:
        svg = svg.replace(d, leher, 1)
    # --- badan samping melengkung alami, tidak lurus papan ---
    if sudut == 'samping':
        D = Wa * .5 + 12; Hd = Hi * .5 + 9
        hem = {'sedang': -312, 'panjang': -262, 'masuk': -326}[c['atasan'][2]]
        dada = c.get('dada', D + 4)
        torso_lama = (f'M-13 -474 C{-D-4} -466 {-D-5} -430 {-D} -405 '
                      f'C{-D+4} -380 {-D*.75} -372 {-D*.75} -360 '
                      f'C{-D*.8} -340 {-Hd+1} -325 {-Hd+1} {hem} L{D*.85} {hem} '
                      f'C{D*.75} -340 {D*.7} -355 {D*.8} -370 '
                      f'C{dada} -395 {dada} -415 {D*.8} -438 '
                      f'C{D*.6} -460 26 -470 13 -475 Q0 -462 -13 -474Z')
        torso = (f'M-6 -476 C{-D-16} -470 {-D-18} -438 {-D-10} -408 '
                 f'C{-D-3} -384 {-D+1} -374 {-D-3} -356 '
                 f'C{-Hd-9} -338 {-Hd-8} -326 {-Hd-7} {hem} L{D*.98:.0f} {hem} '
                 f'C{D+7:.0f} -340 {D+3:.0f} -356 {D+9:.0f} -372 '
                 f'C{dada+13:.0f} -392 {dada+13:.0f} -414 {D+7:.0f} -436 '
                 f'C{D*.8:.0f} -458 27 -470 15 -476 Q3 -464 -6 -476Z')
        svg = svg.replace(torso_lama, torso, 1)
        g = max(0, K - 1) * 7
        lengan_lama = {
            'pendek': (f'M-4 -464 C{-19-g} -458 {-20-g} -425 {-17-g} -402 '
                       f'L{17+g} -402 C{19+g} -430 {17+g} -458 -4 -464Z',
                       f'M-3 -466 C{-27-g:.0f} -460 {-29-g:.0f} -426 {-25-g:.0f} -400 '
                       f'L{25+g:.0f} -400 C{28+g:.0f} -428 {25+g:.0f} -458 -3 -466Z'),
            'panjang': (f'M-4 -464 C{-20-g} -458 {-19-g} -400 -15 -340 L-9 -274 '
                        f'L11 -274 C13 -320 {18+g} -380 {17+g} -430 '
                        f'C{15+g} -455 8 -464 -4 -464Z',
                        f'M-3 -466 C{-28-g:.0f} -460 {-27-g:.0f} -400 -17 -340 L-9 -274 '
                        f'L11 -274 C13 -320 {26+g:.0f} -380 {25+g:.0f} -430 '
                        f'C{23+g:.0f} -456 8 -466 -3 -466Z'),
        }
        if c['atasan'][0] in lengan_lama:
            d_lama, d_baru = lengan_lama[c['atasan'][0]]
            svg = svg.replace(d_lama, d_baru, 1)
    # --- pinggang menyatu, tidak terlihat potongannya ---
    # Koreksi Bos 2027-01-01 06:17 "Masih itu" + "Bagian pinggang":
    # hem atasan bangun.py garis lurus mendatar di -314 (depan) / -312
    # (samping) dengan lebar tidak menyambung siluet bawahan, dan rok
    # digambar SESUDAH atasan dengan tepi atas lurus -332 + garis
    # pinggang gelap, jadi badan terbaca terpotong dua di pinggang.
    # Di sini rok digeser ke bawah atasan, garis pinggang gelap dibuang,
    # dan hem atasan diperpanjang melengkung menimpa bawahan (seperti
    # baju tidak dimasukkan/kebaya menimpa rok) dengan lebar sisi
    # menyambung siluet pinggul, plus bayangan lembut memudar di bawah
    # hem supaya tumpang tindihnya terbaca pakaian di satu badan utuh,
    # bukan dua potong ditempel. Baju/bawahan tetap beda warna.
    rok = c['bawah'][0] in ('rok', 'rokpanjang')
    grad = ('<defs><linearGradient id="bayang_pinggang" x1="0" y1="0" '
            'x2="0" y2="1"><stop offset="0" stop-color="#000" '
            'stop-opacity=".16"/><stop offset="1" stop-color="#000" '
            'stop-opacity="0"/></linearGradient></defs>')
    if sudut == 'samping':
        D = Wa * .5 + 12; Hd = Hi * .5 + 9
        m = re.search(r'<path d="M-?[\d.]+ -332 L[^>]*?/>', svg)
        if rok and m:  # rok di bawah atasan, bukan menimpa pinggang
            svg = svg.replace(m.group(0), '', 1)
            svg = svg.replace('<path d="M-6 -476', m.group(0) + '<path d="M-6 -476', 1)
        lama = (f'C{-Hd-9} -338 {-Hd-8} -326 {-Hd-7} -312 L{D*.98:.0f} -312 '
                f'C{D+7:.0f} -340 {D+3:.0f} -356 {D+9:.0f} -372')
        baru = (f'C{-Hd-10:.0f} -336 {-Hd-9:.0f} -318 {-Hd-8:.0f} -300 '
                f'Q{-Hd+2:.0f} -284 0 -282 Q{D*.62:.0f} -284 {D+6:.0f} -302 '
                f'C{D+9:.0f} -326 {D+6:.0f} -348 {D+9:.0f} -372')
        svg = svg.replace(lama, baru, 1)
        bayang = (grad + f'<path d="M{-Hd-8:.0f} -300 Q{-Hd+2:.0f} -284 0 -282 '
                  f'Q{D*.62:.0f} -284 {D+6:.0f} -302 L{D+4:.0f} -288 '
                  f'Q{D*.55:.0f} -270 0 -268 Q{-Hd+4:.0f} -270 {-Hd-6:.0f} -286Z" '
                  f'fill="url(#bayang_pinggang)"/>')
        m = re.search(r'<path d="M-6 -476[^>]*?/>', svg)
        if m:
            svg = svg[:m.end()] + bayang + svg[m.end():]
        # sudut atas celana samping menyembul keluar hem saat kaki
        # berputar berjalan; kecilkan dan turunkan sudutnya ke bawah hem
        svg = re.sub(r'(<path d="M)(-?[\d.]+) -330 (C[^"]*?) (-?[\d.]+) -330Z"',
                     lambda m: (f'{m.group(1)}{float(m.group(2))+7:.0f} -320 '
                                f'{m.group(3)} {float(m.group(4))-9:.0f} -318Z"'), svg)
    else:
        hw = Hi + 2; sw = Hi + 7 if rok else Hi + 4
        m = re.search(r'<path d="M0 -332L[^>]*?/>', svg)
        if rok and m:  # rok di bawah atasan, bukan menimpa pinggang
            svg = svg.replace(m.group(0), '', 1)
            svg = svg.replace('<path d="M0 -452', m.group(0) + '<path d="M0 -452', 1)
        svg = re.sub(r'<path d="M-?[\d.]+ -326 Q0 -320 [\d.]+ -326"[^>]*?/>', '', svg)
        lama = (f'C{Wa:.1f} -342.0 {hw-2:.1f} -334.0 {hw:.1f} -314.0'
                f'Q{hw/2:.1f} -305.0 0.0 -305.0Q{-hw/2:.1f} -305.0 {-hw:.1f} -314.0'
                f'C{-(hw-2):.1f} -334.0 {-Wa:.1f} -342.0 {-Wa:.1f} -362.0')
        baru = (f'C{Wa} -340 {sw} -324 {sw} -302 Q{sw*.55:.0f} -283 0 -281 '
                f'Q{-sw*.55:.0f} -283 {-sw} -302 C{-sw} -324 {-Wa} -340 {-Wa} -362')
        svg = svg.replace(lama, baru, 1)
        bayang = (grad + f'<path d="M{-sw} -302 Q{-sw*.55:.0f} -283 0 -281 '
                  f'Q{sw*.55:.0f} -283 {sw} -302 L{sw-2} -288 '
                  f'Q{sw*.5:.0f} -270 0 -268 Q{-sw*.5:.0f} -270 {-sw+2} -288Z" '
                  f'fill="url(#bayang_pinggang)"/>')
        m = re.search(r'<path d="M0 -452[^>]*?/>', svg)
        if m:
            svg = svg[:m.end()] + bayang + svg[m.end():]
    # --- kepala duduk di bahu, tidak melayang di kolom leher ---
    hy = -496 * ky - 68 * hk
    rahang = hy + c['wajah'][4] * hk
    kerah = -475 * ky
    turun = max(8.0, min(16.0, kerah - rahang - 8))
    dx = 12 if sudut == 'samping' else 6 if sudut == 'pojok' else 0
    svg = svg.replace(f'translate(0 {hy:.0f}) scale({hk})',
                      f'translate({dx} {hy + turun:.0f}) scale({hk})')
    svg = re.sub(r'(fill="(?!none)[^"]*" stroke="[^"]*" stroke-width=")[\d.]+(")',
                 r'\g<1>0\2', svg)
    svg = re.sub(r'<path[^>]*fill="#d5a672"[^>]*/>', '', svg)
    # --- baju dan tangan jangan sampai terpisah ---
    # Koreksi Bos 2027-01-01 07:02 "Baju dan tanga. Tolong jangan
    # sampai terpisah" + "Itu ada yang terpisah": lengan kulit dan
    # lengan baju dua grup bernama sama, putaran pose count=1 hanya
    # memutar kulitnya sehingga tangan lepas dari baju yang tertinggal
    # menggantung (terlihat di semua tokoh baru pose berakting v4,
    # lengan panjang maupun pendek; samping lengan panjang di siku).
    # Gabung jadi satu grup per sendi supaya berputar bersama.
    for nama in ('lengan_kanan', 'lengan_kiri',
                 'siku_kanan', 'siku_kiri', 'siku'):
        svg = _gabung_grup(svg, nama)
    return svg

PD = lambda c: ('pendek', c, 'sedang')
PM = lambda c: ('pendek', c, 'masuk')
LG = lambda c: ('panjang', c, 'sedang')
CL = ('celana', 'hitam')
SR = lambda c: ('rokpanjang', c)


def _final(c, nama):
    g = c['grup']; w = B.BENTUK[c['bentuk']]
    if g in ('kecil', 'sd'):
        t = .25 if g == 'kecil' else .12
        w = tuple(a * (1 - t) + b_ * t for a, b_ in zip(w, (56, 62, 50, 18, 60)))
    if c.get('pria'):
        t = 1 if g in ('muda', 'tua', 'bapak') else .4
        w = (w[0], w[1], w[2] + 9 * t, w[3] + 9 * t, w[4])
    c['wajah'] = tuple(round(v) for v in w)
    c['mata'] = (c['mata0'], {'kecil': 1.1, 'sd': 1.03, 'muda': .93,
                              'tua': .86, 'ibu': .98, 'bapak': .9}[g],
                 24 if c['wajah'][1] < 60 else 26)
    c['badan'] = c['bdn']
    if c.get('pria'):
        c['dada'] = c['bdn'][1] * .5 + 12
    if g in ('kecil', 'sd'):
        c['bibir'] = (10, 7)
    c['nama'] = nama
    c['id'] = 'baru_' + ''.join(ch if ch.isalnum() else '_' for ch in nama.lower())
    return c


def _perempuan(grup, bentuk, gaya, wr, baju, bawah, aksen=(), nama='',
               mata='almond', alis='lembut', hidung='kecil', b=(60, 36, 48, 1.05), **k):
    c = B.buat(grup, bentuk, gaya, wr, baju, bawah, aksen,
               mata=mata, alis=alis, hidung=hidung, bibir=(12, 8), b=b)
    c.update(baru=True, **k)
    return _final(c, nama)


# --- tokoh baru yang dibutuhkan cerita (naskah natural 12 babak) ---
KARAKTER_BARU = [
    # Babak 2 kilas balik: Mbah Painem muda, rambut hitam sanggul rendah
    # (belum abu), kebaya ungu + rok batik cokelat sama identitasnya dgn Mbah tua.
    _perempuan('muda', 'panjang', B.GY(60, ''), 'r_hitam',
               LG('ungu'), SR('cokelat'), ['kebaya'], nama='Mbah Painem muda',
               mata='almond', hidung='tegas', b=(60, 38, 48, 1.05), sanggul=True),
    # Babak 2 & 12: Budi kecil kelas enam SD, kaos garis merah seperti Budi dewasa.
    _final(B.pria('sd', 'bulat', 'crop', 'r_hitam', PD('p_garis'),
                  ('pendekc', 'khaki'), mata='bulat', alis='lurus',
                  hidung='lebar', b=(54, 40, 42, 1.1)), 'Budi kecil (SD)'),
    # Istri Pak Budi, babak 2/4/9/10/11: jilbab toska, blus sage, rok navy.
    _final(B.ibu('oval', B.GY(60, ''), 'r_hitam', LG('sage'), SR('navy'),
                 ['kerudung'], jilbab='toska'), 'Bu Tini'),
    # Pemuda-pemudi pembantu hajatan babak 6/9/12.
    _perempuan('muda', 'oval', B.GY(170, 'samping', o=(6, 70), samping=True),
               'r_hitam', PD('mustard'), ('celana', 'jeans'),
               nama='Nadia', mata='bulat', b=(58, 34, 46, 1.0)),
    _final(B.pria('muda', 'persegi', 'samping', 'r_hitam', PD('toska'),
                  ('celana', 'khaki'), ['kancing'], b=(70, 46, 46, 1.25)), 'Galih'),
    # Tetangga tamu hajatan babak 8: ibu sanggul kebaya teal.
    _final(B.ibu('hati', B.GY(60, ''), 'r_tua', LG('p_kebaya'), SR('p_batik2'),
                 ['kebaya'], sanggul=True), 'Bu Lastri'),
    # Babak 3/12 penengah + ukur batas: bapak peci batik bawa meteran.
    _final(B.pria('bapak', 'oval', 'cepak', 'r_hitam', LG('p_batik3'),
                  ('celana', 'hitam'), ['kancing'], b=(72, 54, 52, 1.25),
                  peci=True, kumis=True, warna_kumis='#4a3a38'), 'Pak RT'),
    # Anak-anak kampung babak 2/10: tiga anak berbeda, bukan mini-Mbah.
    _final(B.pria('sd', 'persegi', 'cepak', 'r_hitam', PD('biru'),
                  ('pendekc', 'cokelat'), mata='bulat', alis='lurus',
                  b=(54, 38, 40, 1.05)), 'Anak kampung 1'),
    _perempuan('sd', 'hati', B.GY(120, 'tipis', o=(8, 54), lapis=True),
               'r_hitam', PD('ungu'), ('rok', 'navy'),
               nama='Anak kampung 2', mata='bulat', b=(52, 34, 42, .95)),
    _final(B.pria('kecil', 'bulat', 'ikal', 'r_tua', PD('hijau'),
                  ('pendekc', 'jeans'), mata='bulat', alis='lurus',
                  hidung='kecil', b=(52, 40, 40, 1.05)), 'Anak kampung 3'),
    # Ibu-ibu pawon babak 6 memasak jam tiga pagi: daster + celemek.
    _final(B.ibu('bulat', B.GY(92, 'samping', o=(5, 60), u='masuk', samping=True),
                 'r_hitam', PD('p_daster'), SR('p_daster'), ['daster']),
           'Ibu pawon'),
    # Pengantin babak 8 (anak bungsu; naskah tidak menyebut laki/perempuan,
    # dibuat pengantin perempuan berkebaya putih, pasangan belum dibuat).
    _perempuan('muda', 'hati', B.GY(60, ''), 'r_hitam',
               LG('putihb'), SR('p_batik'), ['kebaya'], nama='Pengantin',
               mata='almond', b=(56, 32, 44, .95), sanggul=True),
]

# pembanding skala: tokoh terkunci, tidak digambar ulang
PEMBANDING = [('Mbah Painem tua (terkunci)',
               next(c for c in B.KAR if c['id'] == '16')),
              ('Pak Budi dewasa (terkunci)',
               next(c for c in B.KAR if c['id'] == '34'))]
