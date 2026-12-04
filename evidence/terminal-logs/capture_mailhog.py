import asyncio, sys
from playwright.async_api import async_playwright

SHOT = sys.argv[1]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 1500, "height": 950})
        page = await ctx.new_page()
        await page.goto("http://127.0.0.1:8025/", wait_until="domcontentloaded")
        await page.wait_for_timeout(1200)
        # Open the captured message so the body and headers are visible.
        subj = page.get_by_text("[LAB SIMULATION] Day 2 mail-sink test - sealed environment proof").first
        await subj.click()
        await page.wait_for_timeout(900)
        print("url:", page.url)
        print("opened text:", " ".join((await page.inner_text("body")).split())[:700])
        await page.screenshot(path=SHOT, full_page=False)
        print("screenshot:", SHOT)
        await b.close()

asyncio.run(main())
