import json, os
from collectors.twitter_collector import collect_twitter_by_keywords
from collectors.instagram_collector import collect_instagram_posts
from collectors.tiktok_collector import collect_tiktok_posts
from collectors.filters import filter_posts
from utils.exporter import export_to_csv
from utils.login_helpers import load_env_cookies

def main():
    cfg = json.load(open('config.json'))
    all_posts = []
    # Twitter
    print('Collecting Twitter via snscrape...')
    for kw in cfg['twitter']['keywords']:
        items = collect_twitter_by_keywords(kw, limit=cfg['twitter'].get('max_results_per_keyword',2000))
        all_posts.extend(items)
        print('  collected', len(items), 'for', kw)
    # Playwright cookies
    cookies = load_env_cookies()
    # Instagram
    print('Collecting Instagram (Playwright)...')
    ig = collect_instagram_posts(max_posts=cfg['instagram'].get('max_posts',300), cookies=cookies.get('instagram'))
    print('  instagram collected', len(ig))
    all_posts.extend(ig)
    # TikTok
    print('Collecting TikTok (Playwright)...')
    tt = collect_tiktok_posts(max_posts=cfg['tiktok'].get('max_posts',300), cookies=cookies.get('tiktok'))
    print('  tiktok collected', len(tt))
    all_posts.extend(tt)
    # Filter
    filtered = filter_posts(all_posts, cfg['filter'])
    print('Filtered down to', len(filtered), 'low-engagement, english, non-NSFW posts')
    # Deduplicate by post_url
    seen = set(); dedup = []
    for p in filtered:
        if p.get('post_url') in seen:
            continue
        seen.add(p.get('post_url'))
        dedup.append(p)
    csv_path = cfg['export'].get('csv_path','data/social_links.csv')
    export_to_csv(dedup, csv_path)

if __name__ == '__main__':
    main()
