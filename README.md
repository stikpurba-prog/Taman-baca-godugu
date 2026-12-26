# Karakter Taman Baca

18 karakter (anak kecil, SD, muda, tua), 4 sudut: depan, samping, belakang, pojok.

![contoh 1](animasi/01_kecil.svg) ![contoh 2](animasi/10_muda.svg)

## Isi
- `animasi/` : SVG bergerak (napas dan kedip), bisa dilihat langsung di GitHub
- `aset/` : SVG per sudut, latar transparan
- `latar.svg` : latar Taman Baca terpisah
- `bangun.py` : sumber semua gambar

## Render di GitHub
Tab **Actions** → **Render karakter** → **Run workflow**. Setelah selesai, unduh **hasil-render** (PNG 1200×1440, latar transparan).

## Render di komputer
    pip install playwright
    playwright install chromium
    python bangun.py

## Lapisan untuk animasi
`bayangan`, `rambut_belakang`, `badan`, `kepala` (tampak depan berisi `wajah` dan `rambut_depan`).
Mata di tampak depan memakai class `mata`. Lengan dan kaki belum dipisah.
