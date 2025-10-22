from typing import List, Dict
from playwright.sync_api import sync_playwright
import time

def inject_cookies(context, cookies: List[Dict], domain: str):
    formatted = []
    for c in cookies:
        entry = { 'name': c['name'], 'value': c['value'], 'domain': domain }
        formatted.append(entry)
    try:
        context.add_cookies(formatted)
    except Exception as e:
        print('inject cookies err', e)

def collect_tiktok_posts(max_posts: int = 300, cookies: List[Dict] = None) -> List[Dict]:
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        if cookies:
            try:
                inject_cookies(context, cookies, '.tiktok.com')
            except Exception as e:
                print('cookie inject failed', e)
        page = context.new_page()
        page.goto('https://www.tiktok.com/foryou', timeout=60000)
        time.sleep(2)
        collected = set()
        while len(results) < max_posts:
            posts = page.query_selector_all('article')
            for post in posts:
                try:
                    link = post.query_selector('a')
                    href = link.get_attribute('href') if link else None
                    if not href:
                        continue
                    if href in collected:
                        continue
                    text = post.inner_text() if post else ''
                    results.append({'platform':'tiktok','username':None,'post_url':href,'like_count':None,'comment_count':None,'share_count':None,'text':text})
                    collected.add(href)
                except Exception:
                    continue
                if len(results) >= max_posts:
                    break
            page.mouse.wheel(0, 1000)
            time.sleep(1)
        browser.close()
    return results
