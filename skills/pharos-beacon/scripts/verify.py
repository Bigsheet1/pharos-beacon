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
  - modal (1440 / 820 px): setiap modal dibuka; tabel atau isi yang lebih lebar dari modal
    dilaporkan dengan saran size (modal(..., size=...)), jadi tidak ada kolom yang terpotong
  - spacing (1440 px, mantine-themes docs/rules Rules 12/44): antartombol 12, toolbar/bulk bar -> tabel 12,
    isi modal -> baris tombol 24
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


MODAL_JS = """() => {
  const out = [], sizes = [['md', 440], ['lg', 620], ['xl', 780]];
  for (const w of document.querySelectorAll('[data-proto-modal]')) {
    const was = w.hidden; w.hidden = false;
    const c = w.querySelector('.mantine-Modal-content, [class*=Modal-content]');
    const body = c && c.querySelector('.mantine-Modal-body');
    if (body) {
      const cs = getComputedStyle(body), padX = parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight);
      const avail = body.clientWidth - padX;
      let need = body.scrollWidth - padX;
      for (const t of body.querySelectorAll('table')) need = Math.max(need, t.scrollWidth);
      if (need > avail + 2) {
        const want = need + padX + (c.offsetWidth - body.clientWidth), fit = sizes.find(s => s[1] >= want);
        const title = (w.querySelector('h2') || {}).innerText || w.dataset.protoModal;
        const fits = !!fit;
        out.push(`modal "${title}": isi ${Math.round(need)}px > ruang ${Math.round(avail)}px` + (fits ? `, pakai size="${fit[0]}"` : ', melebihi xl 780px: Rules 27, pindah ke halaman/Drawer atau kurangi kolom'));
      }
    }
    w.hidden = was;
  }
  return out;
}"""


SPACING_JS = """() => {
  const out = [], px = v => Math.round(parseFloat(v) || 0);
  const vis = e => e.offsetParent || e.closest('[data-proto-modal]');
  const rects = e => [e, ...e.querySelectorAll('*')].filter(x => x.offsetParent && x.getBoundingClientRect().height > 0).map(x => x.getBoundingClientRect());
  for (const g of document.querySelectorAll('.mantine-Group-root')) {
    const k = [...g.children]; if (!vis(g) || k.length < 2) continue;
    if (k.every(c => c.matches('.mantine-Button-root')) && px(getComputedStyle(g).columnGap) !== 12)
      out.push(`antartombol ${px(getComputedStyle(g).columnGap)}px (aturan 12): "${g.innerText.replace(/\\s+/g, ' ').trim().slice(0, 30)}"`);
  }
  for (const s of document.querySelectorAll('main .mantine-Stack-root')) {
    const k = [...s.children].map(c => ({c, r: rects(c)})).filter(x => x.r.length);
    for (let i = 1; i < k.length; i++) {
      const a = k[i - 1].c.outerHTML.slice(0, 3000), b = k[i].c.outerHTML.slice(0, 6000);
      if (/DataToolbar-module__|BulkActionBar-module__/.test(a) && !/mantine-Table-/.test(a) && /mantine-Table-|DataCard/.test(b)) {
        const d = Math.round(Math.min(...k[i].r.map(r => r.top)) - Math.max(...k[i - 1].r.map(r => r.bottom)));
        if (d !== 12) out.push(`toolbar -> tabel ${d}px (aturan 12)`);
      }
    }
  }
  for (const w of document.querySelectorAll('[data-proto-modal]')) {
    const was = w.hidden; w.hidden = false;
    const body = w.querySelector('.mantine-Modal-body > .mantine-Stack-root');
    const last = body && body.lastElementChild;
    if (last && last.matches('.mantine-Group-root') && last.previousElementSibling && last.querySelector('.mantine-Button-root:not(.proto-hide-below-sm)')) {
      const d = Math.round(last.getBoundingClientRect().top - Math.max(...rects(last.previousElementSibling).map(r => r.bottom)));
      if (d !== 24) out.push(`modal "${(w.querySelector('h2') || {}).innerText}": isi -> tombol ${d}px (aturan 24)`);
    }
    w.hidden = was;
  }
  return [...new Set(out)];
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
                if w >= 820:
                    issues += await pg.evaluate(MODAL_JS)
                if w == 1440:
                    issues += await pg.evaluate(SPACING_JS)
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
