from langdetect import detect, DetectorFactory
DetectorFactory.seed = 0
from typing import List, Dict

def is_english(text: str) -> bool:
    if not text:
        return False
    try:
        return detect(text) == 'en'
    except Exception:
        try:
            return all(ord(c) < 128 for c in text)
        except Exception:
            return False

def contains_nsfw(text: str, banned: List[str]) -> bool:
    if not text:
        return False
    t = text.lower()
    for b in banned:
        if b in t:
            return True
    return False

def filter_posts(posts: List[Dict], cfg: Dict) -> List[Dict]:
    res = []
    for p in posts:
        likes = p.get('like_count') or 0
        comments = p.get('comment_count') or 0
        text = p.get('text') or ''
        if likes > cfg.get('max_likes', 25):
            continue
        if comments > cfg.get('max_comments', 5):
            continue
        if not is_english(text):
            continue
        if contains_nsfw(text, cfg.get('nsfw_keywords', [])):
            continue
        res.append(p)
    return res
