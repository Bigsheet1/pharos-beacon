# Token visual Exodus (diukur dari app live v2.24.13)

Baca hanya kalau perlu memutuskan tipografi/warna di luar fungsi exo. Fungsi exo sudah memakai nilai ini.
**Font**: Public Sans (UI), JetBrains Mono (kode). Angka di tabel tabular.

| Peran | Ukuran/line-height | Berat | Warna | Komponen |
|---|---|---|---|---|
| Judul halaman | 24/32 | 600 | primary-7 `#0d4882` | Title order 5 (`h5`) di page header |
| Judul seksi / judul kartu | 16/24 | 700 | hitam | Text `fw 700 size md` |
| Nilai ringkasan (KPI) | 20/28 | 600 | primary-7 | Text size xl |
| Label ringkasan | 14/20 | 400 | dimmed `#5c5c5c` | Text sm dimmed |
| Keterangan kecil | 12/16 | 400 | dimmed | Text xs dimmed ("0,0% dari target", "FG003849 · KOTA BEKASI") |
| Isi tabel / teks | 14/20 | 400 | hitam | td, Text sm |
| Entitas yang bisa diklik (ID, nama) | 14/20 | 500 | primary-7 | Anchor di sel pertama |
| Header tabel | 12/16 | 500 | primary-7 | th; grup kolom: huruf kapital, `#5c5c5c`, letter-spacing .24px |
| Baris total tabel | 14/20 | 600 | hitam | baris "TOTAL · N item" |
| Label input | 14/24 | 600 | `#171717`, tanda wajib `*` merah | InputWrapper label |
| Deskripsi input | 12 | 400 | dimmed | InputWrapper description |
| Badge | 12/18 | 500 | lihat warna status | Badge light |
| Label tombol | 14 | 500 | sesuai varian | Button |
| Nilai kosong | 14 | 400 | `#6e6e6e` | "—" |

**Warna**
- Primary: 0 `#f0fbff` (latar aktif, zebra tabel), 1 `#d6f3ff`, 5 `#2a87ce` (fokus), 7 `#0d4882` (tombol primer, judul, link, header tabel), 8 `#052d5c` (hover).
- Teks `#000000`, dimmed `#5c5c5c`, placeholder `#6e6e6e`, border `#ebebeb`, kartu `#ffffff`, kanvas konten `#fcfcfc`.
- Status (Badge/Alert varian light, latar/teks): success `#d9f7be`/`#092b00`, warning `#ffe7ba`/`#612500`, critical `#fff1f0`/`#cf1322`, info `#bae0ff`/`#001d66`, neutral `#ebebeb`/`#222530`.
- Angka negatif / gagal capai target ditulis merah `#a8071a` (Text fw 600), growth memakai Badge critical/success dengan ikon panah.

**Spacing** xs 8, sm 12, md 16, lg 24, xl 32, plus kunci "2", "4", "20", "40", "48", "56", "64", "72", "80", "104", "120" (tidak ada 6/10). Jarak per pola: `guide.md` bagian 2c. **Radius** default 8 (kartu, input, tombol), xs 4 (badge), Popover/dropdown 12, Modal/Drawer 16. **Shadow** kartu xs, Modal lg. **Modal** xs 320 / sm 380 / md 440 / lg 620 / xl 780 (maksimal). **Tema 2.9.0** (template dt): `Paper variant="subtle"` latar `#f7f7f7` tanpa border (kolom kanban, detail kartu yang dibuka, lampiran); baris tabel `data-detail` latar sama tanpa zebra/hover; judul Accordion 14/600. Snapshot Exodus (bagian 1 CSS, fungsi `accordion()`) tetap mengikuti app v2.24.13.
