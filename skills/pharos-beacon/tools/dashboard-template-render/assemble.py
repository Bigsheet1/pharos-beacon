"""Rakit template dt-*.html untuk Pharos Beacon dari hasil render web-dashboard-template.

Usage: python assemble.py <cap_dir> <skill_dir> <delta.css> <theme-delta.css>
"""
import json
import re
import sys
from pathlib import Path

CAP, SKILL, DELTA, THEME_DELTA = (Path(a) for a in sys.argv[1:5])
sys.path.insert(0, str(SKILL / 'scripts'))
import exo  # noqa: E402

# name: (file stem, judul tab, menu aktif Exodus, deskripsi pendek, dua versi desktop/HP?)
T = {
    'list': ('dt-list', 'Produk', 'Produk', 'Daftar sederhana: DataToolbar (cari, satu filter, tabel/kartu), tabel + TableFooter, kartu di HP', True),
    'claims-data-table': ('dt-data-table', 'Klaim', 'Klaim Sales', 'Tabel data lengkap: pilih baris, BulkActionBar, SortableTh, Ekspor, kartu di HP', True),
    'freeze-column': ('dt-freeze-column', 'Outlet', 'Outlet', 'Tabel lebar dengan kolom beku: checkbox + identitas di kiri, aksi di kanan, TableScroll (scrollbar selalu tampil, bayangan tepi beku); kartu di HP', True),
    'table-components': ('dt-table-components', 'Komponen tabel', 'Produk', 'Katalog komponen tabel: ExpandableTable, kolom beku, slot DataCard', True),
    'cards': ('dt-cards', 'Cards', 'Dashboard', 'Kartu: DataCardGrid dan variasi kartu', False),
    'kanban': ('dt-kanban', 'Kanban tim', 'Dashboard', 'Papan kanban per status dengan kartu tugas', False),
    'calendar': ('dt-calendar', 'Kalender', 'Kunjungan', 'Kalender bulan + daftar agenda hari terpilih', False),
    'activity': ('dt-activity', 'Aktivitas', 'Kunjungan', 'Riwayat aktivitas (Timeline) dikelompokkan per hari', False),
    'claim-detail': ('dt-claim-detail', 'Klaim CLM-1042', 'Klaim Sales', 'Detail dokumen 8/4: item + timeline, ringkasan + aksi', False),
    'request-detail': ('dt-request-detail', 'REQ-2611-0001', 'Entertainment', 'Detail pengajuan 5/7: konteks kiri, pembanding lalu permintaan kanan', False),
    'customer-detail': ('dt-customer-detail', 'Apotek Makmur Jaya', 'Customer', 'Detail master data: strip identitas + Tabs (kunjungan, pesanan, dokumen)', False),
    'document-viewer': ('dt-document-viewer', 'Bukti pembelian.pdf', 'Klaim Sales', 'Penampil dokumen dengan panel info', False),
    'approval-workflow': ('dt-approval-workflow', 'Persetujuan klaim', 'Klaim Sales', 'Rantai approval (Timeline) + aksi Setujui/Tolak', False),
    'add-page': ('dt-add', 'Tambah produk', 'Produk', 'Form tambah', False),
    'edit-page': ('dt-edit', 'Ubah produk', 'Produk', 'Form ubah (terisi)', False),
    'view-page': ('dt-view', 'Paracetamol 500 mg', 'Produk', 'Halaman lihat (read-only) dengan aksi Ubah', False),
    'wizard': ('dt-wizard', 'Tambah vendor', 'Customer', 'Form bertahap (Stepper) dengan Kembali/Lanjut', False),
    'dashboard': ('dt-dashboard', 'Dashboard', 'Dashboard', 'Dashboard: checklist onboarding, SummaryCard, AreaChart, daftar', True),
    'reports': ('dt-reports', 'Laporan', 'Sales', 'Laporan: DateRangePicker, KPI, chart, tabel', True),
    'settings': ('dt-settings', 'Pengaturan', 'Karyawan', 'Pengaturan dengan Tabs vertikal (umum, notifikasi, keamanan, tampilan, integrasi)', False),
    'profile': ('dt-profile', 'Dewi Lestari', 'Karyawan', 'Profil orang: kartu detail + kontak + Timeline', False),
    'team': ('dt-team', 'Tim', 'Karyawan', 'Daftar anggota tim + undang', False),
    'roles-permissions': ('dt-roles-permissions', 'Peran & izin', 'Karyawan', 'Matriks peran x izin (Checkbox) dengan kolom beku', False),
    'help-center': ('dt-help-center', 'Pusat bantuan', 'Dashboard', 'Pusat bantuan: cari, kategori, FAQ Accordion', False),
    'autosave-form': ('dt-autosave-form', 'Laporan kunjungan', 'Kunjungan', 'Form autosave: AutosaveStatus di kiri baris aksi, Ajukan di kanan (Rules 64)', True),
}

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
TAG = re.compile(r'<(/?)([a-zA-Z][\w:-]*)([^>]*?)(/?)>|<!--.*?-->', re.S)


