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
def stack(*children, gap='md', align='stretch'):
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
    """kind: default | primary | danger (light merah, untuk Tolak) | light | subtle (xs, aksi baris).
    icon: nama ikon Tabler. open: id modal/drawer yang dibuka. close: tutup modal."""
    icon_name = icon_name or icon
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
    Tepat satu aksi sekunder di actions (Ekspor, Info approval): di bawah 992px pindah ke samping judul sebagai tombol sm (36px)."""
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
    if single:
        ts, tg = _enclosing(out, '</h5>', 'div', lambda e: 'mantine-Group-root' in e[:120])
        out = _cut(out, ts, tg, tg[:-6] + _small_button(actions[0]) + '</div>')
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
    sm = sm.replace('style="', 'style="margin-left: auto; ', 1)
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
    actions: tombol (Tolak danger, Setujui primary paling kanan). Desktop: bar di atas tabel.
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


def summary(cells):
    """Summary card (satu Paper, sel dipisah garis). cells: [(label, nilai, keterangan)]; maksimal 4 per baris."""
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
    return s_open + g_open + ''.join(out) + '</div></div>'


# ------------------------------------------------------------------ toolbar
def toolbar(search='Cari', filter=True, status=None, period=None, actions=(), view=True, chips=()):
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
        pb = re.sub(r'(mantine-Button-label"[^>]*>)[^<]*(<)', lambda m: m.group(1) + _esc(period) + m.group(2), _uniq(pb), count=1)
        start = re.sub(r'^(<div[^>]*>)', lambda m: m.group(1) + pb, start, count=1)
    if status:
        s, sel = _enclosing(L, 'value="Menunggu SM (25)"', 'div', lambda e: 'mantine-Select-root' in e[:120])
        right += _uniq(sel.replace('value="Menunggu SM (25)"', f'value="{status}"')) + '<input type="hidden" value="">'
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
        mobile += re.sub(r'(mantine-Button-label"[^>]*>)[^<]*(<)', lambda m: m.group(1) + _esc(period) + m.group(2),
                         _uniq(_enclosing(_tpl('list-summary'), '>Bulan ini</span>', 'button')[1]), count=1)
    mobile += group(m_start, icons, gap='xs', wrap='nowrap')
    m_chips = list(chips) + ([f'Status: {status}'] if status else [])
    if m_chips:
        mobile += _chip_row(m_chips, nowrap=True)
    return (f'<div class="mantine-visible-from-sm">{desktop}</div>'
            f'<div class="mantine-hidden-from-sm">{stack(mobile, gap="sm")}</div>')


# ------------------------------------------------------------------ tabel data
def table(columns, rows, select=False, row_action=None, footer=None, cards=True):
    """Tabel data app di dalam Card (header lengket, zebra, kolom pertama beku).
    columns: [(label, 'left'|'right', sortable)] atau string label. Kolom pertama = judul baris (link + keterangan).
    rows: list sel. Sel: str | (utama, keterangan) | html | None. Kolom pertama: (id, keterangan[, href]) jadi link;
          href mengarah ke halaman lain di bundle (misalnya 'detail.html').
          Baris boleh dict {'cells': [...], 'checked': True, 'action': html}.
    select: kolom checkbox. row_action: fungsi(baris_ke) -> html, atau None.
    footer: (ditampilkan, total, satuan), misalnya (7, 7, 'pengajuan').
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
    mobile = stack(*items, make_footer(mobile=True) if footer else '', gap='sm')
    return f'<div class="mantine-visible-from-sm">{desktop}</div><div class="mantine-hidden-from-sm">{mobile}</div>'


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


def field(kind, label, placeholder='', value='', required=True, disabled=False, description=None):
    """kind: select | text | autocomplete | number | date | textarea. Label 600 + '*' merah kalau required."""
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
        out += re.sub(r'(mantine-SegmentedControl-innerLabel"[^>]*>)[^<]*', lambda m: m.group(1) + _esc(o), c, count=1)
    head = seg[:seg.find(ctrls[0])]
    lab2 = re.sub(r'(<label[^>]*>)[^<]*', lambda m: m.group(1) + _esc(label), lab, count=1)
    if not required:
        lab2 = re.sub(r'<span class="m_78a94662[^"]*"[^>]*> \*</span>', '', lab2)
    return _uniq(stack(lab2 + head + out + '</div>', gap='xs'))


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


# ------------------------------------------------------------------ overlay
def modal(id_, title, body, buttons):
    """Dialog. Dibuka tombol ber-open=id_. body: html; buttons: html tombol (pakai close=True)."""
    m = _cat('Modal').replace('modal-ajukan', id_)
    m = _rep(m, '>Ajukan entertainment<', '>' + _esc(title) + '<')
    s, p = _enclosing(m, 'Pengajuan akan dikirim ke SM', 'p')
    m = _cut(m, s, p, body if str(body).startswith('<') else text(body))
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
    return d


# ------------------------------------------------------------------ halaman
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
    html = pre + '\n<!-- ISI HALAMAN -->\n' + main_open + main + '</main>\n</div>\n' + overlays + script
    html = re.sub(r'<title>.*?</title>', f'<title>{title} | Exodus</title>', html, count=1)
    html = html.replace('<!-- ISI HALAMAN -->\n<!-- ISI HALAMAN -->', '<!-- ISI HALAMAN -->')
    return set_active(html, active)


def save(path, title, active, main, overlays=''):
    """Satu halaman lepas (butuh folder assets/ di sebelahnya, atau inline_css.py). Untuk modul, pakai bundle()."""
    Path(path).write_text(page(title, active, main, overlays), encoding='utf-8')
    print('OK:', path)


MOBILE_CSS = """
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
"""


def bundle(outdir, pages, light=True, preview=True, mobile_width=390, desktop_width=1440):
    """Satu prototype multi-halaman = satu artifact. pages: {'index.html': (title, active, main, overlays), 'detail.html': (...)}.
    Antarhalaman dihubungkan dengan href relatif (link/table/header/button). Menulis semua halaman + assets/exodus-mantine.css
    bersama (dengan kunci light mode), menjalankan cek, lalu mencetak daftar file untuk publish_files.
    preview=True (default): halaman app ditaruh di app/, dan index.html di akar menjadi pratinjau dengan toggle
    Desktop / Mobile / Keduanya (iframe 1440 px dan bingkai HP 390 px, navigasi di satu layar ikut ke layar lain).
    preview=False: halaman app langsung di akar seperti dulu."""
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
        plist = [{'f': n, 't': (sp if isinstance(sp, str) else sp[0])} for n, sp in pages.items()]
        v = v.replace('{{PAGES}}', _j.dumps(plist, ensure_ascii=False).replace('</', '<\\/'))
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
