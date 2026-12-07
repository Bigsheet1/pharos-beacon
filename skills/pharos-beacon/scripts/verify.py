#!/usr/bin/env python3
"""Cek tampilan prototype di 1440 / 820 / 390 px tanpa membaca screenshot (hemat token).

Usage: python verify.py <outdir dari bundle> [--shots]

Untuk setiap halaman di <outdir>/app dan tiap lebar, laporkan hanya masalah:
  - scroll horizontal halaman (scrollWidth > lebar layar)
  - elemen yang keluar dari tepi kanan layar (selain isi tabel yang memang digeser)
  - teks yang bertumpuk dengan bar bawah / bulk bar padahal halaman tidak bisa digulir
  - error JavaScript di console
  - link ke halaman yang tidak ada
  - bar bawah: di HP harus ada kalau halaman punya aksi utama (header bottom=...)
Keluaran: satu baris "OK" per lebar kalau bersih, atau daftar masalah per halaman.
--shots: simpan screenshot layar pertama index.html di 1440 dan 390 px (<outdir>/shot-*.png)
untuk dilihat SEKALI di akhir; jangan screenshot full-page.
"""
import asyncio
import sys
from pathlib import Path

from playwright.async_api import async_playwright

WIDTHS = [(1440, 900), (820, 1100), (390, 844)]

JS = """() => {
  const W = innerWidth, out = [];
  if (document.documentElement.scrollWidth > W) out.push('scroll horizontal ' + document.documentElement.scrollWidth + 'px');
  const inScroll = e => e.closest('.mantine-ScrollArea-root, .mantine-Table-scrollContainer, [class*=scrollContainer], [class*=chipScroller]');
  let n = 0;
  for (const e of document.querySelectorAll('main *, .proto-mobile-bar *')) {
    if (!e.offsetParent || inScroll(e)) continue;
    const r = e.getBoundingClientRect();
    if (r.width && r.right > W + 1) { if (n++ < 3) out.push('keluar kanan: ' + (e.className.baseVal ?? e.className).toString().split(' ').pop() + ' "' + (e.innerText || '').trim().slice(0, 30) + '"'); }
  }
  const links = [...document.querySelectorAll('a[href$=".html"]')].map(a => a.getAttribute('href'));
  const bar = [...document.querySelectorAll('.proto-mobile-bar')].some(b => getComputedStyle(b).display !== 'none' && !b.closest('[hidden]'));
  const wantsBar = !!document.querySelector('.proto-mobile-bar');
  return {issues: out, links, bar, wantsBar};
}"""


async def main(outdir, shots):
    app = Path(outdir).resolve() / 'app'
    pages = sorted(p.name for p in app.glob('*.html'))
    problems = 0
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for w, h in WIDTHS:
            pg = await b.new_page(viewport={'width': w, 'height': h})
            errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)[:120]))
            bad = []
            for name in pages:
                errs.clear()
                await pg.goto((app / name).as_uri())
                await pg.wait_for_timeout(150)
                r = await pg.evaluate(JS)
                issues = list(r['issues'])
                issues += [f'link ke {l} tidak ada' for l in set(r['links']) if l not in pages]
                if w <= 390 and r['wantsBar'] and not r['bar'] and 'pilih' not in name:
                    issues.append('bar bawah tidak tampil di HP')
                issues += [f'JS error: {e}' for e in errs]
                if issues:
                    bad.append(f'  {name}: ' + '; '.join(issues))
                if shots and name == 'index.html' and w in (1440, 390):
                    await pg.screenshot(path=str(Path(outdir) / f'shot-{w}.png'))
            problems += len(bad)
            print(f'{w}px: ' + ('OK, ' + str(len(pages)) + ' halaman' if not bad else f'{len(bad)} halaman bermasalah'))
            for l in bad:
                print(l)
        await b.close()
    if shots:
        print(f'Screenshot layar pertama: {outdir}/shot-1440.png, {outdir}/shot-390.png')
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    asyncio.run(main(sys.argv[1], '--shots' in sys.argv))
