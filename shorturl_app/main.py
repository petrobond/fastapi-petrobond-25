from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
import sqlite3
import os
import string
import random

app = FastAPI(title="Short URL Service", description="URL shortening service")

# Database path - using /app/data for Docker volume
DATA_DIR = os.environ.get("DATA_DIR", "/app/data")
DB_PATH = os.path.join(DATA_DIR, "shorturl.db")


def get_db():
    """Get database connection."""
    os.makedirs(DATA_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize database table."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            short_id TEXT UNIQUE NOT NULL,
            full_url TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


# Initialize database on startup
@app.on_event("startup")
def startup():
    init_db()


def generate_short_id(length: int = 6) -> str:
    """Generate a random short ID."""
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))


class URLCreate(BaseModel):
    url: str


class URLResponse(BaseModel):
    short_id: str
    short_url: str
    full_url: str


class URLStats(BaseModel):
    short_id: str
    full_url: str
    created_at: str


@app.post("/shorten", response_model=URLResponse, status_code=201)
def shorten_url(data: URLCreate):
    """Create a short URL for the given full URL."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Generate unique short_id
    while True:
        short_id = generate_short_id()
        cursor.execute("SELECT id FROM urls WHERE short_id = ?", (short_id,))
        if not cursor.fetchone():
            break
    
    cursor.execute(
        "INSERT INTO urls (short_id, full_url) VALUES (?, ?)",
        (short_id, data.url)
    )
    conn.commit()
    conn.close()
    
    return URLResponse(
        short_id=short_id,
        short_url=f"/{short_id}",
        full_url=data.url
    )


@app.get("/stats/{short_id}", response_model=URLStats)
def get_url_stats(short_id: str):
    """Get statistics for a short URL."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT short_id, full_url, created_at FROM urls WHERE short_id = ?",
        (short_id,)
    )
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="Short URL not found")
    
    return URLStats(
        short_id=row["short_id"],
        full_url=row["full_url"],
        created_at=str(row["created_at"])
    )


@app.get("/{short_id}")
def redirect_to_url(short_id: str):
    """Redirect to the full URL."""
    # Skip docs paths
    if short_id in ["docs", "openapi.json", "redoc"]:
        raise HTTPException(status_code=404, detail="Not found")
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT full_url FROM urls WHERE short_id = ?",
        (short_id,)
    )
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="Short URL not found")
    
    return RedirectResponse(url=row["full_url"], status_code=307)