def children(html):
    """Elemen anak tingkat atas dari potongan html."""
    out, depth, start, pos = [], 0, None, 0
    while True:
        m = TAG.search(html, pos)
        if not m:
            break
        pos = m.end()
        if m.group(0).startswith('<!--'):
            continue
        close, name, selfc = m.group(1), m.group(2).lower(), m.group(4)
        if name in ('style', 'script') and not close:
            end = html.find(f'</{name}>', m.end()) + len(name) + 3
            pos = end
            if depth == 0:
                out.append(html[m.start():end])
            continue
        if close:
            depth -= 1
            if depth == 0:
                out.append(html[start:m.end()])
        elif name in VOID or selfc:
            if depth == 0:
                out.append(html[m.start():m.end()])
        else:
            if depth == 0:
                start = m.start()
            depth += 1
    return out


def main_inner(h):
    return h[h.find('>') + 1:h.rfind('</main>')]


def norm(h):
    h = re.sub(r'\s(id|for|name|aria-[a-z]+|data-state|data-[a-z]+-hidden|tabindex)="[^"]*"', '', h)
    return re.sub(r'--sa-corner-[a-z]+: \d+px;?', '', h)


def fluid_charts(h):
    """Recharts menulis lebar px; buat ikut lebar kolom (viewBox tetap, skala proporsional)."""
    h = re.sub(r'(<div[^>]*class="recharts-wrapper"[^>]*style="[^"]*?)width: \d+(?:\.\d+)?px;', r'\1width: 100%;', h)
    h = re.sub(r'(<div)( width="\d+(?:\.\d+)?" height="\d+(?:\.\d+)?")( class="recharts-wrapper")', r'\1\3', h)
    h = re.sub(r'(<svg[^>]*class="recharts-surface") width="\d+(?:\.\d+)?" height="\d+(?:\.\d+)?"', r'\1', h)
    h = h.replace('<div style="width: 0px; height: 0px; overflow: visible;"><div class="recharts-wrapper"',
                  '<div style="width: 100%; height: 100%; overflow: visible;"><div class="recharts-wrapper"')
    h = re.sub(r'(class="recharts-legend-wrapper" style="[^"]*?)width: \d+(?:\.\d+)?px;', r'\1width: 100%;', h)
    return h


def suffix_ids(h, sfx):
    h = re.sub(r'\s(id|for|name|aria-controls|aria-labelledby|aria-describedby|aria-owns)="([^"]+)"',
               lambda m: f' {m.group(1)}="' + ' '.join(x + sfx for x in m.group(2).split()) + '"', h)
    # class unik Grid/SimpleGrid inline (__m__-_r_xx_) ikut dibedakan
    return re.sub(r'__m__-(_r_\w+?_)', lambda m: f'__m__-{m.group(1)}{sfx}', h)


SKIP = {'Stack', 'Group', 'Text', 'Paper', 'Box', 'Badge', 'Button', 'ActionIcon', 'UnstyledButton', 'Title', 'ThemeIcon',
        'Divider', 'ScrollArea', 'Flex', 'Input', 'InputBase', 'Tooltip', 'Anchor', 'Avatar', 'Center', 'Loader', 'Checkbox',
        'CheckboxIndicator', 'Popover', 'Breadcrumbs', 'Space', 'VisuallyHidden', 'Combobox', 'InputWrapper', 'Pill', 'PillsInput',
        'CloseButton', 'Indicator', 'Image', 'Kbd', 'Code', 'Highlight', 'Mark', 'SimpleGrid', 'Grid', 'Container', 'Card'}


