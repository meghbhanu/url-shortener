import random
import string
from typing import Optional

from sqlalchemy.orm import Session 
from sqlalchemy.exc import IntegrityError

from app.models import URL


def _generate_code(length: int = 6) -> str:
    """Generates a random alphanumeric code."""
    chars = string.ascii_letters + string.digits
    return ''.join(random.choices(chars, k=length))


def shorten_url(db: Session, original_url: str) -> str:
    # First, try to find an existing URL with the same original_url
    existing = db.query(URL).filter(URL.original_url == original_url).first()
    if existing:
        return existing.short_code

    # Generate a unique code
    for _ in range(5):  # Try up to 5 times to avoid collisions
        code = _generate_code()
        try:
            url_entry = URL(short_code=code, original_url=original_url)
            db.add(url_entry)
            db.commit()
            return code
        except IntegrityError:
            db.rollback()  # Code collision, try again
    raise RuntimeError("Failed to generate a unique short code after 5 attempts.")


def resolve_url(db: Session, code: str) -> Optional[URL]:
    return db.query(URL).filter(URL.short_code == code).first()


def get_all_urls(db: Session) -> list[URL]:
    return db.query(URL).all()