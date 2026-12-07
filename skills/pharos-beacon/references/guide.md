# EXODUS PROTOTYPE GUIDE (v3)

Aturan desain agar mockup sama dengan Exodus v2.24.13 (menu dengan design system baru: Dashboard, Outlet, Produk, Customer, Karyawan, Sales, Sales Target, Entertainment). Markup dan CSS diurus `exo.py`; panduan ini soal keputusan desain dan isi.

## 1. Aturan ketat
1. Rakit halaman dengan fungsi `exo.py`. Markup manual hanya untuk komponen di luar API, diambil dari template/katalog dengan Python (lihat SKILL.md), tidak diketik ulang.
2. Dilarang class atau `style` karangan, utilitas Tailwind, framework CSS lain, `<style>` sendiri, `<script src>`. `check_mockup.py` menolak semua itu.
3. Copy Bahasa Indonesia sentence case untuk label UI. Data master boleh huruf kapital seperti di database (nama outlet, produk, zona, orang). Tanpa em dash kecuali nilai kosong "—" (`None` di exo).
4. Komponen yang tidak ada padanannya: pakai yang terdekat + `<!-- TODO: komponen X -->`.
5. Data contoh fiktif dan realistis. Jangan menyalin data asli pelanggan atau karyawan dari app.

## 2. Pola halaman
**Page header** (`header`): judul h5 24/600 biru; `back` untuk detail/form ("DPL/DPF"); badge status di samping ID; `meta` abu ("ETHICAL · AMS · Diajukan NAMA (NIP), 2 Des 2026, 17.11 · 1 hari berjalan"). Aksi kanan: `default` untuk netral (Ekspor, Ubah, Syarat ...) di `actions`; aksi utama (`danger` Tolak/Batalkan, satu `primary` paling kanan: Tambah ..., Buat ..., Ajukan, Setujui) di `bottom`, supaya di HP menempel di bawah layar. Form: Batal + Ajukan/Simpan di `bottom`.

**Daftar**: header → `summary` opsional (2 sampai 4 angka; angka besar diringkas "Rp23,15 jt" dengan nilai lengkap di keterangan) → `toolbar` (cari + Filter kiri; periode, select status "Menunggu SM (7)", Ekspor, pilihan tampilan kanan) → `table` (kolom pertama link ID/nama + keterangan "kode · kota"; angka rata kanan; status = badge + keterangan "N hari berjalan"; aksi baris `action_icon` atau `button(..., "subtle")`; footer "Menampilkan 1-10 dari N") → filter lengkap di `drawer_filter`, satu kolom, field opsional. Pilih banyak baris: `select=True` + bar aksi massal (card + group, TODO BulkActionBar).

**Detail pengajuan**: header dengan back, badge, meta, aksi → `grid((5, kiri), (7, kanan))`: kiri `card` Informasi umum (`data_list`), Purchase order, Riwayat approval; kanan performa (`simple_table`), ringkasan (`data_list(columns=2)`) → tabel item lebar penuh di bawah grid. Aksi berisiko membuka `modal` konfirmasi; Tolak meminta alasan (`field("textarea", ...)`).

**Detail master data** (outlet): tabs di bawah header, alert masalah, summary grid, kartu profil kanan. Belum ada di exo: pakai template `detail-tabs` lewat `outline.py`.

**Form**: header dengan back, aksi Batal (default) + Ajukan/Simpan (primary, buka modal konfirmasi) → `grid((6, kiri), (6, kanan))` berisi `form_card`. Field wajib bertanda `*`; deskripsi di bawah label ("Terisi otomatis dari daftar produk"); item berulang pakai `accordion` + tombol `light` "Tambah ..." (disabled + keterangan "Pilih outlet dulu." kalau ada syarat); pilihan tipe pakai `segmented`; unggah pakai `dropzone`.

**Dashboard**: "Halo, NAMA!" + badge peran, seksi berjudul 16/700 masing-masing `summary`, kartu quick menu (template `dashboard`).

