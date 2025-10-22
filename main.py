import json
import os
from collectors.twitter_collector import collect_twitter_by_keywords
from collectors.instagram_collector import collect_instagram_posts
from collectors.tiktok_collector import collect_tiktok_posts
from collectors.filters import filter_posts
from utils.exporter import export_to_csv
from utils.login_helpers import load_env_cookies


def main():
    # --- Load config file ---
    if not os.path.exists("config.json"):
        raise FileNotFoundError("Missing config.json. Run sample_run.py first to generate a template.")
    cfg = json.load(open("config.json"))

    all_posts = []

    # --- Load browser cookies or login credentials ---
    cookies = load_env_cookies()

    # --- Twitter (Playwright version) ---
    print("Collecting Twitter (Playwright)...")
    twitter_cfg = cfg.get("twitter", {})
    for kw in twitter_cfg.get("keywords", []):
        items = collect_twitter_by_keywords(
            keyword=kw,
            limit=twitter_cfg.get("max_results_per_keyword", 300),
            username=twitter_cfg.get("username"),
            password=twitter_cfg.get("password"),
            cookies=cookies.get("twitter")
        )
        all_posts.extend(items)
        print(f"  Collected {len(items)} tweets for '{kw}'")

    # --- Instagram ---
    print("Collecting Instagram (Playwright)...")
    ig = collect_instagram_posts(
        max_posts=cfg.get("instagram", {}).get("max_posts", 300),
        cookies=cookies.get("instagram")
    )
    print("  Instagram collected", len(ig))
    all_posts.extend(ig)

    # --- TikTok ---
    print("Collecting TikTok (Playwright)...")
    tt = collect_tiktok_posts(
        max_posts=cfg.get("tiktok", {}).get("max_posts", 300),
        cookies=cookies.get("tiktok")
    )
    print("  TikTok collected", len(tt))
    all_posts.extend(tt)

    # --- Filtering ---
    print("Filtering collected posts...")
    filtered = filter_posts(all_posts, cfg.get("filter", {}))
    print(f"Filtered down to {len(filtered)} low-engagement, English, non-NSFW posts")

    # --- Deduplicate by post_url ---
    seen = set()
    dedup = []
    for p in filtered:
        url = p.get("post_url")
        if url and url not in seen:
            seen.add(url)
            dedup.append(p)

    # --- Export ---
    csv_path = cfg.get("export", {}).get("csv_path", "data/social_links.csv")
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    export_to_csv(dedup, csv_path)
    print(f"✅ Export complete: {len(dedup)} posts saved to {csv_path}")


if __name__ == "__main__":
    main()
