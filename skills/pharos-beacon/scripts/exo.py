"""exo.py: rakit mockup Exodus dari markup asli tanpa membaca template.

Semua fungsi mengembalikan string HTML yang diambil dari template/katalog skill (render asli
Exodus v2.24.13), lalu hanya teks, jumlah pengulangan, id, value, placeholder, dan warna
semantik yang diubah. Pakai di file spec pendek:

    import sys; sys.path.insert(0, "<skill>/scripts"); from exo import *
    main = header("DPL/DPF", actions=[button("Buat pengajuan", "primary", icon="plus")])
    save("mockup-dpl.html", "DPL/DPF", "Discounts", main + stack(...))

Daftar ikon: python exo.py --icons. Contoh lengkap: references/exo-api.md.
"""
import itertools
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_T = {}


def _tpl(name):
    if name not in _T:
        _T[name] = (ROOT / 'assets' / 'templates' / f'{name}.html').read_text(encoding='utf-8')
    return _T[name]


_CAT = None


def _cat(prefix):
    global _CAT
    if _CAT is None:
        _CAT = (ROOT / 'references' / 'components.html').read_text(encoding='utf-8')
    i = _CAT.find('<!-- ===== ' + prefix)
    assert i >= 0, prefix
    i = _CAT.find('-->', i) + 3
    return _CAT[i:_CAT.find('<!-- =====', i)].strip()


# ------------------------------------------------------------------ util markup
def _elem_at(s, start):
    tag = re.match(r'<([a-zA-Z0-9]+)', s[start:]).group(1)
    depth = 0
    for m in re.compile(r'<(/?)%s\b[^>]*?(/?)>' % tag).finditer(s, start):
        if m.group(2) or tag in ('input', 'img'):
            if depth == 0:
                return s[start:m.end()]
            continue
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return s[start:m.end()]
    raise ValueError('unbalanced ' + tag)


def _enclosing(s, marker, tag, test=None):
    """Elemen <tag> terdalam yang membungkus marker (dan lolos test, kalau ada)."""
    k = s.find(marker)
    assert k >= 0, marker
    pos = k
    while True:
        pos = s.rfind('<' + tag, 0, pos)
        assert pos >= 0, (marker, tag)
        e = _elem_at(s, pos)
        if pos + len(e) > k and (test is None or test(e)):
            return pos, e
        pos -= 1


def _first(s, pattern, start=0):
    m = re.compile(pattern, re.S).search(s, start)
    assert m, pattern
    return m.start(), _elem_at(s, m.start())


def _rep(s, old, new, count=1):
    assert old in s, ('tidak ketemu', old[:100])
    return s.replace(old, new, count)


def _cut(s, start, old, new=''):
    return s[:start] + new + s[start + len(old):]


_uid = itertools.count(1)


def _uniq(e):
    n = next(_uid)
    e = re.sub(r'(\s(?:id|for|aria-labelledby|aria-describedby|aria-controls|name)=")([^"]+)"', lambda m: f'{m.group(1)}x{n}-{m.group(2)}"', e)
    e = re.sub(r'__m__-[\w-]+', lambda m: f'{m.group(0)}x{n}', e)
    return e


def _esc(t):
    return str(t).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;') if not str(t).startswith('<') else str(t)


def _set_text(e, new):
    """Ganti teks node terakhir sebelum tag penutup elemen."""
    return re.sub(r'>[^<>]*(</[a-z0-9]+>)$', lambda m: '>' + _esc(new) + m.group(1), e, count=1)


# ------------------------------------------------------------------ ikon
_ICONS = None


def icons():
    global _ICONS
    if _ICONS is None:
        _ICONS = {}
        srcs = [_tpl(n) for n in ('list', 'list-summary', 'list-grouped-header', 'list-simple', 'list-insight', 'detail', 'detail-tabs', 'form', 'dashboard')]
        srcs.append((ROOT / 'references' / 'components.html').read_text(encoding='utf-8'))
        for s in srcs:
            for m in re.finditer(r'<svg[^>]*class="tabler-icon tabler-icon-([\w-]+)[^"]*"[^>]*>.*?</svg>', s, re.S):
                _ICONS.setdefault(m.group(1), m.group(0))
        if 'dots' not in _ICONS and 'x' in _ICONS:  # Tabler IconDots, bentuk svg sama dengan ikon lain
            x = _ICONS['x']
            _ICONS['dots'] = (x[:x.find('>') + 1].replace('tabler-icon-x', 'tabler-icon-dots')
                              + '<path d="M4 12a1 1 0 1 0 2 0a1 1 0 1 0 -2 0"></path><path d="M11 12a1 1 0 1 0 2 0a1 1 0 1 0 -2 0"></path>'
                              '<path d="M18 12a1 1 0 1 0 2 0a1 1 0 1 0 -2 0"></path></svg>')
    return _ICONS


def icon(name):
    i = icons()
    assert name in i, f'ikon "{name}" tidak ada. Pilihan: {", ".join(sorted(i))}'
    return i[name]


# ------------------------------------------------------------------ teks
_TEXTS = None


def _texts():
    global _TEXTS
    if _TEXTS is None:
        _TEXTS = {}
        for n in ('detail', 'list-summary', 'dashboard', 'form', 'list', 'detail-tabs'):
            for m in re.finditer(r'<(p|span) class="mantine-focus-auto m_b6d8b162 mantine-Text-root" data-size="(\w+)" style="([^"]*)">', _tpl(n)):
                st = m.group(3)
                if re.search(r'margin|padding|text-transform|text-align|line-clamp', st):
                    continue
                dim = 'color: var(--mantine-color-dimmed)' in st
                col = re.search(r'(?:^|; )color: ([^;]+);', st)
                if col and not dim:
                    continue
                fw = re.search(r'font-weight: (\d+)', st)
                key = (m.group(1), m.group(2), dim, fw.group(1) if fw else '400')
                _TEXTS.setdefault(key, m.group(0))
    return _TEXTS


def text(s, size='sm', dimmed=False, weight=400, tag='p'):
    """Text Mantine. size xs/sm/md/xl, weight 400/500/600/700. Kombinasi yang ada di app saja."""
    key = (tag, size, dimmed, str(weight))
    t = _texts()
    assert key in t, f'Kombinasi Text {key} tidak ada di app. Ada: {sorted(t)}'
    return t[key] + _esc(s) + f'</{tag}>'


def sub(s):
    """Keterangan kecil abu-abu (xs dimmed)."""
    return text(s, 'xs', dimmed=True)


def two(main, note=None, weight=400):
    """Dua baris: teks sm + keterangan xs dimmed."""
    return text(main, 'sm', weight=weight) + (sub(note) if note else '')


def link(s, href='#'):
    """Anchor entitas (ID, nama): 14/500 warna primary. href: halaman lain di bundle, misalnya 'detail.html'."""
    a = _cat('Anchor (size=sm')
    a = re.sub(r'^<span', f'<a href="{href}"', a, count=1)
    a = re.sub(r'</span>$', '</a>', a)
    return _set_text(a, s)


def empty():
    """Nilai kosong '—' seperti app."""
    m = re.search(r'<span class="[^"]*mantine-Text-root"[^>]*><span aria-hidden="true">—</span><span class="m_515a97f8 mantine-VisuallyHidden-root">Kosong</span></span>', _tpl('detail'))
    return m.group(0)


# ------------------------------------------------------------------ layout
def _is_toolbar(h):
    return ('DataToolbar-module__' in h[:600] or 'BulkActionBar-module__' in h[:300]) and 'mantine-Table-' not in h


def _is_data(h):
    return 'mantine-Table-' in h or 'DataCard' in h


def stack(*children, gap='md', align='stretch'):
    """Stack. Toolbar data yang langsung diikuti tabel/kartu otomatis dibungkus Stack gap sm (12), Rules 12:
    "Toolbar data -> tabel atau kartu 12", sementara blok halaman lain tetap md (16)."""
    kids = [c for c in children if c]
    if gap != 'sm':
        out, i = [], 0
        while i < len(kids):
            if i + 1 < len(kids) and _is_toolbar(kids[i]) and _is_data(kids[i + 1]):
                out.append(stack(kids[i], kids[i + 1], gap='sm'))
                i += 2
            else:
                out.append(kids[i])
                i += 1
        kids = out
    children = kids
    return (f'<div class="m_6d731127 mantine-Stack-root" style="--stack-gap: var(--mantine-spacing-{gap}); --stack-align: {align}; '
            f'--stack-justify: flex-start;">' + ''.join(children) + '</div>')


def group(*children, gap='sm', justify='flex-start', align='center', wrap='wrap'):
    return (f'<div class="m_4081bf90 mantine-Group-root" style="--group-gap: var(--mantine-spacing-{gap}); --group-align: {align}; '
            f'--group-justify: {justify}; --group-wrap: {wrap};">' + ''.join(children) + '</div>')


def grid(*cols, gap='md'):
    """Grid 12 kolom responsif (tumpuk di bawah 992px). cols: (span, html), misalnya grid((5, kiri), (7, kanan))."""
    n = next(_uid)
    out = (f'<style data-mantine-styles="inline">.__m__-g{n}{{--grid-gap:var(--mantine-spacing-{gap});--grid-row-gap:var(--mantine-spacing-{gap});'
           f'--grid-column-gap:var(--mantine-spacing-sm);}}</style><div class="m_410352e9 mantine-Grid-root __m__-g{n}"><div class="m_dee7bd2f mantine-Grid-inner">')
    for i, (span, html) in enumerate(cols):
        pct = span / 12 * 100
        k = (12 - span) / 12
        c = f'g{n}c{i}'
        out += (f'<style data-mantine-styles="inline">.__m__-{c}{{--col-flex-grow:auto;--col-flex-basis:100%;--col-max-width:100%;}}'
                f'@media(min-width: 62em){{.__m__-{c}{{--col-flex-grow:auto;--col-flex-basis:calc({pct}% - {k} * var(--grid-column-gap));'
                f'--col-max-width:calc({pct}% - {k} * var(--grid-column-gap));}}}}</style>'
                f'<div class="m_96bdd299 mantine-Grid-col __m__-{c}">{stack(html)}</div>')
    return out + '</div></div>'


def card(*children, title=None):
    """Card app (border, radius md, padding md). title = judul tebal 16/700."""
    _, c = _enclosing(_tpl('detail'), '>Supplier</p>', 'div', lambda e: 'mantine-Card-root' in e[:200])
    open_tag = re.match(r'<div[^>]*>', c).group(0)
    t = re.search(r'<p [^>]*>Supplier</p>', c).group(0)
    return open_tag + (_set_text(t, title) if title else '') + ''.join(children) + '</div>'


# ------------------------------------------------------------------ tombol, badge, alert
_BTN = {}


def _btn_src(kind, with_icon):
    key = (kind, with_icon)
    if key in _BTN:
        return _BTN[key]
    src = {
        ('default', False): 'Button (variant=default, warna var(--mantine-color-default)) ·',
        ('default', True): 'Button (variant=default, icon, warna',
        ('primary', False): 'Button (variant=filled, warna',
        ('primary', True): 'Button (variant=filled, icon',
        ('danger', True): 'Button (variant=light, icon, warna light-dark(#fff1f0',
        ('subtle', False): 'Button (variant=subtle, size=xs',
        ('light', True): 'Button (variant=light, size=sm, icon',
    }
    if key in src:
        b = _cat(src[key])
    elif kind == 'danger':
        b = _strip_icon(_cat(src[('danger', True)]))
    elif kind == 'light':
        b = _strip_icon(_cat(src[('light', True)]))
    elif kind == 'subtle':
        b = _cat(src[('subtle', False)])
    else:
        raise ValueError(kind)
    b = b.replace(' disabled=""', '').replace(' data-disabled="true"', '')
    _BTN[key] = b
    return b


def _strip_icon(b):
    b = re.sub(r'<span class="pharos-xxm8bG-section[^"]*" data-position="left">.*?</svg></span>', '', b, count=1, flags=re.S)
    return b.replace(' data-with-left-section="true"', '')


def button(label, kind='default', icon_name=None, open=None, close=False, disabled=False, icon=None, href=None):
    """kind: default | primary | secondary (biru muda, ukuran sama dengan default) | danger (light merah, untuk Tolak)
    | light (sm) | subtle (xs, aksi baris).
    icon: nama ikon Tabler. open: id modal/drawer yang dibuka. close: tutup modal."""
    icon_name = icon_name or icon
    if kind == 'secondary':  # Button variant light Pharos (biru muda) dengan ukuran auto tombol default
        b = button(label, 'default', icon_name, open, close, disabled, href=href)
        b = b.replace('data-variant="default"', 'data-variant="light"', 1).replace(' pharos-xxm8bG-rootDefault', ' pharos-xxm8bG-rootLight', 1)
        for k, v in (('bg', 'light-dark(#f0fbff, rgba(42, 135, 206, 0.1))'), ('hover', 'light-dark(#d6f3ff, rgba(42, 135, 206, 0.16))'),
                     ('color', 'light-dark(#0d4882, #4994c7)'), ('bd', 'none')):
            b = re.sub(r'--button-%s: [^;]*;' % k, f'--button-{k}: {v};', b, count=1)
        return b
    b = _btn_src(kind, bool(icon_name) and kind != 'subtle')
    if icon_name and kind != 'subtle':
        b = re.sub(r'<svg.*?</svg>', lambda _: globals()['icon'](icon_name), b, count=1, flags=re.S)
    b = re.sub(r'(mantine-Button-label"[^>]*>)[^<]*(<)', lambda m: m.group(1) + _esc(label) + m.group(2), b, count=1)
    attrs = ''
    if open:
        attrs += f' data-proto-open="{open}"'
    if close:
        attrs += ' data-proto-close=""'
    if disabled:
        attrs += ' data-disabled="true" disabled=""'
    b = re.sub(r'^<(button|a)', lambda m: f'<{m.group(1)}{attrs}', b, count=1)
    if href:  # Button component="a" (seperti tombol "Tambah entertainment" di app)
        b = re.sub(r'^<button', '<a', b, count=1)
        b = re.sub(r'</button>$', '</a>', b)
        b = re.sub(r' type="button"', '', b, count=1)
        b = re.sub(r' href="[^"]*"', '', b, count=1)
        b = b.replace('<a', f'<a href="{href}"', 1)
    return b


def action_icon(icon_name, label, open=None):
    """ActionIcon subtle kecil (aksi baris tabel), misalnya action_icon('history', 'Riwayat DPF...')."""
    b = _cat('ActionIcon (variant=subtle, size=sm')
    b = re.sub(r'<svg.*?</svg>', lambda _: icon(icon_name), b, count=1, flags=re.S)
    b = re.sub(r'aria-label="[^"]*"', f'aria-label="{label}"', b, count=1)
    return b.replace('<button', f'<button data-proto-open="{open}"', 1) if open else b


def badge(label, color='neutral'):
    """color: success | warning | critical | info | neutral."""
    if color == 'neutral':
        b = _cat('Badge (variant=light, warna light-dark(#ebebeb')
    else:
        b = _cat('Badge (variant=light, warna var(--mantine-color-success-light))')
        b = b.replace('--mantine-color-success-', f'--mantine-color-{color}-')
    return re.sub(r'(mantine-Badge-label"[^>]*>)[^<]*(<)', lambda m: m.group(1) + _esc(label) + m.group(2), b, count=1)


_ALERT = {'warning': ('#fff7e6', 'rgba(250, 140, 22, 0.16)', '#fa8c16', '#d87a16', 'alert-triangle'),
          'info': ('#e6f4ff', 'rgba(22, 119, 255, 0.16)', '#1677ff', '#1668dc', 'info-circle'),
          'critical': ('#fff1f0', 'rgba(245, 34, 45, 0.16)', '#f5222d', '#d32029', 'alert-circle'),
          'success': ('#f6ffed', 'rgba(82, 196, 26, 0.16)', '#52c41a', '#49aa19', 'circle-check')}


def alert(title, message, color='info'):
    a = _uniq(_cat('Alert '))
    a = _rep(a, 'Tidak ada transaksi dalam 30 hari terakhir', _esc(title))
    a = _rep(a, 'Transaksi terakhir: 30 Okt 2026.', _esc(message))
    bg, bgd, c, cd, ic = _ALERT[color]
    a = re.sub(r'--alert-bg: light-dark\([^;]*\); --alert-color: light-dark\([^;]*\);',
               f'--alert-bg: light-dark({bg}, {bgd}); --alert-color: light-dark({c}, {cd});', a, count=1)
    if ic in icons():
        a = re.sub(r'<svg.*?</svg>', lambda _: icon(ic), a, count=1, flags=re.S)
    return a