## 2b. Mobile dan tablet (diaudit dari exodus-fe, Des 2026)
Sumber: `DataToolbar`, `useDataView`, `DataCard`, `BulkActionBar`, `StickyActionBar`, `CreateDiscountBar` di `exodus-fe/src/components` dan halaman Outlet, Produk, Dashboard, DPL/DPF; aturan Pharos di `mantine-themes/AGENTS.md`. `exo` sudah menerapkannya; bagian ini untuk keputusan isi.
- **Breakpoint.** HP = di bawah 768 px (`sm`): tabel jadi kartu, kontrol 48 px, toolbar versi HP, filter jadi bottom sheet, aksi detail di bar bawah. HP + tablet = di bawah 992 px (`md`): tombol Buat ... di daftar dan Batal/Ajukan di form pindah ke bar bawah, satu aksi sekunder pindah ke samping judul.
- **Toolbar HP** (`toolbar`): periode (scope halaman) di baris sendiri di atas; satu baris berisi cari + Filter (ikon) + satu aksi tabel sebagai ikon (2 aksi atau lebih: ikon "Aksi lainnya"). Select status dan filter cepat masuk panel Filter (bottom sheet) dan tampil sebagai chip "Status: ...". Pilihan tampilan tabel/kartu tidak ada di HP. Jangan menaruh tombol berlabel di toolbar HP.
- **Header.** Aksi utama di `header(bottom=[...])`: Buat ... (daftar) dan Batal + Ajukan (form) pakai default `bottom_below='md'`; Tolak + Setujui di detail pakai `bottom_below='sm'`. Bar memuat paling banyak 2 aksi (keputusan paling kanan, sisanya "Lainnya"). Tepat satu aksi sekunder di `actions` (Ekspor, Info approval) otomatis jadi tombol 36 px di samping judul. Dua aksi sekunder atau lebih tetap di baris sendiri.
- **Pilih baris.** Bungkus toolbar dengan `selectable(toolbar(...), bulk_bar(..., total=n))`: begitu ada baris tercentang, bulk bar menggantikan toolbar dan bar Buat ... disembunyikan otomatis (prototype interaktif, tidak perlu halaman terpisah). Di HP info pilihan (✕, "2 dari 5 terpilih", Pilih semua) menutupi header app dan Tolak/Setujui menempel di bawah.
- **Kartu** (tabel di HP, otomatis dari `table`): badge status kiri + keterangan kanan di baris atas, judul 16/700 biru yang membuka detail (seluruh kartu bisa diketuk), keterangan baris pertama, lalu pasangan label/nilai 2 kolom. Taruh hal yang dipakai untuk memutuskan di 4 sampai 6 kolom pertama; sisanya cukup di detail.
- **Footer tabel** (TableFooter): pilihan baris per halaman dan nomor halaman hilang kalau semua data muat di 10 baris; di HP bertumpuk dan nomor halaman jadi "‹ Hal 1 dari N ›". `table(footer=...)` sudah mengaturnya.
- **Dialog.** `modal` otomatis jadi bottom sheet di HP (menempel di bawah, sudut atas membulat, tombol sama lebar). Jangan membuat dialog tengah untuk HP. Sheet yang hanya informasi (Riwayat, Info approval) tidak punya tombol Tutup di HP: `modal` dengan satu tombol "Tutup" otomatis menyembunyikannya. Panel Filter: drawer kanan di desktop, bottom sheet di HP dengan Reset + Terapkan menempel di bawah.
- **Yang sudah ada di app (jangan diubah tanpa alasan).** DPL/DPF asli: daftar tanpa tabs dan tanpa ringkasan, status default per role sebagai chip filter, "Periode pengajuan" di kiri cari, cari "Cari Ref ID", aksi Ekspor, "Info approval" (dialog bertab Syarat level approval + Kinerja approval). Detail memakai breadcrumb, badge di samping Ref ID, deskripsi "DPF · PROJECT", tabs Informasi / Produk / Pengajuan distributor; di HP Ekspor jadi ikon kecil di samping badge. Detail pengajuan (Entertainment, DPL/DPF) memakai kolom kiri 5/12 = siapa dan tentang apa, kanan 7/12 = pembanding (performa sales) lalu yang diminta.

## 3. Status dan format
- Badge: menunggu/diajukan/proses = warning ("Menunggu SM"); aktif/disetujui/tercapai = success; ditolak/turun = critical; progres/informasi = info ("1,9% tercapai"); nonaktif/peran/netral = neutral.
- Rupiah "Rp23.146.708", ringkas "Rp23,15 jt", "Rp1,20 M". Persen "1,9%". Tanggal "1 Des 2026", dengan jam "1 Des 2026, 09.06", periode "1–31 Des 2026". Keterangan kode "FG003849 · KOTA BEKASI", "P100322 · Field Force".
- Satu tombol primer per area. Copy tombol: kata kerja singkat ("Setujui", "Tolak", "Buat pengajuan", "Terapkan", "Reset").

## 4. Interaktivitas
Satu modul = satu artifact multi-halaman (`bundle`). Setiap baris daftar membuka detailnya sendiri (detail dibuat per baris dari data yang sama), tombol Tambah/Buat membuka form, link kembali menuju daftar. Prototype harus nyaman di desktop (1440 px), tablet (820 px), dan HP (390 px, pratinjau Mobile), lihat bagian 2b: tabel otomatis jadi kartu di HP, jangan menambah kolom yang membuat kartu terlalu panjang (maksimal ±8 kolom). Tabs, modal, dan drawer bekerja lewat script kit (`open=`/`close=` di `button`). Komponen lain statis: tampilkan state yang ingin direview langsung (misalnya baris tercentang `checked=True`, field berisi `value=`).

## 5. Checklist
- [ ] `check_mockup.py` lolos.
- [ ] Menu aktif di `save(...)` sesuai modul.
- [ ] Satu primer per area, paling kanan; tolak = `danger`.
- [ ] Copy sentence case, data fiktif realistis, format id-ID, angka di ringkasan konsisten dengan tabel.
