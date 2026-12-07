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
| `bundle(outdir, {"index.html": PAGE, ...}, preview=True, mobile_width=390, desktop_width=1440)` | Menulis semua halaman + CSS bersama (light mode terkunci), menjalankan cek, memvalidasi link, dan mencetak `files` untuk `publish_files`. Default `preview=True`: halaman app masuk `app/`, dan `index.html` di akar jadi pratinjau dengan toggle **Desktop / Mobile / Keduanya** (navigasi di satu layar ikut ke layar lain, URL `#mobile/detail-X.html` bisa dibagikan). `preview=False` = halaman langsung di akar. |
| `table(..., rows=[[("DPF...", "ket", "detail-DPF....html"), ...]])` | Kolom pertama jadi link ke detail baris itu. Setiap baris punya halaman detail sendiri (dibuat dengan fungsi dari data). |
| `tabs("Area (6)", "Sub area (13)", active=0, hrefs=None)` | Tabs navigasi; `hrefs` untuk pindah halaman. |
| `header(..., back="DPL/DPF", back_href="index.html")` | Link kembali. |
| `button("Buat pengajuan", "primary", href="buat.html")`, `link("Lihat", href="x.html")` | Pindah halaman. Tombol dengan `href` dirender sebagai `<a>` seperti Button component="a" di app. |
| `save(path, title, menu, main, overlays)` | Hanya untuk satu halaman lepas di luar artifact. |

## Struktur halaman
| Fungsi | Pakai untuk |
|---|---|
| `header(title, actions=[...], back=None, badge_html=None, meta=None, bottom=[...], bottom_below="md", bottom_bar=True)` | Page header. `bottom` = aksi utama: desktop di kanan header, di bawah `bottom_below` (`md` < 992 px untuk daftar/form, `sm` < 768 px untuk detail) pindah ke bar bawah. `bottom_bar=False` saat `bulk_bar` tampil. Tepat satu `actions` otomatis pindah ke samping judul (36 px) di bawah 992 px. `back` = link kembali (detail/form), `badge_html=badge(...)` di samping judul, `meta` = teks abu di bawah judul (juga untuk deskripsi halaman). |
| `stack(*html, gap='md')`, `group(*html, gap='sm', justify='flex-start'/'space-between', align='center')` | Susun vertikal/horizontal. gap: xs sm md lg xl. |
| `grid((5, kiri), (7, kanan))` | Grid 12 kolom (tumpuk di layar sempit). Detail 5/7, form 6/6. |
| `card(*html, title=None)` | Kartu konten berjudul 16/700. |
| `summary([(label, nilai, ket), ...])` | Ringkasan angka satu Paper, sel dipisah garis (2 sampai 4 sel). Pakai juga untuk KPI. |
| `alert(judul, pesan, 'info'/'warning'/'critical'/'success')` | Alert light. |

## Data
| Fungsi | Catatan |
|---|---|
| `toolbar(search, filter=True, status=None, period=None, actions=[...], view=True)` | Desktop: cari + Filter kiri; periode, select status, aksi, pilihan tampilan kanan. HP (< 768 px): periode di atas, lalu cari + ikon Filter + ikon aksi; status jadi chip. |
| `bulk_bar("0 dari 5 terpilih", [tolak, setujui], total=5)` | BulkActionBar. HP: info menutupi header app, aksi menempel di bawah. |
| `selectable(toolbar(...), bulk_bar(..., total=n))` | Pakai ini untuk daftar dengan `table(select=True)`: centang baris (tabel atau kartu HP) langsung mengganti toolbar dengan bulk bar, menyembunyikan bar Buat ..., dan menghitung ulang "n dari N terpilih"; ✕ dan Pilih semua berfungsi. |
| `ai_default(icon, label, open=None)` | ActionIcon default 40/48 px (tombol ikon toolbar). |
| `table(columns, rows, select=False, row_action=None, footer=(n, total, 'satuan'), cards=True)` | Tabel data. `columns`: `"Label"` atau `("Label", "right", True)` (align, bisa diurutkan). Kolom pertama otomatis link + keterangan. Sel: `"teks"`, `("utama", "ket")`, html (mis. `badge(...)` atau `(badge(...), "ket")`), `None` = "—". Baris boleh `{"cells": [...], "checked": True}`. `row_action=lambda i: action_icon("history", "Riwayat ...")`. Di layar < 768 px otomatis tampil sebagai kartu ala DataCard (`cards=False` untuk mematikan). |
| `simple_table(columns, rows)` | Tabel kecil di dalam `card` (performa per periode, daftar item). Sel sama seperti di atas. |
| `data_list(items, columns=1)` | Pasangan label/nilai. Item `(label, nilai)` atau `(label, nilai, True)` untuk lebar penuh saat `columns=2`. |
| `badge(label, color)` | success, warning, critical, info, neutral. |
| `text(s, size, dimmed, weight)`, `sub(s)`, `two(utama, ket)`, `link(s)`, `empty()` | Teks. Kombinasi yang tidak ada di app akan error dan menampilkan pilihan yang ada. |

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

## Overlay (masuk ke argumen `overlays` di `save`)
| Fungsi | Catatan |
|---|---|
| `modal(id, title, body, buttons)` | body: teks atau html. Tombol pakai `close=True`. |
| `drawer_filter([field(..., required=False), ...])` | Drawer filter kanan, satu kolom. Dibuka tombol Filter di `toolbar`. |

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
