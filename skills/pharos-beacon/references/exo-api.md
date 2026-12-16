# exo.py: API rakit mockup

Semua fungsi mengembalikan string HTML dari markup asli app. Gabungkan dengan `+` atau sebagai argumen. Daftar lengkap + docstring: `python <skill>/scripts/exo.py`. Daftar ikon: `python <skill>/scripts/exo.py --icons`.

```python
import sys; sys.path.insert(0, "<skill-dir>/scripts"); from exo import *
PAGE = ("Judul tab", "Label menu aktif", main, overlays)          # di tiap spec halaman
bundle("./out", {"index.html": DAFTAR, "detail.html": DETAIL})   # satu artifact multi-halaman
```

## Prototype multi-halaman (satu artifact)
| Fungsi | Catatan |
|---|---|
| `bundle(outdir, {"index.html": PAGE, ...}, preview=True, mobile_width=390, desktop_width=1440, menu=None, search=None)` | Menulis semua halaman + CSS bersama (light mode terkunci), menjalankan cek, memvalidasi link, dan mencetak `files` untuk `publish_files`. Default `preview=True`: halaman app masuk `app/`, dan `index.html` di akar jadi pratinjau dengan toggle **Desktop / Mobile / Keduanya** (navigasi di satu layar ikut ke layar lain, URL `#mobile/detail-X.html` bisa dibagikan). `preview=False` = halaman langsung di akar. | `menu=[(label, href, [awalan file]), ...]`: navigasi antar-menu/sub-halaman modul (mis. sub-menu PSSP) di bilah pratinjau, di luar kanvas app; tombol aktif ditandai dari awalan nama file (default nama file tanpa `.html`). Navigasi prototipe tidak boleh ditaruh di dalam halaman. `search` = isi meta `claude:search` pratinjau (default dari judul). `flow=[(grup, label, file), ...]`: isi dropdown pratinjau = daftar flow case berkelompok (daftar, form, detail per case); halaman lain (sub-tab, varian kondisi) disembunyikan dari dropdown.
| `table(..., rows=[[("DPF...", "ket", "detail-menunggu-sm.html"), ...]])` | Kolom pertama jadi link ke detail **case** baris itu (satu halaman detail per case alur, bukan per baris). |
| `tabs("Area (6)", "Sub area (13)", active=0, hrefs=None)` | Tabs navigasi; `hrefs` untuk pindah halaman. |
| `header(..., back="DPL/DPF", back_href="index.html")` | Link kembali. |
| `button("Buat pengajuan", "primary", href="buat.html")`, `link("Lihat", href="x.html")` | Pindah halaman. Tombol dengan `href` dirender sebagai `<a>` seperti Button component="a" di app. |
| `save(path, title, menu, main, overlays)` | Hanya untuk satu halaman lepas di luar artifact. |

## Struktur halaman
| Fungsi | Pakai untuk |
|---|---|
| `header(title, actions=[...], back=None, badge_html=None, meta=None, bottom=[...], bottom_below="md", bottom_bar=True)` | Page header. `bottom` = aksi utama: desktop di kanan header, di bawah `bottom_below` (`md` < 992 px untuk daftar/form, `sm` < 768 px untuk detail) pindah ke bar bawah. `bottom_bar=False` saat `bulk_bar` tampil. Tepat satu `actions` otomatis pindah ke baris sendiri di bawah judul + meta, rata kiri (tombol 36 px), di bawah 992 px, seperti `PageHeader` mantine-themes. `back` = link kembali (detail/form), `badge_html=badge(...)` di samping judul, `meta` = teks abu di bawah judul (juga untuk deskripsi halaman). |
| `stack(*html, gap='md')`, `group(*html, gap='sm', justify='flex-start'/'space-between', align='center')` | Susun vertikal/horizontal. gap: xs sm md lg xl. |
| `grid((5, kiri), (7, kanan))` | Grid 12 kolom (tumpuk di layar sempit). Detail 5/7, form 6/6. |
| `card(*html, title=None)` | Kartu konten berjudul 16/700. |
| `summary([(label, nilai, ket), ...], footer=[(label, open_id)])` | Ringkasan angka satu Paper, sel dipisah garis (2 sampai 4 sel). Pakai juga untuk KPI. `footer` (maks 2): aksi yang membuka rincian angka kartu ini ("Rincian per status", "Pergerakan status") tampil sebagai baris link + chevron di kaki kartu (pola `.more` SummaryCard web-dashboard-template), bukan tombol di bawah kartu. `(label, None, href)` untuk pindah halaman. |
| `alert(judul, pesan, 'info'/'warning'/'critical'/'success')` | Alert light. |

