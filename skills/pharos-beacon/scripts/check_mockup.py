#!/usr/bin/env python3
"""Cek mockup Exodus sebelum diserahkan.

Usage: python check_mockup.py <mockup.html>   (jalankan SEBELUM inline_css.py)

Memeriksa:
  1. Link ./assets/exodus-mantine.css ada dan inline script kit ada.
  2. Tidak ada <style> buatan sendiri (yang boleh hanya <style data-mantine-styles="inline">
     milik Grid/SimpleGrid yang disalin dari template/katalog), tidak ada framework/script luar.
  3. Setiap class di halaman ada di CSS kit (class karangan AI akan ketahuan).
  4. Semua id unik.
  5. Em dash hanya di sel tabel/nilai kosong.
  6. Huruf kapital semua di label tombol (copy harus sentence case).
Keluar dengan kode 1 kalau ada error.
"""
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS = (ROOT / 'assets' / 'exodus-mantine.css').read_text(encoding='utf-8')
CSS_CLASSES = set(re.findall(r'\.(-?[_a-zA-Z][\w-]*)', CSS))
# Class penanda Mantine yang memang tidak punya aturan CSS (static class / hook / BEM statis)
STATIC = re.compile(r'^(mantine-[A-Za-z]+-[A-Za-z]+|mantine-focus-auto|mantine-active|mantine-(visible|hidden)-from-\w+|'
                    r'tabler-icon(-[\w-]+)?|__m__-[\w-]+|right-scroll-bar-position|proto-[\w-]+|recharts-[\w-]+|xAxis|yAxis)$')


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    html = Path(sys.argv[1]).read_text(encoding='utf-8')
    err, warn = [], []

    if not re.search(r'<link[^>]*href="\.?/?assets/exodus-mantine\.css"', html):
        err.append('Link ./assets/exodus-mantine.css tidak ada (cek dijalankan sebelum inline_css.py?).')
    if 'Exodus Prototype Kit' not in html:
        err.append('Inline script kit (Tabs/Modal/Drawer) hilang.')

    for m in re.finditer(r'<style([^>]*)>', html):
        if 'data-mantine-styles="inline"' not in m.group(1):
            err.append('Ada <style> buatan sendiri. Yang boleh hanya <style data-mantine-styles="inline"> dari template/katalog.')
            break
    if re.search(r'<script[^>]+src=', html) or re.search(r'tailwind|bootstrap', html, re.I):
        err.append('Ada script eksternal atau framework CSS lain.')

    used = Counter(c for attr in re.findall(r'\sclass="([^"]*)"', html) for c in attr.split())
    PREFIX = re.compile(r'^(m_[0-9a-f]+|pharos-[\w-]+|mantine-[\w-]+|[A-Za-z]+-module__\w+|proto-[\w-]+|tabler-icon(-[\w-]+)?|__m__-[\w-]+|right-scroll-bar-position|recharts-[\w-]+|xAxis|yAxis)$')
    unknown = sorted(c for c in used if (c not in CSS_CLASSES and not STATIC.match(c)) or not PREFIX.match(c))
    if unknown:
        err.append('Class tidak dikenal atau bukan class Mantine/Pharos (dikarang, atau utilitas Tailwind): ' + ', '.join(unknown[:30]))

    dup = [i for i, n in Counter(re.findall(r'\sid="([^"]+)"', html)).items() if n > 1]
    if dup:
        err.append('Id ganda: ' + ', '.join(dup[:20]))

    body = re.sub(r'<script.*?</script>', '', html, flags=re.S)
    for m in re.finditer(r'>([^<>]*—[^<>]*)<', body):
        if m.group(1).strip() != '—':
            warn.append(f'Em dash di dalam kalimat: "{m.group(1).strip()[:60]}"')

    for lab in re.findall(r'class="[^"]*mantine-Button-label"[^>]*>([^<]+)<', html):
        if len(lab) > 3 and lab.isupper():
            warn.append(f'Label tombol huruf kapital semua: "{lab}" (pakai sentence case)')

    for w in warn:
        print('PERINGATAN:', w)
    for e in err:
        print('ERROR:', e)
    if err:
        sys.exit(1)
    print(f'OK: {sys.argv[1]} lolos cek ({len(used)} class, {len(warn)} peringatan).')


if __name__ == '__main__':
    main()
