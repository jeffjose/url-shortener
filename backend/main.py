from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
import sqlite3
import string
import random

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database setup
def init_db():
    conn = sqlite3.connect("urls.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY,
            short_code TEXT UNIQUE,
            original_url TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

class URLCreate(BaseModel):
    url: str

class URLResponse(BaseModel):
    short_code: str
    original_url: str

@app.post("/shorten", response_model=URLResponse)
def shorten_url(data: URLCreate):
    url = data.url.strip()
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url

    conn = sqlite3.connect("urls.db")
    cursor = conn.cursor()

    # Check if URL already exists
    cursor.execute("SELECT short_code FROM urls WHERE original_url = ?", (url,))
    existing = cursor.fetchone()
    if existing:
        conn.close()
        return URLResponse(short_code=existing[0], original_url=url)

    # Generate unique code
    short_code = generate_code()
    while True:
        cursor.execute("SELECT 1 FROM urls WHERE short_code = ?", (short_code,))
        if not cursor.fetchone():
            break
        short_code = generate_code()

    cursor.execute("INSERT INTO urls (short_code, original_url) VALUES (?, ?)",
                   (short_code, url))
    conn.commit()
    conn.close()

    return URLResponse(short_code=short_code, original_url=url)

@app.get("/{short_code}")
def redirect(short_code: str):
    conn = sqlite3.connect("urls.db")
    cursor = conn.cursor()
    cursor.execute("SELECT original_url FROM urls WHERE short_code = ?", (short_code,))
    result = cursor.fetchone()
    conn.close()

    if not result:
        raise HTTPException(status_code=404, detail="URL not found")

    return RedirectResponse(url=result[0], status_code=307)

@app.get("/api/urls")
def list_urls():
    conn = sqlite3.connect("urls.db")
    cursor = conn.cursor()
    cursor.execute("SELECT short_code, original_url FROM urls ORDER BY id DESC LIMIT 50")
    urls = [{"short_code": row[0], "original_url": row[1]} for row in cursor.fetchall()]
    conn.close()
    return urls
