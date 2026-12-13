import json
import os
import sqlite3
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), "database", "products.db")
SAMPLE_PATH = os.path.join(os.path.dirname(__file__), "sample_data", "sample_products.json")


def get_connection(db_path=DB_PATH):
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path=DB_PATH):
    conn = get_connection(db_path)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            product_price REAL NOT NULL,
            product_rating REAL DEFAULT 0.0,
            review_count INTEGER DEFAULT 0,
            availability TEXT DEFAULT 'In Stock',
            product_image TEXT,
            product_url TEXT UNIQUE NOT NULL,
            source_mode TEXT DEFAULT 'DEMO',
            date_added TEXT NOT NULL
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS price_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER NOT NULL,
            price REAL NOT NULL,
            recorded_at TEXT NOT NULL,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
        );
    """)

    conn.commit()

    # Seed sample products if empty
    count = cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    if count == 0 and os.path.exists(SAMPLE_PATH):
        with open(SAMPLE_PATH, "r", encoding="utf-8-sig") as f:
            samples = json.load(f)
        for item in samples:
            upsert_product(item, db_path=db_path)

    conn.close()


def create_user(username, email, password, db_path=DB_PATH):
    conn = get_connection(db_path)
    try:
        conn.execute(
            "INSERT INTO users (username, email, password_hash, created_at) VALUES (?, ?, ?, ?)",
            (username.strip(), email.strip().lower(), generate_password_hash(password), datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit()
        return True, "Account created successfully."
    except sqlite3.IntegrityError:
        return False, "Username or email already exists."
    finally:
        conn.close()


def authenticate_user(email, password, db_path=DB_PATH):
    conn = get_connection(db_path)
    user = conn.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),)).fetchone()
    conn.close()
    if user and check_password_hash(user["password_hash"], password):
        return dict(user)
    return None


def upsert_product(data, db_path=DB_PATH):
    conn = get_connection(db_path)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    existing = conn.execute("SELECT id, product_price FROM products WHERE product_url = ?", (data["product_url"],)).fetchone()

    if existing:
        product_id = existing["id"]
        conn.execute("""
            UPDATE products
            SET product_name = ?, product_price = ?, product_rating = ?, review_count = ?,
                availability = ?, product_image = ?, source_mode = ?
            WHERE id = ?
        """, (
            data["product_name"], float(data["product_price"]), float(data.get("product_rating", 0)),
            int(data.get("review_count", 0)), data.get("availability", "In Stock"),
            data.get("product_image", ""), data.get("source_mode", "DEMO"), product_id
        ))
        conn.execute("INSERT INTO price_history (product_id, price, recorded_at) VALUES (?, ?, ?)", (product_id, float(data["product_price"]), now))
        conn.commit()
        conn.close()
        return product_id, False

    cur = conn.execute("""
        INSERT INTO products (product_name, product_price, product_rating, review_count, availability, product_image, product_url, source_mode, date_added)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["product_name"], float(data["product_price"]), float(data.get("product_rating", 0)),
        int(data.get("review_count", 0)), data.get("availability", "In Stock"),
        data.get("product_image", ""), data["product_url"], data.get("source_mode", "DEMO"), now
    ))
    product_id = cur.lastrowid
    conn.execute("INSERT INTO price_history (product_id, price, recorded_at) VALUES (?, ?, ?)", (product_id, float(data["product_price"]), now))
    conn.commit()
    conn.close()
    return product_id, True


def get_products(q="", availability="", sort="date_desc", db_path=DB_PATH):
    conn = get_connection(db_path)
    query = "SELECT * FROM products WHERE 1=1"
    params = []

    if q:
        query += " AND (product_name LIKE ? OR product_url LIKE ?)"
        like_q = f"%{q}%"
        params.extend([like_q, like_q])
    if availability:
        query += " AND availability = ?"
        params.append(availability)

    sort_map = {
        "date_desc": "date_added DESC, id DESC",
        "price_asc": "product_price ASC",
        "price_desc": "product_price DESC",
        "rating_desc": "product_rating DESC",
    }
    query += f" ORDER BY {sort_map.get(sort, 'date_added DESC, id DESC')}"

    rows = [dict(r) for r in conn.execute(query, params).fetchall()]
    conn.close()
    return rows


def get_product_by_id(product_id, db_path=DB_PATH):
    conn = get_connection(db_path)
    row = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
    history = [dict(h) for h in conn.execute("SELECT price, recorded_at FROM price_history WHERE product_id = ? ORDER BY id ASC", (product_id,)).fetchall()]
    conn.close()
    if not row:
        return None, []
    return dict(row), history


def update_product_price(product_id, new_price, availability, db_path=DB_PATH):
    conn = get_connection(db_path)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute("UPDATE products SET product_price = ?, availability = ? WHERE id = ?", (float(new_price), availability, product_id))
    conn.execute("INSERT INTO price_history (product_id, price, recorded_at) VALUES (?, ?, ?)", (product_id, float(new_price), now))
    conn.commit()
    conn.close()


def delete_product_by_id(product_id, db_path=DB_PATH):
    conn = get_connection(db_path)
    conn.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()


def get_stats(db_path=DB_PATH):
    conn = get_connection(db_path)
    row = conn.execute("SELECT COUNT(*) AS total, COALESCE(AVG(product_price), 0) AS avg_price, COALESCE(AVG(product_rating), 0) AS avg_rating FROM products").fetchone()
    conn.close()
    return {
        "total_products": row["total"],
        "avg_price": round(row["avg_price"], 2),
        "avg_rating": round(row["avg_rating"], 2),
    }
