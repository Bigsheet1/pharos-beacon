"""Tambahkan komponen web-dashboard-template ke references/components.html Pharos Beacon.

Usage: python extract_components.py <cap_dir> <skill_dir>
"""
import json
import re
import sys
from pathlib import Path

CAP, SKILL = Path(sys.argv[1]), Path(sys.argv[2])
src = (Path(__file__).parent / 'assemble.py').read_text()
ns = {"re": re}
exec(src[src.find('VOID = '):src.find('def main_inner')], ns)  # children(), TAG, VOID
children = ns['children']
exec(src[src.find('def suffix_ids'):src.find('SKIP = ')], ns)
suffix_ids = ns['suffix_ids']


def load(c, w, k='closed'):
    return json.loads((CAP / f'sc-{c}-{w}.json').read_text())[k]


def elem_at(html, i):
    return children(html[i:])[0]


def sc_block(main, name):
    i = main.find(f'data-sc="{name}"')
    i = main.rfind('<div', 0, i)
    el = elem_at(main, i)
    inner = el[el.find('>') + 1:el.rfind('</div>')]
    return inner


def portal_root(portal, cls):
    m = re.search(r'<div class="[^"]*\bmantine-%s\b[^"]*"' % cls, portal)
    return elem_at(portal, m.start())


def as_modal(root, id_, sheet=True):
    root = re.sub(r'\sid="mantine-[\w-]+"', f' id="{id_}-dialog"', root, count=1)
    cls = ' class="proto-modal"' if sheet else ''
    return f'<div data-proto-modal="{id_}" hidden=""{cls}><div>{root}</div></div>'


def clean(h):
    h = re.sub(r'\shref="/[^"]*"', ' href="#"', h)
    return h.replace(' data-initialized="true"', '')


E = []


def dedupe_ids(h):
    seen = {}
    def f(m):
        n = seen.get(m.group(1), 0); seen[m.group(1)] = n + 1
        return m.group(0) if n == 0 else f' id="{m.group(1)}-{n + 1}"'
    return re.sub(r'\sid="([^"]+)"', f, h)


add = lambda name, html: E.append(f'<!-- ===== {name} · sumber: web-dashboard-template ===== -->\n{dedupe_ids(suffix_ids(clean(html), "-k" + str(len(E) + 1)))}\n')

m = load('dropzone', 1440)['main']
for k, label in [('file-dropzone kosong', 'FileDropzone (kosong, dibungkus Input.Wrapper berlabel)'),
                 ('file-dropzone compact', 'FileDropzone (compact, untuk form padat)'),
                 ('file-dropzone satu file terpilih', 'FileDropzone (satu file terpilih: item file + Hapus)'),
                 ('file-dropzone error', 'FileDropzone (error format, pesan di Input.Wrapper)'),
                 ('file-dropzone multiple + status upload', 'FileDropzone (multiple, status terunggah / mengunggah 50% / gagal + Coba lagi)')]:
    add(label, sc_block(m, k))

d = load('date-range-picker', 1440)
add('DateRangePicker (tombol periode, buka dialog ber-id "periode")',
    sc_block(d['main'], 'date-range-picker').replace('<button ', '<button data-proto-open="periode" ', 1))
add('DateRangePicker dialog desktop (preset kiri + 2 bulan + Batal/Terapkan; overlay, dibuka data-proto-open="periode")',
    as_modal(portal_root(load('date-range-picker', 1440, 'open')['portals'][0], 'Modal-root'), 'periode', sheet=False))
add('DateRangePicker sheet HP (chip preset + 1 bulan; pakai di halaman HP saja)',
    as_modal(portal_root(load('date-range-picker', 390, 'open')['portals'][0], 'Modal-root'), 'periode-hp', sheet=False))

add('ConfirmDialog (konfirmasi destruktif: Batal default + aksi critical; overlay, di HP jadi bottom sheet)',
    as_modal(portal_root(load('confirm-dialog', 1440)['portals'][0], 'Modal-root'), 'confirm-hapus'))
