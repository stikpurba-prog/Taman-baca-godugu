# Panduan untuk agen AI: menganimasikan karakter Taman Baca

## Tugasmu
Ubah permintaan cerita menjadi file `adegan/<nama>.json`, lalu render jadi `video/<nama>.mp4`.
Untuk membuat adegan biasa **jangan ubah** `bangun.py` atau `animasi.py`, dan jangan edit SVG di `aset/`.

## Alur
1. Baca `adegan/contoh.json`.
2. Buat file baru di `adegan/`.
3. Periksa: `python animasi.py --cek`
4. Render: `python animasi.py adegan/<nama>.json` (perlu playwright + chromium + ffmpeg).
   Tanpa itu, commit JSON-nya ke `main`; GitHub Actions merender, video ada di artifact `hasil-render`.


## Karakter perempuan yang dipakai (keputusan pemilik 2026-12-26)
Perempuan dikurangi jadi 11 saja: `01_kecil`, `03_kecil`, `05_sd`, `07_sd`, `09_sd`, `10_muda`, `12_muda`, `14_muda`, `15_muda`, `16_tua`, `18_tua`.
Jangan pakai `02_kecil`, `04_kecil`, `06_sd`, `08_sd`, `11_muda`, `13_muda`, `17_tua` di adegan baru.
Kode lama tidak dihapus supaya nomor karakter laki-laki dan ibu-ibu (19-29) tidak berubah. Total karakter aktif 28 (22 lama + 6 baru nomor 30–35).

## Panggung
- Kanvas 1600 x 720. `x` = posisi kaki, 0 (kiri) sampai 1600 (kanan). Di luar itu = di luar layar.
- Jarak antar karakter minimal 250 supaya tidak bertumpuk. Urutan di `pemain` = urutan lapisan.

## Daftar karakter
01–18 (perempuan): `01_kecil`–`04_kecil`, `05_sd`–`09_sd`, `10_muda`–`15_muda`, `16_tua`–`18_tua`.

| karakter | siapa | pakaian |
|---|---|---|
| `19_kecil` | anak laki-laki kecil | kaos garis, celana pendek biru |
| `20_kecil` | anak laki-laki kecil | koko toska, celana pendek cokelat |
| `21_sd` | anak laki-laki SD | seragam putih, celana pendek merah, dasi |
| `22_sd` | anak laki-laki SD, rambut ikal | seragam pramuka, celana panjang |
| `23_muda` | pemuda, rambut jambul | kemeja batik, celana hitam |
| `24_muda` | pemuda, belah tengah | koko putih, celana hitam |
| `25_muda` | pemuda, rambut disisir ke belakang | kemeja hijau, sarung hijau |
| `26_tua` | kakek, rambut putih, kumis, peci | koko krem, sarung marun |
| `27_ibu` | ibu | daster bunga |
| `28_ibu` | ibu berkerudung ungu | tunik hijau, rok panjang biru tua |
| `29_ibu` | ibu bersanggul | kebaya toska, kain batik |
| `30_muda` | pemuda (Andi) | kaos kuning, celana jeans |
| `31_muda` | pemuda (Rizky) | kemeja flanel merah, celana hitam |
| `32_muda` | pemuda (Dimas), topi toska | jaket biru tua, celana abu |
| `33_bapak` | bapak (Pak Slamet), kumis | kemeja biru muda, sarung biru |
| `34_bapak` | bapak (Pak Budi), agak botak | kaos garis, celana pendek krem |
| `35_bapak` | bapak (Pak Harjo), peci, kumis | batik biru, celana hitam |

Semua sudut dan aksi berlaku untuk 01–35 (`jalan` hanya sudut samping; `lambai` dan `geleng` hanya depan).
Tampak belakang tidak punya ekspresi. Karakter bersarung atau berok panjang: saat jalan yang terlihat hanya betis.
Contoh adegan karakter baru: `adegan/uji_baru.json` (19–29) dan `adegan/uji_pemuda_bapak.json` (30–35).

## Format
| Kunci | Arti |
|---|---|
| `durasi` | detik, maksimal 60 |
| `fps` | bawaan 24 |
| `latar` | `true` = latar Taman Baca |
| `pemain[].karakter` | lihat tabel Daftar karakter |
| `pemain[].sudut` | `depan` (bawaan), `samping`, `belakang`, `pojok` |
| `pemain[].x` | posisi awal |
| `pemain[].balik` | `true` = dicerminkan (samping jadi menghadap kiri) |
| `pemain[].aksi` | gerakan siap pakai: `{"nama", "mulai", "selesai"}` |
| `pemain[].gerak` | keyframe: `{"t", ...kanal}` |

