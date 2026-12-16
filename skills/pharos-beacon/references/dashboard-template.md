# Template dan komponen web-dashboard-template (dt-*)

24 halaman referensi dari repo `web-dashboard-template` (Next.js + Mantine 9.8 + `@utilities/mantine-themes` 2.9.0, render 15 Des 2026), dirender dengan tema Pharos lalu dipasang di shell Exodus. Class tema (`pharos-*`) sama persis dengan CSS Exodus; class komponen template memakai pola `Nama-module__wdXXXXX__slot` (CSS-nya di bagian 2 `exodus-mantine.css`). Data contoh dari repo (fiktif). Template ini sumber markup, bukan menu Exodus: untuk menu Exodus yang sudah ada tetap ikuti `layouts.md`.

## Pilih template
| Halaman yang dibuat | Template | Isi utama |
|---|---|---|
| Daftar sederhana | `dt-list` | DataToolbar (cari, satu filter, tabel/kartu), tabel + TableFooter, kartu di HP |
| Daftar lengkap (pilih baris, urutkan, ekspor) | `dt-data-table` | PageToolbar (Impor, Cetak, Unduh format impor) + DataToolbar + SortableTh + checkbox + TableFooter, kartu di HP |
| Baris yang dibuka di tempat, kolom beku, slot kartu | `dt-table-components` | ExpandableTable, tabel lebar dengan kolom identitas beku, DataCard slot |
| Kartu / grid kartu | `dt-cards` | DataCardGrid, variasi kartu |
| Papan status | `dt-kanban` | Kolom per status, kartu tugas, "Tambah tugas" |
| Kalender / agenda | `dt-calendar` | Kalender bulan + agenda hari terpilih |
| Riwayat aktivitas | `dt-activity` | Timeline per hari |
| Dokumen dengan item + ringkasan/aksi (klaim) | `dt-claim-detail` | Grid 8/4: rincian biaya + timeline, ringkasan + aksi |
| Pengajuan yang dinilai terhadap pembanding | `dt-request-detail` | Grid 5/7: konteks kiri, pembanding (tabel performa) lalu permintaan kanan |
| Master data dengan beberapa riwayat | `dt-customer-detail` | Strip identitas + Tabs (Ringkasan, Riwayat kunjungan, Pesanan, Dokumen; semua panel terisi) |
| Rantai approval tetap | `dt-approval-workflow` | Timeline rantai sign-off + catatan + Setujui/Tolak |
| File yang dibaca/dicek | `dt-document-viewer` | Penampil dokumen + panel info |
| Form tambah / ubah / lihat | `dt-add`, `dt-edit`, `dt-view` | Fieldset berjudul, field, aksi Batal + Simpan |
| Form bertahap | `dt-wizard` | Stepper 3 langkah + Kembali/Lanjut |
| Tabel lebar (banyak kolom, perlu digeser ke samping) | `dt-freeze-column` | TableScroll: checkbox + kolom identitas beku di kiri (`data-frozen="start"`, kolom beku kedua `--pharos-frozen-offset: 48px`), kolom aksi beku di kanan (`data-frozen="end"`), scrollbar selalu tampil, bayangan di tepi beku; di HP kolom identitas tidak dibekukan dan baris jadi kartu. `table()` sudah memakainya |
| Form panjang yang diisi bertahap (laporan kunjungan, catatan) | `dt-autosave-form` | Form autosave: maks ±720 px, foto bukti (FileDropzone), Ajukan di kanan baris aksi, AutosaveStatus di kiri; tanpa "Simpan draft" |
| Dashboard | `dt-dashboard` | Checklist onboarding (Progress), SummaryCard, AreaChart, tabel terakhir diperbarui |
| Laporan | `dt-reports` | DateRangePicker + Ekspor, KPI berdelta, AreaChart, DonutChart, BarChart, tabel kinerja |
| Pengaturan | `dt-settings` | Tabs vertikal (Umum, Notifikasi, Keamanan, Tampilan, Integrasi; semua panel terisi) |
| Profil / tim / peran | `dt-profile`, `dt-team`, `dt-roles-permissions` | Kartu detail + Timeline; daftar anggota + undang; matriks peran x izin |
| Bantuan | `dt-help-center` | Cari, kategori, FAQ Accordion, kontak |

Kalau tidak ada yang pas, tanya dulu sebelum mengarang bentuk baru (aturan repo).

