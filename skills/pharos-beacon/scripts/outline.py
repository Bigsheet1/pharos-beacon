#!/usr/bin/env python3
"""Ringkasan struktur template (tanpa style/svg), supaya hemat token saat perlu menyalin blok manual.

Usage: python outline.py <template> [kata-kunci]
Contoh: python outline.py detail-tabs "BLOK: tabs"
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
name = sys.argv[1]
h = (ROOT / 'assets' / 'templates' / f'{name}.html').read_text(encoding='utf-8')
h = h[h.find('<!-- ISI HALAMAN -->'):h.rfind('<script>')]
h = re.sub(r'<svg.*?</svg>', '', h, flags=re.S)
h = re.sub(r'<style.*?</style>', '', h, flags=re.S)
h = re.sub(r' (style|id|for|aria-[\w-]+|data-[\w-]+|type|role|tabindex|href|rel|target|src|alt|autocomplete)="[^"]*"', '', h)
h = re.sub(r' class="([^"]*)"', lambda m: '.' + '.'.join(c.replace('mantine-', '') for c in m.group(1).split()
                                                         if (c.startswith('mantine-') and c.count('-') == 2) or 'module__' in c), h)
h = re.sub(r'<(/?)(span|div)>', '', h)
if len(sys.argv) > 2:
    i = h.find(sys.argv[2])
    h = h[max(0, i):i + 4000] if i >= 0 else f'"{sys.argv[2]}" tidak ditemukan'
print(h)