# ------------------------------------------------------------------ page header
def header(title, actions=(), back=None, badge_html=None, meta=None, back_href='#', bottom=(), bottom_below='md', bottom_bar=True):
    """Page header asli. back = label link kembali (detail/form), back_href = halaman tujuannya di bundle
    (misalnya 'index.html'). badge_html = badge(...). meta = teks abu di bawah judul.
    bottom = aksi utama (Buat ..., Tolak + Setujui, Batal + Ajukan). Desktop: di kanan header setelah actions.
    Di bawah breakpoint bottom_below pindah ke bar yang menempel di bawah layar, seperti exodus-fe:
    'md' (< 992px, HP + tablet) untuk Buat ... di daftar dan Batal/Ajukan di form; 'sm' (< 768px) untuk aksi detail.
    Lebih dari 2 aksi bawah: dua terakhir di bar (keputusan paling kanan), sisanya di tombol "Lainnya".
    bottom_bar=False: bar bawah tidak dirender (misalnya selama bulk_bar tampil), aksi tetap di header desktop.
    Tepat satu aksi sekunder di actions (Ekspor, Info approval): di bawah 992px pindah ke baris sendiri di bawah judul + meta, rata kiri, tombol sm (36px), seperti PageHeader mantine-themes. Jangan pakai untuk aksi yang isinya sudah ada di tab halaman yang sama (mis. Log status + tab Log status)."""
    _, h = _first(_tpl('detail'), r'<div class="pharos-Jbvjba-root')
    if back:
        h = _rep(h, '>Entertainment</div>', '>' + _esc(back) + '</div>')
        s0, nav = _first(h, r'<nav ')
        h = _cut(h, s0, nav, nav.replace('href="#"', f'href="{back_href}"', 1))
    else:
        s, nav = _first(h, r'<nav ')
        h = _cut(h, s, nav)
    h = _rep(h, '>ENT2612010036</h5>', '>' + _esc(title) + '</h5>')
    s, b = _enclosing(h, '>Diajukan</span>', 'div', lambda e: 'mantine-Badge-root' in e[:120])
    h = _cut(h, s, b, badge_html or '')
    s, p = _enclosing(h, 'ETHICAL · Diajukan', 'p')
    h = _cut(h, s, p, _set_text(p, meta) if meta else '')
    s, grp = _first(h, r'<div class="pharos-Jbvjba-actions')
    inner_s, inner = _first(grp, r'<div class="m_4081bf90 mantine-Group-root"')
    acts = list(actions)
    single = len(acts) == 1
    if single:  # AGENTS.md exodus-fe: "PageHeader single action on phones"
        acts = [_add_class(acts[0], 'proto-hide-below-md')]
    hide = [_add_class(b, f'proto-hide-below-{bottom_below}') for b in bottom]
    new_inner = re.match(r'<div[^>]*>', inner).group(0) + ''.join(acts) + ''.join(hide) + '</div>'
    out = _cut(h, s, grp, _cut(grp, inner_s, inner, new_inner))
    if not acts and not hide:  # tanpa aksi: jangan sisakan baris kosong
        out = out.replace('class="pharos-Jbvjba-actions', 'class="proto-hide pharos-Jbvjba-actions', 1)
    elif len(acts) <= 1:  # semua aksi pindah (samping judul / bar bawah): baris aksi ikut hilang
        below = ('sm' if bottom_below == 'sm' else 'md') if hide else 'md'
        out = out.replace('class="pharos-Jbvjba-actions', f'class="proto-hide-below-{below} pharos-Jbvjba-actions', 1)
    if single:  # PageHeader mantine-themes: di HP aksi di baris sendiri di bawah judul + meta, mulai dari kiri
        ss, stk = _enclosing(out, '</h5>', 'div', lambda e: 'mantine-Stack-root' in e[:120])
        row = ('<div class="mantine-hidden-from-md" style="margin-top: var(--mantine-spacing-sm);">'
               + _small_button(actions[0]) + '</div>')
        out = _cut(out, ss, stk, stk[:-6] + row + '</div>')
    if bottom and bottom_bar:
        out += mobile_bar(*bottom, below=bottom_below)
    return out


def _add_class(html, cls):
    return re.sub(r'class="', f'class="{cls} ', html, count=1)


def _btn_parts(b):
    """(label, svg) dari html tombol hasil button()."""
    lab = re.search(r'mantine-Button-label"[^>]*>([^<]*)<', b)
    svg = re.search(r'<svg.*?</svg>', b, flags=re.S)
    return (lab.group(1) if lab else ''), (svg.group(0) if svg else '')


def _small_button(b):
    """Tombol default size sm (36px) di samping judul untuk HP/tablet, dengan open yang sama."""
    label, svg = _btn_parts(b)
    sm = _uniq(_cat('Button (variant=default, size=sm, icon'))
    sm = sm.replace(' aria-haspopup="menu" aria-expanded="false"', '')
    sm = re.sub(r'<svg.*?</svg>', lambda _: svg, sm, count=1, flags=re.S)
    sm = re.sub(r'(mantine-Button-label"[^>]*>)[^<]*(<)', lambda m: m.group(1) + _esc(label) + m.group(2), sm, count=1)
    op = re.search(r'data-proto-open="[^"]*"', b)
    if op:
        sm = sm.replace('<button', f'<button {op.group(0)}', 1)
    return _add_class(sm, 'mantine-hidden-from-md')


def ai_default(svg_or_icon, label, open=None, variant='default'):
    """ActionIcon default (40px desktop, 48px HP), seperti tombol ikon DataToolbar di HP."""
    a = _uniq(_cat('ActionIcon (variant=subtle, warna transparent'))
    a = a.replace(' aria-expanded="false"', '')
    if variant == 'default':
        a = a.replace('data-variant="subtle"', 'data-variant="default"', 1)
        a = re.sub(r'--ai-bg: [^;]*; --ai-hover: [^;]*; --ai-color: [^;]*; --ai-bd: [^;]*;',
               '--ai-bg: var(--pharos-actionicon-default-bg); --ai-hover: var(--pharos-actionicon-default-hover-bg); '
                   '--ai-color: var(--pharos-actionicon-default-color); --ai-bd: var(--pharos-actionicon-default-border);', a, count=1)
    svg = svg_or_icon if str(svg_or_icon).startswith('<svg') else icon(svg_or_icon)
    a = re.sub(r'<svg.*?</svg>', lambda _: svg, a, count=1, flags=re.S)
    a = re.sub(r'aria-label="[^"]*"', f'aria-label="{_esc(label)}"', a, count=1)
    return a.replace('<button', f'<button data-proto-open="{open}"', 1) if open else a


def _xs_default(label):
    """Tombol default size xs (28px), misalnya "Reset filter" (ukuran dari Button subtle xs di katalog)."""
    b = _uniq(_cat('Button (variant=subtle, size=xs'))
    b = b.replace('data-variant="subtle"', 'data-variant="default"', 1)
    b = re.sub(r'--button-bg: [^;]*;', '--button-bg: var(--mantine-color-default);', b, count=1)
    b = re.sub(r'--button-hover: [^;]*;', '--button-hover: var(--mantine-color-default-hover);', b, count=1)
    b = re.sub(r'--button-color: [^;]*;', '--button-color: var(--mantine-color-default-color);', b, count=1)
    b = re.sub(r'--button-bd: [^;]*;', '--button-bd: calc(0.0625rem * var(--mantine-scale)) solid var(--mantine-color-default-border);', b, count=1)
    return re.sub(r'(mantine-Button-label"[^>]*>)[^<]*(<)', lambda m: m.group(1) + _esc(label) + m.group(2), b, count=1)


def _chip_row(labels, nowrap=False):
    """Chip filter aktif (Pill dengan tombol hapus) + Reset filter, seperti DataToolbar."""
    pills = ''.join(
        f'<div class="m_7cda1cd6 mantine-Pill-root" data-variant="default" data-with-remove="true" role="listitem">'
        f'<span class="m_1e0e6180 mantine-Pill-label">{_esc(l)}</span>'
        f'<button class="m_ae386778 mantine-Pill-remove m_86a44da5 mantine-CloseButton-root m_87cf2631 mantine-UnstyledButton-root" '
        f'type="button" aria-label="Hapus filter {_esc(l)}" style="--cb-size: var(--cb-size-xs);">{_x_svg()}</button></div>'
        for l in labels)
    return group(pills, _xs_default('Reset filter'), gap='xs', wrap='nowrap' if nowrap else 'wrap')


def _x_svg():
    m = re.search(r'<button[^>]*mantine-Modal-close.*?(<svg.*?</svg>)', _cat('Modal'), flags=re.S)
    return m.group(1) if m else ''


def selectable(toolbar_html, bulk_html):
    """Toolbar yang otomatis berganti jadi bulk_bar begitu ada baris tercentang (dan kembali saat kosong),
    di desktop dan HP; bar Buat ... di bawah ikut disembunyikan. Pakai dengan table(select=True) dan
    bulk_bar(..., total=jumlah_baris)."""
    return (f'<div data-proto-bulk-off="">{toolbar_html}</div>'
            f'<div data-proto-bulk-on="" hidden="">{bulk_html}</div>')


BULK_JS = """
<script>
/* Exodus Prototype Kit: pilih baris -> BulkActionBar (seperti exodus-fe) */
(function () {
  var on = document.querySelectorAll('[data-proto-bulk-on]'), off = document.querySelectorAll('[data-proto-bulk-off]');
  if (!on.length) return;
  function boxes() { return Array.prototype.slice.call(document.querySelectorAll('input[data-proto-row]')); }
  function picked() { var s = {}; boxes().forEach(function (b) { if (b.checked) s[b.getAttribute('data-proto-row')] = 1; }); return Object.keys(s).length; }
  function set(i, v) { boxes().forEach(function (b) { if (i === null || b.getAttribute('data-proto-row') === i) b.checked = v; }); }
  function update() {
    var n = picked(), bars = document.querySelectorAll('.proto-mobile-bar');
    on.forEach(function (e) { e.hidden = n === 0; });
    off.forEach(function (e) { e.hidden = n > 0; });
    bars.forEach(function (b) { if (!b.closest('[data-proto-bulk-on]')) b.hidden = n > 0; });
    document.querySelectorAll('[data-proto-bulk-count]').forEach(function (p) { p.textContent = n + ' dari ' + p.getAttribute('data-proto-bulk-count') + ' terpilih'; });
    document.querySelectorAll('[data-proto-bulk-all]').forEach(function (b) { b.hidden = n >= boxes().length / 2; });
    document.querySelectorAll('input[data-proto-row-all]').forEach(function (a) { var t = boxes().length / 2; a.checked = n > 0 && n >= t; a.indeterminate = n > 0 && n < t; });
  }
  document.addEventListener('change', function (e) {
    var t = e.target;
    if (t.matches && t.matches('input[data-proto-row]')) { set(t.getAttribute('data-proto-row'), t.checked); update(); }
    if (t.matches && t.matches('input[data-proto-row-all]')) { set(null, t.checked); update(); }
  });
  document.addEventListener('click', function (e) {
    if (e.target.closest('[data-proto-bulk-clear]')) { set(null, false); update(); }
    if (e.target.closest('[data-proto-bulk-all]')) { set(null, true); update(); }
  });
  update();
})();
</script>
"""


def mobile_bar(*buttons, below='md'):
    """Bar aksi yang menempel di bawah layar di bawah breakpoint `below` ('md' < 992px, 'sm' < 768px).
    Padanan exodus-fe: CreateDiscountBar/CreateEntertainmentBar (daftar) dan StickyActionBar (detail, form).
    Biasanya lewat header(bottom=[...])."""
    bs = [_uniq(b) for b in buttons]
    if len(bs) > 2:  # Rules 37: dua aksi terakhir di bar, sisanya di "Lainnya"
        bs = [button('Lainnya', icon='dots')] + bs[-2:]  # TODO: menu "Lainnya" berisi aksi sisanya
    return ('<!-- Padanan exodus-fe: StickyActionBar / Create...Bar -->'
            f'<div class="m_1b7284a3 mantine-Paper-root proto-mobile-bar mantine-hidden-from-{below}">'
            + group(*bs, gap='sm', wrap='nowrap') + '</div>')


def bulk_bar(selected, actions, select_all='Pilih semua', total=None):
    """Pengganti toolbar selama ada baris terpilih (BulkActionBar exodus-fe). selected: '2 dari 5 terpilih'.
    actions: tombol. Aksi tunggal = button(label, 'secondary') (biru muda); primary hanya
    untuk keputusan berpasangan (Tolak danger, Setujui primary paling kanan). Desktop: bar di atas tabel.
    HP (< 768px): info pilihan menutupi header app, aksi menempel di bawah layar.
    Selama bar ini tampil, jangan render tombol Buat ... di bar bawah (header(bottom=...) dikosongkan)."""
    x = ai_default('x', 'Batal pilih', variant='subtle').replace('<button', '<button data-proto-bulk-clear=""', 1)
    # Sesuai BulkActionBar exodus-fe: desktop = ✕ · jumlah | Pilih semua (dipisah Divider vertikal);
    # HP = ✕ · jumlah di kiri, Pilih semua di kanan, menutupi header app. select_all=None kalau semua sudah terpilih.
    count = text(selected, weight=600)
    if total:  # dihitung ulang oleh script kit saat checkbox berubah
        count = count.replace('<p ', f'<p data-proto-bulk-count="{total}" ', 1)
    sa = button(select_all, 'subtle').replace('<button', '<button data-proto-bulk-all=""', 1) if select_all else ''
    div = _cat('Divider (size') if select_all else ''
    info = group(x, count, div, sa, gap='xs', wrap='nowrap')
    acts = ''.join(_uniq(a) for a in actions)
    desk = ('<div class="m_1b7284a3 mantine-Paper-root BulkActionBar-module__GGD5Zq__toolbar mantine-visible-from-sm" '
            'data-with-border="true">' + group(info, group(acts, gap='sm', wrap='nowrap'), justify='space-between', wrap='nowrap') + '</div>')
    top = ('<div class="m_1b7284a3 mantine-Paper-root BulkActionBar-module__GGD5Zq__header mantine-hidden-from-sm">'
           + group(group(_uniq(x), count, gap='xs', wrap='nowrap'), _uniq(sa) if sa else '', justify='space-between', gap='xs', wrap='nowrap') + '</div>')
    bottom = ('<div class="m_1b7284a3 mantine-Paper-root proto-mobile-bar mantine-hidden-from-sm">'
              + group(*[_uniq(a) for a in actions], gap='sm', wrap='nowrap') + '</div>')
    return desk + top + bottom


def tabs(*labels, active=0, hrefs=None):
    """Tabs navigasi asli (garis bawah biru). labels: 'Area (6)', ...; hrefs opsional per tab untuk pindah halaman di bundle."""
    D = _tpl('detail-tabs')
    _, root = _first(D, r'<div class="[^"]*mantine-Tabs-root')
    _, tl = _first(root, r'<div class="[^"]*mantine-Tabs-list')
    btns = [_elem_at(tl, m.start()) for m in re.finditer(r'<button', tl)]
    on, off = btns[0], btns[1]
    out = ''
    for i, lab in enumerate(labels):
        b = re.sub(r'(mantine-Tabs-tabLabel"[^>]*>)[^<]*', lambda m: m.group(1) + _esc(lab), on if i == active else off, count=1)
        if hrefs and hrefs[i]:
            b = re.sub(r'^<button', f'<a href="{hrefs[i]}"', b, count=1)
            b = re.sub(r'</button>$', '</a>', b).replace(' type="button"', '', 1)
        out += _uniq(b)
    return re.match(r'<div[^>]*>', root).group(0) + re.match(r'<div[^>]*>', tl).group(0) + out + '</div></div>'


# ------------------------------------------------------------------ data list & ringkasan
def data_list(items, columns=1):
    """items: [(label, nilai)] atau (label, nilai, True) untuk lebar penuh. nilai: str, (utama, keterangan), html, atau None (kosong).
    columns=2 untuk pasangan dua kolom."""
    _, card_ = _enclosing(_tpl('detail'), '>Supplier</p>', 'div', lambda e: 'mantine-Card-root' in e[:200])
    _, dl = _first(card_, r'<dl ')
    open_dl = re.match(r'<dl[^>]*>', dl).group(0)
    if columns == 1:
        open_dl = open_dl.replace('EntertainmentDetailView-module__LxtbAa__pairs ', '')
    items_src = [_elem_at(dl, m.start()) for m in re.finditer(r'<div class="pharos-QyD_aa-item', dl)]
    narrow, wide = items_src[0], items_src[2]
    out = []
    for it in items:
        label, val = it[0], it[1]
        w = len(it) > 2 and it[2]
        src = wide if (w and columns == 2) else narrow
        src = re.sub(r'(<dt[^>]*>)[^<]*(</dt>)', lambda m: m.group(1) + _esc(label) + m.group(2), src, count=1)
        if val is None:
            v = empty()
        elif isinstance(val, tuple):
            v = two(*val)
        elif str(val).startswith('<'):
            v = val
        else:
            v = text(val)
        src = re.sub(r'(<dd[^>]*>).*(</dd>)', lambda m: m.group(1) + v + m.group(2), src, count=1, flags=re.S)
        out.append(src)
    return open_dl + ''.join(out) + '</dl>'