## Cara pakai
1. Lihat struktur: `python <skill>/scripts/outline.py dt-reports` (atau dengan kata kunci, mis. `"BLOK: BarChart"`).
2. Ambil blok dengan Python dari `assets/templates/dt-<nama>.html`: potong dari `<!-- BLOK: ... -->` sampai BLOK berikutnya, ganti teks/angka, lalu masukkan sebagai string ke `main` di spec (bisa dicampur dengan fungsi `exo`). Jangan mengetik ulang markup.
3. Blok berlabel `(desktop + tablet, >= 768 px)` dan `(HP, < 768 px)` adalah pasangan: salin keduanya dan ubah isinya sama-sama (di HP tabel jadi kartu, toolbar versi HP, chart lebih sempit). Id di versi HP berakhiran `-m`.
4. Seluruh halaman juga bisa dipakai langsung: `bundle(out, {"index.html": open(".../dt-list.html").read(), ...})` (string HTML utuh diterima), lalu ganti teks lewat `str.replace`. Ganti menu aktif dengan `new_page.set_active(html, "Label menu")`.
5. Tab di `dt-customer-detail` dan `dt-settings` berfungsi lewat script kit (panel non-aktif sudah berisi, disembunyikan `display: none`).
6. Chart (recharts) statis: SVG ikut lebar kolom. Ubah angka dengan mengganti label sumbu/legend; bentuk garis/batang tetap dari data contoh, jadi tandai `<!-- TODO: data chart -->` kalau angkanya penting.

## Komponen di katalog (`references/components.html`, bagian web-dashboard-template)
FileDropzone (kosong, compact, satu file, error, multiple + status upload), DateRangePicker (tombol, dialog desktop, sheet HP), ConfirmDialog, SheetModal, BulkActionBar (desktop, HP), GlobalSearchTrigger + GlobalSearch (kosong, dengan hasil). Baru di v1.4: PageToolbar (desktop + tombol HP, sheet "Semua aksi"), AutosaveStatus (menyimpan, tersimpan, gagal), OfflineBanner, ReadOnlyNotice, kondisi tabel (memuat, belum ada data, tidak ada hasil, gagal; baris `data-empty` desktop + kartu HP), detail memuat (DataListSkeleton), ErrorState 404 / 403 / 500. Sebagian besar sudah punya fungsi exo (`page_toolbar`, `read_only_notice`, `offline_banner`, `autosave_status`, `form_actions`, `error_state`, `table(..., state=...)`), lihat `exo-api.md`. Dialog sudah dibungkus `data-proto-modal="id"`: taruh di `overlays`, buka dengan tombol `data-proto-open="id"` (atau `button(..., open="id")`). ConfirmDialog dan SheetModal otomatis jadi bottom sheet di HP.

## Kondisi data (keputusan 14 Des 2026, `docs/page-templates.md` repo)
Halaman bukan hanya jalur normalnya. **Setiap halaman yang diminta dibuat dengan happy path + kosong + gagal** (`with_states(...)`, file `<nama>-<kondisi>.html`), kecuali user story/PRD/BRD menentukan lain: ikuti dokumennya (tambah memuat/404/403/hanya-lihat/tanpa-hasil/offline, lewati yang tidak berlaku) dan sebut di balasan. Reviewer berpindah kondisi lewat pilihan Kondisi di bilah pratinjau.

Isi tiap kondisi per jenis halaman (default):

| Jenis halaman | Memuat (hanya bila diminta) | Kosong | Gagal |
|---|---|---|---|
| Daftar | Header, ringkasan (`SKELETON` di nilai), toolbar tetap; `table(..., state='memuat')` | `table(..., state='kosong')`: apa yang akan muncul + "Tambah ..." bila peran boleh (`state_text` dengan `None` untuk menghapus tombol); ringkasan berisi 0, bukan "—" | `table(..., state='gagal')` + Coba lagi; header dan toolbar tetap jalan |
| Detail (bertab: tab pertama saja) | Header (ID tetap, tanpa badge/aksi), ringkasan dan `data_list` berisi `SKELETON`, tabel `state='memuat'` | Bagian yang belum berisi data, mis. tab Dokumen/Produk kosong: tabel `state='kosong'` di bagian itu, bagian lain normal | `header(...) + error_state('500', action='Coba lagi')`, tanpa tab dan aksi |
| Form | Hanya form ubah (data awal dimuat): field dan ringkasan `SKELETON`, tombol Simpan disabled. Form tambah: lewati, atau pilihan dropdown yang dimuat | Field yang bergantung belum bisa diisi ("Pilih outlet dulu."), daftar item kosong dengan tombol "Tambah ..." | `alert('... gagal dikirim', 'Isian tetap tersimpan. Periksa koneksi lalu coba lagi.', 'critical')` di atas form, isian tetap terisi |
| Dashboard | Tiap `summary` berisi `SKELETON`, chart = Skeleton setinggi chart | Periode tanpa data: angka 0 dan keterangan periode, ajakan ganti periode | Kartu yang gagal menampilkan pesan + Coba lagi; kartu lain tetap tampil |

