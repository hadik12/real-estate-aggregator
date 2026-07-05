import json
import sqlite3
from pathlib import Path

from models import Listing

DB_PATH = Path(__file__).parent / "listings.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS listings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    district TEXT, rooms INTEGER, area REAL, price INTEGER,
    address TEXT, photo TEXT, summary TEXT, description TEXT, sources TEXT
);
"""


def connect(path=DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def replace_all(conn, listings: list[Listing]) -> None:
    conn.execute("DELETE FROM listings")
    conn.executemany(
        "INSERT INTO listings (district, rooms, area, price, address, photo, summary, description, sources)"
        " VALUES (?,?,?,?,?,?,?,?,?)",
        [(l.district, l.rooms, l.area, l.price, l.address, l.photo, l.summary,
          l.description, json.dumps(sorted(set(l.sources)))) for l in listings],
    )
    conn.commit()


def _row_to_dict(row: sqlite3.Row) -> dict:
    d = dict(row)
    d["sources"] = json.loads(d["sources"] or "[]")
    return d


def query(conn, min_price=None, max_price=None, district=None, rooms=None, min_area=None) -> list[dict]:
    sql = "SELECT * FROM listings WHERE 1=1"
    params: list = []
    if min_price is not None:
        sql += " AND price >= ?"; params.append(min_price)
    if max_price is not None:
        sql += " AND price <= ?"; params.append(max_price)
    if district:
        sql += " AND district = ?"; params.append(district)
    if rooms is not None:
        sql += " AND rooms = ?"; params.append(rooms)
    if min_area is not None:
        sql += " AND area >= ?"; params.append(min_area)
    sql += " ORDER BY price ASC"
    return [_row_to_dict(r) for r in conn.execute(sql, params)]


def get(conn, listing_id: int) -> dict | None:
    row = conn.execute("SELECT * FROM listings WHERE id = ?", (listing_id,)).fetchone()
    return _row_to_dict(row) if row else None


def districts(conn) -> list[str]:
    return [r[0] for r in conn.execute("SELECT DISTINCT district FROM listings ORDER BY district")]


def count(conn) -> int:
    return conn.execute("SELECT COUNT(*) FROM listings").fetchone()[0]
