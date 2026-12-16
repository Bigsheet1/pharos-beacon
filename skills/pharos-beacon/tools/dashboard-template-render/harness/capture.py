import asyncio, json, sys
from playwright.async_api import async_playwright
ROUTES = __import__("sys").argv[1:] or ["list","claims-data-table","freeze-column","table-components","cards","kanban","calendar","activity","claim-detail","request-detail","customer-detail","document-viewer","approval-workflow","add-page","edit-page","view-page","wizard","dashboard","reports","settings","profile","team","roles-permissions","help-center","autosave-form"]
JS = """() => {
  const main = document.querySelector('main');
  const css = [];
  for (const s of document.styleSheets) { try { css.push([s.ownerNode?.dataset?.viteDevId || s.ownerNode?.getAttribute?.('data-mantine-styles') || 'x', [...s.cssRules].map(r => r.cssText).join('\\n')]); } catch (e) {} }
  const portals = [...document.body.children].filter(e => e.id !== 'root' && e.tagName !== 'SCRIPT').map(e => e.outerHTML);
  return { main: main ? main.outerHTML : null, css, portals, title: document.querySelector('h1,h2,h3,h4,h5')?.textContent };
}"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w in (1440, 390):
            pg = await b.new_page(viewport={"width": w, "height": 900})
            for t in ROUTES:
                errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                await pg.goto(f"http://127.0.0.1:5173/?t={t}", wait_until="networkidle")
                await pg.wait_for_timeout(1200)
                d = await pg.evaluate(JS)
                d["errors"] = errs
                json.dump(d, open(f"cap/{t}-{w}.json", "w"))
                await pg.screenshot(path=f"cap/{t}-{w}.png", full_page=(w == 1440))
                print(t, w, len(d["main"] or ""), d["title"], errs[:1])
            await pg.close()
        await b.close()
asyncio.run(main())