## Data
| Fungsi | Catatan |
|---|---|
| `toolbar(search, filter=True, status=None, period=None, actions=[...], view=True)` | Desktop: cari + Filter kiri; periode, select status, aksi, pilihan tampilan kanan. HP (< 768 px): periode di atas, lalu cari + ikon Filter + ikon aksi; status jadi chip. |
| `bulk_bar("0 dari 5 terpilih", [tolak, setujui], total=5)` | BulkActionBar. HP: info menutupi header app, aksi menempel di bawah. |
| `selectable(toolbar(...), bulk_bar(..., total=n))` | Pakai ini untuk daftar dengan `table(select=True)`: centang baris (tabel atau kartu HP) langsung mengganti toolbar dengan bulk bar, menyembunyikan bar Buat ..., dan menghitung ulang "n dari N terpilih"; ✕ dan Pilih semua berfungsi. |
| `ai_default(icon, label, open=None)` | ActionIcon default 40/48 px (tombol ikon toolbar). |
| `table(columns, rows, select=False, row_action=None, footer=(n, total, 'satuan'), cards=True)` | Tabel data. `columns`: `"Label"` atau `("Label", "right", True)` (align, bisa diurutkan). Kolom pertama otomatis link + keterangan. Sel: `"teks"`, `("utama", "ket")`, html (mis. `badge(...)` atau `(badge(...), "ket")`), `None` = "—". Baris boleh `{"cells": [...], "checked": True}`. `row_action=lambda i: action_icon("history", "Riwayat ...")`. Di layar < 768 px otomatis tampil sebagai kartu ala DataCard (`cards=False` untuk mematikan); kartu yang sama dipakai di desktop saat Tampilan = kartu (v1.5.0). Desktop dibungkus **TableScroll** (v1.5.0): scrollbar selalu tampil + bayangan di tepi kolom beku (kolom pertama kiri, kolom aksi kanan) yang diukur saat runtime. `state='memuat' | 'kosong' | 'tanpa-hasil' | 'gagal'`: kondisi data dari web-dashboard-template (header tetap; memuat = baris skeleton sesuai bentuk kolom + TableFooter loading + kartu skeleton HP; kosong/gagal = satu baris `data-empty` + kartu HP, tanpa total dan footer). Teks ikut satuan footer ("Belum ada pengajuan"); `state_text=(judul, keterangan, None)` menimpa teks, `None` di posisi tombol menghapus "Tambah ..." untuk peran yang tidak boleh menambah. |
| `simple_table(columns, rows)` | Tabel kecil di dalam `card` (performa per periode, daftar item). Sel sama seperti di atas. |
| `data_list(items, columns=1)` | Pasangan label/nilai. Item `(label, nilai)` atau `(label, nilai, True)` untuk lebar penuh saat `columns=2`. |
| `badge(label, color)` | success, warning, critical, info, neutral. |
| `text(s, size, dimmed, weight)`, `sub(s)`, `two(utama, ket)`, `link(s)`, `empty()` | Teks. Kombinasi yang tidak ada di app akan error dan menampilkan pilihan yang ada. |

