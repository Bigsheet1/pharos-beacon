---
name: "pharos-beacon"
version: "1.0.0"
description: "Pharos Beacon (dulu exodus-prototype). Bikin mockup/prototype HTML statis halaman Exodus (aplikasi sales Pharos) yang visualnya identik dengan app aslinya (design system baru: Mantine + tema Pharos), dari markup komponen asli. Pakai skill ini setiap kali user minta mockup, prototype, wireframe, redesign, atau contoh tampilan halaman Exodus (list, form, detail, dashboard, modal, drawer filter, dsb.), termasuk saat user cuma menyebut fitur/modul Exodus seperti entertainment, outlet, produk, customer, karyawan, sales, sales target, DPL/DPF, klaim, approval SM/NSM, atau user story Exodus yang perlu divisualkan, walau kata \"mockup\" tidak disebut."
---

# Pharos Beacon

Prototype halaman Exodus yang identik dengan app, desktop dan mobile. (Nama lama: exodus-prototype.)

Mockup HTML statis yang tampilannya sama dengan Exodus v2.24.13. Halaman dirakit dengan `scripts/exo.py`: setiap fungsinya mengambil markup asli dari template app dan hanya mengganti teks, jumlah pengulangan, dan atribut yang aman. Kamu cukup menulis spec Python pendek; jangan membaca template, katalog, atau CSS secara utuh (ratusan KB).

## Alur kerja
1. **Pahami halaman.** Tentukan polanya (daftar, detail, form, dashboard) dan isi data contoh realistis untuk sales farmasi Indonesia dengan nama fiktif (Ref ID seperti `DPF2612020042`, nama + NIP, Rupiah format id-ID). Kalau user memberi screenshot halaman lama, petakan tiap bagiannya ke pola app baru. Tanya hanya kalau polanya benar-benar ambigu.
2. **Baca** `references/layouts.md` dulu: layout menu Exodus yang sudah berjalan (diaudit dari kode exodus-fe). Cari menu yang paling mirip dan tiru strukturnya (header, ada/tidaknya ringkasan, isi toolbar, kolom, tab detail, susunan form). Jangan menambah blok yang tidak ada di menu itu; kalau user meminta usulan perubahan, sebutkan bagian mana yang usulan. Lalu `references/guide.md` (aturan desain, ±5 KB) dan `references/exo-api.md` (API, ±4 KB). Contoh modul di `assets/examples/` **opsional**: buka satu hanya kalau polanya tidak tercakup `layouts.md` + `exo-api.md` (hemat ±3–4 rb token).
3. **Tulis satu file modul, hasilkan satu prototype.** Satu modul (daftar, detail, form, dst.) = **satu artifact multi-halaman**. Tulis `<modul>_module.py` yang berisi data contoh (list of tuple/dict) dan fungsi per jenis halaman yang mengembalikan `(title, menu_aktif, main, overlays)`, lalu `bundle("./out", pages)`.
   - **Setiap baris daftar membuka detailnya sendiri.** Buat halaman detail dari data barisnya dengan fungsi, misalnya `pages.update({f"detail-{r.id}.html": detail_page(r) for r in ROWS})`, dan isi kolom pertama tabel `(id, ket, f"detail-{id}.html")`. Angka di daftar dihitung dari data yang sama dengan detail supaya konsisten. Untuk data yang banyak (>15 baris), buat detail untuk baris yang tampil di halaman pertama saja.
   - Link lain: `header(..., back="DPL/DPF", back_href="index.html")`, `button(..., href="buat.html")`, `link(s, href)`, `tabs(..., hrefs=[...])`. Halaman pertama selalu `index.html`.
   - Contoh lengkap: `assets/examples/dpl_module.py` (daftar + detail per pengajuan + form) dan `zona_module.py` (region + detail per area). Baca satu yang paling mirip.
