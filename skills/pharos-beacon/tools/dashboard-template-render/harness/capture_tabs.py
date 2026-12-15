import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for t in ["customer-detail", "settings"]:
            pg = await b.new_page(viewport={"width": 1440, "height": 900})
            await pg.goto(f"http://127.0.0.1:5173/?t={t}", wait_until="networkidle")
            await pg.wait_for_timeout(1200)
            d = json.load(open(f"cap/{t}-1440.json"))
            d["main"] = await pg.evaluate("() => document.querySelector('main').outerHTML")
            panels = {}
            tabs = await pg.query_selector_all('main [role="tab"]')
            for tab in tabs[1:]:
                await tab.click(); await pg.wait_for_timeout(500)
                pid = await tab.get_attribute("aria-controls")
                panels[pid] = await pg.evaluate("id => document.getElementById(id).innerHTML", pid)
            d["panels"] = panels
            json.dump(d, open(f"cap/{t}-1440.json", "w"))
            print(t, {k: len(v) for k, v in panels.items()})
        await b.close()
asyncio.run(main())