## Halaman: alat, peran, kondisi (web-dashboard-template, v1.4)
| Fungsi | Catatan |
|---|---|
| `with_states(nama, fn, states=('kosong','gagal'))` | **Default untuk setiap halaman yang diminta.** Mengembalikan `{nama: fn(None), '<nama>-kosong.html': fn('kosong'), ...}` untuk `pages.update(...)`. `fn(state)` mengembalikan `(title, menu, main, overlays)`. Kondisi lain (hanya bila diminta): `'memuat'`, `'tanpa-hasil'`, `'404'`, `'403'`, `'hanya-lihat'`, `'offline'`. Pratinjau otomatis menampilkan pilihan Kondisi untuk halaman yang punya varian. Isi per jenis halaman: tabel di `dashboard-template.md` bagian Kondisi data. |
| `SKELETON` | Hanya untuk kondisi memuat yang diminta user story/PRD. Penanda nilai yang sedang dimuat. Pakai sebagai nilai di `summary`, `data_list`, `simple_table`, atau sel `table`; `page()` menggantinya dengan Skeleton katalog (label tetap, nilai jadi bar 8rem). Contoh: `v = (lambda x: SKELETON) if state == 'memuat' else (lambda x: x)`. |
| `page_toolbar([(label, ikon), (label, ikon, 'disabled', alasan), (label, ikon, 'critical')])` | Mengembalikan `(html, overlay)`. Alat seluruh halaman (impor, cetak, unduh template impor) di bawah header: `main = header(...) + pt + stack(...)` (jangan di dalam stack; jarak 16/16 sudah dibawa). Tanpa primary, destruktif terakhir, Ekspor daftar tetap di `toolbar`. HP: "Semua aksi (n)" membuka sheet (`overlay` masuk `overlays`). Ikon: nama Tabler yang ada di `icons()` (mis. `file-import`, `download`, `printer`, `trash`). |
| `read_only_notice(message=None)` | Banner peran hanya-lihat, item pertama `stack` isi. Sembunyikan aksi yang tidak bisa dipakai (jangan disabled). |
| `offline_banner()` | Banner offline, item pertama isi halaman (form autosave). |
| `autosave_status('saving' | 'saved' | 'error')` + `form_actions(status_html, button(...), ...)` | Baris aksi form autosave: status kiri, tombol kanan; taruh sebagai anak terakhir `form_card` (24 px dari field terakhir). Status kosong (`''`) sebelum simpan pertama. Tanpa "Simpan draft". |
| `error_state('404' | '403' | '500', title=None, description=None, action=None)` | Halaman satu record yang tidak ditemukan / tanpa akses / gagal dimuat: `header(...) + error_state(...)`, tanpa tab dan aksi. `action` = label tombol ("Kembali ke DPL/DPF", "Minta akses", "Coba lagi"). |

## Aksi
| Fungsi | Catatan |
|---|---|
| `button(label, kind, icon=None, open=None, close=False, disabled=False)` | kind: `default` (netral), `primary` (satu per area, paling kanan), `danger` (light merah untuk Tolak/Batalkan), `light`, `subtle` (xs, aksi baris). `open="id"` membuka modal/drawer, `close=True` di dalam modal. |
| `action_icon(icon, label, open=None)` | Ikon aksi baris tabel. |

## Form
| Fungsi | Catatan |
|---|---|
| `field(kind, label, placeholder, value='', required=True, disabled=False, description=None)` | kind: select, text, autocomplete, number, date, textarea. |
| `fields_row(f1, f2)` | Dua field berdampingan. |
| `segmented(label, ["DPF", "DPL"], active=0)` | Pilihan tersegmen. |
| `dropzone(label, hint)` | Unggah file. |
| `form_card(title, *fields)` | Kartu form (fieldset). |
| `accordion([(kecil, judul, html_isi), ...])` | Item berulang (form) atau ringkasan yang bisa dibuka. |

## Proses
| Fungsi | Catatan |
|---|---|
| `timeline([(state, judul, badge, baris1, baris2), ...])` | Stepper vertikal (Mantine Timeline) untuk progres approval atau langkah berurutan. state `done` / `now` / `todo`; badge `None` atau `("Disetujui", "success")`; baris2 boleh `None`. Taruh di `card(..., title="Progres approval")`. Kapan dipakai: `layout-decisions.md` bagian 3. |

## Overlay (masuk ke argumen `overlays` di `save`)
| Fungsi | Catatan |
|---|---|
| `modal(id, title, body, buttons, size='auto')` | Di tengah layar desktop (`data-centered`, seperti ConfirmDialog/SheetModal), bottom sheet di HP. body: teks atau html. Tombol pakai `close=True`. `size` mengikuti isi (lihat tabel di bawah); isi manual xs/sm/md/lg/xl kalau perlu (maks xl). Di HP selalu bottom sheet lebar penuh. |
| `drawer_filter([field(..., required=False), ...])` | Drawer filter kanan, satu kolom. Dibuka tombol Filter di `toolbar`. |

**Ukuran modal** (Rules 27 mantine-themes `docs/rules/overlays.md`; `size='auto'` memilih dari perkiraan lebar isi):

