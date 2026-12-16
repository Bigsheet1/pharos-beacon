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

**Detail pengajuan** (pilih tanpa tab atau dengan tab lewat `layout-decisions.md`; yang di bawah ini versi tanpa tab): header dengan back, badge, meta, aksi → `grid((5, kiri), (7, kanan))`: kiri `card` Informasi umum (`data_list`), Purchase order, Riwayat approval (`timeline` kalau ≥ 3 level); kanan performa (`simple_table`), ringkasan (`data_list(columns=2)`) → tabel item lebar penuh di bawah grid. Aksi berisiko membuka `modal` konfirmasi; Tolak meminta alasan (`field("textarea", ...)`).

**Detail master data** (outlet): tabs di bawah header, alert masalah, summary grid, kartu profil kanan. Belum ada di exo: pakai template `detail-tabs` lewat `outline.py`.

**Form**: header dengan back, aksi Batal (default) + Ajukan/Simpan (primary, buka modal konfirmasi) → `grid((6, kiri), (6, kanan))` berisi `form_card`. Field wajib bertanda `*`; deskripsi di bawah label ("Terisi otomatis dari daftar produk"); item berulang pakai `accordion` + tombol `light` "Tambah ..." (disabled + keterangan "Pilih outlet dulu." kalau ada syarat); pilihan tipe pakai `segmented`; unggah pakai `dropzone`.

**Alat halaman dan peran** (web-dashboard-template 14 Des 2026, `dashboard-template.md`): satu aksi utama di header (`primary`); alat seluruh halaman (impor, cetak, unduh template impor) di `page_toolbar` di antara header dan isi; Ekspor daftar tetap di `toolbar`; aksi satu record di baris/kartunya. Peran hanya-lihat: `read_only_notice()` sekali di atas isi dan aksi yang tak bisa dipakai disembunyikan (bukan disabled).

**Kondisi data**: setiap halaman yang diminta punya happy path + kosong + gagal (`with_states`); memuat hanya bila diminta, atau kondisi yang disebut user story/PRD/BRD. Tabel kosong/gagal: header tetap, satu baris isi, tanpa total dan footer. Memuat: skeleton bentuk isi (`SKELETON`, `table(state='memuat')`), bukan spinner halaman. Record gagal/tidak ditemukan: `error_state('500'|'404'|'403')` tanpa tab dan aksi. Isi per jenis halaman: `dashboard-template.md` bagian Kondisi data.

**Form autosave** (laporan kunjungan, rencana, catatan panjang): template `dt-autosave-form`; `form_card(..., form_actions(autosave_status(), button('Ajukan', 'primary')))`, meta header "Isian tersimpan otomatis di perangkat ini sampai diajukan.", tanpa "Simpan draft"; offline: `offline_banner()` pertama di isi.

**Dashboard**: "Halo, NAMA!" + badge peran, seksi berjudul 16/700 masing-masing `summary`, kartu quick menu (template `dashboard`).

