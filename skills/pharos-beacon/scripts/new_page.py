#!/usr/bin/env python3
"""Mulai mockup Exodus dari template halaman asli.

Menyalin assets/templates/<template>.html ke file baru, mengganti <title>, dan
memindahkan item navbar aktif (data-variant="light" + aria-current="page").

Usage:
  python new_page.py <template> <output.html> [--title "Judul"] [--active "Label menu"]

Template: list, list-summary, list-grouped-header, list-simple, list-insight,
          detail, detail-tabs, form, dashboard, dan dt-* (lihat references/dashboard-template.md)
Label menu = aria-label item navbar, misalnya: Dashboard, Outlet, Produk, Zona,
  Customer, Karyawan, Cost Monitoring, Tagging Produk, Sales, Sales Target,
  Stock Tracker, Klaim Sales, KPI Personil, Kunjungan, Geotagging, B2B Helper,
  Entertainment, Discounts, PSSP, Listing Fee, Registrasi Customer,
  Perubahan Data Customer.
"""
import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ITEM = r'<(?:a|button) class="[^"]*mantine-ActionIcon-root[^"]*" data-variant="%s"[^>]*>'


def set_active(html: str, label: str) -> str:
    nav_start = html.find('<nav class="m_45252eee mantine-AppShell-navbar"')
    nav_end = html.find('</nav></nav>', nav_start)
    nav = html[nav_start:nav_end]
    light = re.search(ITEM % 'light', nav)
    subtle = re.search(ITEM % 'subtle', nav)
    light_tag, subtle_tag = light.group(0), subtle.group(0)
    light_style = re.search(r'style="([^"]*)"', light_tag).group(1)
    subtle_style = re.search(r'style="([^"]*)"', subtle_tag).group(1)
    target = re.search(r'<(?:a|button) class="[^"]*mantine-ActionIcon-root[^"]*"[^>]*aria-label="%s"[^>]*>' % re.escape(label), nav)
    if not target:
        labels = re.findall(r'mantine-ActionIcon-root[^>]*aria-label="([^"]*)"', nav)
        raise SystemExit(f'Menu "{label}" tidak ada. Pilihan: {", ".join(labels)}')
    nav = nav.replace(light_tag, light_tag.replace('data-variant="light"', 'data-variant="subtle"')
                      .replace(' aria-current="page"', '').replace(light_style, subtle_style), 1)
    t = re.search(r'<(?:a|button) class="[^"]*mantine-ActionIcon-root[^"]*"[^>]*aria-label="%s"[^>]*>' % re.escape(label), nav).group(0)
    t2 = re.sub(r'data-variant="\w+"', 'data-variant="light"', t, count=1)
    t2 = t2.replace(re.search(r'style="([^"]*)"', t2).group(1), light_style)
    if 'aria-current' not in t2:
        t2 = t2.replace(f'aria-label="{label}"', f'aria-label="{label}" aria-current="page"', 1)
    nav = nav.replace(t, t2, 1)
    return html[:nav_start] + nav + html[nav_end:]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('template')
    ap.add_argument('output')
    ap.add_argument('--title')
    ap.add_argument('--active')
    a = ap.parse_args()
    src = ROOT / 'assets' / 'templates' / f'{a.template}.html'
    if not src.exists():
        names = sorted(p.stem for p in (ROOT / 'assets' / 'templates').glob('*.html'))
        raise SystemExit(f'Template "{a.template}" tidak ada. Pilihan: {", ".join(names)}')
    html = src.read_text(encoding='utf-8')
    if a.title:
        html = re.sub(r'<title>.*?</title>', f'<title>{a.title} | Exodus</title>', html, count=1)
    if a.active:
        html = set_active(html, a.active)
    Path(a.output).write_text(html, encoding='utf-8')
    print(f'OK: {a.output} dari template {a.template}. Ingat: salin folder assets/ sejajar file ini, atau jalankan inline_css.py.')


if __name__ == '__main__':
    main()