Kondisi tambahan bila dokumen menyebutnya: `tanpa-hasil` (daftar dengan cari/filter), `404`/`403` (record), `hanya-lihat` (`read_only_notice()`, aksi disembunyikan), `offline` (form autosave, `offline_banner()`).

| Kondisi | Yang dilakukan halaman | Di exo |
|---|---|---|
| Memuat | Skeleton sesuai bentuk isi, header/toolbar/judul kolom tetap (Rules 21) | `table(..., state='memuat')`; detail: katalog "Detail memuat" |
| Belum ada data | Header tetap; isi menyebut apa yang akan muncul + cara menambah yang pertama kalau peran boleh (Rules 45 tipe 1) | `table(..., state='kosong')` |
| Tidak ada hasil | Apa yang dicari/difilter + "Reset filter" (Rules 45 tipe 2) | `table(..., state='tanpa-hasil')` |
| Gagal dimuat | Daftar: error di baris isi + "Coba lagi", bagian lain tetap jalan (Rules 28). Record: ErrorState 500 di bawah header yang tetap menyisakan jalan kembali | `table(..., state='gagal')`, `error_state('500')` |
| Tidak ditemukan / Tanpa akses | Record: ErrorState 404 / 403 ("Minta akses", peran di keterangan); tanpa tab dan aksi | `error_state('404'/'403')` |
| Data sebagian kosong | `EmptyValue` "—" untuk nilai yang tidak ada; 0 tetap angka | `data_list` / `table` dengan `None` |
| Status menentukan aksi | Hanya status tertentu yang punya Ubah/Hapus; outlet nonaktif dapat "Aktifkan kembali", bukan "Nonaktifkan" | aksi per status di spec |
| Hanya melihat (peran) | Aksi yang tak bisa dipakai **disembunyikan, bukan disabled** (checkbox, aksi baris, primary, impor); `ReadOnlyNotice` sekali di bawah header | `read_only_notice()` |

Tombol demo kondisi (DemoConditions, mengambang di pojok) hanya untuk review di repo: jangan disalin ke mockup.

## Tempat aksi (docs/page-toolbar.md repo, keputusan 14 Des 2026)
- Global (bantuan, WhatsApp, notifikasi): Topbar.
- Satu aksi utama halaman ("Tambah klaim"): header, `primary`.
- Alat untuk seluruh halaman (impor, cetak, unduh template impor): **PageToolbar** di bawah header. Tanpa primary; destruktif `light` merah paling akhir; label kata kerja + objek dengan ikon 16; aksi disabled tetap tampil dengan alasannya. Baris boleh lebih dari 3 tombol dan membungkus (pengecualian Rules 22/37 yang tercatat); lebih dari ±6 tombol di 1280 px berarti terlalu banyak alat. HP: satu tombol lebar penuh "Semua aksi (n)" membuka sheet; satu aksi tampil apa adanya.
- Ekspor daftar: DataToolbar (mengekspor hasil cari/filter), bukan Ekspor kedua di PageToolbar.
- Satu record atau satu bagian: di baris, kartu, atau bagiannya.
- Yang sudah ditangani alur: tanpa tombol ("Simpan draft" saat ada autosave, "Refresh", "Terapkan" filter yang langsung berlaku).

