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

def collect_instagram_posts(max_posts: int = 300, cookies: List[Dict] = None) -> List[Dict]:
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        if cookies:
            try:
                inject_cookies(context, cookies, '.instagram.com')
            except Exception as e:
                print('cookie inject failed', e)
        page = context.new_page()
        page.goto('https://www.instagram.com/explore/', timeout=60000)
        time.sleep(2)
        collected = set()
        while len(results) < max_posts:
            cards = page.query_selector_all('article a')
            for a in cards:
                href = a.get_attribute('href')
                if not href:
                    continue
                if '/p/' not in href:
                    continue
                url = 'https://www.instagram.com' + href.split('?')[0]
                if url in collected:
                    continue
                try:
                    page2 = context.new_page()
                    page2.goto(url, timeout=30000)
                    time.sleep(1)
                    likes = None
                    comments = None
                    text = page2.inner_text('article') if page2.query_selector('article') else ''
                    results.append({'platform': 'instagram','username': None,'post_url': url,'like_count': likes,'comment_count':comments,'share_count': None,'text': text})
                    collected.add(url)
                    page2.close()
                except Exception:
                    continue
                if len(results) >= max_posts:
                    break
            page.mouse.wheel(0, 1000)
            time.sleep(1)
        browser.close()
    return results