add('SheetModal (dialog form pendek: tengah di desktop, bottom sheet di HP; overlay)',
    as_modal(portal_root(load('sheet-modal', 1440)['portals'][0], 'Modal-root'), 'sheet-undang'))

add('BulkActionBar desktop (pengganti DataToolbar saat ada baris terpilih: ✕, "2 dari 12 terpilih", Pilih semua, aksi kanan)',
    sc_block(load('bulk-action-bar', 1440)['main'], 'bulk-action-bar'))
b = load('bulk-action-bar', 390)
add('BulkActionBar HP (info menutupi header app + bar aksi di tepi bawah; Ekspor masuk menu ⋯; sudah dibungkus mantine-hidden-from-sm)',
    '<div class="mantine-hidden-from-sm">' + sc_block(b['main'], 'bulk-action-bar') + '\n' + re.sub(r'^<div data-portal="true"[^>]*>|</div>$', '', b['portals'][0]) + '</div>')

g = load('global-search', 1440)
add('GlobalSearchTrigger (field cari global di Topbar; buka palet ber-id "cari-global")',
    sc_block(g['main'], 'global-search trigger').replace('<button ', '<button data-proto-open="cari-global" ', 1))
add('GlobalSearch kosong (Spotlight: Terakhir dilihat + Terakhir dicari)',
    as_modal(portal_root(load('global-search', 1440, 'open')['portals'][0], 'Spotlight-root'), 'cari-global', sheet=False))
add('GlobalSearch dengan hasil (dikelompokkan per entitas + Lihat semua, petunjuk keyboard)',
    as_modal(portal_root(load('global-search', 1440, 'query')['portals'][0], 'Spotlight-root'), 'cari-global-hasil', sheet=False))

# ---- v1.4: komponen baru web-dashboard-template (PageToolbar, AutosaveStatus, OfflineBanner, ReadOnlyNotice) dan kondisi data
def var(n, w=1440):
    return json.loads((CAP / f'var-{n}-{w}.json').read_text())


def tpl(n, w=1440):
    return json.loads((CAP / f'{n}-{w}.json').read_text())


def around(html, needle, cond, start=0):
    """Elemen terkecil yang memuat `needle` dan memenuhi cond(tag pembuka)."""
    i = html.find(needle, start)
    assert i >= 0, needle
    k = i
    while True:
        k = html.rfind('<', 0, k)
        if html.startswith('</', k) or html.startswith('<!--', k):
            continue
        el = elem_at(html, k)
        if k + len(el) > i and cond(re.match(r'<[^>]*>', el).group(0)):
            return el


cls = lambda c: (lambda head: c in head)
m = tpl('claims-data-table')['main']
add('PageToolbar (aksi halaman di bawah PageHeader: desktop baris tombol default + ikon 16, HP satu tombol "Semua aksi (n)" yang membuka sheet ber-id "semua-aksi")',
    (lambda w: w[:w.find('mantine-hidden-from-sm')] + w[w.find('mantine-hidden-from-sm'):].replace('<button ', '<button data-proto-open="semua-aksi" ', 1))(
        around(m, 'aria-label="Aksi halaman"', lambda h: h.startswith('<div class=""') or 'mantine-Stack' in h)))
pt = load('page-toolbar', 390, 'open')['portals'][-1]
add('PageToolbar sheet HP ("Semua aksi": tombol lebar penuh berlabel, aksi destruktif di bawah garis; overlay)',
    as_modal(portal_root(pt, 'Modal-root'), 'semua-aksi'))
