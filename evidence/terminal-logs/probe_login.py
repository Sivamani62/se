import asyncio, sys
from playwright.async_api import async_playwright

PASSWORD = sys.argv[1] if len(sys.argv) > 1 else "ChangeMe123!"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(ignore_https_errors=True, viewport={"width":1440,"height":900})
        page = await ctx.new_page()
        await page.goto("https://127.0.0.1:3333/login?next=%2F", wait_until="domcontentloaded")
        await page.fill('input[name="username"]', "admin")
        await page.fill('input[name="password"]', PASSWORD)
        await page.click('button[type="submit"]')
        await page.wait_for_load_state("domcontentloaded")
        await page.wait_for_timeout(1500)
        print("AFTER LOGIN URL:", page.url)
        print("TITLE:", await page.title())
        html = await page.content()
        print(html[:6000])
        # save for inspection
        with open("/tmp/gophish-after-login.html","w") as f:
            f.write(html)
        await b.close()

asyncio.run(main())
