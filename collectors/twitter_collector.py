import asyncio
import json
import os
import time
from typing import List, Optional
from playwright.async_api import async_playwright

COOKIES_FILE = "data/twitter_cookies.json"


async def _collect_twitter_async(keyword: str, limit: int, username: Optional[str], password: Optional[str], cookies=None):
    results = []
    async with async_playwright() as p:
        # 👇 Launch browser visibly so we can debug login
        browser = await p.chromium.launch(headless=False, slow_mo=200)
        context = await browser.new_context()

        # --- Load cookies if available ---
        if cookies:
            print("🔹 Using cookies from environment...")
            await context.add_cookies(cookies)
        elif os.path.exists(COOKIES_FILE):
            print("🔹 Loading cookies from local file...")
            with open(COOKIES_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
                await context.add_cookies(saved)

        page = await context.new_page()
        await page.goto("https://x.com/login", timeout=60000)
        print("🌐 Opening Twitter login page...")

        # --- Perform login if necessary ---
        if username and password and "login" in page.url:
            print("🔑 Logging into Twitter...")
            try:
                await page.fill('input[name="text"]', username)
                await page.keyboard.press("Enter")
                await page.wait_for_timeout(2000)
                await page.fill('input[name="password"]', password)
                await page.keyboard.press("Enter")
                await page.wait_for_timeout(5000)

                # --- Save cookies for next time ---
                cookies = await context.cookies()
                os.makedirs("data", exist_ok=True)
                with open(COOKIES_FILE, "w", encoding="utf-8") as f:
                    json.dump(cookies, f, indent=2)
                print("✅ Logged in and cookies saved.")
            except Exception as e:
                print(f"⚠️ Login may have failed: {e}")

        # --- Navigate to search page ---
        search_url = f"https://x.com/search?q={keyword}&src=typed_query&f=live"
        print(f"🔍 Searching for: {keyword}")
        await page.goto(search_url, wait_until="domcontentloaded")

        # --- Wait for tweets to appear ---
        try:
            await page.wait_for_selector("article", timeout=40000)
            print("✅ Tweets detected, scraping...")
        except Exception:
            print("⚠️ No tweets detected yet. Scrolling manually...")

        # --- Scroll loop to load tweets ---
        prev_height = 0
        while len(results) < limit:
            tweets = await page.query_selector_all("article")
            for t in tweets:
                try:
                    username_el = await t.query_selector('div[dir="ltr"] a[href^="/"]')
                    text_el = await t.inner_text()
                    url = await t.evaluate(
                        """el => {
                            let link = el.querySelector('a[href*="/status/"]');
                            return link ? link.href : null;
                        }"""
                    )
                    if not url:
                        continue
                    rec = {
                        "platform": "twitter",
                        "username": (await username_el.inner_text()) if username_el else "",
                        "post_url": url,
                        "text": text_el,
                        "like_count": 0,
                        "comment_count": 0,
                        "share_count": 0,
                    }
                    if rec not in results:
                        results.append(rec)
                except Exception:
                    continue

            await page.evaluate("window.scrollBy(0, document.body.scrollHeight)")
            await asyncio.sleep(2)
            height = await page.evaluate("document.body.scrollHeight")
            if height == prev_height:
                print("🔚 Reached end of scroll or no new tweets loaded.")
                break
            prev_height = height

        await browser.close()
        print(f"✅ Done. Collected {len(results[:limit])} tweets for '{keyword}'.")
        return results[:limit]


def collect_twitter_by_keywords(keyword: str, limit: int = 100, username=None, password=None, cookies=None) -> List[dict]:
    """Collects tweets via Playwright login automation."""
    return asyncio.run(_collect_twitter_async(keyword, limit, username, password, cookies))
