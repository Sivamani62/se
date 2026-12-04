import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(ignore_https_errors=True, viewport={"width":1440,"height":900})
        page = await ctx.new_page()
        await page.goto("https://127.0.0.1:3333/", wait_until="domcontentloaded", timeout=20000)
        await page.wait_for_timeout(1500)
        print("URL:", page.url)
        print("TITLE:", await page.title())
        html = await page.content()
        print(html[:9000])
        await b.close()

asyncio.run(main())
