import random
import string
from typing import Optional

_url_store: dict[str, str] = {}


def _generate_code(length: int = 6) -> str:
    """Generates a random alphanumeric code."""
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))


def shorten_url(original_url: str) -> str:
    for code, url in _url_store.items():
        if url == original_url:
            return code
        
    code = _generate_code()
    while code in _url_store:
        code = _generate_code()
    
    _url_store[code] = original_url
    return code


def resolve_url(code: str) -> Optional[str]:
    return _url_store.get(code)


def get_all_urls() -> dict[str, str]:
    return dict(_url_store)