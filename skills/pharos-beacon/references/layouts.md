# Layout menu Exodus yang sudah berjalan (diaudit dari exodus-fe, 4 Des 2026)

Sebelum merakit halaman, cari menu di bawah yang paling mirip dan **tiru strukturnya**. Jangan menambah blok yang tidak ada di menu itu (tab status, kartu ringkasan, kolom baru) kecuali user memintanya sebagai usulan; kalau diminta, sebut di balasan bagian mana yang usulan.

Komponen app → fungsi exo: PageHeader → `header`, SummaryCard → `summary`, DataToolbar → `toolbar`, tabel/DataCard → `table`, BulkActionBar → `bulk_bar`, Create...Bar/StickyActionBar → `header(bottom=...)`, InfoCard (judul + DataList) → `card(data_list(...), title=...)`, SalesPerformanceCard → `card(simple_table(...), title="Performa sales outlet")`, ConfirmDialog/SheetModal → `modal` (bottom sheet di HP), Tabs di bawah header → `tabs(..., hrefs=...)`.

Urutan umum halaman daftar: `header` → (ringkasan, hanya di menu yang memang punya) → `toolbar` (atau `bulk_bar` selama ada baris terpilih) → `table`. Header 16 px di atas isi; antarblok 16 px; toolbar ke tabel 12 px.

## Daftar (list)
| Menu | Header | Ringkasan | Toolbar | Catatan |
|---|---|---|---|---|
| Outlet | "Outlet"; aksi tunggal "Info pembaruan data sales" (ikon info) | Ya: Aktual sales outlet, Target sales, Outlet aktif, Total outlet | cari "Cari kode atau nama outlet", Filter, filter cepat Project + Status (kanan, desktop saja), Ekspor, tabel/kartu | panel: Project, Status, Jenis outlet, Group outlet, Sektor, Kota, Jabatan, User, Zona, Periode struktur |
| Produk | "Produk"; aksi tunggal "Info pembaruan data sales" | Ya | cari "Cari nama produk", Filter, filter cepat Project + PT Principal, Ekspor, tabel/kartu | panel: Project, PT Principal, Jabatan, User, Zona, Periode struktur |
| Karyawan | "Karyawan", tanpa aksi | Tidak | cari, Filter, tabel/kartu | |
| Sales Target | "Sales Target", tanpa aksi | Ya (SalesTargetSummary) | toolbar sendiri | |
| Sales (sales distributor) | "Sales"; aksi "Info ..." (ikon info) | Ya: ringkasan + kartu insentif area | cari, Filter, Ekspor | detail invoice di `sales-distributor/[id]` |
| Entertainment | "Entertainment"; aksi info persyaratan/kinerja approval + "Tambah entertainment" (primer) | Tidak | cari, Filter, Ekspor | bar bawah "Tambah entertainment" di < 992 px; BulkActionBar untuk approver |
| DPL/DPF | "DPL/DPF"; aksi tunggal "Info approval" (dialog bertab Syarat level approval + Kinerja approval) + "Buat pengajuan" (primer) | Tidak | periode "Periode pengajuan" (kiri cari), cari "Cari Ref ID", Filter, Ekspor, tabel/kartu | tanpa tab status: status default per role muncul sebagai chip "Status: Menunggu SM" + Reset filter. Panel: Tipe diskon, Status (multi), Project, Outlet, Jabatan, Pembuat, Zona, Periode diskon |
| Dashboard | judul "Halo, NAMA!" + badge peran; aksi tunggal info | seksi berjudul berisi ringkasan, quick menu | — | lihat template `dashboard` |
| Customer | — | — | — | di salinan lokal masih halaman MUI lama; revamp ada di branch lain. Tanyakan user sebelum meniru |

**Kolom tabel DPL/DPF** (urutan asli: dasar keputusan dulu, lalu untuk siapa dan siapa yang mengajukan): Diskon (Ref ID + "DPF · ETHICAL · AMS"), Status (badge + "N hari berjalan", bisa diurutkan), Range diskon, Nilai diskon, Produk (jumlah + kategori), Periode diskon (DPL saja), Outlet (nama + kode), Pembuat (nama + NIP), aksi Riwayat. Checkbox hanya untuk role approver dan hanya baris yang bisa ia putuskan.