def summary_footer(items, root_html=None):
    """Kaki SummaryCard (pola "Lihat n metrik lain" web-dashboard-template, kelas .more): baris link sm + chevron
    di dalam kartu, dipisah garis. items: [(label, open_id)] atau [(label, None, href)]; 1-2 item (lebih: pindah ke halaman)."""
    assert 1 <= len(items) <= 2, 'kaki SummaryCard memuat 1-2 aksi; aksi lain taruh di header halaman'
    src = root_html or _first(_tpl('list-summary'), r'<div class="SummaryCard-module__\w+__root')[1]
    h = re.search(r'SummaryCard-module__(\w+?)__root', src).group(1)
    a = re.sub(r'^<a href="[^"]*"', '<span', link('X')).replace('</a>', '</span>')
    chev = re.sub(r'(width|height)="\d+"', r'\1="16"', icon('chevron-right'), count=2)
    out = ''
    for it in items:
        label, open_id = it[0], it[1]
        href = it[2] if len(it) > 2 else None
        inner = a.replace('>X</span>', '>' + _esc(label) + '</span>') + chev
        cls = f'mantine-focus-auto SummaryCard-module__{h}__more m_87cf2631 mantine-UnstyledButton-root'
        out += (f'<a href="{href}" class="{cls}">' + inner + '</a>') if href else \
               (f'<button type="button" data-proto-open="{open_id}" class="{cls}">' + inner + '</button>')
    return f'<div class="proto-summary-footer" data-count="{len(items)}">' + out + '</div>'


def summary(cells, footer=()):
    """Summary card (satu Paper, sel dipisah garis). cells: [(label, nilai, keterangan)]; maksimal 4 per baris.
    footer: aksi yang membuka rincian angka di kartu ini, [(label, open_id)] atau [(label, None, href)], maks 2.
    Tampil sebagai baris link + chevron di kaki kartu (pola SummaryCard .more), bukan tombol di bawah kartu."""
    _, s = _first(_tpl('list-summary'), r'<div class="SummaryCard-module__\w+__root')
    _, g = _first(s, r'<div class="SummaryCard-module__\w+__grid')
    cell_src = [_elem_at(g, m.start()) for m in re.finditer(r'<div class="SummaryCard-module__\w+__cell"', g)]
    plain = cell_src[2]
    out = []
    for c in cells:
        label, value = c[0], c[1]
        note = c[2] if len(c) > 2 else None
        e = plain
        e = re.sub(r'(SummaryCard-module__\w+__label[^>]*>)[^<]*(<)', lambda m: m.group(1) + _esc(label) + m.group(2), e, count=1)
        e = re.sub(r'(SummaryCard-module__\w+__value[^>]*>)[^<]*(<)', lambda m: m.group(1) + _esc(value) + m.group(2), e, count=1)
        last_p = list(re.finditer(r'<p [^>]*data-size="xs"[^>]*>[^<]*</p>', e))[-1]
        e = e[:last_p.start()] + (_set_text(last_p.group(0), note) if note else '') + e[last_p.end():]
        out.append(e)
    g_open = re.sub(r'data-count="\d+"', f'data-count="{len(cells)}"', re.match(r'<div[^>]*>', g).group(0)).replace(' data-hero="true"', '')
    s_open = re.match(r'<div[^>]*>', s).group(0)
    return s_open + g_open + ''.join(out) + '</div>' + (summary_footer(list(footer), s) if footer else '') + '</div>'


# ------------------------------------------------------------------ toolbar
def toolbar(search='Cari', filter=True, status=None, period=None, actions=(), view=True, chips=(), status_options=None):
    """Toolbar data: cari + Filter (buka drawer-filter) di kiri; kanan: tombol periode, select status, actions, pilihan tampilan.
    chips: filter aktif dari panel, misalnya ['Status: Menunggu SM'], tampil sebagai chip + "Reset filter" di baris kedua
    (desktop) atau baris geser (HP). DPL/DPF memakai chip ini untuk status default per role, bukan select status."""
    L = _tpl('list')
    _, start = _first(L, r'<div class="DataToolbar-module__\w+__start')
    start = _uniq(start)
    start = re.sub(r'placeholder="[^"]*"', f'placeholder="{search}"', start, count=1)
    start = re.sub(r'aria-label="Cari[^"]*"', f'aria-label="{search}"', start, count=1)
    if not filter:
        s, b = _enclosing(start, '>Filter</span>', 'button')
        start = _cut(start, s, b)
    right = ''
    start_plain = start
    if period:  # scopeSection DataToolbar: kontrol lingkup halaman ada di KIRI cari (satu per halaman)
        _, pb = _enclosing(_tpl('list-summary'), '>Bulan ini</span>', 'button')
        pb = _period_btn(pb, period)
        start = re.sub(r'^(<div[^>]*>)', lambda m: m.group(1) + pb, start, count=1)
    if status:
        s, sel = _enclosing(L, 'value="Menunggu SM (25)"', 'div', lambda e: 'mantine-Select-root' in e[:120])
        sel = _uniq(sel.replace('value="Menunggu SM (25)"', f'value="{status}"'))
        right += _with_options(sel, status_options or [status]) + '<input type="hidden" value="">'
    right += ''.join(actions)
    if view:
        _, seg = _first(L, r'<div class="DataToolbar-module__\w+__viewRoot')
        right += _uniq(seg)
    _, row = _enclosing(L, 'DataToolbar-module__eztUWa__start', 'div', lambda e: 'space-between' in e[:300])
    open_row = re.match(r'<div[^>]*>', row).group(0)
    desktop = open_row + start + group(right, gap='sm') + '</div>'
    chip_row = _chip_row(chips) if chips else ''
    if chip_row:
        desktop = stack(desktop, chip_row, gap='sm')
    # HP (< 768px, DataToolbar exodus-fe): periode di baris sendiri di atas; satu baris cari + Filter (ikon)
    # + satu aksi sebagai ikon (2+ aksi: menu "Aksi lainnya"). Select status pindah ke panel Filter
    # (bottom sheet) dan tampil sebagai chip; pilihan tampilan disembunyikan (daftar selalu kartu).
    m_start = start_plain
    if filter:
        s, b = _enclosing(m_start, '>Filter</span>', 'button')
        m_start = _cut(m_start, s, b)
    m_start = _uniq(m_start)
    icons = ai_default('filter', 'Filter', open='drawer-filter') if filter else ''
    parts = [_btn_parts(a) for a in actions]
    if len(parts) == 1:
        icons += ai_default(parts[0][1] or 'dots', parts[0][0])
    elif len(parts) > 1:
        icons += ai_default('dots', 'Aksi lainnya')  # TODO: menu berisi aksi tabel
    mobile = ''
    if period:
        mobile += _period_btn(_enclosing(_tpl('list-summary'), '>Bulan ini</span>', 'button')[1], period)
    mobile += group(m_start, icons, gap='xs', wrap='nowrap')
    m_chips = list(chips) + ([f'Status: {status}'] if status else [])
    if m_chips:
        mobile += _chip_row(m_chips, nowrap=True)
    return (f'<div class="mantine-visible-from-sm">{desktop}</div>'
            f'<div class="mantine-hidden-from-sm">{stack(mobile, gap="sm")}</div>')


def _period_btn(b, period):
    """Tombol periode DataToolbar (scopeSection): membuka DateRangePicker (dialog desktop / sheet HP) lewat CONTROLS_JS."""
    b = re.sub(r'(mantine-Button-label"[^>]*>)[^<]*(<)', lambda m: m.group(1) + _esc(period) + m.group(2), _uniq(b), count=1)
    b = re.sub(r'aria-label="Periode[^"]*"', f'aria-label="Periode: {_esc(period)}"', b, count=1)
    return b.replace('<button', '<button data-proto-daterange="periode" aria-haspopup="dialog"', 1) if 'aria-haspopup' not in b else b.replace('<button', '<button data-proto-daterange="periode"', 1)


def _with_options(root_html, options):
    """Pilihan dropdown Select untuk CONTROLS_JS (data-proto-options di root Select)."""
    import json
    opts = json.dumps(list(options), ensure_ascii=False).replace('&', '&amp;').replace('"', '&quot;')
    return root_html.replace('class="', f'data-proto-options="{opts}" class="', 1)


# ------------------------------------------------------------------ TableScroll (web-dashboard-template 16 Des 2026)
def _table_scroll(card_html, label='Tabel'):
    """Bungkus Table.ScrollContainer dengan TableScroll repo (template freeze-column): scrollbar selalu tampil, bayangan di
    tepi kolom beku (kiri selama tabel bisa digeser, kanan sampai kolom terakhir terlihat), viewport bisa difokus keyboard.
    Posisi dan tinggi bayangan diukur TABLE_SCROLL_JS dari header tabel, seperti komponen aslinya."""
    T = _tpl('dt-freeze-column')
    i = T.find('<div class="TableScroll-module__')
    root_open = T[i:T.find('>', i) + 1]
    shadows = ''.join(x + '></div>' for x in re.findall(r'<div aria-hidden="true" class="TableScroll-module__\w+__shadow(?:Start|End)"', T))
    m = re.search(r'<div class="[^"]*mantine-TableScrollContainer-scrollContainer[^"]*"', card_html)
    if not m or 'TableScroll-module__' in card_html:
        return card_html
    el = _elem_at(card_html, m.start())
    attrs = f' tabindex="0" role="region" aria-label="{_esc(label)}"'
    if 'mantine-ScrollArea-viewport"' in el:
        el2 = el.replace('mantine-ScrollArea-viewport"', 'mantine-ScrollArea-viewport"' + attrs, 1)
    else:  # Table.ScrollContainer native (template Exodus): kontainernya sendiri yang digeser
        el2 = el.replace('mantine-TableScrollContainer-scrollContainer"', 'mantine-TableScrollContainer-scrollContainer"' + attrs, 1)
    return card_html.replace(el, root_open + el2 + shadows + '</div>', 1)


TABLE_SCROLL_JS = """
<script>
/* Pharos Beacon: TableScroll (web-dashboard-template). Ukur tepi kolom beku dari header, tampilkan bayangan saat ada kolom
   tersembunyi di baliknya: kiri selama tabel bisa digeser (juga sebelum digeser pertama kali), kanan sampai kolom terakhir. */
(function () {
  var roots = [].slice.call(document.querySelectorAll('div[class^="TableScroll-module__"][class$="__root"]'));
  roots.forEach(function (root) {
    var vp = root.querySelector('.mantine-ScrollArea-viewport') || root.querySelector('.mantine-TableScrollContainer-scrollContainer');
    var ss = root.querySelector('[class*="__shadowStart"]'), se = root.querySelector('[class*="__shadowEnd"]');
    if (!vp || !ss || !se) return;
    function measure() {
      var box = vp.getBoundingClientRect();
      var head = vp.querySelector('thead tr:last-child') || vp.querySelector('tr');
      var starts = head ? head.querySelectorAll('[data-frozen="start"]') : [];
      var last = starts.length ? starts[starts.length - 1] : null;
      var end = head ? head.querySelector('[data-frozen="end"]') : null;
      var max = vp.scrollWidth - vp.clientWidth, sc = Math.abs(vp.scrollLeft);
      ss.style.left = Math.round(last ? last.getBoundingClientRect().right - box.left : 0) + 'px';
      se.style.right = Math.round(end ? box.right - end.getBoundingClientRect().left : 0) + 'px';
      ss.style.height = se.style.height = vp.clientHeight + 'px';
      if (max > 1) ss.setAttribute('data-visible', 'true'); else ss.removeAttribute('data-visible');
      if (sc < max - 1) se.setAttribute('data-visible', 'true'); else se.removeAttribute('data-visible');
    }
    vp.addEventListener('scroll', measure, { passive: true });
    if (window.ResizeObserver) { var ro = new ResizeObserver(measure); ro.observe(vp); if (vp.firstElementChild) ro.observe(vp.firstElementChild); }
    window.addEventListener('resize', measure);
    measure();
  });
})();
</script>
"""