## Loading dan autosave (docs/loading.md, docs/autosave.md repo)
- Skeleton hanya untuk bagian yang memuat, bentuk dan ukuran sama dengan isi (jumlah baris = ukuran halaman, judul + baris redup, badge, angka rata kanan); tidak ada spinner satu halaman. Aksi pengguna (simpan, kirim, hapus) memakai spinner di tombolnya. Chart tanpa komponen: satu Skeleton setinggi chart di dalam Card.
- "Belum ada ..." hanya untuk jawaban kosong, bukan saat memuat.
- Autosave untuk form panjang/bertahap (laporan kunjungan, rencana, catatan): status di kiri baris aksi, Ajukan di kanan, satu baris juga di HP ("Tersimpan 14.30" di HP, "Tersimpan di perangkat 14.30" di desktop); tidak pernah bersama tombol "Simpan draft". Form pendek yang langsung berlaku (pengaturan, master data) memakai Simpan manual + dialog perubahan belum disimpan.
- Draft yang ditemukan saat form dibuka ditawarkan ("Lanjutkan draft" / "Mulai dari awal"), bukan diterapkan diam-diam. Offline: `OfflineBanner` pertama di isi halaman.
- Teks baru yang masih usulan (perlu persetujuan Head of UI/UX): "Memuat {objek}", "Tersimpan di perangkat", "Semua aksi", copy OfflineBanner.

## Aturan komponen (ringkas dari docs repo)
- **DataToolbar**: cari + Filter kiri; panel Filter > 6 field dilipat per grup (`FilterGroups`, Accordion "Lokasi (2)" dengan jumlah terisi; grup yang terisi terbuka sendiri), ≤ 6 field tanpa grup; filter cepat, Ekspor, tabel/kartu kanan; chip filter aktif dan urutan di bawah. Tidak ada jumlah hasil (ada di TableFooter) dan tidak ada pemilih kolom. Periode yang mengatur seluruh halaman di `scopeSection` (paling kiri, di HP baris sendiri di atas cari). Toolbar dan tabel dalam `Stack gap="sm"` (12 px).
- **Tabel**: semua kolom selalu tampil (±7–8 kolom); tabel lebih lebar dari layar digeser dengan kolom identitas beku. Di HP tabel selalu jadi kartu, kecuali tabel tipe spreadsheet. Kosong/gagal: header tetap, satu baris `data-empty` berisi EmptyState, tanpa total dan TableFooter.
- **SortableTh**: klik berputar naik, turun, tanpa urutan. Satu kolom saja.
- **TableFooter**: "Menampilkan 1-10 dari n"; kontrol 28 px; di dalam Card tabel (dengan inset) atau di bawah DataCardGrid.
- **DataCard** (slot tetap A–F): kepala (badge status + waktu), samping (avatar/foto), identitas (judul wajib + minimal satu baris konteks, maksimal 3 baris info, satu baris kode `#`), fokus (`highlight` ATAU `contacts`), rincian (maks 4 Field label di atas nilai), aksi (maks 2 tombol lebar penuh, sisanya ⋯). Badge hanya untuk status (maks 2).
- **DataCardGrid**: 2–3 kolom, maks 4; kartu 320–448 px; 1 kolom di HP.
- **BulkActionBar**: menggantikan DataToolbar saat ada baris terpilih; keputusan utama (satu filled) paling kanan; aksi destruktif membuka ConfirmDialog. HP: info menutupi header app, aksi di bar bawah.
- **ReadOnlyNotice**: banner peran hanya-lihat, pertama di isi halaman di bawah header, 16 px di atas isi; menyingkir saat offline (OfflineBanner jadi satu-satunya banner).
- **Paper subtle** (tema 2.9.0): kotak dengan latar abu muda tanpa border untuk kolom kanban, ringkasan di dalam langkah, detail kartu yang dibuka, atau file lampiran (Rules 72); baris tabel yang dibuka memakai `data-detail` (latar abu, tanpa zebra/hover).
- **Accordion** (tema 2.9.0): judul 14 px semibold dari tema; jangan dibungkus Text sendiri.
- **SummaryCard**: angka kunci di atas chart/daftar/detail; nilai sudah diringkas ("Rp2,31 M", nilai lengkap di caption); warna delta mengikuti makna, bukan arah.
- **ConfirmDialog**: label dari aplikasi ("Hapus 3 klaim", bukan "Konfirmasi"); Batal default + aksi `critical`.
- **SheetModal**: form/isi pendek; tengah di desktop, bottom sheet di HP.
- **DateRangePicker**: filter periode dengan preset + "Terapkan"; jangan membuat Select periode sendiri.
- **FileDropzone**: "Pilih file" selalu ada; format dan batas ukuran di dalam zona; satu file = item dengan Hapus (file tersimpan: Ganti); multiple = daftar di bawah zona, "n dari max file", "Hapus semua"; status upload per file (mengunggah %, terunggah, gagal + Coba lagi).
- **GlobalSearch**: palet (Ctrl/Cmd+K) dari field di Topbar; kosong = Terakhir dilihat + Terakhir dicari (maks 5); dengan kueri = hasil per entitas (maks 5 + Lihat semua), Enter membuka hasil pertama.
- **Format**: tanggal `8 Jun 2026`, `8 Jun 2026, 08.00`, rentang `8–14 Jun 2026`, relatif hanya untuk metadata (`2 jam lalu`); uang `Rp1.250.000`, ringkas `Rp1,25 jt` / `Rp1,34 M` / `Rp2,5 T` (unit `jt` huruf kecil, tanpa spasi setelah `Rp`), persen `64,0%`.
- **Aksi halaman tanpa langkah workflow** (detail milik pembuat): "Ubah" default, "Tarik pengajuan" light + critical; `primary` hanya untuk langkah seperti Setujui/Proses.