a = load('autosave-status', 1440)['main']
for k, lab in [('autosave saving', 'AutosaveStatus menyimpan ("Menyimpan..." + Loader 16)'),
               ('autosave saved', 'AutosaveStatus tersimpan ("Tersimpan di perangkat 14.30"; di HP "Tersimpan 14.30")'),
               ('autosave error', 'AutosaveStatus gagal ("Gagal menyimpan" + Coba lagi)')]:
    add(lab + '; letaknya di kiri baris aksi form, Ajukan di kanan, satu baris juga di HP', sc_block(a, k))
add('OfflineBanner (banner pertama di isi halaman saat offline: isian tetap tersimpan di perangkat, ajukan setelah online)',
    around(var('autosave-offline')['main'], 'online', cls('mantine-Alert-root')))
add('ReadOnlyNotice ("Tampilan ini hanya untuk melihat": sekali di bawah PageHeader, 16 px di atas isi; aksi yang tak bisa dipakai disembunyikan, bukan disabled)',
    around(var('data-table-lihat')['main'], 'hanya untuk melihat', cls('mantine-Alert-root')))
mm = var('data-table-memuat')['main']
add('Tabel memuat (TableSkeletonRows: header tetap, baris skeleton sesuai bentuk kolom, TableFooter loading; aria-busy)',
    around(mm, 'aria-busy="true"', cls('mantine-Card-root')))
add('Kartu memuat HP (DataCardSkeleton di DataCardGrid; sudah dibungkus mantine-hidden-from-sm)',
    '<div class="mantine-hidden-from-sm">' + around(var('data-table-memuat', 390)['main'], 'mantine-Skeleton-root', cls('DataCardGrid-module')) + '</div>')
for n, lab in [('data-table-kosong', 'Belum ada data (Rules 45 tipe 1: apa yang akan muncul + cara menambah yang pertama)'),
               ('data-table-tanpa-hasil', 'Tidak ada hasil filter (Rules 45 tipe 2: yang dicari/difilter + Reset filter)'),
               ('data-table-gagal', 'Gagal dimuat (Rules 28: EmptyState critical + Coba lagi; bagian lain halaman tetap jalan)')]:
    v = var(n)['main']
    add(f'Baris tabel {lab}: satu <tr data-empty> di tbody, header tetap, tanpa total dan TableFooter',
        around(v, 'data-empty="true"', lambda h: h.startswith('<tr')))
    v2 = var(n, 390)['main']
    add(f'Kartu HP {lab}: EmptyState di Card sendiri (sudah dibungkus mantine-hidden-from-sm)',
        '<div class="mantine-hidden-from-sm">' + around(v2, 'mantine-ThemeIcon-root', cls('mantine-Card-root')) + '</div>')
cm = var('customer-memuat')['main']
add('Detail memuat (DataListSkeleton dalam kartu: label tetap, nilai jadi bar)',
    around(cm, 'mantine-Skeleton-root', cls('mantine-Card-root')))
for n, lab in [('customer-tidak-ditemukan', 'ErrorState 404 "tidak ditemukan" (tanpa tab dan aksi; header menyisakan jalan kembali)'),
               ('customer-tanpa-akses', 'ErrorState 403 "tanpa akses" (Minta akses; peran pengguna di keterangan)'),
               ('customer-gagal', 'ErrorState 500 "gagal dimuat" untuk satu record (Coba lagi)')]:
    add(lab, around(var(n)['main'], 'mantine-EmptyState-root', cls('mantine-EmptyState-root')))

p = SKILL / 'references' / 'components.html'
s = p.read_text(encoding='utf-8')
MARK = '\n<!-- ##### web-dashboard-template'
if MARK in s:
    s = s[:s.find(MARK)]
s += (MARK + ': komponen yang tidak tampil terbuka di template dt-*. Render 15 Des 2026, tema Pharos 2.9.0. '
      'Dialog dibungkus data-proto-modal (taruh sebelum </body>, buka dengan data-proto-open). ##### -->\n\n' + '\n'.join(E))
p.write_text(s, encoding='utf-8')
print(len(E), 'komponen;', sum(len(e) for e in E) // 1024, 'KB')
