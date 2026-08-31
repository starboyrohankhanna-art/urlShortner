"""FastAPI URL shortener application."""
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from . import models
from .database import engine, get_db
from .schemas import URLCreate, URLInfo, URLStats
from .shortener import generate_short_code

models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="URL Shortener",
    description="A fast, minimal URL shortener built with FastAPI.",
    version="1.0.0",
)

MAX_CODE_ATTEMPTS = 5


def _build_short_url(request: Request, short_code: str) -> str:
    base = str(request.base_url).rstrip("/")
    return f"{base}/{short_code}"


@app.get("/", tags=["meta"])
def root():
    return {"service": "URL Shortener", "docs": "/docs"}


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}


@app.post("/shorten", response_model=URLInfo, tags=["urls"])
def shorten_url(
    payload: URLCreate, request: Request, db: Session = Depends(get_db)
):
    target_url = str(payload.url)

    if payload.custom_alias:
        existing = (
            db.query(models.URL)
            .filter(models.URL.short_code == payload.custom_alias)
            .first()
        )
        if existing:
            raise HTTPException(
                status_code=409, detail="Custom alias already in use"
            )
        short_code = payload.custom_alias
    else:
        short_code = _generate_unique_code(db)

    url = models.URL(short_code=short_code, target_url=target_url)
    db.add(url)
    db.commit()
    db.refresh(url)

    return URLInfo(
        short_code=url.short_code,
        short_url=_build_short_url(request, url.short_code),
        target_url=url.target_url,
        clicks=url.clicks,
    )


@app.get("/stats/{short_code}", response_model=URLStats, tags=["urls"])
def get_stats(short_code: str, db: Session = Depends(get_db)):
    url = _get_url_or_404(db, short_code)
    return url


@app.get("/{short_code}", tags=["urls"])
def redirect_to_target(short_code: str, db: Session = Depends(get_db)):
    url = _get_url_or_404(db, short_code)
    url.clicks += 1
    db.commit()
    return RedirectResponse(url=url.target_url)


def _generate_unique_code(db: Session) -> str:
    for _ in range(MAX_CODE_ATTEMPTS):
        code = generate_short_code()
        exists = (
            db.query(models.URL).filter(models.URL.short_code == code).first()
        )
        if not exists:
            return code
    raise HTTPException(
        status_code=500, detail="Could not generate a unique short code"
    )


def _get_url_or_404(db: Session, short_code: str) -> models.URL:
    url = (
        db.query(models.URL)
        .filter(models.URL.short_code == short_code)
        .first()
    )
    if url is None:
        raise HTTPException(status_code=404, detail="Short code not found")
    return url
