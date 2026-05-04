from fastapi import FastAPI, HTTPException
from fastapi.params import Depends
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
from sqlalchemy.orm import Session
from app.database import get_db
from app.shortener import shorten_url, resolve_url, get_all_urls

app = FastAPI(
    title="URL Shortener",
    description="Project 1 - now with Postgres persistence",
    version="0.2.0",
)


class ShortenRequest(BaseModel):
    url: HttpUrl


class ShortenResponse(BaseModel):
    orginal_url: str 
    short_code: str
    short_url: str
    click_count: int


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "version": "0.1.0"}


@app.post("/shorten", response_model=ShortenResponse, tags=["URLs"])
def shorten(request: ShortenRequest, db: Session = Depends(get_db)):
    original = str(request.url)
    code = shorten_url(db, original)
    short_url = f"http://localhost:8000/{code}"
    return ShortenResponse(orginal_url=original, short_code=code, short_url=short_url, click_count=0)


@app.get("/{code}", tags=["URLs"])
def redirect(code: str, db: Session = Depends(get_db)):
    url_entry = resolve_url(db, code)
    if not url_entry:
        raise HTTPException(status_code=404, detail=f"Short code '{code}' not found")
    return RedirectResponse(url=url_entry.original_url)


@app.get("/debug/urls", tags=["Debug"])
def list_urls(db: Session = Depends(get_db)):
    urls = get_all_urls(db)
    return [{"code": url.short_code, "url": url.original_url, "clicks": url.click_count} for url in urls]