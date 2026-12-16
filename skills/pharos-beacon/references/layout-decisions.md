# Keputusan layout (UX): kapan tab, grid, stepper, wizard

Baca setelah `layouts.md`. Urutan prioritas: (1) menu Exodus yang sudah ada di `layouts.md` ditiru apa adanya; (2) halaman baru atau redesign memakai aturan di bawah; (3) kalau aturan ini menghasilkan bentuk yang berbeda dari menu yang sudah ada, sebut di balasan sebagai **usulan** beserta alasannya. Jangan memilih layout karena "lebih lengkap"; pilih yang membuat orang paling cepat memutuskan atau mengisi.

Dasar: detail DPL/DPF Exodus (tabs Informasi / Produk / Pengajuan distributor), detail Entertainment (grid 5/7 tanpa tab), detail Outlet/Produk/Karyawan (tabs di bawah header), invoice Sales (grid 4/8), serta template `dt-request-detail` (5/7), `dt-claim-detail` (8/4), `dt-customer-detail` (tabs), `dt-approval-workflow` (Timeline), `dt-wizard` (stepper), `dt-settings` (tabs vertikal).

## 1. Detail: tanpa tab atau dengan tab
Mulai dengan menghitung **bagian isi**: kelompok yang punya judul sendiri (informasi umum, item/produk, approval, dokumen, diskusi, riwayat, pembayaran, pelunasan).

| Kondisi | Layout |
|---|---|
| 1–3 bagian, satu daftar item pendek (≤ ±8 baris), muat ±1,5 layar di 1440 px | **Tanpa tab.** Pengajuan yang dinilai terhadap pembanding: grid 5/7 (kiri konteks, kanan pembanding lalu permintaan) seperti Entertainment / `dt-request-detail`. Dokumen dengan item + keputusan: grid 8/4 (kiri item + riwayat, kanan ringkasan + aksi) seperti `dt-claim-detail`. Invoice: 4/8. |
| ≥ 4 bagian, **atau** ≥ 2 bagian berupa tabel/daftar yang bisa panjang, **atau** halaman > 2 layar, **atau** bagian yang dipakai peran berbeda (approver vs pengaju vs admin) | **Dengan tab** di bawah ringkasan, seperti DPL/DPF dan `dt-customer-detail`. |
| Master data (outlet, produk, karyawan, customer) dengan beberapa riwayat | Tab, tab pertama "Ringkasan"/"Informasi". |

Tanda layout tanpa tab sudah gagal: tabel item jatuh di bawah lipatan jauh dari angka yang ia hasilkan, kolom kiri berisi lebih dari 3 kartu bertumpuk, atau riwayat/dokumen tampil sejajar dengan angka keputusan.

## 2. Struktur detail dengan tab
```
header (back, ID + badge status, meta, aksi keputusan)
alert status            ← hanya kalau berlaku untuk seluruh halaman: ditahan, pending, ditolak, dibatalkan
summary (2–4 angka)     ← kesimpulan semua tab yang memengaruhi keputusan, termasuk posisi approval
tabs
isi tab aktif
```
- **Ringkasan di atas tab wajib menyimpulkan tab lain**: total value, total estimasi/sales, rasio, dan posisi approval ("Di NSM", keterangan "Level 3 dari 4 · final FIC"). Approver harus bisa memutuskan dari tab pertama; tab lain adalah bukti.
- **Aksi keputusan** (Tolak, Setujui, Tahan) tetap di header/bar bawah, tidak di dalam tab.
- **Urutan tab**: Informasi/Ringkasan → item yang dinilai (Produk, Kebutuhan) → proses (Approval) → arsip (Dokumen, Diskusi, Riwayat). Tab fase lanjut (Pelunasan, Pembayaran) di akhir.
- **Tab default** = Informasi (sama dengan DPL/DPF). Kalau pengguna utama halaman adalah approver yang menilai item, boleh Produk sebagai usulan, dengan alasan di balasan.
- **Jumlah dan label**: maksimal 5 tab di desktop; di HP (390 px) maksimal 4 tab berlabel satu kata. `tabs` kit tidak bisa digeser, jadi label panjang atau tab ke-5 terpotong: pendekkan label, hilangkan hitungan yang tidak penting, atau pindahkan bagian kecil ke tab lain. Hitungan "(n)" hanya untuk tab berisi daftar (Produk (4)).
- **Tab bersyarat**: tampilkan tab hanya untuk jenis/fase yang relevan (Kebutuhan hanya untuk jasa, Pelunasan/Pembayaran hanya setelah aktif, List turunan hanya untuk multi outlet/group). Jangan menampilkan tab kosong atau disabled.
- **Peringatan**: yang memblokir atau mengubah status → alert di atas tab. Yang tidak memblokir → di tab tempat datanya, dan jumlahnya bisa disebut di keterangan ringkasan.
- **Isi tab**: tab Informasi memakai grid 5/7 (kiri konteks dengan `data_list(columns=2)` supaya pendek, kanan pembanding/performa). Tab item = satu tabel lebar penuh + baris Total + penjelasan cara hitung. Tab Approval = grid 7/5: `timeline` kiri, dasar level approval kanan. Tab Dokumen = grid 5/7: dokumen kiri, diskusi kanan.
- **Implementasi di exo**: satu halaman per tab (`detail-ID.html`, `detail-ID-produk.html`, `detail-ID-approval.html`, ...) dengan `tabs(..., active=i, hrefs=[...])`. Header, alert, ringkasan, dan overlays sama di semua halaman tab; buat dengan satu fungsi yang mengembalikan dict halaman.