**Label status DPL/DPF**: Menunggu ASM/SM/NSM/ASD/SD/FIC, Disetujui trade, Menunggu distributor (warning); Disetujui, Selesai, Aktif (success); Ditolak, Dibatalkan, Dihentikan (critical); tambahan "Ditahan FIC" (warning) di samping status.

## Detail
| Menu | Struktur |
|---|---|
| DPL/DPF | Header: Ref ID + badge status, deskripsi "DPF · ETHICAL", breadcrumb ke DPL/DPF, aksi sekunder Ekspor (di HP ikon kecil di samping badge). Tabs di bawah header: **Informasi / Produk / Pengajuan distributor**. Tab Informasi = grid 5/7: kiri "Informasi umum" (Outlet, Sektor, Kota, Distributor, Pembuat, Kategori produk; footer tombol subtle xs "Riwayat" dan "Diskon sebelumnya"); kanan "Performa sales outlet" lalu "Pengajuan DPF/DPL" (Tujuan pengajuan, Nilai PO, Total nilai diskon, Periode diskon untuk DPL, Range diskon, Total produk, Tanggal PO, Dokumen PO). Tab Produk = tabel dengan kolom grup Diskon PI / Diskon distributor / Total / DPL aktif (masing-masing Diajukan, Sebelumnya, Selisih). Aksi keputusan (urutan: Ubah, Tarik pengajuan, Tahan, Tolak, Setujui) di header desktop; di < 768 px dua terakhir di bar bawah, sisanya di "Lainnya". Alert "Pengajuan ditahan FIC" di atas tab kalau ditahan. |
| Entertainment | Header: Ref ID + badge, deskripsi "PROJECT · Diajukan NAMA (NIP), tanggal", breadcrumb. Banner alasan penolakan kalau ditolak. Grid 5/7: kiri konteks (Informasi umum: Kategori, Outlet, Customer, Disetujui SM; Supplier); kanan Performa sales outlet lalu Aktivitas (Tanggal, Tujuan, Total biaya, foto struk, Tanggal transfer, Catatan). Aksi di bar bawah di HP. |
| Outlet, Produk, Karyawan | Header dengan badge (Karyawan: Aktif/Nonaktif), Tabs di slot bawah header, isi per tab. |
| Sales (invoice) | Grid 4/8 (xl 3/9): kiri kartu DataList (Distributor, Outlet, Tanggal invoice) + SummaryCard; kanan daftar produk. |

## Form
| Menu | Struktur |
|---|---|
| DPL/DPF (Buat pengajuan) | Header "Buat pengajuan", aksi Batal + Ajukan (bar bawah < 992 px). **Satu kolom**: alert diskon berjalan (kalau ada) → Card fieldset "Informasi diskon" berisi baris 3 kolom (Outlet, Distributor, Kategori produk / Tipe diskon radio DPF-DPL, Tujuan pengajuan, Penjelasan tujuan / Tanggal PO, Nomor PO, Dokumen PO untuk DPF atau Bulan mulai untuk DPL / Catatan) → Card "Produk (n)": tabel input (Produk, Quantity untuk DPF, Diskon PI, Diskon distributor, lalu referensi dan total), di HP jadi tumpukan kartu, tombol light "Tambah produk" (lebar penuh di HP). Kosong: "Pilih distributor dulu untuk menambahkan produk." |
| Entertainment (Tambah) | EntertainmentForm: kartu-kartu fieldset satu kolom, foto dan bukti pakai dropzone. |

Aturan form Pharos: field 16 px antar-field, grup form 32 px di atas judulnya, baris aksi 24 px di bawah field terakhir tanpa Divider, primer paling kanan.

## Halaman di luar menu di atas
Pola yang tidak ada di menu Exodus (kanban, kalender, aktivitas, approval berantai, penampil dokumen, wizard, laporan dengan chart, pengaturan, profil/tim/peran, pusat bantuan): pakai template `dt-*`, lihat `dashboard-template.md`. Sebutkan di balasan bahwa itu pola dari web-dashboard-template, belum ada di Exodus.