## Catatan dari render (perilaku asli repo, tidak diubah)
- Render 15 Des 2026 (tema 2.9.0), temuan untuk tim template:
  - `DataCardGrid` saat memuat: label pembaca layar "Memuat data" (VisuallyHidden) adalah anak langsung grid, jadi `.root > * { inline-size: 100% }` memberinya lebar penuh dan halaman HP bisa digeser ke samping. `table(..., state='memuat')` di exo memindahkannya ke luar grid.
  - Jarak antartombol 8/16, bukan 12 (Rules 12): `dt-document-viewer` (Bagikan, Unduh), `dt-profile` (Kirim pesan, Ubah profil), `dt-reports` (periode, Ekspor) 8 px; `dt-wizard` (Kembali, Lanjut) 16 px (Group tanpa `gap="sm"`). Template dibiarkan sama dengan repo; untuk mockup baru pakai 12.
- `dt-settings` di 390 px: panel pengaturan melebar sampai 421 px (scroll horizontal), karena Tabs vertikal tidak berubah di HP.
- `dt-reports` dan `dt-team` di 390 px: tabel lebih lebar dari layar.
- FileDropzone multiple: setiap item file memakai id yang sama dengan wrapper-nya (id ganda). Di katalog sudah dibuat unik.
- `verify.py` juga melaporkan tab "Dokumen" di `dt-customer-detail` keluar kanan di 390 px: itu daftar tab yang bisa digeser (dengan efek pudar), bukan kesalahan.

## Membangun ulang
Kalau repo berubah: `tools/dashboard-template-render/README.md` (render ulang di workspace dari `C:\Pharos\web-dashboard-template`, `mantine-themes`, `design-tokens`). Jangan dibaca untuk membuat mockup biasa.


## TableScroll (web-dashboard-template 16 Des 2026)
- Pengganti `Table.ScrollContainer` untuk tabel yang punya kolom `data-frozen`. Scrollbar selalu tampil; bayangan di tepi kolom beku diukur dari baris header: kiri tampil selama tabel bisa digeser (juga sebelum digeser pertama kali), kanan sampai kolom terakhir terlihat. Area tabel bisa difokus (`tabIndex=0`, `role="region"`, `aria-label`).
- Di kit: `exo.table()` membungkus kartunya otomatis (`_table_scroll`), dan `page()` menyisipkan `TABLE_SCROLL_JS` saat halaman berisi TableScroll. Untuk blok manual dari `dt-freeze-column`, cukup pakai markupnya; script ikut tersisip otomatis dan menimpa posisi bayangan px hasil tangkapan.
- Aturan: kolom beku hanya identitas (kiri) dan aksi (kanan); jangan bekukan kolom data lain. Di HP (< 768 px) tabel jadi kartu, tanpa kolom beku.

## Kontrol interaktif di prototipe (v1.5.0)
Perilaku diambil dari komponen repo: DataToolbar (Tampilan tabel/kartu → DataCardGrid, maks 4 kolom), DateRangePicker (SheetModal: desktop preset NavLink + 2 bulan + Batal/Terapkan, HP chip preset geser + 1 bulan, maxDate hari ini, minggu mulai Minggu), Select (Combobox, centang di kanan pilihan aktif). Markup dialog/sheet periode diambil dari katalog dan kalendernya digambar ulang oleh `CONTROLS_JS`.