## 2b. Mobile dan tablet (diaudit dari exodus-fe, Des 2026)
Sumber: `DataToolbar`, `useDataView`, `DataCard`, `BulkActionBar`, `StickyActionBar`, `CreateDiscountBar` di `exodus-fe/src/components` dan halaman Outlet, Produk, Dashboard, DPL/DPF; aturan Pharos di `mantine-themes/AGENTS.md`. `exo` sudah menerapkannya; bagian ini untuk keputusan isi.
- **Breakpoint.** HP = di bawah 768 px (`sm`): tabel jadi kartu, kontrol 48 px, toolbar versi HP, filter jadi bottom sheet, aksi detail di bar bawah. HP + tablet = di bawah 992 px (`md`): tombol Buat ... di daftar dan Batal/Ajukan di form pindah ke bar bawah, satu aksi sekunder pindah ke baris sendiri di bawah judul + meta.
- **Toolbar HP** (`toolbar`): periode (scope halaman) di baris sendiri di atas; satu baris berisi cari + Filter (ikon) + satu aksi tabel sebagai ikon (2 aksi atau lebih: ikon "Aksi lainnya"). Select status dan filter cepat masuk panel Filter (bottom sheet) dan tampil sebagai chip "Status: ...". Pilihan tampilan tabel/kartu tidak ada di HP. Jangan menaruh tombol berlabel di toolbar HP.
- **Header.** Aksi utama di `header(bottom=[...])`: Buat ... (daftar) dan Batal + Ajukan (form) pakai default `bottom_below='md'`; Tolak + Setujui di detail pakai `bottom_below='sm'`. Bar memuat paling banyak 2 aksi (keputusan paling kanan, sisanya "Lainnya"). Tepat satu aksi sekunder di `actions` (Ekspor, Info approval) otomatis jadi tombol 36 px di baris sendiri di bawah judul + meta, rata kiri (`PageHeader` mantine-themes: di bawah `sm` aksi pindah ke baris sendiri mulai dari tepi kiri; jangan di samping judul, judul panjang membuatnya turun baris dan rata kanan). Dua aksi sekunder atau lebih tetap di baris sendiri. Jangan buat tombol header yang membuka isi yang sudah ada di tab halaman yang sama (mis. tombol "Log status" + tab Log status): cukup tab-nya.
- **Tabel yang digeser ke samping** (`simple_table`, tabel di modal, kolom beku): CSS kit memberi scrollbar native tipis dan pudar di tepi kanan selama masih ada kolom tersembunyi, karena scrollbar Mantine ScrollArea digambar React dan tidak terekam di mockup statis. Kolom beku di HP hanya untuk kolom pertama pendek, maks ±40% layar (mantine-themes `docs/rules/data.md`).
- **Pilih baris.** Bungkus toolbar dengan `selectable(toolbar(...), bulk_bar(..., total=n))`: begitu ada baris tercentang, bulk bar menggantikan toolbar dan bar Buat ... disembunyikan otomatis (prototype interaktif, tidak perlu halaman terpisah). Di HP info pilihan (✕, "2 dari 5 terpilih", Pilih semua) menutupi header app dan Tolak/Setujui menempel di bawah.
- **Kartu** (tabel di HP, otomatis dari `table`): badge status kiri + keterangan kanan di baris atas, judul 16/700 biru yang membuka detail (seluruh kartu bisa diketuk), keterangan baris pertama, lalu pasangan label/nilai 2 kolom. Taruh hal yang dipakai untuk memutuskan di 4 sampai 6 kolom pertama; sisanya cukup di detail.
- **Footer tabel** (TableFooter): pilihan baris per halaman dan nomor halaman hilang kalau semua data muat di 10 baris; di HP bertumpuk dan nomor halaman jadi "‹ Hal 1 dari N ›". `table(footer=...)` sudah mengaturnya.
- **Dialog.** Lebar modal di desktop mengikuti isi (`size='auto'`, tabel di `exo-api.md` bagian Overlay): konfirmasi `sm`, form singkat `md`, form 2 kolom/tabel kecil `lg`, `xl` 780 px batas maksimal (Rules 27). Kolom tabel dan badge di modal tidak boleh terpotong; isi yang butuh lebih dari 780 px pindah ke halaman atau Drawer, bukan modal. Isi → tombol 24, antartombol 12. `modal` otomatis jadi bottom sheet di HP (menempel di bawah, sudut atas membulat, tombol sama lebar). Jangan membuat dialog tengah untuk HP. Sheet yang hanya informasi (Riwayat, Info approval) tidak punya tombol Tutup di HP: `modal` dengan satu tombol "Tutup" otomatis menyembunyikannya. Panel Filter: drawer kanan di desktop, bottom sheet di HP dengan Reset + Terapkan menempel di bawah.
- **Yang sudah ada di app (jangan diubah tanpa alasan).** DPL/DPF asli: daftar tanpa tabs dan tanpa ringkasan, status default per role sebagai chip filter, "Periode pengajuan" di kiri cari, cari "Cari Ref ID", aksi Ekspor, "Info approval" (dialog bertab Syarat level approval + Kinerja approval). Detail memakai breadcrumb, badge di samping Ref ID, deskripsi "DPF · PROJECT", tabs Informasi / Produk / Pengajuan distributor; di HP Ekspor jadi ikon kecil di samping badge. Detail pengajuan (Entertainment, DPL/DPF) memakai kolom kiri 5/12 = siapa dan tentang apa, kanan 7/12 = pembanding (performa sales) lalu yang diminta.

## 2c. Sizing, padding, gap (aturan mantine-themes, `docs/rules/layout.md` Rules 11/12/72, `forms.md` Rules 44)
Hanya token spacing: 4, 8 (xs), 12 (sm), 16 (md), 20, 24 (lg), 32 (xl), 40+. Grid 4 hanya di dalam komponen; antarkomponen grid 8. Jangan menulis `style` jarak sendiri di html tambahan; pakai fungsi exo atau `stack(..., gap=)` / `group(..., gap=)` dengan kunci token.

