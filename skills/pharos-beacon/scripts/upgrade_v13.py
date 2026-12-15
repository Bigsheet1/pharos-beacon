"""Usage: python upgrade_v13.py app/*.html  (ubah file di tempat; jalankan verify.py sesudahnya)
Terapkan aturan v1.3 (mantine-themes) ke HTML prototipe Pharos Beacon yang sudah jadi:
ukuran modal mengikuti isi, isi modal -> tombol 24, antartombol 12, toolbar/bulk bar -> tabel 12."""
import re, sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
from exo import _elem_at, _modal_auto_size, stack, _is_toolbar, _is_data

def children(e):
    """Elemen anak langsung (lewati teks dan komentar)."""
    op = re.match(r'<[^>]*>', e).group(0)
    i, end, out = len(op), e.rfind('</'), []
    while i < end:
        j = e.find('<', i)
        if j < 0 or j >= end: break
        if e.startswith('<!--', j):
            i = e.find('-->', j) + 3; continue
        c = _elem_at(e, j); out.append((j, c)); i = j + len(c)
    return out

def set_gap(open_tag, kind, gap):
    return re.sub(r'(--%s-gap:\s*)var\(--mantine-spacing-\w+\)' % kind, r'\1var(--mantine-spacing-%s)' % gap, open_tag, count=1)

def fix_modal(m, log):
    if 'mantine-Modal-root' not in m: return m
    bi = m.find('mantine-Modal-body"')
    b0 = m.rfind('<', 0, bi); body = _elem_at(m, b0)
    kids = children(body)
    if not kids: return m
    outer = kids[0][1]
    ok = children(outer)
    last = ok[-1][1] if ok else ''
    is_btn = 'mantine-Group-root' in last[:200] and all('mantine-Button-root' in c[:400] for _, c in children(last))
    content = [c for _, c in (ok[:-1] if is_btn else ok)]
    size = _modal_auto_size(''.join(content))
    if size == 'sm' and is_btn and re.findall(r'<button', last) and all('>Tutup<' in b for b in re.findall(r'<button.*?</button>', last, flags=re.S)):
        size = 'md'  # info (Rules 27), bukan konfirmasi
    new_outer = outer
    if is_btn and content:
        inner = content[0] if (len(content) == 1 and content[0].startswith('<div class="m_6d731127 mantine-Stack-root"')) else stack(*content)
        op = re.match(r'<[^>]*>', outer).group(0)
        new_outer = set_gap(op, 'stack', 'lg') + inner + last + '</div>'
    m = m.replace(outer, new_outer, 1)
    root = re.search(r'<div[^>]*class="m_9df02822 mantine-Modal-root"[^>]*>', m).group(0)
    r2 = re.sub(r' data-size="\w+"', '', root)
    r2 = r2.replace('class="m_9df02822 mantine-Modal-root"', f'class="m_9df02822 mantine-Modal-root" data-size="{size}"', 1)
    r2 = re.sub(r'--modal-size:[^;"]*;?', '', r2)
    r2 = re.sub(r'style="', f'style="--modal-size:var(--modal-size-{size});', r2, count=1) if 'style="' in r2 else r2.replace('>', f' style="--modal-size:var(--modal-size-{size})">', 1)
    m = m.replace(root, r2, 1)
    t = re.search(r'mantine-Modal-title"[^>]*>([^<]*)<', m)
    log.append(f'modal "{t.group(1) if t else "?"}" -> {size}' + (', isi->tombol 24' if is_btn else ''))
    return m

def fix(html):
    log = []
    # 1) modal
    for mm in list(re.finditer(r'<div data-proto-modal="[^"]+"', html)):
        pass
    i = 0
    while True:
        j = html.find('<div data-proto-modal="', i)
        if j < 0: break
        e = _elem_at(html, j); ne = fix_modal(e, log)
        html = html[:j] + ne + html[j + len(e):]; i = j + len(ne)
    # 2) deret tombol gap xs -> sm
    n = 0; i = 0
    while True:
        j = html.find('mantine-Group-root"', i)
        if j < 0: break
        s0 = html.rfind('<div', 0, j); e = _elem_at(html, s0)
        op = re.match(r'<[^>]*>', e).group(0)
        ks = children(e)
        if 'spacing-xs)' in op and len(ks) >= 2 and all(re.match(r'<(button|a)\b[^>]*mantine-Button-root', c) for _, c in ks):
            e2 = set_gap(op, 'group', 'sm')
            e2 = e2.replace('var(--mantine-spacing-xs) - var(--mantine-spacing-xs) / 2', 'var(--mantine-spacing-sm) - var(--mantine-spacing-sm) / 2')
            html = html[:s0] + e2 + html[s0 + len(op):]; n += 1
        i = j + 20
    if n: log.append(f'{n} deret tombol 8 -> 12')
    # 3) toolbar/bulk bar -> tabel 12: rangkaian [toolbar desktop, toolbar HP] + [tabel desktop, kartu HP] dibungkus Stack sm
    tb = lambda c: ('DataToolbar-module__' in c[:4000] or 'BulkActionBar-module__' in c[:1500]) and 'mantine-Table-' not in c
    w = 0; i = 0
    while True:
        j = html.find('mantine-Stack-root"', i)
        if j < 0: break
        s0 = html.rfind('<div', 0, j); e = _elem_at(html, s0)
        i = j + 20
        if 'spacing-sm)' in re.match(r'<[^>]*>', e).group(0): continue
        ks = [c for _, c in children(e)]
        k = 0
        while k < len(ks):
            if tb(ks[k]):
                t = k
                while t < len(ks) and tb(ks[t]): t += 1
                d = t
                while d < len(ks) and _is_data(ks[d]) and not tb(ks[d]): d += 1
                if d > t:
                    run = ''.join(ks[k:d]); pos = html.find(run, s0)
                    if pos >= 0:
                        html = html[:pos] + stack(*ks[k:d], gap='sm') + html[pos + len(run):]; w += 1
                    break
                k = t
            else:
                k += 1
    if w: log.append(f'{w} toolbar->tabel 12')
    return html, log

if __name__ == '__main__':
    for p in sys.argv[1:]:
        h = open(p, encoding='utf-8').read()
        h2, log = fix(h)
        if h2 != h: open(p, 'w', encoding='utf-8').write(h2)
        print(p.split('/')[-1], '|', '; '.join(log) if log else 'tidak berubah')
