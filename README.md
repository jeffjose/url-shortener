# URL Shortener

Minimal URL shortener with FastAPI backend and Svelte 5 frontend.

## Run Backend

```bash
cd backend
uv run uvicorn main:app --reload
```

Runs on http://localhost:8000

## Run Frontend

```bash
cd frontend
pnpm install
pnpm dev
```

Runs on http://localhost:5173

## API

- `POST /shorten` - Create short URL (body: `{"url": "https://example.com"}`)
- `GET /{short_code}` - Redirect to original URL
- `GET /api/urls` - List recent URLs