| Pola | Jarak | Di exo |
|---|---|---|
| Antar blok halaman (card, panel, ringkasan) | vertikal 16, horizontal 12 | `stack()` default `md`, `grid()` |
| PageHeader → isi | 16 | `header` + `stack`, jangan tambah margin |
| PageHeader → PageToolbar → isi | 16 / 16 | `header(...) + page_toolbar(...)[0] + stack(...)` (margin sudah di komponen) |
| Banner halaman (ReadOnlyNotice, OfflineBanner) → isi | 16 | item pertama `stack` isi |
| Toolbar data / bulk bar → tabel atau kartu | 12 | otomatis: `stack()` membungkus pasangan toolbar + tabel dengan `sm` |
| Padding card | 12 (default theme); tabel/daftar di card `padding 0` | `card`, `table` (jangan `p=`) |
| Judul card → isi | 12 | `card(title=...)` |
| Isi card → baris tombol di card | 16 | `stack(isi, group(tombol, justify='flex-end', gap='sm'))` |
| Antartombol dalam satu baris | 12 | `group(..., gap='sm')`; ikon aksi baris tabel boleh 8 |
| Antar field (vertikal dan 2 kolom) | 16 | `form_card`, `fields_row` |
| Antar grup/section dalam satu form | 32 | `stack(grup1, grup2, gap='xl')` |
| Field terakhir → bar aksi form, isi modal → tombol | 24, tanpa Divider | `modal` sudah; bar form di `header(bottom=...)` |
| Antar item kartu kanban / item ditumpuk | 8 | `stack(..., gap='xs')` |
| Aksi rincian milik ringkasan angka | di dalam kartu: kaki kartu, garis atas, padding 12/16, link sm + chevron | `summary(..., footer=[...])`; jangan tombol subtle di bawah kartu |
| Kartu koleksi (DataCardGrid), Accordion separated | 12 | theme |

Jarak di atas heading lebih besar dari di bawahnya; jangan menyamakan semua jarak. Tinggi tombol/input 40 desktop, 48 HP (theme). Card tidak boleh di dalam Card (pakai Paper). Nilai padding yang tampak "aneh" di dalam input (13), badge (10), dan sel tabel (7 vertikal) berasal dari CSS tema dan tidak perlu diubah. `verify.py` mengecek antartombol 12, toolbar → tabel 12, dan isi modal → tombol 24 di 1440 px.

## 3. Status dan format
- Badge: menunggu/diajukan/proses = warning ("Menunggu SM"); aktif/disetujui/tercapai = success; ditolak/turun = critical; progres/informasi = info ("1,9% tercapai"); nonaktif/peran/netral = neutral.
- Rupiah "Rp23.146.708", ringkas "Rp23,15 jt", "Rp1,20 M". Persen "1,9%". Tanggal "1 Des 2026", dengan jam "1 Des 2026, 09.06", periode "1–31 Des 2026". Keterangan kode "FG003849 · KOTA BEKASI", "P100322 · Field Force".
- Satu tombol primer per area. Copy tombol: kata kerja singkat ("Setujui", "Tolak", "Buat pengajuan", "Terapkan", "Reset").

## 4. Interaktivitas
Satu modul = satu artifact multi-halaman (`bundle`). Detail dibuat per case alur (status/tahap, jenis, peran), bukan per baris: baris dengan case yang sama membuka detail case itu, dan dropdown pratinjau berisi daftar flow case (`bundle(flow=...)`). Tombol Tambah/Buat membuka form, link kembali menuju daftar. Prototype harus nyaman di desktop (1440 px), tablet (820 px), dan HP (390 px, pratinjau Mobile), lihat bagian 2b: tabel otomatis jadi kartu di HP, jangan menambah kolom yang membuat kartu terlalu panjang (maksimal ±8 kolom). Tabs, modal, dan drawer bekerja lewat script kit (`open=`/`close=` di `button`). Komponen lain statis: tampilkan state yang ingin direview langsung (misalnya baris tercentang `checked=True`, field berisi `value=`).

## 5. Checklist
- [ ] `check_mockup.py` lolos.
- [ ] Menu aktif di `save(...)` sesuai modul.
- [ ] Satu primer per area, paling kanan; tolak = `danger`.
- [ ] Detail per case alur, bukan per baris; dropdown pratinjau berisi flow case (`flow=`), tidak lebih dari ±25 entri.
- [ ] Setiap halaman yang diminta punya varian kosong dan gagal (memuat hanya bila diminta) (atau kondisi sesuai user story/PRD/BRD), dan pilihan Kondisi muncul di pratinjau.
- [ ] Copy sentence case, data fiktif realistis, format id-ID, angka di ringkasan konsisten dengan tabel.
