# URL Shortener

A fast, minimal URL shortener built with FastAPI and SQLite.

## Features

- Shorten any long URL into a compact short code
- Redirect from short code to the original URL
- Track click counts per short link
- Optional custom aliases
- Interactive API docs at `/docs`

## Setup

```powershell
# Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

## Run

```powershell
uvicorn app.main:app --reload
```

The API will be available at http://127.0.0.1:8000 and interactive docs at http://127.0.0.1:8000/docs.

## API

### Create a short URL

```
POST /shorten
Content-Type: application/json

{
  "url": "https://example.com/some/very/long/path",
  "custom_alias": "optional-alias"
}
```

Response:

```json
{
  "short_code": "abc123",
  "short_url": "http://127.0.0.1:8000/abc123",
  "target_url": "https://example.com/some/very/long/path",
  "clicks": 0
}
```

### Redirect

```
GET /{short_code}
```

Redirects (HTTP 307) to the original URL and increments the click counter.

### Stats

```
GET /stats/{short_code}
```

Returns metadata and click count for a short link.
