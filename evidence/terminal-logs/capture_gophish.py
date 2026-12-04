import asyncio, sys
from playwright.async_api import async_playwright

OLD = "fe35471726133805"
NEW = "MeridianLab!2026"
SHOT = sys.argv[1]

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(ignore_https_errors=True, viewport={"width": 1600, "height": 1000})
        page = await ctx.new_page()

        # 1. Log in with the temporary password printed on first boot.
        await page.goto("https://127.0.0.1:3333/login?next=%2F", wait_until="domcontentloaded")
        await page.fill('input[name="username"]', "admin")
        await page.fill('input[name="password"]', OLD)
        await page.click('button[type="submit"]')
        await page.wait_for_load_state("domcontentloaded")
        await page.wait_for_timeout(800)

        # 2. Rotate the admin password via the forced reset form.
        if "/reset_password" in page.url:
            await page.fill('input[name="password"]', NEW)
            await page.fill('input[name="confirm_password"]', NEW)
            await page.click('button[type="submit"]')
            await page.wait_for_load_state("domcontentloaded")
            await page.wait_for_timeout(800)
        print("after reset:", page.url)

        # 3. Prove the new password works: log out, log back in with NEW only.
        await page.goto("https://127.0.0.1:3333/logout", wait_until="domcontentloaded")
        await page.wait_for_timeout(500)
        await page.goto("https://127.0.0.1:3333/login?next=%2F", wait_until="domcontentloaded")
        await page.fill('input[name="username"]', "admin")
        await page.fill('input[name="password"]', NEW)
        await page.click('button[type="submit"]')
        await page.wait_for_load_state("domcontentloaded")
        await page.wait_for_timeout(1500)

        print("final url:", page.url)
        print("title:", await page.title())
        body = await page.inner_text("body")
        print("dashboard snippet:", " ".join(body.split())[:400])

        await page.screenshot(path=SHOT, full_page=False)
        print("screenshot:", SHOT)
        await b.close()

asyncio.run(main())
