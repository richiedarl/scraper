import os
from dotenv import load_dotenv
from typing import Dict, List
load_dotenv()
import http.cookies as Cookie

def parse_cookie_string(cookie_str: str) -> List[Dict]:
    """Parse 'name=value; name2=value2' into list of dicts with name/value."""
    cookies = []
    if not cookie_str:
        return cookies
    morsel = Cookie.SimpleCookie()
    morsel.load(cookie_str)
    for key, m in morsel.items():
        cookies.append({
            'name': key,
            'value': m.value
        })
    return cookies

def load_env_cookies():
    return {
        'instagram': parse_cookie_string(os.getenv('IG_COOKIES', '')),
        'tiktok': parse_cookie_string(os.getenv('TIKTOK_COOKIES', ''))
    }
