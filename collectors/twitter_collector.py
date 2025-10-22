# collectors/twitter_collector.py
from typing import List
import sys, importlib.machinery

# --- Compatibility patch for Python 3.12+ ---
# snscrape uses deprecated import machinery internally, causing
# "AttributeError: 'FileFinder' object has no attribute 'find_module'"
# This monkey-patch restores that attribute safely for new Python versions.
if not hasattr(importlib.machinery.FileFinder, "find_module"):
    importlib.machinery.FileFinder.find_module = lambda self, fullname, path=None: None
# --------------------------------------------

import snscrape.modules.twitter as sntwitter
import time

def collect_twitter_by_keywords(keyword: str, limit: int = 1000) -> List[dict]:
    """
    Collect public Twitter posts for a given keyword.
    Filters for English-language tweets and low engagement.
    """
    results = []
    query = f'{keyword} lang:en' if 'lang:' not in keyword else keyword
    for i, tweet in enumerate(sntwitter.TwitterSearchScraper(query).get_items()):
        if i >= limit:
            break
        try:
            text = getattr(tweet, 'content', '')
            rec = {
                'platform': 'twitter',
                'username': tweet.user.username,
                'post_url': f'https://x.com/{tweet.user.username}/status/{tweet.id}',
                'like_count': getattr(tweet, 'likeCount', 0) or 0,
                'comment_count': getattr(tweet, 'replyCount', 0) or 0,
                'share_count': getattr(tweet, 'retweetCount', 0) or 0,
                'text': text,
            }

            # --- Optional low-engagement filter (keep only low-activity tweets) ---
            total_engagement = rec['like_count'] + rec['comment_count'] + rec['share_count']
            if total_engagement < 50:
                results.append(rec)
        except Exception:
            continue

    time.sleep(0.1)
    return results
