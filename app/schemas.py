"""Pydantic request/response schemas."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl


class URLCreate(BaseModel):
    url: HttpUrl = Field(..., description="The long URL to shorten")
    custom_alias: Optional[str] = Field(
        None,
        min_length=3,
        max_length=32,
        pattern=r"^[A-Za-z0-9_-]+$",
        description="Optional custom short code (letters, digits, - and _)",
    )


class URLInfo(BaseModel):
    short_code: str
    short_url: str
    target_url: str
    clicks: int


class URLStats(BaseModel):
    short_code: str
    target_url: str
    clicks: int
    created_at: datetime

    class Config:
        from_attributes = True
