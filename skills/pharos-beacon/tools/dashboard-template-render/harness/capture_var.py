"""Rekam kondisi data (?kondisi= / ?peran=) dan offline untuk katalog. Hasil: cap/var-<nama>-<w>.json"""
import asyncio, json
from playwright.async_api import async_playwright
V = [
  ("data-table-memuat", "claims-data-table", "kondisi=memuat", False),
  ("data-table-kosong", "claims-data-table", "kondisi=kosong", False),
  ("data-table-tanpa-hasil", "claims-data-table", "kondisi=tanpa-hasil-filter", False),
  ("data-table-gagal", "claims-data-table", "kondisi=gagal", False),
  ("data-table-lihat", "claims-data-table", "peran=lihat", False),
  ("customer-memuat", "customer-detail", "kondisi=memuat", False),
  ("customer-gagal", "customer-detail", "kondisi=gagal", False),
  ("customer-tidak-ditemukan", "customer-detail", "kondisi=tidak-ditemukan", False),
  ("customer-tanpa-akses", "customer-detail", "kondisi=tanpa-akses", False),
  ("customer-sebagian", "customer-detail", "kondisi=sebagian", False),
  ("autosave-offline", "autosave-form", "", True),
]
JS = "() => ({ main: document.querySelector('main').outerHTML, portals: [...document.body.children].filter(e => e.id !== 'root' && e.tagName !== 'SCRIPT').map(e => e.outerHTML) })"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w in (1440, 390):
            ctx = await b.new_context(viewport={"width": w, "height": 900})
            for name, t, q, offline in V:
                pg = await ctx.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                await pg.goto(f"http://127.0.0.1:5173/?t={t}" + (("&" + q) if q else ""), wait_until="networkidle")
                if offline:
                    await ctx.set_offline(True); await pg.evaluate("window.dispatchEvent(new Event('offline'))")
                await pg.wait_for_timeout(1500)
                d = await pg.evaluate(JS); d["errors"] = errs
                json.dump(d, open(f"cap/var-{name}-{w}.json", "w"))
                await pg.screenshot(path=f"cap/var-{name}-{w}.png")
                if offline: await ctx.set_offline(False)
                print(name, w, len(d["main"]), errs[:1]); await pg.close()
            await ctx.close()
        await b.close()
asyncio.run(main())