## Aksi siap pakai
| nama | sudut | hasil |
|---|---|---|
| `jalan` | samping | ayunan kaki dan lengan. Perpindahan diatur lewat `gerak.x` |
| `lambai` | depan | lengan kanan layar melambai |
| `bicara` | depan, samping | mulut buka-tutup (tanpa suara) |
| `angguk` | semua | mengangguk (setuju) |
| `geleng` | depan | menggeleng (tidak) |
| `senyum`, `sedih`, `marah`, `kaget` | depan, samping, pojok | ekspresi wajah; satu ekspresi per waktu |
| `lompat` | semua | melompat di tempat |

## Gerakan baru: duduk, bawa_buku, pegang_hp, menunjuk, tepuk_tangan
Berlaku untuk semua karakter aktif (01–35). Cara pakainya sama dengan aksi lain.

| nama | sudut | hasil |
|---|---|---|
| `duduk` | depan, samping | duduk di bangku kayu (bangku muncul sendiri). Bisa digabung `bicara`, `senyum`, dan aksi tangan |
| `bawa_buku` | depan, samping | memegang buku di depan dada. Samping: bisa sambil `jalan` |
| `pegang_hp` | depan, samping | melihat layar HP, kepala menunduk, jempol bergerak |
| `menunjuk` | depan, samping | depan: ke samping, pilih `"arah": "kanan"` (bawaan) atau `"kiri"` menurut layar. Samping: ke arah hadap (`balik` untuk ke kiri) |
| `tepuk_tangan` | depan | dua tangan bertepuk berulang |

Contoh jalan bawa buku lalu duduk:
```json
{"karakter": "30_muda", "sudut": "samping",
 "gerak": [{"t": 0, "x": -90}, {"t": 4, "x": 400}],
 "aksi": [{"nama": "jalan", "mulai": 0, "selesai": 4},
          {"nama": "bawa_buku", "mulai": 0, "selesai": 10},
          {"nama": "duduk", "mulai": 4.3, "selesai": 10}]}
```
Aturan:
- Aksi tangan (`bawa_buku`, `pegang_hp`, `menunjuk`, `tepuk_tangan`) hanya satu pada satu waktu, dan tidak bersamaan dengan `lambai`.
- `jalan` selesai dulu, baru `duduk` mulai.
- Bila `selesai` duduk sama dengan `durasi`, karakter tetap duduk sampai akhir. Bila lebih awal, ia berdiri lagi.
- Bangku diletakkan di posisi `x` saat karakter duduk.
- `duduk` tampak depan berpindah pose seketika; tampak samping bergerak halus.

Contoh adegan: `adegan/uji_gerakan.json`.

## Kanal keyframe
| kanal | sudut | arti |
|---|---|---|
| `x`, `y` | semua | posisi; `y` negatif = naik |
| `kepala` | semua | derajat, wajar -10..10 |
| `lengan_kiri`, `lengan_kanan` | depan, pojok | derajat, 0 = turun, + = ke luar (sisi menurut layar), wajar 0..150 |
| `lengan` | samping | derajat, + = ke depan, wajar -30..90 |
| `siku_kiri`, `siku_kanan` | depan, pojok | derajat tekukan siku, + = searah mengangkat lengan, wajar 0..130 |
| `siku` | samping | derajat, + = menekuk ke depan, wajar 0..130 |
| `kaki_dekat`, `kaki_jauh` | samping | derajat, + = ke depan, wajar -30..30 |
| `mulut` | depan, samping | 0 tutup, 1 buka |
| `lutut_dekat`, `lutut_jauh` | samping | derajat tekukan lutut, wajar 0..60 |
| `tunduk` | semua | 0..1 |
| `toleh` | depan | -1..1 |

Napas dan kedip otomatis.

## Kecepatan jalan yang wajar
Sekitar 120–180 piksel per detik. `jalan` ke kiri: pakai `"balik": true`.

## Keterbatasan (beri tahu pemilik kalau diminta)
Belum ada putaran badan halus, atau suara. Gerakan baru belum tersedia untuk sudut `pojok` dan `belakang`; `tepuk_tangan` hanya depan.
Ganti sudut = pakai karakter yang sama sebagai pemain lain di adegan berbeda.

## Batasan teknologi (berlaku kalau kamu diminta menulis atau mengubah kode)
- Boleh: Python, JavaScript, three.js, SVG, HTML, ffmpeg.
- Jangan: kode yang butuh GPU besar, render Blender yang berat/lama, atau layanan yang terkunci akun berbayar.
- Karakter 2D ini cukup pakai Python + SVG, dirender di GitHub Actions. Jangan pindah ke 3D kecuali diminta.
- Kalau diminta fitur baru, ubah kode hanya atas permintaan itu, lalu uji dengan `python animasi.py`.
