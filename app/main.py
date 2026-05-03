from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

from app.shortener import shorten_url, resolve_url, get_all_urls

app = FastAPI(
    title="URL Shortener",
    description="A simple URL shortener service built with FastAPI.",
    version="0.1.0",
)


class ShortenRequest(BaseModel):
    url: HttpUrl


class ShortenResponse(BaseModel):
    orginal_url: str 
    short_code: str
    short_url: str


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "version": "0.1.0"}


@app.post("/shorten", response_model=ShortenResponse, tags=["URLs"])
def shorten(request: ShortenRequest):
    original = str(request.url)
    code = shorten_url(original)
    short_url = f"http://localhost:8000/{code}"
    return ShortenResponse(orginal_url=original, short_code=code, short_url=short_url)


@app.get("/{code}", tags=["URLs"])
def redirect(code: str):
    original_url = resolve_url(code)
    if not original_url:
        raise HTTPException(status_code=404, detail=f"Short code '{code}' not found")
    return RedirectResponse(url=original_url)


@app.get("/debug/urls", tags=["Debug"])
def list_urls():
    return get_all_urls()