def label(block):
    if block.startswith('<style'):
        return None
    head = re.match(r'<\w+[^>]*>', block).group(0)
    if 'aria-label="Aksi halaman"' in block[:400]:
        return 'PageToolbar (aksi halaman: desktop baris tombol default, HP satu tombol "Semua aksi (n)")'
    if 'pharos-Jbvjba-root' in head:
        t = re.search(r'<h\d[^>]*>([^<]+)', block)
        return 'page header' + (f' ({t.group(1).strip()})' if t else '')
    mods = []
    for n in re.findall(r'([A-Z][A-Za-z]+)-module__wd', block):
        if n not in mods and n != 'views':
            mods.append(n)
    comps = []
    for n in re.findall(r'mantine-([A-Z][A-Za-z]+)-root', block):
        if n not in comps and n not in SKIP:
            comps.append(n)
    if 'recharts-surface' in block and 'Chart' not in ' '.join(comps):
        comps.append('Chart')
    if 'mantine-Table-table' in block and 'Table' not in comps:
        comps.append('Table')
    if not comps and not mods:
        comps.append('Card' if 'mantine-Card-root' in head else 'Paper' if 'mantine-Paper-root' in head else '')
    t = re.search(r'<h\d[^>]*>([^<]+)', block) or re.search(r'font-weight: (?:600|700)[^>]*>([^<]{3,})<', block)
    parts = mods[:4] + [c for c in comps if c not in mods][:4]
    base = 'Grid' if 'mantine-Grid-root' in head else 'SimpleGrid' if 'mantine-SimpleGrid-root' in head else ''
    s = ' + '.join(x for x in ([base] if base else []) + parts if x) or 'blok'
    return s + (f' "{t.group(1).strip()[:40]}"' if t else '')


def clean(h):
    h = re.sub(r'\shref="/[^"]*"', ' href="#"', h)
    h = h.replace(' data-initialized="true"', '')
    return fluid_charts(h)


WRAP = re.compile(r'^<div class="(?:pharos-[\w-]+ )?m_6d731127 mantine-Stack-root"[^>]*>')


def dual_block(lab, d, m):
    return (f'<!-- BLOK: {lab} (desktop + tablet, >= 768 px) -->\n<div class="mantine-visible-from-sm">{d}</div>\n'
            f'<!-- BLOK: {lab} (HP, < 768 px) -->\n<div class="mantine-hidden-from-sm">{suffix_ids(m, "-m")}</div>')


def blocks(desk, mob=None, depth=0):
    db = children(desk)
    mb = children(mob) if mob is not None else None
    if mb is not None and len(mb) != len(db):
        return dual_block(label('<div>' + desk + '</div>') or 'isi halaman', desk, mob)
    out = []
    for i, b in enumerate(db):
        m = mb[i] if mb is not None else None
        head = re.match(r'<\w+[^>]*>', b)
        if depth == 0 and head and WRAP.match(b) and 'pharos-Jbvjba-root' not in head.group(0):
            inner_d = b[head.end():b.rfind('</div>')]
            inner_m = None
            if m is not None:
                hm = re.match(r'<\w+[^>]*>', m)
                inner_m = m[hm.end():m.rfind('</div>')]
            out.append(head.group(0) + '\n' + blocks(inner_d, inner_m, depth + 1) + '\n</div>')
            continue
        lab = label(b)
        if m is not None and norm(b) != norm(m):
            out.append(dual_block(lab, b, m))
        elif lab:
            out.append(f'<!-- BLOK: {lab} -->\n{b}')
        else:
            out.append(b)
    return '\n'.join(out)


def build(name, meta):
    stem, title, active, desc, dual = meta
    d = json.loads((CAP / f'{name}-1440.json').read_text())
    desk = clean(main_inner(d['main']))
    for pid, inner in d.get('panels', {}).items():  # isi tab yang tidak aktif (Mantine tidak merendernya)
        desk = re.sub(r'(<div[^>]*id="%s"[^>]*>)</div>' % re.escape(pid), lambda m: m.group(1) + clean(inner) + '</div>', desk, count=1)
    mob = None
    if dual:
        mob = clean(main_inner(json.loads((CAP / f'{name}-390.json').read_text())['main']))
    body = blocks(desk, mob)
    html = exo.page(title, active, '\n' + body + '\n')
    html = html.replace('<!-- ISI HALAMAN -->', f'<!-- TEMPLATE: {stem} · {desc} · sumber: web-dashboard-template /templates/{name} -->\n<!-- ISI HALAMAN -->', 1)
    (SKILL / 'assets' / 'templates' / f'{stem}.html').write_text(html, encoding='utf-8')
    return stem, len(html), [l for l in re.findall(r'<!-- BLOK: (.*?) -->', html)]


# CSS: tambahkan hanya aturan yang belum ada di snapshot Exodus
cssp = SKILL / 'assets' / 'exodus-mantine.css'
css = cssp.read_text(encoding='utf-8')
MARK = '\n\n/* ====== 2. web-dashboard-template'
if MARK in css:
    css = css[:css.find(MARK)]
css += (MARK + ' (Pharos, @utilities/mantine-themes 2.9.0, Mantine 9.8.0; render 15 Des 2026). '
        'Hanya aturan dan class yang belum ada di bagian 1. ====== */\n'
        + THEME_DELTA.read_text() + '\n' + DELTA.read_text() + '\n')
cssp.write_text(css, encoding='utf-8')

for n, m in T.items():
    stem, size, blks = build(n, m)
    print(f'{stem}: {size // 1024} KB, {len(blks)} blok')