# ------------------------------------------------------------------ tabel data
def table(columns, rows, select=False, row_action=None, footer=None, cards=True, state=None, state_text=None):
    """Tabel data app di dalam Card (header lengket, zebra, kolom pertama beku).
    columns: [(label, 'left'|'right', sortable)] atau string label. Kolom pertama = judul baris (link + keterangan).
    rows: list sel. Sel: str | (utama, keterangan) | html | None. Kolom pertama: (id, keterangan[, href]) jadi link;
          href mengarah ke halaman lain di bundle (misalnya 'detail.html').
          Baris boleh dict {'cells': [...], 'checked': True, 'action': html}.
    select: kolom checkbox. row_action: fungsi(baris_ke) -> html, atau None.
    footer: (ditampilkan, total, satuan), misalnya (7, 7, 'pengajuan').
    state: kondisi data (web-dashboard-template, keputusan 14 Des 2026): 'memuat' (baris skeleton sesuai bentuk kolom +
    TableFooter loading; kartu skeleton di HP), 'kosong' (Belum ada data), 'tanpa-hasil' (hasil filter kosong + Reset filter),
    'gagal' (Gagal dimuat + Coba lagi). Header tetap; kondisi kosong/gagal tanpa total dan TableFooter.
    Teks ikut satuan footer ("Belum ada pengajuan", "Memuat pengajuan"); state_text=(judul, keterangan, tombol) untuk menimpa.
    Tombol "Tambah ..." di Belum ada data hanya untuk peran yang boleh menambah: state_text=(judul, keterangan, None) menghapusnya.
    cards: di layar < 768px (sm, useDataView exodus-fe) tabel diganti kartu ala DataCard: badge status + keterangan di
    baris atas, judul 16/700 yang membuka detail (seluruh kartu bisa diketuk), keterangan, lalu pasangan label/nilai."""
    L = _tpl('list')
    _, tbl = _first(L, r'<table ')
    _, thead = _first(tbl, r'<thead')
    ths = [_elem_at(thead, m.start()) for m in re.finditer(r'<th ', thead)]
    th_cb, th_title, th_plain, th_sort_r, th_sort = ths[0], ths[1], ths[2], ths[3], ths[6]
    th_aksi = ths[-1]
    _, tbody = _first(tbl, r'<tbody')
    tr = _elem_at(tbody, tbody.find('<tr'))
    tr_open = re.match(r'<tr[^>]*>', tr).group(0)
    tds = [_elem_at(tr, m.start()) for m in re.finditer(r'<td ', tr)]
    td_cb, td_title, td_plain, td_right, td_aksi = tds[0], tds[1], tds[2], tds[3], tds[-1]
    td_plain = re.sub(r'(<td[^>]*>).*(</td>)', r'\1\2', td_plain, flags=re.S)
    td_right = re.sub(r'(<td[^>]*>).*(</td>)', r'\1\2', td_right, flags=re.S)
    if not select:
        th_title = th_title.replace(' --pharos-frozen-offset: 48px;', '', 1)
        td_title = td_title.replace(' style="--pharos-frozen-offset: 48px;"', '', 1)

    def th(col, first):
        label, align, sort = (col, 'left', False) if isinstance(col, str) else (list(col) + ['left', False])[:3]
        if first:
            e = th_title if sort else re.sub(r'<button.*</button>', _esc(label), th_title, flags=re.S)
            return re.sub(r'<span>[^<]*</span>', f'<span>{_esc(label)}</span>', e, count=1)
        if sort:
            e = th_sort_r if align == 'right' else th_sort
            return re.sub(r'<span>[^<]*</span>', f'<span>{_esc(label)}</span>', e, count=1)
        e = th_plain if align != 'right' else (th_plain.replace('style="', 'style="text-align: right; ', 1) if 'style="' in th_plain[:300] else th_plain.replace('<th ', '<th style="text-align: right;" ', 1))
        return _set_text(e, label)

    def cell(val, align, first):
        if first:
            idv, note, href = (tuple(val) + (None, None))[:3] if isinstance(val, tuple) else (val, None, None)
            e = re.sub(r'(<a [^>]*>)[^<]*(</a>)', lambda m: m.group(1) + _esc(idv) + m.group(2), td_title, count=1)
            if href:
                e = re.sub(r'(<a [^>]*?)href="[^"]*"', lambda m: m.group(1) + f'href="{href}"', e, count=1)
            p = re.search(r'<p [^>]*>[^<]*</p>', e).group(0)
            return e.replace(p, _set_text(p, note) if note else '', 1)
        base = td_right if align == 'right' else td_plain
        if val is None:
            v = empty()
        elif isinstance(val, tuple):
            v = (val[0] if str(val[0]).startswith('<') else text(val[0])) + (sub(val[1]) if val[1] else '')
        else:
            v = _esc(val)
        return base.replace('></td>', '>' + v + '</td>', 1)

    aligns = ['left' if isinstance(c, str) else (list(c) + ['left'])[1] for c in columns]
    head = (_uniq(th_cb).replace('type="checkbox"', 'type="checkbox" data-proto-row-all=""', 1) if select else '') + ''.join(th(c, i == 0) for i, c in enumerate(columns)) + (th_aksi if row_action else '')
    body = ''
    for i, r in enumerate(rows):
        r = r if isinstance(r, dict) else {'cells': r}
        cb = ''
        if select:
            cb = _uniq(td_cb).replace('type="checkbox"', f'type="checkbox" data-proto-row="{i}"', 1)
            if r.get('checked'):
                cb = cb.replace('type="checkbox"', 'type="checkbox" checked=""', 1)
        act = ''
        if row_action:
            a = r.get('action') or row_action(i)
            act = re.sub(r'(<div class="m_4081bf90 mantine-Group-root"[^>]*>).*(</div></td>)$', lambda m: m.group(1) + a + m.group(2), td_aksi, flags=re.S)
        body += tr_open + cb + ''.join(cell(v, aligns[j], j == 0) for j, v in enumerate(r['cells'])) + act + '</tr>'
    t = tbl
    _, th_old = _first(t, r'<thead')
    t = t.replace(th_old, th_old[:th_old.find('<tr')] + re.match(r'<tr[^>]*>', th_old[th_old.find('<tr'):]).group(0) + head + '</tr></thead>', 1)
    _, tb_old = _first(t, r'<tbody')
    t = t.replace(tb_old, tb_old[:tb_old.find('<tr')] + body + '</tbody>', 1)
    s, card_ = _enclosing(L, '<table ', 'div', lambda e: 'mantine-Card-root' in e[:120])
    _, tbl_full = _first(card_, r'<table ')
    out = card_.replace(tbl_full, t, 1)
    # Lebar minimum tabel mengikuti kolom yang dipakai (template aslinya 96.25rem untuk 9 kolom)
    ws = [re.search(r'width: calc\(([\d.]+)rem', e) for e in re.findall(r'<th [^>]*>', head)]
    min_rem = sum(float(w.group(1)) if w else 10 for w in ws)
    out = re.sub(r'--table-min-width: calc\([\d.]+rem', f'--table-min-width: calc({min_rem:g}rem', out, count=1)
    out = _table_scroll(out)  # TableScroll repo: tabel dengan kolom beku (v1.5.0)
    def make_footer(mobile=False):
        # TableFooter exodus-fe: jumlah baris per halaman dan nomor halaman hilang kalau semua muat di 10 baris;
        # HP: bertumpuk, nomor halaman jadi "sebelumnya · Hal 1 dari N · berikutnya".
        shown, total, noun = footer
        size = next((n for n in (10, 20, 50, 100) if n >= shown), 100)
        pages = max(1, -(-total // size))
        _, f = _first(L, r'<div class="TableFooter-module__\w+__root')
        f = _uniq(f.replace('Menampilkan 1-10 dari 25 entertainment', f'Menampilkan 1-{shown} dari {total} {noun}'))
        f = f.replace('value="10"', f'value="{size}"')
        if total <= 10:
            s2, b2 = _enclosing(f, 'aria-label="Baris per halaman"', 'div', lambda e: 'mantine-Select-root' in e[:120])
            f = _cut(f, s2, b2)
            f = f.replace(f'<input type="hidden" value="{size}">', '', 1)
        s2, pg = _first(f, r'<div class="m_4addd315 mantine-Pagination-root')
        if pages == 1:
            f = _cut(f, s2, pg)
        elif mobile:
            _, prev = _enclosing(pg, 'aria-label="Halaman sebelumnya"', 'button')
            _, nxt = _enclosing(pg, 'aria-label="Halaman berikutnya"', 'button')
            f = _cut(f, s2, pg, group(prev, text(f'Hal 1 dari {pages}'), nxt, gap='md', justify='center', wrap='nowrap'))
        else:
            for n in (2, 3):
                if n > pages:
                    s3, b3 = _enclosing(f, f'aria-label="Halaman {n}"', 'button')
                    f = _cut(f, s3, b3)
        if mobile:
            f = f.replace('__root"', '__root" data-mobile="true"', 1)
        return f

    desktop = stack(out, make_footer(), gap='sm') if footer else out
    if not cards:
        return desktop
    # HP (< 768px, useDataView exodus-fe): tabel diganti kartu ala DataCard.
    labels = [c if isinstance(c, str) else c[0] for c in columns]
    items = []
    for ri, r in enumerate(rows):
        r = r if isinstance(r, dict) else {'cells': r}
        cells = r['cells']
        first = cells[0]
        idv, note, href = (tuple(first) + (None, None))[:3] if isinstance(first, tuple) else (first, None, None)
        badge_html, badge_note, pairs = '', None, []
        for lab, v in zip(labels[1:], cells[1:]):
            raw = v[0] if isinstance(v, tuple) else v
            if not badge_html and isinstance(raw, str) and 'mantine-Badge-root' in raw[:200]:
                badge_html = v if not isinstance(v, tuple) else raw
                badge_note = v[1] if isinstance(v, tuple) else None
                continue
            if v is not None:  # DataCard tidak menampilkan baris yang kosong
                pairs.append((lab, v))
        title = (f'<a class="DataCard-module___rk3WW__link" href="{href or "#"}" '
                 f'style="--datacard-link-color: var(--mantine-color-primary-7);">' + text(idv, size='md', weight=700) + '</a>')
        top = group(badge_html, sub(badge_note) if badge_note else '', justify='space-between', gap='xs') if badge_html else ''
        ident = stack(title, sub(note) if note else '', gap='xs')
        if select:  # DataCard `leading`: checkbox di kiri judul, di atas link kartu (cardCheckbox exodus-fe)
            cbx = _uniq(re.sub(r'^<td[^>]*>|</td>$', '', td_cb)).replace('type="checkbox"', f'type="checkbox" data-proto-row="{ri}"', 1)
            cbx = re.sub(r'aria-label="[^"]*"', f'aria-label="Pilih {_esc(idv)}"', cbx, count=1)
            if r.get('checked'):
                cbx = cbx.replace('type="checkbox"', 'type="checkbox" checked=""', 1)
            ident = group(f'<label class="proto-card-check">{cbx}</label>', ident, gap='sm', align='flex-start', wrap='nowrap')
        body = stack(top, ident, data_list(pairs, columns=2), gap='sm')
        items.append(_add_class(card(body), 'DataCard-module___rk3WW__root').replace('class="', 'data-interactive="true" class="', 1))
    # DataCardGrid (repo): 1 kolom di HP; di desktop dipakai saat Tampilan = kartu (maks 4 kolom, min 20rem)
    grid_ = ('<div class="DataCardGrid-module__xCQ1_G__root" style="--pharos-card-grid-min: 20rem; --pharos-card-grid-max: 28rem; '
             '--pharos-card-grid-cols: 4;">' + ''.join(items) + '</div>')
    foot = (f'<div class="mantine-hidden-from-sm">{make_footer(mobile=True)}</div>'
            f'<div class="mantine-visible-from-sm">{make_footer()}</div>') if footer else ''
    mobile = stack(grid_, foot, gap='sm')
    if state:
        return _mark_views(_table_state(f'<div class="mantine-visible-from-sm">{desktop}</div><div class="mantine-hidden-from-sm">{mobile}</div>',
                            state, columns, select, row_action, len(rows) or 5, footer[2] if footer else 'data', state_text))
    return _mark_views(f'<div class="mantine-visible-from-sm">{desktop}</div><div class="mantine-hidden-from-sm">{mobile}</div>')


def _mark_views(h):
    """Penanda pasangan tabel/kartu untuk pilihan Tampilan di DataToolbar (CONTROLS_JS + CSS body[data-proto-view])."""
    if not h.startswith('<div class="mantine-visible-from-sm">'):
        return h
    h = h.replace('<div class="mantine-visible-from-sm">', '<div class="mantine-visible-from-sm" data-proto-view="table">', 1)
    i = len(_elem_at(h, 0))
    if h.startswith('<div class="mantine-hidden-from-sm">', i):
        h = h[:i] + '<div class="mantine-hidden-from-sm" data-proto-view="cards">' + h[i + len('<div class="mantine-hidden-from-sm">'):]
    return h


TABLE_STATES = {'memuat': None, 'kosong': 'Belum ada data', 'tanpa-hasil': 'Tidak ada hasil filter', 'gagal': 'Gagal dimuat'}


def _state_copy(h, noun, state, state_text):
    """Teks kondisi dari template (klaim) diganti ke entitas modul."""
    N = noun[:1].upper() + noun[1:]
    h = h.replace('Klaim biaya lapangan yang diajukan tim sales akan muncul di sini.', f'{N} yang dibuat akan muncul di sini.')
    h = h.replace('>Memuat klaim<', f'>Memuat {noun}<').replace('Belum ada klaim', f'Belum ada {noun}').replace('Tambah klaim', f'Tambah {noun}')
    h = h.replace('Tidak ada klaim yang cocok', f'Tidak ada {noun} yang cocok').replace('Klaim gagal dimuat', f'{N} gagal dimuat')
    if state_text:
        title, desc, btn = (list(state_text) + [None, None])[:3]
        h = re.sub(r'(<h3[^>]*>)[^<]*(</h3>)', lambda m: m.group(1) + _esc(title) + m.group(2), h) if title else h
        h = re.sub(r'(mantine-EmptyState-description"[^>]*>)[^<]*', lambda m: m.group(1) + _esc(desc), h) if desc else h
    return h


def _table_state(html, state, columns, select, row_action, nrows, noun='data', state_text=None):
    """Ganti isi tbody (desktop) dan kartu (HP) dengan markup kondisi dari katalog web-dashboard-template."""
    if state not in TABLE_STATES:
        raise ValueError(f'state tabel "{state}" tidak ada. Pilihan: ' + ', '.join(TABLE_STATES))
    d0 = html.find('<div class="mantine-visible-from-sm">'); d = _elem_at(html, d0)
    m0 = html.find('<div class="mantine-hidden-from-sm">', d0 + len(d)); m = _elem_at(html, m0)
    tb = re.search(r'<tbody[^>]*>.*</tbody>', d, flags=re.S).group(0)
    tb_open = re.match(r'<tbody[^>]*>', tb).group(0)
    ncol = len(re.findall(r'<th[ >]', d[:d.find('<tbody')]))
    # footer Exodus (TableFooter) dibuang dari versi desktop: kosong/gagal tanpa footer, memuat pakai footer loading katalog
    fm = re.search(r'<div class="[^"]*TableFooter-module__\w+__root', d)
    if fm:
        fe = _elem_at(d, fm.start())
        d = d.replace(fe, '', 1)
    if state == 'memuat':
        cat = _cat('Tabel memuat')
        row = re.search(r'<tr[^>]*>.*?</tr>', cat[cat.find('<tbody'):], flags=re.S).group(0)
        tds = re.findall(r'<td[^>]*>.*?</td>', row, flags=re.S)
        ctrl, title, text, badge, right, acts = tds[0], tds[1], tds[2], tds[3], tds[4], tds[6]
        tr_open = re.match(r'<tr[^>]*>', row).group(0)
        cols = [(c, 'left') if isinstance(c, str) else (c[0], c[1] if len(c) > 1 else 'left') for c in columns]
        one = ''.join(([ctrl] if select else []) +
                      [title if i == 0 else (right if a == 'right' else (badge if re.search(r'status', l, re.I) else text))
                       for i, (l, a) in enumerate(cols)] + ([acts] if row_action else []))
        body = ''.join(tr_open + (one if k == 0 else re.sub(r'<span class="m_515a97f8 mantine-VisuallyHidden-root" role="status">[^<]*</span>', '', one)) + '</tr>'
                       for k in range(min(nrows, 10)))
        if not select:  # status pembaca layar ada di sel kontrol; pindahkan ke sel pertama
            body = body.replace(title, title.replace('<div aria-hidden="true">', '<span class="m_515a97f8 mantine-VisuallyHidden-root" role="status">Memuat klaim</span><div aria-hidden="true">', 1), 1)
        d = d.replace(tb, tb_open + body + '</tbody>', 1).replace('<table class=', '<table aria-busy="true" class=', 1)
        tf = re.search(r'<div class="TableFooter-module__\w+__root".*', cat, flags=re.S)
        if tf:  # TableFooter loading di dalam Card tabel (inset), setelah ScrollContainer
            foot = _elem_at(cat, tf.start())
            cm = re.search(r'<div class="[^"]*mantine-Card-root', d)
            card = _elem_at(d, cm.start())
            d = d.replace(card, card[:card.rfind('</div>')] + foot + '</div>', 1)
        mob = _cat('Kartu memuat HP')
        # label "Memuat ..." dipindah ke luar DataCardGrid: di repo `.root > *` memberinya lebar 100% (scroll samping di HP)
        vh = re.search(r'<span class="m_515a97f8 mantine-VisuallyHidden-root" role="status">[^<]*</span>', mob)
        if vh:
            g = re.search(r'<div class="[^"]*DataCardGrid-module', mob)
            mob = mob.replace(vh.group(0), '', 1)
            mob = mob[:g.start()] + vh.group(0) + mob[g.start():]
    else:
        label = TABLE_STATES[state]
        tr = _cat('Baris tabel ' + label)
        if state == 'kosong' and state_text and len(state_text) > 2 and state_text[2] is None:  # peran yang tidak boleh menambah
            tr = re.sub(r'<div class="[^"]*mantine-EmptyState-actions.*?</div>', '', tr, count=1, flags=re.S)
        tr = re.sub(r'colspan="\d+"', f'colspan="{ncol}"', tr, count=1)
        d = d.replace(tb, tb_open + tr + '</tbody>', 1)
        d = re.sub(r'<tfoot.*?</tfoot>', '', d, flags=re.S)
        mob = _cat('Kartu HP ' + label)
    mob_inner = mob[mob.find('>') + 1:mob.rfind('</div>')] if mob.startswith('<div class="mantine-hidden-from-sm">') else mob
    if state == 'kosong' and state_text and len(state_text) > 2 and state_text[2] is None:
        mob_inner = re.sub(r'<button[^>]*>.*?</button>', '', mob_inner, count=1, flags=re.S)
    m = '<div class="mantine-hidden-from-sm">' + _uniq(mob_inner) + '</div>'
    d = _state_copy(d, noun, state, state_text)
    m = _state_copy(m, noun, state, state_text)
    return html[:d0] + d + html[d0 + len(_elem_at(html, d0)):m0] + m + html[m0 + len(_elem_at(html, m0)):]


def simple_table(columns, rows):
    """Tabel ringkas di dalam card (contoh: performa per periode). columns: [(label, 'left'|'right')]; sel str/(utama, ket)/None."""
    D = _tpl('detail')
    _, c = _enclosing(D, '>Performa sales outlet</p>', 'div', lambda e: 'mantine-Card-root' in e[:200])
    _, sa = _first(c, r'<div class="[^"]*mantine-ScrollArea-root')
    _, tbl = _first(sa, r'<table ')
    _, thead = _first(tbl, r'<thead')
    ths = [_elem_at(thead, m.start()) for m in re.finditer(r'<th ', thead)]
    _, tbody = _first(tbl, r'<tbody')
    tr = _elem_at(tbody, tbody.find('<tr'))
    tr_open = re.match(r'<tr[^>]*>', tr).group(0)
    tds = [_elem_at(tr, m.start()) for m in re.finditer(r'<td ', tr)]
    cols = [(c, 'left') if isinstance(c, str) else c for c in columns]
    head = ''.join(_set_text(ths[0] if (i == 0) else (ths[1] if a == 'right' else ths[0].replace(' data-frozen="start"', '')), l) for i, (l, a) in enumerate(cols))
    body = ''
    for r in rows:
        body += tr_open
        for i, v in enumerate(r):
            base = tds[0] if i == 0 else (tds[1] if cols[i][1] == 'right' else tds[0].replace(' data-frozen="start"', ''))
            base = re.sub(r'(<td[^>]*>).*(</td>)', r'\1\2', base, flags=re.S)
            vv = empty() if v is None else (two(*v) if isinstance(v, tuple) else _esc(v))
            body += base.replace('></td>', '>' + vv + '</td>', 1)
        body += '</tr>'
    t = tbl.replace(thead, thead[:thead.find('<tr')] + re.match(r'<tr[^>]*>', thead[thead.find('<tr'):]).group(0) + head + '</tr></thead>', 1)
    _, tb_old = _first(t, r'<tbody')
    t = t.replace(tb_old, tb_old[:tb_old.find('<tr')] + body + '</tbody>', 1)
    return sa.replace(tbl, t, 1)


# ------------------------------------------------------------------ form
def _field_src(kind, disabled=False):
    F = _tpl('form')
    marks = {('select', False): ('>Kategori<span', 'mantine-Select-root'), ('select', True): ('>Jabatan<span', 'mantine-Select-root'),
             ('text', False): ('>Nama<span', 'mantine-TextInput-root'), ('text', True): ('>No HP<span', 'mantine-TextInput-root'),
             ('autocomplete', False): ('>Outlet<span', 'mantine-Select-root'), ('autocomplete', True): ('>Nama customer<span', 'mantine-Autocomplete-root'),
             ('number', False): ('>Total biaya<span', 'mantine-NumberInput-root'), ('date', False): ('>Tanggal<span', 'mantine-DateInput-root'),
             ('textarea', False): ('>Catatan<span', 'mantine-Textarea-root')}
    mk, cls = marks[(kind, disabled)]
    _, e = _enclosing(F, mk, 'div', lambda x: cls in x[:200])
    i = F.find(e) + len(e)
    if F.startswith('<input type="hidden"', i):
        e += _elem_at(F, i)
    return e


def field(kind, label, placeholder='', value='', required=True, disabled=False, description=None, options=None):
    """kind: select | text | autocomplete | number | date | textarea. Label 600 + '*' merah kalau required.
    options (select): pilihan dropdown, mis. ['Semua status', 'Menunggu approval', 'Ditolak']; tanpa options dropdown
    hanya berisi placeholder "Semua ..." dan nilai sekarang. date: nilai/placeholder berisi '–' membuka DateRangePicker,
    selain itu kalender satu tanggal."""
    e = _uniq(_field_src(kind, disabled and kind in ('select', 'text', 'autocomplete')))
    e = re.sub(r'(mantine-InputWrapper-label[^>]*>)[^<]*', lambda m: m.group(1) + _esc(label), e, count=1)
    if not required:
        e = re.sub(r'<span class="m_78a94662[^"]*"[^>]*> \*</span>', '', e).replace(' data-required="true"', '').replace(' required=""', '')
    desc = re.search(r'<p class="[^"]*mantine-InputWrapper-description[^"]*"[^>]*>[^<]*</p>', _tpl('form')).group(0)
    e = re.sub(r'<p class="[^"]*mantine-InputWrapper-description[^"]*"[^>]*>[^<]*</p>', '', e)
    if description:
        e = re.sub(r'(</label>)', lambda m: m.group(1) + _uniq(_set_text(desc, description)), e, count=1)
    tag = 'textarea' if kind == 'textarea' else 'input'
    m = re.search(r'<%s [^>]*class="[^"]*mantine-Input-input[^"]*"[^>]*>' % tag, e)
    t = m.group(0)
    t2 = re.sub(r' placeholder="[^"]*"', '', t)
    t2 = t2.replace(f'<{tag} ', f'<{tag} placeholder="{placeholder}" ', 1) if placeholder else t2
    if tag == 'input':
        t2 = re.sub(r' value="[^"]*"', f' value="{value}"', t2) if ' value="' in t2 else t2.replace('<input ', f'<input value="{value}" ', 1)
    e = e.replace(t, t2, 1)
    if tag == 'textarea' and value:
        e = re.sub(r'(<textarea[^>]*>)(</textarea>)', lambda mm: mm.group(1) + _esc(value) + mm.group(2), e, count=1)
    if kind == 'select' and options:
        e = _with_options(e, options)
    return e


def fields_row(*fields):
    """Dua field berdampingan (SimpleGrid 2 kolom asli form)."""
    F = _tpl('form')
    _, g = _enclosing(F, '>Jabatan<', 'div', lambda x: 'mantine-SimpleGrid-root' in x[:120])
    st_i = F.rfind('<style data-mantine-styles="inline">', 0, F.find(g))
    st = F[st_i:F.find(g)]
    open_g = re.match(r'<div[^>]*>', g).group(0)
    return _uniq(st + open_g + '{{F}}</div>').replace('{{F}}', ''.join(fields))


def segmented(label, options, active=0, required=True):
    """SegmentedControl dengan label (misalnya pilihan DPF/DPL)."""
    F = _tpl('form')
    _, lab = _enclosing(F, '>Bukti penyerahan<', 'label')
    _, seg = _first(F, r'<div class="[^"]*mantine-SegmentedControl-root')
    ctrls = [_elem_at(seg, m.start()) for m in re.finditer(r'<div class="[^"]*mantine-SegmentedControl-control', seg)]
    on, off = ctrls[0], ctrls[1]
    out = ''
    for i, o in enumerate(options):
        c = on if i == active else off
        # id/for per opsi dibuat unik (sebelum v1.2 opsi ke-3 dst. memakai id yang sama)
        c = re.sub(r'(\s(?:id|for)=")([^"]+)"', lambda m, i=i: f'{m.group(1)}{m.group(2)}-o{i}"', c)
        out += re.sub(r'(mantine-SegmentedControl-innerLabel"[^>]*>)[^<]*', lambda m: m.group(1) + _esc(o), c, count=1)
    head = seg[:seg.find(ctrls[0])]
    # Indikator (FloatingIndicator) di template berukuran px tetap dari tangkapan 2 opsi, opsi pertama aktif.
    # Lebar = 1/n lebar kontrol (dikurangi padding 4 px kiri-kanan), geser 100% lebarnya per opsi (sebelum v1.1.0: salah untuk ≥ 3 opsi dan active > 0).
    head = re.sub(r'transform: translateY\(4px\) translateX\([^)]*\); width: [\d.]+px;',
                  f'transform: translateY(4px) translateX(calc(4px + {active} * 100%)); width: calc((100% - 8px) / {len(options)});', head, count=1)
    assert 'width: calc((100% - 8px)' in head, 'segmented: style indikator di template berubah, sesuaikan regex'
    lab2 = re.sub(r'(<label[^>]*>)[^<]*', lambda m: m.group(1) + _esc(label), lab, count=1)
    if not required:
        lab2 = re.sub(r'<span class="m_78a94662[^"]*"[^>]*> \*</span>', '', lab2)
    return _uniq(stack(lab2 + head + out + '</div>', gap='xs'))



_BADGE_BG = '--mantine-color-warning-light'


def timeline(steps):
    """Stepper vertikal (Mantine Timeline, dari template dt-approval-workflow) untuk progres approval atau riwayat berurutan.
    steps: [(state, judul, badge, baris1, baris2)]; state 'done' (lewat, garis biru), 'now' (sedang berjalan), 'todo' (belum).
    badge: None atau (label, warna) dengan warna success/warning/critical/info/neutral. baris2 boleh None.
    Contoh: timeline([('done', 'Diajukan', None, 'KEVIN YOHAN (L250446)', '2 Des 2026, 08.53'),
                      ('done', 'ASM', ('Disetujui', 'success'), 'DEWI ANGGRAINI (L250300)', '2 Des 2026, 11.25'),
                      ('now', 'NSM', ('Menunggu', 'warning'), 'HENDRA KUSUMA (L100005)', 'Sejak 2 Des 2026 · idle 2 hari'),
                      ('todo', 'FIC', None, 'ERIYANTO (L250345)', None)])"""
    T = _tpl('dt-approval-workflow')
    _, root = _first(T, r'<div class="[^"]*mantine-Timeline-root')
    its = [m.start() for m in re.finditer(r'<div class="[^"]*mantine-Timeline-item"', root)]
    head, item = root[:its[0]], _elem_at(root, its[2])  # item 3: judul + badge + dua baris
    out = ''
    for state, title, bd, l1, l2 in steps:
        if state not in ('done', 'now', 'todo'):
            raise ValueError(f"state '{state}' tidak dikenal. Pilihan: done, now, todo")
        it = item.replace(' data-active="true"', '').replace(' data-line-active="true"', '')
        if state != 'todo':
            it = it.replace('mantine-Timeline-item"', 'mantine-Timeline-item"' + (' data-line-active="true"' if state == 'done' else '') + ' data-active="true"', 1)
            it = it.replace('data-align="left"', 'data-align="left" data-active="true"', 1)
        it = it.replace('>Persetujuan Finance<', f'>{_esc(title)}<', 1)
        if bd:
            it = it.replace('>Perlu tindakan<', f'>{_esc(bd[0])}<', 1).replace(_BADGE_BG, f'--mantine-color-{bd[1]}-light').replace(
                '--mantine-color-warning-light-color', f'--mantine-color-{bd[1]}-light-color')
        else:
            b0 = it.find('<div class="m_347db0ec mantine-Badge-root')
            it = it.replace(_elem_at(it, b0), '', 1)
        it = it.replace('>Menunggu keputusan Anda<', f'>{_esc(l1)}<', 1)
        k = it.find('>Sejak 13 Sep 2026, 09.00<')
        if l2:
            it = it.replace('>Sejak 13 Sep 2026, 09.00<', f'>{_esc(l2)}<', 1)
        else:
            pi = it.rfind('<p class', 0, k)
            it = it[:pi] + it[it.find('</p>', pi) + 4:]
        out += it
    return _uniq(head + out + '</div>')

def dropzone(label, hint='PNG, JPG, GIF atau PDF, maksimal 5 MB', required=True):
    F = _tpl('form')
    _, lab = _enclosing(F, '>Foto penyerahan<span', 'label')
    _, dz = _enclosing(F, 'aria-label="Foto penyerahan"', 'div', lambda x: 'mantine-Dropzone-root' in x[:200])
    lab2 = re.sub(r'(<label[^>]*>)[^<]*', lambda m: m.group(1) + _esc(label), lab, count=1)
    if not required:
        lab2 = re.sub(r'<span class="m_78a94662[^"]*"[^>]*> \*</span>', '', lab2)
    dz = dz.replace('aria-label="Foto penyerahan"', f'aria-label="{label}"').replace('PNG, JPG, GIF atau PDF, maksimal 5 MB', hint)
    return _uniq(stack(lab2 + dz, gap='xs'))


def form_card(title, *children):
    """Card form ber-fieldset (judul 16/700, field berjarak 16px)."""
    F = _tpl('form')
    _, c = _enclosing(F, '>Supplier<', 'div', lambda e: 'mantine-Card-root' in e[:200])
    _, fs = _first(c, r'<fieldset')
    _, st = _first(fs, r'<div class="m_6d731127 mantine-Stack-root"')
    new_fs = fs.replace(st, re.match(r'<div[^>]*>', st).group(0) + ''.join(children) + '</div>', 1)
    new_fs = re.sub(r'(mantine-Fieldset-legend[^>]*><span[^>]*>)[^<]*', lambda m: m.group(1) + _esc(title), new_fs, count=1)
    return c.replace(fs, new_fs, 1)


def accordion(items):
    """Accordion asli (item berulang di form, atau detail yang bisa dibuka). items: [(judul_kecil, judul, html_isi)]; item pertama terbuka."""
    F = _tpl('form')
    _, acc = _first(F, r'<div class="m_9bdbb667 mantine-Accordion-root')
    _, item = _first(acc, r'<div class="[^"]*mantine-Accordion-item')
    _, content = _first(item, r'<div class="m_4ba554d4 mantine-Accordion-content')
    out = ''
    for small, big, body in items:
        it = item.replace(content, re.match(r'<div[^>]*>', content).group(0) + body + '</div>', 1)
        it = it.replace('>Customer 1<', '>' + _esc(small) + '<', 1).replace('>Belum diisi<', '>' + _esc(big) + '<', 1)
        out += _uniq(it)
    return acc[:acc.find(item)] + out + '</div>'


# ------------------------------------------------------------------ web-dashboard-template v1.4
def _svg16(name):
    if not name:
        return None
    return re.sub(r'(width|height)="\d+"', r'\1="16"', icon(name), count=2)


def _set_btn(btn, label, ic):
    btn = re.sub(r'(mantine-Button-label"[^>]*>)[^<]*(<)', lambda m: m.group(1) + _esc(label) + m.group(2), btn, count=1)
    sec = re.search(r'<span class="[^"]*mantine-Button-section" data-position="left">(<svg.*?</svg>)</span>', btn, flags=re.S)
    if sec:
        btn = btn.replace(sec.group(1), _svg16(ic), 1) if ic else btn.replace(sec.group(0), '', 1).replace(' data-with-left-section="true"', '', 1)
    return btn


def page_toolbar(actions, id_='semua-aksi'):
    """PageToolbar web-dashboard-template: alat untuk seluruh halaman (impor, cetak, unduh template) di bawah header.
    actions: [(label, ikon_tabler)] atau (label, ikon, 'critical') untuk aksi destruktif (selalu terakhir, light merah)
    atau (label, ikon, 'disabled', alasan). Tanpa primary; Ekspor daftar tetap di toolbar data, bukan di sini.
    Desktop: baris tombol default (membungkus, tidak disembunyikan). HP: satu tombol "Semua aksi (n)" membuka sheet;
    satu aksi saja tampil apa adanya. Mengembalikan (html, overlay). Letakkan html DI ANTARA header dan stack isi,
    bukan di dalam stack: komponen ini membawa margin bawah 16 sendiri (header -> toolbar 16, toolbar -> isi 16):
        main = header(...) + pt + stack(...)"""
    acts = [tuple(a) + (None, None)[:4 - len(a)] if len(a) < 4 else tuple(a) for a in actions]
    acts = sorted(acts, key=lambda a: a[2] == 'critical')
    cat, sheet = _cat('PageToolbar (aksi'), _cat('PageToolbar sheet HP')
    _, grp = _first(cat, r'<div class="[^"]*mantine-Group-root mantine-visible-from-sm"')
    base = _elem_at(grp, grp.find('<button'))
    sb = [_elem_at(sheet, m.start()) for m in re.finditer(r'<div class="m_6d731127 mantine-Stack-root"[^>]*><button', sheet)]
    s_norm, s_dis, s_crit = sb[0], next(x for x in sb if 'data-disabled="true"' in x), next(x for x in sb if 'data-variant="light"' in x)
    desk = ''
    for label, ic, kind, why in acts:
        if kind == 'critical':
            b = _elem_at(s_crit, s_crit.find('<button')).replace(' data-block="true"', '').replace(' justify="flex-start"', '')
        elif kind == 'disabled':
            b = _elem_at(s_dis, s_dis.find('<button')).replace(' data-block="true"', '').replace(' justify="flex-start"', '')
            b = b.replace('<button ', f'<button title="{_esc(why or "")}" ', 1)
        else:
            b = base
        desk += _uniq(_set_btn(b, label, ic))
    desk = re.match(r'<div[^>]*>', grp).group(0) + desk + '</div>'
    _, mob = _first(cat, r'<div class="mantine-hidden-from-sm"')
    if len(acts) == 1:
        mob = '<div class="mantine-hidden-from-sm">' + _uniq(re.sub(r'<button ', '<button data-block="true" ', desk[desk.find('<button'):desk.rfind('</div>')], count=1)) + '</div>'
        overlay = ''
    else:
        mob = mob.replace('data-proto-open="semua-aksi"', f'data-proto-open="{id_}"').replace('Semua aksi (3)', f'Semua aksi ({len(acts)})')
        items, div = '', re.search(r'<div class="[^"]*mantine-Divider-root[^>]*></div>', sheet).group(0)
        for k, (label, ic, kind, why) in enumerate(acts):
            src = s_crit if kind == 'critical' else s_dis if kind == 'disabled' else s_norm
            it = _set_btn(src, label, ic)
            if kind == 'disabled':
                it = re.sub(r'(<p [^>]*>)[^<]*(</p>)', lambda m: m.group(1) + _esc(why or '') + m.group(2), it, count=1)
            if kind == 'critical' and (k == 0 or acts[k - 1][2] != 'critical'):
                items += div
            items += _uniq(it)
        _, lst = _first(sheet, r'<div class="m_6d731127 mantine-Stack-root"[^>]*><div class="m_6d731127 mantine-Stack-root"[^>]*><button')
        overlay = sheet.replace(lst, re.match(r'<div[^>]*>', lst).group(0) + items + '</div>', 1).replace('data-proto-modal="semua-aksi"', f'data-proto-modal="{id_}"')
        overlay = _uniq(overlay)
    wrap = re.match(r'<div[^>]*>', cat).group(0)
    return wrap + desk + mob + '</div>', overlay


def read_only_notice(message=None):
    """ReadOnlyNotice: sekali di bawah header untuk peran yang hanya melihat; aksi yang tak bisa dipakai disembunyikan."""
    h = _uniq(_cat('ReadOnlyNotice'))
    if message:
        h = re.sub(r'(mantine-Alert-label">)[^<]*', lambda m: m.group(1) + _esc(message), h, count=1)
    return h


def offline_banner():
    """OfflineBanner: banner pertama di isi halaman saat offline (form autosave)."""
    return _uniq(_cat('OfflineBanner'))


def autosave_status(kind='saved'):
    """AutosaveStatus: 'saving' | 'saved' | 'error'. Letaknya di kiri baris aksi, Ajukan di kanan (form_actions)."""
    key = {'saving': 'AutosaveStatus menyimpan', 'saved': 'AutosaveStatus tersimpan', 'error': 'AutosaveStatus gagal'}
    if kind not in key:
        raise ValueError('autosave_status: saving | saved | error')
    return _uniq(_cat(key[kind]))


def form_actions(left, *buttons):
    """Baris aksi form autosave (template autosave-form): status kiri (autosave_status(), kosong '' sebelum simpan
    pertama), tombol kanan, satu baris juga di HP. Taruh sebagai anak TERAKHIR form_card: jarak dari field terakhir
    jadi 24 (16 gap + 8), tanpa Divider (Rules 44). Header form memakai meta "Isian tersimpan otomatis di perangkat
    ini sampai diajukan." Jangan ada tombol "Simpan draft" di form autosave."""
    g = group(left, group(*buttons, gap='sm', wrap='nowrap'), justify='space-between', wrap='nowrap')
    return g.replace('<div class="m_4081bf90 mantine-Group-root" style="', '<div class="m_4081bf90 mantine-Group-root" style="margin-top: var(--mantine-spacing-xs); ', 1)


def error_state(kind='404', title=None, description=None, action=None):
    """ErrorState untuk satu record: '404' tidak ditemukan, '403' tanpa akses (Minta akses), '500' gagal dimuat (Coba lagi).
    Tanpa tab dan aksi halaman; header tetap menyisakan jalan kembali."""
    key = {'404': 'ErrorState 404', '403': 'ErrorState 403', '500': 'ErrorState 500'}
    if kind not in key:
        raise ValueError('error_state: 404 | 403 | 500')
    h = _uniq(_cat(key[kind]))
    if title:
        h = re.sub(r'(mantine-EmptyState-title"[^>]*>)[^<]*', lambda m: m.group(1) + _esc(title), h, count=1)
    if description:
        h = re.sub(r'(mantine-EmptyState-description"[^>]*>)[^<]*', lambda m: m.group(1) + _esc(description), h, count=1)
    if action:  # label tombol (404: "Kembali ke <daftar>", 403: "Minta akses", 500: "Coba lagi")
        h = re.sub(r'(mantine-Button-label"[^>]*>)[^<]*', lambda m: m.group(1) + _esc(action), h, count=1)
    return h


# ------------------------------------------------------------------ kondisi data (v1.5.0)
# Penanda nilai yang sedang dimuat: tulis SKELETON sebagai nilai di data_list / summary / simple_table / teks,
# page() menggantinya dengan Skeleton katalog ("Detail memuat": label tetap, nilai jadi bar).
SKELETON = '§SK§'
STATE_LABELS = {'memuat': 'Memuat', 'kosong': 'Kosong', 'tanpa-hasil': 'Tanpa hasil', 'gagal': 'Gagal',
                '404': 'Tidak ditemukan', '403': 'Tanpa akses', 'hanya-lihat': 'Hanya lihat', 'offline': 'Offline'}
DEFAULT_STATES = ('kosong', 'gagal')  # v1.5.0: memuat hanya bila user story/PRD memintanya


def _skeleton_bar():
    c = _cat('Detail memuat')
    i = c.find('<div class="" style="align-items: center')
    # Lebar tetap 8rem (bukan 55%): di dalam Group/DataList yang flex, persen membuat bar selebar nol.
    return _elem_at(c, i).replace('--skeleton-width: 55%', '--skeleton-width: calc(8rem * var(--mantine-scale))')


def _apply_skeleton(html):
    if SKELETON not in html:
        return html
    bar = _skeleton_bar()
    # Elemen teks yang hanya berisi penanda diganti baris skeleton (block, selebar induk); di sel tabel, isi sel saja.
    for _ in range(3):
        html = re.sub(r'<(p|span|h\d)\b[^>]*>\s*' + SKELETON + r'\s*</\1>', bar, html)
    return html.replace(SKELETON, bar)


def with_states(name, fn, states=DEFAULT_STATES):
    """Halaman + varian kondisinya dalam satu dict untuk bundle. fn(state) mengembalikan (title, menu, main, overlays);
    state None = happy path, lalu tiap nama di states ('memuat', 'kosong', 'tanpa-hasil', 'gagal', '404', '403',
    'hanya-lihat', 'offline'). Nama file varian: <nama>-<state>.html, mis. index-memuat.html; pratinjau menampilkan
    pilihan Kondisi untuk halaman yang punya varian. Default: kosong, gagal (aturan SKILL.md langkah 3); 'memuat' hanya bila diminta."""
    assert name.endswith('.html'), 'with_states: nama halaman harus .html'
    bad = [x for x in states if x not in STATE_LABELS]
    assert not bad, f'with_states: kondisi {bad} tidak dikenal. Pilihan: {", ".join(STATE_LABELS)}'
    out = {name: fn(None)}
    for st in states:
        out[f'{name[:-5]}-{st}.html'] = fn(st)
    return out


# ------------------------------------------------------------------ overlay
# Rules 27 (mantine-themes docs/rules/overlays.md): xl 780 px = batas maksimal; theme memotong size di atasnya.
MODAL_SIZES = {'xs': '320 px, konfirmasi', 'sm': '380 px, konfirmasi (ConfirmDialog)', 'md': '440 px, form 1-5 field/pilihan/info',
               'lg': '620 px, form 2 kolom/tabel kecil', 'xl': '780 px, BATAS MAKSIMAL'}


MODAL_PX = [('sm', 380), ('md', 440), ('lg', 620), ('xl', 780)]


def _table_px(t):
    """Perkiraan lebar tabel: per kolom, teks terpanjang (satu baris) x ±7,5 px + padding sel."""
    cols = {}
    for tr in re.findall(r'<tr[ >].*?</tr>', t, flags=re.S):
        for i, cell in enumerate(re.findall(r'<t[hd][ >].*?</t[hd]>', tr, flags=re.S)):
            segs = [x.strip() for x in re.split(r'<[^>]+>', cell) if x.strip()]
            w = max((len(html.unescape(x)) for x in segs), default=1) * 7.5 + 24 + (16 if 'mantine-Badge' in cell else 0)
            cols[i] = max(cols.get(i, 0), w)
    return sum(cols.values())


def _modal_auto_size(body):
    """Pilih size Modal dari isi: lebar konten yang dibutuhkan, bukan satu ukuran untuk semua."""
    b = str(body)
    if not b.startswith('<') or not re.search(r'<(table|dl|input|textarea|div class="[^"]*mantine-(Grid|SimpleGrid|Timeline|Tabs))', b):
        return 'sm'  # hanya teks: konfirmasi
    floor = 'lg' if (re.search(r'mantine-(Grid|SimpleGrid)-root', b) or '__pairs' in b) else 'md'
    need = max([float(x) * 16 for x in re.findall(r'min-width:\s*calc\(([\d.]+)rem', b)] + [0])
    need = max([need] + [_table_px(t) for t in re.findall(r'<table[ >].*?</table>', b, flags=re.S)])
    need += 32 + 2  # padding body Modal + border
    order = [k for k, _ in MODAL_PX]
    fit = next((k for k, px in MODAL_PX if px >= need), None)
    if fit is None:
        print(f'PERINGATAN modal: isi butuh ±{round(need)} px > xl 780 px. Rules 27: tabel lebar/banyak kolom bukan untuk modal; '
              'pindahkan ke halaman sendiri atau Drawer samping, atau kurangi kolom.', file=sys.stderr)
        fit = 'xl'
    return max(floor, fit, key=order.index)


def modal(id_, title, body, buttons, size='auto'):
    """Dialog. Dibuka tombol ber-open=id_. body: html; buttons: html tombol (pakai close=True).
    size: 'auto' (dari isi) atau xs/sm/md/lg/xl, lihat MODAL_SIZES (maks xl, Rules 27). Di HP tetap bottom sheet lebar penuh.
    Jarak (Rules 12/44, sama dengan ConfirmDialog): antarelemen isi 16 (md), isi -> baris tombol 24 (lg), antartombol 12 (sm)."""
    if size == 'auto':
        size = _modal_auto_size(body)
        if size == 'sm' and len(re.findall(r'<button', buttons)) == 1 and '>Tutup<' in buttons:
            size = 'md'  # Rules 27: info (hanya Tutup) md; sm hanya untuk konfirmasi
    if size not in MODAL_SIZES:
        raise ValueError(f'size modal "{size}" tidak ada. Pilihan: auto, ' + ', '.join(f'{k} ({v})' for k, v in MODAL_SIZES.items()))
    m = _cat('Modal').replace('modal-ajukan', id_)
    var = f'var(--modal-size-{size})'
    # data-centered: dialog di tengah layar desktop, sama dengan ConfirmDialog dan SheetModal katalog (v1.5.0).
    # Di HP tetap bottom sheet (MOBILE_CSS memakai !important pada Modal-inner).
    m = _rep(m, 'class="m_9df02822 mantine-Modal-root"', f'class="m_9df02822 mantine-Modal-root" data-size="{size}" data-centered="true"')
    m = _rep(m, 'style="--modal-radius:1rem;', f'style="--modal-size:{var};--modal-radius:1rem;')
    m = _rep(m, '>Ajukan entertainment<', '>' + _esc(title) + '<')
    s, p = _enclosing(m, 'Pengajuan akan dikirim ke SM', 'p')
    b = str(body) if str(body).startswith('<') else text(body)
    if not b.lstrip().startswith('<div class="m_6d731127 mantine-Stack-root"'):
        b = stack(b)  # antarelemen isi 16 (md)
    m = _cut(m, s, p, b)
    # isi -> baris tombol 24 (lg), seperti ConfirmDialog dan aksi form (Rules 44); antartombol tetap sm (12)
    m = _rep(m, 'class="m_5df29311 mantine-Modal-body" id="' + id_ + '-dialog-body"><div style="--stack-gap:var(--mantine-spacing-md);',
             'class="m_5df29311 mantine-Modal-body" id="' + id_ + '-dialog-body"><div style="--stack-gap:var(--mantine-spacing-lg);')
    if len(re.findall(r'<button', buttons)) == 1 and '>Tutup<' in buttons:  # sheet informasi: tanpa Tutup di HP
        buttons = _add_class(buttons, 'proto-hide-below-sm')
    return _rep(m, '<!-- Salin Button default (Batal) lalu Button primer (Ajukan) dari katalog, beri atribut data-proto-close -->', buttons)


def drawer_filter(fields, id_='drawer-filter', title='Filter'):
    """Drawer filter kanan, field satu kolom. fields: html field (pakai field(..., required=False))."""
    L = _tpl('list')
    d = L[L.find('<div data-proto-modal="drawer-filter"'):L.find('\n<script>')]
    _, pf = _first(d, r'<div class="DataToolbar-module__\w+__panelFields')
    d = d.replace(pf, re.match(r'<div[^>]*>', pf).group(0) + ''.join(fields) + '</div>', 1)
    d = d.replace('data-proto-modal="drawer-filter"', f'data-proto-modal="{id_}"').replace('>Filter</h2>', f'>{_esc(title)}</h2>')
    # Reset + Terapkan: antartombol 12 (sm), Rules 12 "Antar tombol dalam satu baris"
    _, ft = _first(d, r'<div class="DataToolbar-module__\w+__panelFooter')
    d = d.replace(ft, ft.replace('var(--mantine-spacing-xs)', 'var(--mantine-spacing-sm)'), 1)
    return d


# ------------------------------------------------------------------ halaman
CONTROLS_JS = r"""
<script>
/* Pharos Beacon v1.5.0: kontrol interaktif ala web-dashboard-template.
   Select (dropdown opsi), SegmentedControl (indikator bergeser), pilihan Tampilan tabel/kartu, DateRangePicker
   (dialog preset + 2 bulan di desktop, sheet chip + 1 bulan di HP), DateInput (kalender popover), chip filter aktif. */
(function () {
  var MON = ['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember'];
  var MS = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
  function d0(d) { return new Date(d.getFullYear(), d.getMonth(), d.getDate()); }
  var TODAY = d0(new Date());
  function same(a, b) { return !!a && !!b && a.getTime() === b.getTime(); }
  function addD(d, n) { return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n); }
  function addM(d, n) { return new Date(d.getFullYear(), d.getMonth() + n, 1); }
  function fmt(d) { return d.getDate() + ' ' + MS[d.getMonth()] + ' ' + d.getFullYear(); }
  function fmtRange(a, b) {
    if (same(a, b)) return fmt(a);
    if (a.getFullYear() === b.getFullYear()) {
      if (a.getMonth() === b.getMonth()) return a.getDate() + ' – ' + fmt(b);
      return a.getDate() + ' ' + MS[a.getMonth()] + ' – ' + fmt(b);
    }
    return fmt(a) + ' – ' + fmt(b);
  }
  function days(a, b) { return Math.round((b - a) / 864e5) + 1; }
  function mi(s) { s = (s || '').slice(0, 3).toLowerCase(); for (var i = 0; i < 12; i++) if (MS[i].slice(0, 3).toLowerCase() === s) return i; return -1; }
  /* "11 Nov – 10 Des 2026", "Nov – Des 2026", "5 Des 2026", "05/12/2026" */
  function parsePart(p, yDef, end) {
    p = p.trim(); var m;
    if ((m = p.match(/^(\d{1,2})\/(\d{1,2})\/(\d{4})$/))) return new Date(+m[3], m[2] - 1, +m[1]);
    if ((m = p.match(/^(\d{1,2})?\s*([A-Za-z]{3,})\s*(\d{4})?$/))) {
      var mo = mi(m[2]); if (mo < 0) return null; var y = m[3] ? +m[3] : yDef; if (!y) return null;
      if (m[1]) return new Date(y, mo, +m[1]);
      return end ? new Date(y, mo + 1, 0) : new Date(y, mo, 1);
    }
    if ((m = p.match(/^(\d{1,2})$/))) return { day: +m[1] };
    return null;
  }
  function parseRange(t) {
    if (!t) return null; var p = t.split(/\s[–-]\s/);
    var yr = (t.match(/(\d{4})\s*$/) || [])[1];
    if (p.length === 1) { var d = parsePart(p[0], yr ? +yr : 0); return d && d.getTime ? [d, d] : null; }
    var b = parsePart(p[1], yr ? +yr : 0, true); if (!b || !b.getTime) return null;
    var a = parsePart(p[0], b.getFullYear(), false);
    if (a && a.day) a = new Date(b.getFullYear(), b.getMonth(), a.day);
    if (!a || !a.getTime) return null;
    if (b > TODAY) b = TODAY; if (a > b) a = b;
    return [a, b];
  }
  var PRESETS = [
    ['Hari ini', function () { return [TODAY, TODAY]; }],
    ['Kemarin', function () { var y = addD(TODAY, -1); return [y, y]; }],
    ['7 hari terakhir', function () { return [addD(TODAY, -6), TODAY]; }],
    ['30 hari terakhir', function () { return [addD(TODAY, -29), TODAY]; }],
    ['90 hari terakhir', function () { return [addD(TODAY, -89), TODAY]; }],
    ['Bulan ini', function () { return [new Date(TODAY.getFullYear(), TODAY.getMonth(), 1), TODAY]; }],
    ['Bulan lalu', function () { return [addM(TODAY, -1), new Date(TODAY.getFullYear(), TODAY.getMonth(), 0)]; }],
    ['Tahun ini', function () { return [new Date(TODAY.getFullYear(), 0, 1), TODAY]; }]
  ];
  function preset(label) { for (var i = 0; i < PRESETS.length; i++) if (PRESETS[i][0] === label) return PRESETS[i][1](); return null; }
  function setDis(el, on) { if (!el) return; if (on) { el.setAttribute('disabled', ''); el.setAttribute('data-disabled', 'true'); } else { el.removeAttribute('disabled'); el.removeAttribute('data-disabled'); } }
  function attr(el, k, on) { if (on) el.setAttribute(k, 'true'); else el.removeAttribute(k); }
  function setText(el, s) { if (el) el.textContent = s; }

  /* ---------------- kalender (markup Mantine DatePicker dari katalog) ---------------- */
  var TPL = document.getElementById('proto-day-tpl');
  function renderCal(cal, st) {
    if (!TPL) return;
    var months = cal.querySelectorAll('[data-month-level]');
    var lastMonth = addM(st.base, months.length - 1);
    months.forEach(function (mEl, i) {
      var m = addM(st.base, i), y = m.getFullYear(), mo = m.getMonth();
      setText(mEl.querySelector('.mantine-DatePicker-calendarHeaderLevel'), MS[mo] + ' ' + y);
      var prev = mEl.querySelector('[data-direction="previous"]'), next = mEl.querySelector('[data-direction="next"]');
      if (next) setDis(next, st.max && lastMonth >= new Date(st.max.getFullYear(), st.max.getMonth(), 1));
      if (prev) setDis(prev, false);
      var tb = mEl.querySelector('.mantine-DatePicker-monthTbody'); tb.innerHTML = '';
      var first = new Date(y, mo, 1), off = first.getDay(), dim = new Date(y, mo + 1, 0).getDate();
      var rows = Math.ceil((off + dim) / 7), cur = addD(first, -off);
      for (var r = 0; r < rows; r++) {
        var tr = document.createElement('tr'); tr.className = 'mantine-DatePicker-monthRow';
        for (var c = 0; c < 7; c++, cur = addD(cur, 1)) {
          var td = TPL.content.firstElementChild.cloneNode(true), b = td.querySelector('button');
          var outside = cur.getMonth() !== mo, dis = outside || (st.max && cur > st.max);
          b.textContent = cur.getDate();
          b.setAttribute('aria-label', cur.getDate() + ' ' + MON[cur.getMonth()] + ' ' + cur.getFullYear());
          b.setAttribute('data-proto-day', cur.getTime());
          attr(b, 'data-weekend', c === 0 || c === 6); attr(b, 'data-hidden', outside); setDis(b, dis);
          var s = st.start, e = st.end || st.start;
          var inR = s && cur >= s && cur <= e && !outside;
          attr(b, 'data-selected', !outside && (same(cur, s) || (st.end && same(cur, st.end))));
          attr(b, 'data-in-range', st.mode === 'range' && inR && !!st.end);
          attr(b, 'data-first-in-range', st.mode === 'range' && !!st.end && same(cur, s) && !same(s, st.end));
          attr(b, 'data-last-in-range', st.mode === 'range' && !!st.end && same(cur, st.end) && !same(s, st.end));
          b.tabIndex = same(cur, s) ? 0 : -1;
          tr.appendChild(td);
        }
        tb.appendChild(tr);
      }
    });
  }

  /* ---------------- DateRangePicker ---------------- */
  var DR = null; /* {modal, trigger, start, end, preset, base, cols, mode:'range', max} */
  function drSync() {
    var m = DR.modal;
    m.querySelectorAll('[data-proto-dr-preset]').forEach(function (p) {
      var on = p.getAttribute('data-proto-dr-preset') === (DR.preset || 'Kustom');
      if (p.classList.contains('mantine-NavLink-root')) {
        attr(p, 'data-active', on); p.setAttribute('aria-pressed', on ? 'true' : 'false');
        var ck = p.querySelector('.proto-nl-check'); if (ck) ck.hidden = !on;
      } else {
        var inp = p.querySelector('input'), lab = p.querySelector('label'); if (inp) inp.checked = on; if (lab) attr(lab, 'data-checked', on);
        var iw = p.querySelector('.mantine-Chip-iconWrapper'); if (iw) iw.hidden = !on;
      }
    });
    var sum = m.querySelector('[data-proto-dr-summary]');
    if (sum) sum.textContent = DR.start && DR.end ? fmtRange(DR.start, DR.end) + ' · ' + days(DR.start, DR.end) + ' hari' : DR.start ? fmt(DR.start) : '';
    setDis(m.querySelector('[data-proto-dr-apply]'), !(DR.start && DR.end));
    var cal = m.querySelector('[data-proto-cal]'); if (cal) renderCal(cal, DR);
  }
  function drMatch() {
    if (!(DR.start && DR.end)) return null;
    for (var i = 0; i < PRESETS.length; i++) { var r = PRESETS[i][1](); if (same(r[0], DR.start) && same(r[1], DR.end) && DR.modal.querySelector('[data-proto-dr-preset="' + PRESETS[i][0] + '"]')) return PRESETS[i][0]; }
    return null;
  }
  function drOpen(trigger) {
    var mobile = window.innerWidth < 768;
    var modal = document.querySelector('[data-proto-modal="' + (mobile ? 'proto-periode-hp' : 'proto-periode') + '"]');
    if (!modal) return;
    var label = trigger.tagName === 'INPUT' ? trigger.value : ((trigger.querySelector('.mantine-Button-label') || trigger).textContent || '');
    var r = preset(label.trim()) || parseRange(label) || PRESETS[3][1]();
    var cols = modal.querySelectorAll('[data-month-level]').length || 1;
    DR = { modal: modal, trigger: trigger, start: r[0], end: r[1], preset: preset(label.trim()) ? label.trim() : null, mode: 'range', max: TODAY, cols: cols };
    DR.preset = DR.preset || drMatch();
    DR.base = addM(DR.end, -(cols - 1));
    drSync();
    modal.hidden = false;
  }
  function drApply() {
    if (!(DR.start && DR.end)) return;
    var label = DR.preset && DR.preset !== 'Kustom' ? DR.preset : fmtRange(DR.start, DR.end);
    var t = DR.trigger;
    if (t.tagName === 'INPUT') { t.value = fmtRange(DR.start, DR.end); }
    else {
      var group = t.getAttribute('data-proto-daterange') || '';
      var all = group ? document.querySelectorAll('[data-proto-daterange="' + group + '"]') : [t];
      [].forEach.call(all, function (b) { setText(b.querySelector('.mantine-Button-label'), label); b.setAttribute('aria-label', 'Periode: ' + label); });
    }
    DR.modal.hidden = true;
  }

  /* ---------------- popover (Select, DateInput) ---------------- */
  var POP = null;
  function closePop() { if (POP) { POP.el.remove(); if (POP.anchor) POP.anchor.setAttribute('aria-expanded', 'false'); POP = null; } }
  function place(el, anchor) {
    var r = anchor.getBoundingClientRect(), h = el.offsetHeight, w = el.offsetWidth, vw = window.innerWidth, vh = window.innerHeight;
    var top = r.bottom + 8; if (top + h > vh - 8 && r.top - 8 - h > 8) { top = r.top - 8 - h; el.setAttribute('data-position', 'top'); }
    var left = Math.min(Math.max(8, r.left), vw - w - 8);
    el.style.top = top + 'px'; el.style.left = left + 'px';
  }
  var DROP_STYLE = 'background-color: var(--mantine-color-body); border-color: var(--mantine-color-default-border); --popover-border-color: var(--mantine-color-default-border); --popover-radius: var(--mantine-radius-lg); --popover-shadow: var(--mantine-shadow-sm); z-index: 400;';
  var CHECK = '<svg viewBox="0 0 10 7" fill="none" xmlns="http://www.w3.org/2000/svg" class="m_8ee53fc2 mantine-Select-optionsDropdownCheckIcon" style="width: 0.8em; min-width: 0.8em; height: 0.8em;"><path d="M4 4.586L1.707 2.293A1 1 0 1 0 .293 3.707l3 3a.997.997 0 0 0 1.414 0l5-5A1 1 0 1 0 8.293.293L4 4.586z" fill="currentColor" fill-rule="evenodd" clip-rule="evenodd"></path></svg>';
  function esc(s) { var d = document.createElement('div'); d.textContent = s; return d.innerHTML; }
  function openSelect(root) {
    var inp = root.querySelector('input.mantine-Input-input'); if (!inp || inp.disabled) return;
    if (POP && POP.anchor === inp) { closePop(); return; }
    closePop();
    var opts = null; try { opts = JSON.parse(root.getAttribute('data-proto-options') || 'null'); } catch (e) {}
    if (!opts || !opts.length) {
      opts = []; var ph = inp.getAttribute('placeholder') || '';
      if (/^Semua/.test(ph)) opts.push(ph); if (inp.value && opts.indexOf(inp.value) < 0) opts.push(inp.value);
      if (!opts.length) opts.push(ph || 'Pilih');
    }
    var cur = inp.value || (/^Semua/.test(inp.getAttribute('placeholder') || '') ? inp.getAttribute('placeholder') : '');
    var el = document.createElement('div');
    el.className = 'm_38a85659 mantine-Popover-dropdown m_88b62a41 mantine-Select-dropdown';
    el.setAttribute('data-fixed', 'true'); el.setAttribute('data-position', 'bottom'); el.setAttribute('role', 'presentation');
    el.style.cssText = DROP_STYLE + ' --combobox-option-fz: var(--mantine-font-size-sm); --combobox-option-padding: var(--combobox-option-padding-sm); width: ' + inp.getBoundingClientRect().width + 'px;';
    el.innerHTML = '<div class="m_b2821a6e mantine-Select-options" role="listbox" style="max-height: calc(13.75rem * var(--mantine-scale)); overflow-y: auto;">' + opts.map(function (o) {
      var on = o === cur;
      return '<div class="pharos-vDX7gq-option m_92253aa5 mantine-Select-option m_390b5f4" data-combobox-option="true" data-reverse="true" role="option" aria-selected="' + on + '"' + (on ? ' data-checked="true"' : '') + ' style="--pharos-combobox-option-hover-bg: light-dark(#f0fbff, rgba(42, 135, 206, 0.1));"><span>' + esc(o) + '</span>' + (on ? CHECK : '') + '</div>';
    }).join('') + '</div>';
    document.body.appendChild(el); place(el, inp);
    inp.setAttribute('aria-expanded', 'true');
    POP = { el: el, anchor: inp, kind: 'select', root: root };
    el.addEventListener('click', function (e) {
      var o = e.target.closest('[role="option"]'); if (!o) return;
      var v = o.textContent;
      inp.value = (/^Semua/.test(v) && v === inp.getAttribute('placeholder')) ? '' : v;
      if (!inp.value) inp.setAttribute('placeholder', v);
      inp.dispatchEvent(new Event('change', { bubbles: true }));
      closePop();
    });
  }
  function openDate(inp) {
    if (POP && POP.anchor === inp) { closePop(); return; }
    closePop();
    var src = document.querySelector('[data-proto-modal="proto-periode-hp"] [data-proto-cal]'); if (!src) return;
    var el = document.createElement('div');
    el.className = 'm_38a85659 mantine-Popover-dropdown mantine-DateInput-dropdown';
    el.setAttribute('data-fixed', 'true'); el.setAttribute('data-position', 'bottom');
    el.style.cssText = DROP_STYLE + ' padding: var(--mantine-spacing-sm); width: max-content;';
    var cal = src.cloneNode(true); cal.querySelectorAll('[data-full-width]').forEach(function (x) { x.removeAttribute('data-full-width'); }); cal.removeAttribute('data-full-width'); el.appendChild(cal);
    document.body.appendChild(el);
    var r = parseRange(inp.value); var d = r ? r[0] : null;
    var st = { mode: 'single', start: d, end: null, base: addM(d || TODAY, 0), max: null };
    renderCal(cal, st); place(el, inp);
    POP = { el: el, anchor: inp, kind: 'date', st: st, cal: cal };
    el.addEventListener('click', function (e) {
      var nav = e.target.closest('.mantine-DatePicker-calendarHeaderControl');
      if (nav && !nav.disabled) { st.base = addM(st.base, nav.getAttribute('data-direction') === 'next' ? 1 : -1); renderCal(cal, st); return; }
      var b = e.target.closest('[data-proto-day]'); if (!b || b.disabled) return;
      var dd = new Date(+b.getAttribute('data-proto-day'));
      inp.value = /\//.test(inp.getAttribute('placeholder') || '') && !/[A-Za-z]/.test(inp.value) && inp.value
        ? ('0' + dd.getDate()).slice(-2) + '/' + ('0' + (dd.getMonth() + 1)).slice(-2) + '/' + dd.getFullYear() : fmt(dd);
      closePop();
    });
  }

  /* ---------------- SegmentedControl ---------------- */
  function segMove(root) {
    var ind = root.querySelector(':scope > .mantine-SegmentedControl-indicator');
    var act = root.querySelector(':scope > .mantine-SegmentedControl-control[data-active]');
    if (!ind || !act) return;
    ind.style.width = act.offsetWidth + 'px'; ind.style.height = act.offsetHeight + 'px';
    ind.style.transform = 'translateY(' + act.offsetTop + 'px) translateX(' + act.offsetLeft + 'px)';
    root.setAttribute('data-proto-seg-moved', '');
  }
  function segSet(root, input) {
    root.querySelectorAll(':scope > .mantine-SegmentedControl-control').forEach(function (c) {
      var on = c.contains(input); attr(c, 'data-active', on);
      var l = c.querySelector('label'); if (l) attr(l, 'data-active', on);
      var i = c.querySelector('input'); if (i) i.checked = on;
    });
    segMove(root);
  }
  function setView(v, save) {
    if (v === 'card') document.body.setAttribute('data-proto-view', 'card'); else document.body.removeAttribute('data-proto-view');
    document.querySelectorAll('[class*="DataToolbar-module__"][class*="__viewRoot"]').forEach(function (root) {
      var i = root.querySelector('input[value="' + (v === 'card' ? 'card' : 'table') + '"]'); if (i && !i.checked) segSet(root, i);
    });
    if (save) try { sessionStorage.setItem('proto-view', v); } catch (e) {}
    window.dispatchEvent(new Event('resize'));
  }
  document.addEventListener('change', function (e) {
    var i = e.target;
    if (i.classList && i.classList.contains('mantine-SegmentedControl-input')) {
      var root = i.closest('.mantine-SegmentedControl-root'); segSet(root, i);
      if (/__viewRoot/.test(root.className)) setView(i.value, true);
    }
  });
  window.addEventListener('resize', function () {
    document.querySelectorAll('[data-proto-seg-moved]').forEach(segMove);
    if (POP) closePop();
  });

  /* ---------------- klik ---------------- */
  document.addEventListener('click', function (e) {
    var t = e.target;
    if (POP && !POP.el.contains(t) && t !== POP.anchor && !(POP.root && POP.root.contains(t))) closePop();
    var dr = t.closest('[data-proto-daterange]');
    if (dr) { e.preventDefault(); drOpen(dr); return; }
    var di = t.closest('.mantine-DateInput-root input, .mantine-DatePickerInput-root input, .mantine-DateInput-root button, .mantine-DatePickerInput-root button');
    if (di) {
      var inp = di.tagName === 'INPUT' ? di : di.closest('[class*="InputWrapper-root"]').querySelector('input');
      if (inp && !inp.disabled) {
        e.preventDefault();
        if (/[–]/.test(inp.value || '') || /[–]/.test(inp.getAttribute('placeholder') || '')) drOpen(inp); else openDate(inp);
      }
      return;
    }
    var sel = t.closest('.mantine-Select-root');
    if (sel && (t.closest('input') || t.closest('.mantine-Select-section'))) { e.preventDefault(); openSelect(sel); return; }
    if (DR && DR.modal.contains(t)) {
      var p = t.closest('[data-proto-dr-preset]');
      if (p) {
        e.preventDefault();
        var name = p.getAttribute('data-proto-dr-preset'), r = preset(name);
        DR.preset = name; if (r) { DR.start = r[0]; DR.end = r[1]; DR.base = addM(DR.end, -(DR.cols - 1)); }
        drSync(); return;
      }
      var nav = t.closest('.mantine-DatePicker-calendarHeaderControl');
      if (nav && !nav.disabled) { DR.base = addM(DR.base, nav.getAttribute('data-direction') === 'next' ? 1 : -1); drSync(); return; }
      var b = t.closest('[data-proto-day]');
      if (b && !b.disabled) {
        var d = new Date(+b.getAttribute('data-proto-day'));
        if (!DR.start || DR.end) { DR.start = d; DR.end = null; }
        else if (d < DR.start) { DR.end = DR.start; DR.start = d; }
        else DR.end = d;
        DR.preset = DR.end ? (drMatch() || 'Kustom') : 'Kustom';
        var keep = DR.base; drSync(); DR.base = keep; return;
      }
      if (t.closest('[data-proto-dr-apply]')) { e.preventDefault(); drApply(); return; }
    }
    var rm = t.closest('.mantine-Pill-remove');
    if (rm) {
      var row = rm.closest('.mantine-Group-root'); rm.closest('.mantine-Pill-root').remove();
      if (row && !row.querySelector('.mantine-Pill-root')) row.hidden = true;
      return;
    }
    var bt = t.closest('button');
    if (bt && /^\s*Reset filter\s*$/.test(bt.textContent) && bt.parentElement && bt.parentElement.querySelector('.mantine-Pill-root')) {
      bt.parentElement.hidden = true; return;
    }
  }, true);
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closePop(); });
  window.addEventListener('scroll', function () { if (POP) place(POP.el, POP.anchor); }, true);

  var v = null; try { v = sessionStorage.getItem('proto-view'); } catch (e) {}
  if (v === 'card' && document.querySelector('[data-proto-view="cards"]')) setView('card', false);
})();
</script>
"""


def _daterange_overlays():
    """Dialog DateRangePicker desktop (preset kiri + 2 bulan) dan sheet HP (chip + 1 bulan) dari katalog, dengan isi kalender
    dikosongkan (digambar CONTROLS_JS) supaya ringan. Disisipkan page() saat ada tombol periode atau DateInput."""
    out = ''
    tpl = None
    for prefix, id_ in (('DateRangePicker dialog desktop', 'proto-periode'), ('DateRangePicker sheet HP', 'proto-periode-hp')):
        h = _cat(prefix)
        h = re.sub(r'data-proto-modal="[^"]*"', f'data-proto-modal="{id_}"', h, count=1)
        if tpl is None:
            for m in re.finditer(r'<td class="[^"]*mantine-DatePicker-monthCell[^"]*"[^>]*>\s*<button[^>]*>[^<]*</button>\s*</td>', h):
                if not re.search(r'data-(weekend|selected|in-range|disabled|hidden|outside)', m.group(0)):
                    tpl = re.sub(r' data-autofocus="true"', '', m.group(0)); break
        h = re.sub(r'(<tbody class="mantine-DatePicker-monthTbody"[^>]*>).*?(</tbody>)', r'\1\2', h, flags=re.S)
        h = re.sub(r'(class="m_30b26e33 mantine-DatePicker-levelsGroup")', r'\1 data-proto-cal=""', h)
        h = re.sub(r' data-active="true"', '', h)
        h = re.sub(r'<p ([^>]*aria-live="polite")', r'<p data-proto-dr-summary="" \1', h, count=1)
        for lab in ('Batal', 'Terapkan'):
            i = h.rfind(f'mantine-Button-label">{lab}<')
            j = h.rfind('<button', 0, i)
            h = h[:j] + ('<button data-proto-close=""' if lab == 'Batal' else '<button data-proto-dr-apply=""') + h[j + 7:]
        def nl(m):
            b = m.group(0); lab = re.search(r'mantine-NavLink-label">([^<]*)<', b).group(1)
            b = b.replace('<button', f'<button data-proto-dr-preset="{lab}"', 1)
            chk = ('<span class="m_690090b5 mantine-NavLink-section proto-nl-check" data-position="right" hidden>' + _svg16('check') + '</span>')
            return b[:-len('</button>')] + chk + '</button>'
        h = re.sub(r'<button[^>]*mantine-NavLink-root.*?</button>', nl, h, flags=re.S)
        def ch(m):
            b = m.group(0); lab = re.search(r'<span>([^<]*)</span></label>', b)
            b = re.sub(r' checked=""', '', b).replace(' data-checked="true"', '')
            return b.replace('<div class="m_f59ffda3', f'<div data-proto-dr-preset="{lab.group(1) if lab else ""}" class="m_f59ffda3', 1)
        h = re.sub(r'<div class="m_f59ffda3 mantine-Chip-root".*?</label></div>', ch, h, flags=re.S)
        out += h
    return out + f'<template id="proto-day-tpl">{tpl}</template>'


def page(title, active, main, overlays=''):
    """Halaman lengkap: shell asli + main. active = label menu navbar (lihat new_page.py)."""
    sys.path.insert(0, str(ROOT / 'scripts'))
    from new_page import set_active
    L = _tpl('list')
    pre = L[:L.find('<main')]
    main_open = re.match(r'<main[^>]*>', L[L.find('<main'):]).group(0)
    script = L[L.find('\n<script>'):]
    if 'data-proto-bulk-on' in main:
        script = script.replace('</body>', BULK_JS + '</body>', 1) if '</body>' in script else script + BULK_JS
    if 'TableScroll-module__' in main + overlays:
        script = script.replace('</body>', TABLE_SCROLL_JS + '</body>', 1) if '</body>' in script else script + TABLE_SCROLL_JS
    # v1.5.0: kontrol interaktif (Select, Segmented, Tampilan tabel/kartu, periode, DateInput, chip filter)
    if ('data-proto-daterange' in main + overlays or 'mantine-DateInput-root' in main + overlays) and 'proto-periode' not in overlays:
        overlays += _daterange_overlays()
    script = script.replace('</body>', CONTROLS_JS + '</body>', 1) if '</body>' in script else script + CONTROLS_JS
    html = pre + '\n<!-- ISI HALAMAN -->\n' + main_open + main + '</main>\n</div>\n' + overlays + script
    html = re.sub(r'<title>.*?</title>', f'<title>{title} | Exodus</title>', html, count=1)
    html = html.replace('<!-- ISI HALAMAN -->\n<!-- ISI HALAMAN -->', '<!-- ISI HALAMAN -->')
    html = _apply_skeleton(html)
    return set_active(html, active)


def save(path, title, active, main, overlays=''):
    """Satu halaman lepas (butuh folder assets/ di sebelahnya, atau inline_css.py). Untuk modul, pakai bundle()."""
    Path(path).write_text(page(title, active, main, overlays), encoding='utf-8')
    print('OK:', path)


MOBILE_CSS = """
/* Kaki SummaryCard: 1-2 link .more; 2 link = dua sel dipisah garis 1px seperti sel angka; satu kolom di kartu sempit */
.proto-summary-footer { display: grid; grid-template-columns: repeat(var(--proto-sf-cols, 1), minmax(0, 1fr)); gap: 1px;
  background: var(--summary-border); border-top: 1px solid var(--summary-border); }
.proto-summary-footer[data-count="2"] { --proto-sf-cols: 2; }
.proto-summary-footer > [class*="__more"] { border-top: 0; background: var(--mantine-color-body); cursor: pointer; text-decoration: none; color: inherit; }
.proto-summary-footer > [class*="__more"] svg { flex: none; color: var(--mantine-color-dimmed); }
@media (hover: hover) { .proto-summary-footer > [class*="__more"]:hover .mantine-Anchor-root { text-decoration: underline; } }
@container (max-width: 39.99rem) { .proto-summary-footer[data-count="2"] { --proto-sf-cols: 1; } }
/* Exodus Prototype Kit: pola mobile dari exodus-fe (CreateDiscountBar, StickyActionBar, BulkActionBar).
   Ukuran tombol, padding, dan tipografi lain tetap mengikuti CSS asli app. */
.proto-hide { display: none !important; }
.proto-mobile-bar { position: fixed; bottom: 0; left: var(--app-shell-navbar-offset, 0px); right: 0;
  z-index: calc(var(--app-shell-header-z-index, 100) - 1); border-radius: 0; border-top: 1px solid var(--mantine-color-default-border);
  padding: var(--mantine-spacing-sm); padding-bottom: calc(var(--mantine-spacing-sm) + env(safe-area-inset-bottom, 0px)); }
.proto-mobile-bar > .mantine-Group-root > * { flex: 1 1 0; min-width: 0; }
/* Checkbox kartu di atas link kartu: ketuk = pilih, bukan buka detail; area ketuk ±40px (cardCheckbox exodus-fe) */
.proto-card-check { position: relative; z-index: 1; display: flex; padding: var(--mantine-spacing-xs); margin: calc(var(--mantine-spacing-xs) * -1); cursor: pointer; }
.BulkActionBar-module__GGD5Zq__toolbar { border: 1px solid var(--mantine-color-default-border); }
.BulkActionBar-module__GGD5Zq__header { border-bottom-color: var(--mantine-color-default-border); display: flex; align-items: center; }
.BulkActionBar-module__GGD5Zq__header > .mantine-Group-root { width: 100%; }
.BulkActionBar-module__GGD5Zq__toolbar .mantine-Divider-root { align-self: stretch; }
@media (max-width: 61.99em) {
  .proto-hide-below-md { display: none !important; }
  body:has(.proto-mobile-bar.mantine-hidden-from-md) { padding-bottom: calc(3rem + 2 * var(--mantine-spacing-sm) + env(safe-area-inset-bottom, 0px)); }
}
@media (max-width: 47.99em) {
  .proto-hide-below-sm { display: none !important; }
  /* Modal = bottom sheet di HP (ConfirmDialog / SheetModal exodus-fe) */
  .proto-modal .mantine-Modal-inner { align-items: flex-end !important; padding: 0 !important; }
  .proto-modal .mantine-Modal-content { flex: 0 0 100% !important; max-width: 100% !important; width: 100%;
    max-height: 90dvh; border-radius: var(--mantine-radius-lg) var(--mantine-radius-lg) 0 0;
    padding-bottom: env(safe-area-inset-bottom, 0px); }
  .proto-modal .mantine-Modal-body > .mantine-Stack-root > .mantine-Group-root:last-child > .mantine-Button-root { flex: 1 1 0; }
  body:has(.proto-mobile-bar) { padding-bottom: calc(3rem + 2 * var(--mantine-spacing-sm) + env(safe-area-inset-bottom, 0px)); }
}
/* Tabel yang digeser ke samping (TableScrollContainer, termasuk kolom beku): scrollbar Mantine ScrollArea digambar React
   setelah mount, jadi tidak terekam di prototipe statis, dan viewport-nya menyembunyikan scrollbar bawaan. Akibatnya tidak ada
   tanda bisa digeser, dan di pratinjau Mobile pada layar desktop tidak ada bar untuk ditarik. Ganti dengan scrollbar native
   tipis (seperti Table.ScrollContainer type="native", mantine-themes Table.module.css) + pudar di tepi kanan selama masih ada
   kolom tersembunyi (pola tepi pudar Tabs.module.css, scroll-driven; hanya tepi akhir supaya kolom beku tidak ikut pudar). */
.mantine-TableScrollContainer-scrollContainer > .mantine-ScrollArea-viewport { scrollbar-width: thin; scrollbar-color: rgba(0, 0, 0, 0.25) transparent; }
.mantine-TableScrollContainer-scrollContainer > .mantine-ScrollArea-viewport::-webkit-scrollbar { display: block; height: 6px; }
.mantine-TableScrollContainer-scrollContainer > .mantine-ScrollArea-viewport::-webkit-scrollbar-thumb { background: rgba(0, 0, 0, 0.25); border-radius: 3px; }
/* Di dalam TableScroll (v1.5.0) tepi akhir sudah ditandai bayangan komponen; pudar kit dimatikan supaya tidak dobel. */
[class^="TableScroll-module__"][class$="__root"] .mantine-ScrollArea-viewport, [class^="TableScroll-module__"][class$="__root"] .mantine-TableScrollContainer-scrollContainer { mask-image: none !important; animation: none !important; }
/* Scrollbar TableScroll selalu tampil (repo: Table.ScrollContainer type="always"). */
[class^="TableScroll-module__"][class$="__root"] .mantine-TableScrollContainer-scrollContainer { scrollbar-width: thin; scrollbar-color: rgba(0, 0, 0, 0.25) transparent; }
/* v1.5.0 Tampilan kartu di desktop (DataToolbar viewRoot): sembunyikan tabel, tampilkan DataCardGrid */
@media (min-width: 48em) {
  body[data-proto-view="card"] [data-proto-view="table"] { display: none !important; }
  body[data-proto-view="card"] [data-proto-view="cards"].mantine-hidden-from-sm { display: block !important; }
}
.mantine-Select-root .mantine-Input-input, .mantine-DateInput-root .mantine-Input-input { cursor: pointer; }
/* Scrollbar dropdown Select setipis ScrollArea Combobox Mantine (4px, tanpa panah) */
/* scrollbar-color tema di <html> ikut diwarisi dan mematikan ::-webkit-scrollbar di Chrome, jadi kembalikan ke auto */
.mantine-Select-dropdown .mantine-Select-options { scrollbar-color: auto; scrollbar-width: auto; }
.mantine-Select-dropdown .mantine-Select-options::-webkit-scrollbar { width: 4px; height: 4px; }
.mantine-Select-dropdown .mantine-Select-options::-webkit-scrollbar-button { display: none; height: 0; }
.mantine-Select-dropdown .mantine-Select-options::-webkit-scrollbar-track { background: transparent; }
.mantine-Select-dropdown .mantine-Select-options::-webkit-scrollbar-thumb { background: light-dark(rgba(0, 0, 0, 0.3), rgba(255, 255, 255, 0.3)); border-radius: 4px; }
@supports not selector(::-webkit-scrollbar) { .mantine-Select-dropdown .mantine-Select-options { scrollbar-width: thin; } }
.mantine-DateInput-dropdown .mantine-DatePicker-levelsGroup { width: max-content; }
@property --proto-table-fade-end { syntax: "<length>"; inherits: false; initial-value: 0px; }
@keyframes proto-table-fade { 0% { --proto-table-fade-end: 2.5rem; } 85% { --proto-table-fade-end: 2.5rem; } 100% { --proto-table-fade-end: 0px; } }
@supports (animation-timeline: scroll()) {
  .mantine-TableScrollContainer-scrollContainer > .mantine-ScrollArea-viewport {
    mask-image: linear-gradient(to right, #000 calc(100% - var(--proto-table-fade-end)), transparent);
    animation: proto-table-fade linear both; animation-timeline: scroll(self inline); }
}
"""


def bundle(outdir, pages, light=True, preview=True, mobile_width=390, desktop_width=1440, menu=None, search=None, flow=None):
    """Satu prototype multi-halaman = satu artifact. pages: {'index.html': (title, active, main, overlays), 'detail.html': (...)}.
    Antarhalaman dihubungkan dengan href relatif (link/table/header/button). Menulis semua halaman + assets/exodus-mantine.css
    bersama (dengan kunci light mode), menjalankan cek, lalu mencetak daftar file untuk publish_files.
    preview=True (default): halaman app ditaruh di app/, dan index.html di akar menjadi pratinjau dengan toggle
    Desktop / Mobile / Keduanya (iframe 1440 px dan bingkai HP 390 px, navigasi di satu layar ikut ke layar lain).
    preview=False: halaman app langsung di akar seperti dulu.
    menu: navigasi antar-menu/sub-halaman modul di bilah pratinjau (di luar kanvas app), mis. sub-menu PSSP:
    [('Pengajuan', 'index.html', ['index', 'buat', 'detail-']), ('Kebutuhan', 'kebutuhan.html'), ...]. Elemen ketiga = awalan
    nama file yang menandai menu aktif (default: nama file tanpa .html). Jangan menaruh navigasi prototipe di dalam halaman.
    search: isi meta claude:search pratinjau (2–4 kalimat); default dibuat dari judul.
    flow: isi dropdown halaman di pratinjau = daftar flow case, bukan semua file. [(label, file)] atau
    [(grup, label, file)], mis. [('Pengajuan', 'Daftar', 'index.html'), ('Pengajuan', 'Detail · menunggu NSM', 'detail-menunggu-nsm.html')].
    Halaman lain (sub-tab, varian kondisi) tetap bisa dibuka dari kanvas tapi tidak tampil di dropdown.
    Tanpa flow: semua halaman kecuali varian kondisi (<nama>-memuat.html, dst.)."""
    import shutil, subprocess, json
    root = Path(outdir)
    out = root / 'app' if preview else root
    (out / 'assets').mkdir(parents=True, exist_ok=True)
    css = (ROOT / 'assets' / 'exodus-mantine.css').read_text(encoding='utf-8')
    if light:  # penampil artifact bisa memaksa color-scheme gelap
        css += '\n/* Kunci light mode untuk penampil artifact */\n:root, :host { color-scheme: light !important; }\n'
    css += MOBILE_CSS
    (out / 'assets' / 'exodus-mantine.css').write_text(css, encoding='utf-8')
    assert 'index.html' in pages, 'bundle butuh index.html sebagai halaman pertama'
    names = set(pages)
    first_title = None
    warn = []
    for name, spec in pages.items():
        html = spec if isinstance(spec, str) else page(*spec)
        if name == 'index.html':
            m = re.search(r'<title>(.*?)(?: \| Exodus)?</title>', html)
            first_title = m.group(1) if m else 'Prototype'
        for ref in re.findall(r'href="([\w-]+\.html)"', html):
            assert ref in names, f'{name}: link ke {ref} tapi halaman itu tidak ada di bundle'
        (out / name).write_text(html, encoding='utf-8')
        r = subprocess.run([sys.executable, str(ROOT / 'scripts' / 'check_mockup.py'), str(out / name)], capture_output=True, text=True)
        msg = (r.stdout.strip() or r.stderr.strip())
        if r.returncode:
            print(msg)
            raise SystemExit(f'Cek gagal untuk {name}')
        warn += [f'{name}: {l}' for l in msg.splitlines() if l.startswith('PERINGATAN')]
    pre = 'app/' if preview else ''
    files = [{'as': pre + n, 'path': str((out / n).resolve())} for n in pages] + [{'as': pre + 'assets/exodus-mantine.css', 'path': str((out / 'assets' / 'exodus-mantine.css').resolve())}]
    if preview:
        v = (ROOT / 'assets' / 'preview.html').read_text(encoding='utf-8')
        import json as _j
        sfx = tuple(f'-{k}.html' for k in STATE_LABELS)
        if flow:
            fl = [(f[0], f[1], f[2]) if len(f) == 3 else (None, f[0], f[1]) for f in flow]
            for _, _, fn in fl:
                assert fn in names, f'flow: {fn} tidak ada di bundle'
            seen = {fn for _, _, fn in fl}
            plist = [{'f': fn, 't': lab, 'g': g} for g, lab, fn in fl]
            plist += [{'f': n, 't': (sp if isinstance(sp, str) else sp[0]), 'h': 1} for n, sp in pages.items() if n not in seen]
        else:
            plist = [{'f': n, 't': (sp if isinstance(sp, str) else sp[0]), **({'h': 1} if n.endswith(sfx) else {})} for n, sp in pages.items()]
        if len([x for x in plist if not x.get('h')]) > 25:
            print(f'PERINGATAN: dropdown pratinjau berisi {len([x for x in plist if not x.get("h")])} halaman. Buat detail per case alur, bukan per baris, dan isi bundle(flow=[...]) (SKILL.md langkah 3).')
        v = v.replace('{{PAGES}}', _j.dumps(plist, ensure_ascii=False).replace('</', '<\\/'))
        mitems = [(m[0], m[1], list(m[2]) if len(m) > 2 else [m[1][:-5]]) for m in (menu or [])]
        for _, h, _p in mitems:
            assert h in names, f'menu: {h} tidak ada di bundle'
        mhtml = ('<div class="ctl"><span class="ctl-l" id="l-menu">Menu</span><div class="seg menu" role="group" aria-labelledby="l-menu">'
                 + ''.join(f'<button type="button" data-go="{h}">{_esc(l)}</button>' for l, h, _p in mitems) + '</div></div>\n  ') if mitems else ''
        v = v.replace('{{MENU}}', mhtml).replace('{{MENUJS}}', _j.dumps([[l, h, pr] for l, h, pr in mitems], ensure_ascii=False).replace('</', '<\\/'))
        srch = search or (f'Prototype klik-able {first_title} di Exodus (aplikasi sales Pharos), dirakit dengan design system Pharos (Mantine). '
                          'Bilah pratinjau berisi pindah tampilan desktop 1440 px dan mobile 390 px serta daftar halaman. Tampilan aplikasi web internal dengan sidebar, tabel, dan dialog.')
        v = v.replace('{{SEARCH}}', _esc(srch))
        v = v.replace('{{STATES}}', _j.dumps(list(STATE_LABELS.items()), ensure_ascii=False))
        v = v.replace('{{TITLE}}', first_title).replace('{{DW}}', str(desktop_width)).replace('{{MW}}', str(mobile_width)).replace('{{MH}}', '844')
        (root / 'index.html').write_text(v, encoding='utf-8')
        files.insert(0, {'as': 'index.html', 'path': str((root / 'index.html').resolve())})
    # Ringkas (hemat token): satu baris status + daftar file sebagai pola, bukan JSON panjang.
    print(f'OK: {len(pages)} halaman lolos cek' + (f', {len(warn)} peringatan' if warn else ''))
    for w in warn:
        print(w)
    (root / 'files.json').write_text(json.dumps(files), encoding='utf-8')
    names_s = ', '.join(pages)
    print(f'publish_files: root={root.resolve()}; "as" = path relatif dari root, "path" = root/"as". '
          f'File: {"index.html, " if preview else ""}{pre}assets/exodus-mantine.css, {pre}{{{names_s}}}')

if __name__ == '__main__':
    if '--icons' in sys.argv:
        print(', '.join(sorted(icons())))
    else:
        import inspect
        for name, fn in list(globals().items()):
            if callable(fn) and not name.startswith('_') and getattr(fn, '__module__', '') == '__main__' and inspect.isfunction(fn):
                doc = (fn.__doc__ or '').strip().split('\n')[0]
                print(f'{name}{inspect.signature(fn)}  # {doc}')