4. **Cek.** `bundle` sudah menjalankan `check_mockup.py` di tiap halaman dan menolak link ke halaman yang tidak ada. Kalau fungsi exo melempar error, pesannya menyebut pilihan yang valid.
5. **Cek tampilan tanpa banyak screenshot**: `python <skill>/scripts/verify.py <outdir> --shots`. Script ini memeriksa semua halaman di 1440, 820, dan 390 px (scroll horizontal, elemen keluar layar, link mati, bar bawah HP, error JS) dan hanya mencetak masalah. Perbaiki sampai semua lebar OK. Lalu lihat **sekali** dua screenshot layar pertama yang dibuatnya (`shot-1440.png`, `shot-390.png`) untuk menilai kerapian visual. Screenshot tambahan hanya untuk halaman yang dilaporkan bermasalah atau yang dikeluhkan user, dan hanya layar pertama (bukan full-page). Pola HP dan tablet (toolbar, kartu, bar bawah, bulk bar, bottom sheet) sudah diterapkan exo; aturannya di `references/guide.md` bagian 2b.
6. **Serahkan sebagai satu artifact berisi dua tampilan**: `bundle` mencetak satu baris status dan pola daftar file (root + nama halaman); daftar lengkapnya juga tersimpan di `<outdir>/files.json`. Susun `files` untuk `publish_files` dari pola itu tanpa membaca files.json, yaitu `index.html` pratinjau (toggle Desktop 1440 px / Mobile 390 px / Keduanya) serta semua halaman dan `assets/exodus-mantine.css` di `app/`. Publikasikan sekaligus; saat memperbarui artifact yang sama, pakai `mode: "replace"` kalau daftar halamannya berubah. Kalau tool artifact tidak ada, `bundle(..., preview=False)` lalu buat versi mandiri per halaman dengan `inline_css.py` dan kirim filenya (link antarhalaman tetap jalan kalau file disimpan di folder yang sama). Ringkas di balasan: halaman apa saja, cara pindah halaman dan pindah Desktop/Mobile, asumsi data, TODO komponen.

## Kalau exo tidak cukup
Untuk komponen di luar API (misalnya header tabel bertingkat, kartu profil outlet, kartu quick menu dashboard):
- `python <skill>/scripts/outline.py <template> "BLOK: nama"` menampilkan struktur ringkas blok itu. Template: list, list-summary, list-grouped-header, list-simple, list-insight, detail, detail-tabs, form, dashboard.
- Ambil markup blok itu dari `assets/templates/<template>.html` atau `references/components.html` (cari `<!-- ===== Nama`) dengan Python (potong elemen, ganti teks), lalu sisipkan sebagai string html ke spec. Jangan mengetik ulang markup panjang dan jangan mengarang class/style; beri `<!-- TODO: komponen X -->` kalau tidak ada padanannya.

## File
- `references/layouts.md`: resep layout per menu (Outlet, Produk, Karyawan, Sales, Sales Target, Entertainment, DPL/DPF, Dashboard) dari exodus-fe.
- `scripts/exo.py`: API perakit. Jangan dibaca; gunakan `exo-api.md` atau `python exo.py`.
- `scripts/verify.py` (cek tampilan semua halaman di 3 lebar, keluaran teks), `scripts/check_mockup.py`, `scripts/inline_css.py`, `scripts/outline.py`, `scripts/new_page.py` (salin template utuh, untuk kasus manual).
- `references/guide.md`, `references/exo-api.md`, `references/tokens.md` (ukuran huruf dan warna terukur, baca hanya kalau perlu memutuskan tipografi/warna), `references/components.html` (katalog markup, jangan dibaca utuh).
- `assets/examples/dpl_module.py`, `zona_module.py`, `assets/templates/*.html`, `assets/exodus-mantine.css` (snapshot CSS app, jangan dibaca).

Mockup ini untuk Exodus web: desktop (1280 sampai 1440 px) dan web yang sama dibuka di HP (390 px, lewat pratinjau Mobile). Kalau user minta desain mobile app Exodus (native: bottom navigation, bottom sheet, dsb.), bilang dulu bahwa kit ini untuk web dan tampilan Mobile-nya adalah versi web responsif.

## Riwayat versi
- **v1.0** (4 Des 2026): rilis pertama Pharos Beacon, penerus exodus-prototype. Pratinjau Desktop / Mobile / Keduanya, resep layout per menu dari kode exodus-fe (`references/layouts.md`), pola mobile asli (toolbar HP, DataCard + checkbox, bar bawah, BulkActionBar interaktif, bottom sheet, TableFooter), `verify.py`, output hemat token.
