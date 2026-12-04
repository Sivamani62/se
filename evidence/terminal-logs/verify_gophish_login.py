import asyncio
from playwright.async_api import async_playwright

NEW = "MeridianLab!2026"

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(ignore_https_errors=True, viewport={"width":1600,"height":1000})
        page = await ctx.new_page()
        await page.goto("https://127.0.0.1:3333/login?next=%2F", wait_until="domcontentloaded")
        await page.fill('input[name="username"]', "admin")
        await page.fill('input[name="password"]', NEW)
        await page.click('button[type="submit"]')
        await page.wait_for_load_state("domcontentloaded")
        await page.wait_for_timeout(1000)
        txt = " ".join((await page.inner_text("body")).split())
        print("FINAL URL:", page.url)
        print("TITLE:", await page.title())
        print("HAS DASHBOARD:", "Dashboard" in txt)
        print("HAS NO CAMPAIGNS:", "No campaigns created yet" in txt)
        print("HAS ACCOUNT SETTINGS:", "Account Settings" in txt)
        await b.close()

asyncio.run(main())