## 3. Progres approval dan langkah berurutan
| Isi | Komponen |
|---|---|
| Rantai approval ≥ 3 level, riwayat proses berurutan | `timeline(steps)` (stepper vertikal): done = disetujui (badge success + nama + waktu), now = posisi saat ini (badge warning/critical + sejak kapan/idle atau alasan), todo = belum (nama approver saja). Akhiri dengan langkah hasil ("Active", "Dicairkan"). |
| Posisi approval yang perlu terlihat tanpa membuka tab | Sel ringkasan "Approval": "Di NSM" + "Level 3 dari 4 · final FIC". |
| 1–2 level saja | `data_list` cukup, atau badge + meta di header. |
| Form yang diisi bertahap | Stepper horizontal `dt-wizard`, bukan Timeline. |
Jangan menampilkan rantai approval sebagai tabel atau daftar label/nilai biasa kalau urutannya penting.

## 4. Daftar
- **Status bukan tab.** Exodus memakai select status + chip status default per peran ("Status: Menunggu SM") dan Reset filter, bukan tab status bercount. Tab hanya kalau user meminta sebagai usulan.
- Ringkasan angka di atas daftar hanya kalau menu sejenis memilikinya (`layouts.md`) atau angkanya dipakai untuk memprioritaskan kerja.
- Sub-halaman satu modul (mis. PSSP: Pengajuan, Kebutuhan, Request bayar, Pembayaran, Saldo): di app tempatnya di sub-menu navbar, yang belum ada di kit. **Jangan menaruh navigasi prototipe di dalam halaman** (deretan tombol, `tabs`, atau `segmented` di bawah judul): isi layar app harus hanya desain halaman yang diinginkan, supaya tim dev tidak mengira itu komponen yang perlu dibangun. Pasang navigasinya di bilah pratinjau lewat `bundle(..., menu=[('Pengajuan', 'index.html', ['index', 'buat', 'detail-']), ('Kebutuhan', 'kebutuhan.html'), ...])`, dan sebut di balasan bahwa di app tempatnya di sub-menu navbar (TODO komponen).

## 5. Form
| Kondisi | Layout |
|---|---|
| Field sedikit, tidak saling bergantung | Satu kolom kartu fieldset (pola DPL/DPF Buat pengajuan), atau grid 6/6 kalau dua kelompok setara. |
| ≥ 3 kelompok yang berurutan dan saling bergantung (pilihan langkah 1 mengubah isi langkah 2), atau isian panjang dengan validasi per langkah | Wizard `dt-wizard`: stepper horizontal + Kembali/Lanjut, ringkasan sebelum Ajukan. |
| Item berulang (produk, kebutuhan) | Tabel input di kartu sendiri + "Tambah ..." (di HP jadi tumpukan kartu), atau `accordion` kalau tiap item punya banyak field. |
| Pengaturan banyak kelompok | Tabs vertikal `dt-settings`. |
Pilihan tipe 2–3 opsi pakai `segmented`; ≥ 4 opsi pakai select.

## 6. Cek sebelum menyerahkan
- [ ] Tidak ada blok yang ditambah ke menu Exodus yang sudah ada tanpa disebut sebagai usulan.
- [ ] Angka keputusan terlihat di layar pertama (1440 dan 390 px) tanpa membuka tab lain.
- [ ] Tabel item tidak terpisah jauh dari angka yang dihasilkannya.
- [ ] Tab ≤ 4 di HP, tidak ada tab kosong.
- [ ] Rantai approval ≥ 3 level memakai `timeline`.
- [ ] Balasan menjelaskan keputusan layout dalam 1–3 kalimat (kenapa tab/tanpa tab, tab default).
