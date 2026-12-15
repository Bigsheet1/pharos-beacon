import asyncio, json
from playwright.async_api import async_playwright
SC = ["dropzone", "date-range-picker", "confirm-dialog", "sheet-modal", "bulk-action-bar", "global-search", "autosave-status", "page-toolbar"]
CSSJS = "() => { const css = []; for (const s of document.styleSheets) { try { css.push([s.ownerNode?.dataset?.viteDevId || s.ownerNode?.getAttribute?.('data-mantine-styles') || 'x', [...s.cssRules].map(r => r.cssText).join('\\n')]); } catch (e) {} } return css; }"
JS = "() => ({ main: document.querySelector('main').outerHTML, portals: [...document.body.children].filter(e => e.id !== 'root' && e.tagName !== 'SCRIPT').map(e => e.outerHTML) })"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w in (1440, 390):
            pg = await b.new_page(viewport={"width": w, "height": 900})
            for c in SC:
                errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                await pg.goto(f"http://127.0.0.1:5173/?c={c}", wait_until="networkidle"); await pg.wait_for_timeout(1000)
                d = {"closed": await pg.evaluate(JS)}
                if c == "date-range-picker":
                    await pg.click('[data-sc="date-range-picker"] button'); await pg.wait_for_timeout(900)
                    d["open"] = await pg.evaluate(JS)
                if c == "global-search":
                    await pg.click('[data-sc="global-search trigger"] button, [data-sc="global-search trigger"] input, [data-sc="global-search trigger"] > *'); await pg.wait_for_timeout(900)
                    d["open"] = await pg.evaluate(JS)
                    await pg.keyboard.type("CLM"); await pg.wait_for_timeout(1200)
                    d["query"] = await pg.evaluate(JS)
                if c == "page-toolbar" and w == 390:
                    await pg.locator('[data-sc="page-toolbar"] button:visible').first.click(); await pg.wait_for_timeout(900)
                    d["open"] = await pg.evaluate(JS)
                d["css"] = await pg.evaluate(CSSJS)
                json.dump(d, open(f"cap/sc-{c}-{w}.json", "w"))
                await pg.screenshot(path=f"cap/sc-{c}-{w}.png")
                print(c, w, {k: (len(v["main"]), len(v["portals"])) for k, v in d.items() if k != "css"}, [e for e in errs if "__done__" not in e][:1])
        await b.close()
asyncio.run(main())
