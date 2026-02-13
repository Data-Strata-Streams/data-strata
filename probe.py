import asyncio
import csv
import os
from datetime import datetime
from dotenv import load_dotenv
from playwright.async_api import async_playwright

load_dotenv()

async def run_mobile_harvest():
    async with async_playwright() as p:
        iphone = p.devices['iPhone 13']
        PROXY_URL = os.getenv('PROXY_URL')
        USER = os.getenv('PROXY_USER')
        PASS = os.getenv('PROXY_PASS')

        print(f'🚀 Starting Secure Harvest...')
        browser = await p.chromium.launch(headless=True, proxy={'server': PROXY_URL, 'username': USER, 'password': PASS})
        context = await browser.new_context(**iphone)
        page = await context.new_page()
        all_leads = []
        try:
            await page.goto('https://www.redfin.com/city/30794/TX/Dallas', wait_until='domcontentloaded')
            current_page = 1
            while current_page <= 5:
                print(f'Processing Page {current_page}...')
                await page.wait_for_selector('text=$', timeout=15000)
                prices = await page.locator('.bp-Homecard__Price--value').all_text_contents()
                addresses = await page.locator('.bp-Homecard__Address').all_text_contents()
                for p_val, a_val in zip(prices, addresses):
                    all_leads.append([p_val.strip(), a_val.strip(), datetime.now().isoformat()])
                next_btn = page.locator('button[aria-label="next"]')
                if await next_btn.is_visible() and current_page < 5:
                    await next_btn.click()
                    await asyncio.sleep(5)
                    current_page += 1
                else:
                    break
            with open('dallas_mobile_leads.csv', 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Price', 'Address', 'Timestamp'])
                writer.writerows(all_leads)
            print(f'✅ SUCCESS: {len(all_leads)} leads saved.')
        finally:
            await browser.close()

if __name__ == '__main__':
    asyncio.run(run_mobile_harvest())
