from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import sqlite3
import os

app = FastAPI(title="TODO Service", description="CRUD operations for TODO items")

# Database path - using /app/data for Docker volume
DATA_DIR = os.environ.get("DATA_DIR", "/app/data")
DB_PATH = os.path.join(DATA_DIR, "todo.db")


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
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed BOOLEAN DEFAULT FALSE
        )
    """)
    conn.commit()
    conn.close()


# Initialize database on startup
@app.on_event("startup")
def startup():
    init_db()


class ItemCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False


class ItemUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None


class Item(BaseModel):
    id: int
    title: str
    description: Optional[str]
    completed: bool


@app.post("/items", response_model=Item, status_code=201)
def create_item(item: ItemCreate):
    """Create a new TODO item."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
        (item.title, item.description, item.completed)
    )
    conn.commit()
    item_id = cursor.lastrowid
    conn.close()
    
    return Item(
        id=item_id,
        title=item.title,
        description=item.description,
        completed=item.completed
    )


@app.get("/items", response_model=list[Item])
def get_items():
    """Get all TODO items."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, title, description, completed FROM items")
    rows = cursor.fetchall()
    conn.close()
    
    return [
        Item(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            completed=bool(row["completed"])
        )
        for row in rows
    ]


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int):
    """Get a TODO item by ID."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, title, description, completed FROM items WHERE id = ?",
        (item_id,)
    )
    row = cursor.fetchone()
    conn.close()
    
    if not row:
        raise HTTPException(status_code=404, detail="Item not found")
    
    return Item(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"])
    )


@app.put("/items/{item_id}", response_model=Item)
def update_item(item_id: int, item: ItemUpdate):
    """Update a TODO item by ID."""
    conn = get_db()
    cursor = conn.cursor()
    
    # Check if item exists
    cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
    existing = cursor.fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Item not found")
    
    # Build update query
    updates = []
    values = []
    if item.title is not None:
        updates.append("title = ?")
        values.append(item.title)
    if item.description is not None:
        updates.append("description = ?")
        values.append(item.description)
    if item.completed is not None:
        updates.append("completed = ?")
        values.append(item.completed)
    
    if updates:
        values.append(item_id)
        cursor.execute(
            f"UPDATE items SET {', '.join(updates)} WHERE id = ?",
            values
        )
        conn.commit()
    
    # Fetch updated item
    cursor.execute(
        "SELECT id, title, description, completed FROM items WHERE id = ?",
        (item_id,)
    )
    row = cursor.fetchone()
    conn.close()
    
    return Item(
        id=row["id"],
        title=row["title"],
        description=row["description"],
        completed=bool(row["completed"])
    )


@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    """Delete a TODO item by ID."""
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
    if not cursor.fetchone():
        conn.close()
        raise HTTPException(status_code=404, detail="Item not found")
    
    cursor.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    
    return {"message": "Item deleted successfully"}

