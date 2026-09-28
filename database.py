import sqlite3
import os
import json

DB_PATH = os.path.join(os.path.dirname(__file__), "savdo.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            name TEXT NOT NULL,
            description TEXT DEFAULT '',
            photo_id TEXT DEFAULT '[]',
            file_id TEXT DEFAULT '',
            price INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS likes (
            user_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            PRIMARY KEY (user_id, item_id)
        );
        CREATE TABLE IF NOT EXISTS purchases (
            user_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            PRIMARY KEY (user_id, item_id)
        );
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            receipt_photo_id TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    conn.close()


def add_item(category, name, description, photo_id, file_id, price):
    if isinstance(photo_id, list):
        photo_id = json.dumps(photo_id)
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO items (category, name, description, photo_id, file_id, price) VALUES (?, ?, ?, ?, ?, ?)",
        (category, name, description, photo_id, file_id, price),
    )
    conn.commit()
    item_id = cur.lastrowid
    conn.close()
    return item_id


def get_item(item_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM items WHERE id=?", (item_id,))
    row = cur.fetchone()
    conn.close()
    return row


def get_items_by_category(category):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM items WHERE category=? ORDER BY id", (category,))
    rows = cur.fetchall()
    conn.close()
    return rows


def get_all_categories():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT category FROM items ORDER BY category")
    rows = cur.fetchall()
    conn.close()
    return [r["category"] for r in rows]


def update_item(item_id, field, value):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(f"UPDATE items SET {field}=? WHERE id=?", (value, item_id))
    conn.commit()
    conn.close()


def delete_item(item_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM items WHERE id=?", (item_id,))
    cur.execute("DELETE FROM likes WHERE item_id=?", (item_id,))
    cur.execute("DELETE FROM purchases WHERE item_id=?", (item_id,))
    cur.execute("DELETE FROM payments WHERE item_id=?", (item_id,))
    conn.commit()
    conn.close()


def toggle_like(user_id, item_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM likes WHERE user_id=? AND item_id=?", (user_id, item_id))
    if cur.fetchone():
        cur.execute("DELETE FROM likes WHERE user_id=? AND item_id=?", (user_id, item_id))
        liked = False
    else:
        cur.execute("INSERT INTO likes (user_id, item_id) VALUES (?, ?)", (user_id, item_id))
        liked = True
    conn.commit()
    conn.close()
    return liked


def get_liked_items(user_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT i.* FROM items i
        JOIN likes l ON i.id = l.item_id
        WHERE l.user_id=?
        ORDER BY i.id
    """, (user_id,))
    rows = cur.fetchall()
    conn.close()
    return rows


def get_likes_count(item_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM likes WHERE item_id=?", (item_id,))
    count = cur.fetchone()[0]
    conn.close()
    return count


def has_purchased(user_id, item_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM purchases WHERE user_id=? AND item_id=?", (user_id, item_id))
    row = cur.fetchone()
    conn.close()
    return row is not None


def add_purchase(user_id, item_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO purchases (user_id, item_id) VALUES (?, ?)", (user_id, item_id))
    conn.commit()
    conn.close()


def is_liked(user_id, item_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM likes WHERE user_id=? AND item_id=?", (user_id, item_id))
    row = cur.fetchone()
    conn.close()
    return row is not None


def format_price(price):
    if price == 0:
        return "Tekin"
    return f"{price:,} so'm"


def parse_photos(photo_id_str):
    if not photo_id_str:
        return []
    try:
        return json.loads(photo_id_str)
    except (json.JSONDecodeError, TypeError):
        if photo_id_str:
            return [photo_id_str]
        return []


def get_first_photo(photo_id_str):
    photos = parse_photos(photo_id_str)
    return photos[0] if photos else ""


def get_photo_count(photo_id_str):
    return len(parse_photos(photo_id_str))


def add_payment(user_id, item_id, receipt_photo_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO payments (user_id, item_id, receipt_photo_id) VALUES (?, ?, ?)",
        (user_id, item_id, receipt_photo_id),
    )
    conn.commit()
    payment_id = cur.lastrowid
    conn.close()
    return payment_id


def get_payment(payment_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM payments WHERE id=?", (payment_id,))
    row = cur.fetchone()
    conn.close()
    return row


def update_payment_status(payment_id, status):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE payments SET status=? WHERE id=?", (status, payment_id))
    conn.commit()
    conn.close()


def get_pending_payments():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT * FROM payments WHERE status='pending' ORDER BY created_at")
    rows = cur.fetchall()
    conn.close()
    return rows