| Isi modal | size | Lebar |
|---|---|---|
| Konfirmasi/alert (ConfirmDialog, ada tombol aksi) | `sm` | 380 px |
| Info teks dengan tombol Tutup saja | `md` | 440 px |
| Form singkat 1–5 field, pilihan, info, `data_list`, `timeline` (SheetModal) | `md` | 440 px |
| Form 2 kolom pendek (`fields_row`, `grid`), `data_list(columns=2)`, tabel kecil (`simple_table`) | `lg` | 620 px |
| Isi yang butuh ±620–780 px (preview dokumen/gambar, tabel ±5–6 kolom pendek) | `xl` | 780 px, **batas maksimal** |

- Di atas 780 px **jangan pakai modal**: theme memotong size apa pun ke xl. Tabel lebar/banyak kolom, form > ±8 field, atau isi yang perlu URL pindah ke halaman sendiri, Drawer samping, atau full-screen. `modal` mencetak PERINGATAN kalau isi melebihi xl.
- `auto` memperkirakan lebar isi (min-width tabel, misalnya `simple_table` 480 px, dan teks terpanjang per kolom) lalu memilih size terkecil yang muat.
- **Jarak di dalam modal** (Rules 12/44, sama dengan ConfirmDialog web-dashboard-template): padding header/body 16 (theme), antarelemen isi 16 (`md`, body otomatis dibungkus `stack`), isi → baris tombol 24 (`lg`), antartombol 12 (`sm`), aksi utama paling kanan.
- `verify.py` membuka setiap modal di 1440 dan 820 px dan menyarankan size kalau isinya terpotong, serta mengecek jarak isi → tombol 24.

## Contoh minimal (daftar)
```python
main = header("Klaim sales", meta="Pantau klaim invoice distributor.", actions=[button("Ekspor", icon="file-export")])
main += stack(
    summary([("Total klaim", "Rp12,4 jt", "18 invoice"), ("Disetujui", "12", None)]),
    toolbar("Cari nomor invoice", period="Bulan ini", status="Semua status"),
    table([("Invoice", "left", True), "Distributor", ("Nilai", "right", True), "Status"],
          [[("8311309782", "1 Des 2026"), ("PARIT PADANG GLOBAL PT", "8010274701"), "Rp1.470.000", badge("Disetujui", "success")]],
          footer=(1, 1, "invoice")))
bundle("./out-klaim", {"index.html": ("Klaim sales", "Klaim Sales", main,
     drawer_filter([field("select", "Distributor", "Semua distributor", required=False)]))})
```
Contoh lengkap: `assets/examples/dpl_module.py` (daftar dengan pilih baris + modal, detail grid 5/7 per pengajuan, form 6/6) dan `zona_module.py` (ringkasan + tabs + detail per area). Baca satu yang paling mirip.


## Kontrol interaktif (v1.5.0)
Semua halaman membawa `CONTROLS_JS`; tidak perlu memanggil apa pun selain mengisi data pilihan.
| Kontrol | Cara mengisi |
|---|---|
| Select | `field('select', 'Status', 'Semua status', options=['Semua status', 'Menunggu approval', 'Ditolak'])`; toolbar: `toolbar(status='Semua status (15)', status_options=[...])`. Selalu isi options; tanpa itu dropdown hanya berisi placeholder + nilai sekarang. |
| Periode | `toolbar(period='Nov – Des 2026')` → tombol membuka DateRangePicker (dialog preset + 2 bulan di desktop, sheet chip + 1 bulan di HP). Label boleh preset ("Bulan ini") atau rentang ("11 Nov – 10 Des 2026"). |
| DateInput | `field('date', 'Tanggal invoice', 'DD/MM/YYYY', value='5 Des 2026')` → kalender popover. Nilai/placeholder berisi "–" (mis. filter "9 Nov – 9 Des 2026") membuka DateRangePicker. |
| SegmentedControl | `segmented(...)`: indikator bergeser saat opsi diklik; pilihan Tampilan di toolbar mengganti tabel ↔ DataCardGrid. |
| Chip filter aktif | `toolbar(chips=[...])`: ✕ menghapus chip, Reset filter menghapus semua. |
| BulkActionBar | aksi bulk tunggal pakai `button(label, 'secondary')` (secondary biru muda: variant light Pharos, ukuran sama dengan tombol default); `primary` hanya untuk keputusan berpasangan (Approve di samping Reject). |
