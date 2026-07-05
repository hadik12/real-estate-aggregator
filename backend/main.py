from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

import db

app = FastAPI(title="Real Estate Aggregator")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

DIST = Path(__file__).resolve().parent.parent / "frontend" / "dist"


def _conn():
    return db.connect()


@app.get("/listings")
def list_listings(
    min_price: int | None = Query(None),
    max_price: int | None = Query(None),
    district: str | None = Query(None),
    rooms: int | None = Query(None),
    min_area: float | None = Query(None),
):
    conn = _conn()
    try:
        return db.query(conn, min_price, max_price, district, rooms, min_area)
    finally:
        conn.close()


@app.get("/listings/{listing_id}")
def get_listing(listing_id: int):
    conn = _conn()
    try:
        item = db.get(conn, listing_id)
        if not item:
            return JSONResponse(status_code=404, content={"error": "listing not found"})
        return item
    finally:
        conn.close()


@app.get("/meta")
def meta():
    conn = _conn()
    try:
        rows = db.query(conn)
        prices = [r["price"] for r in rows] or [0]
        return {
            "districts": db.districts(conn),
            "rooms": sorted({r["rooms"] for r in rows}),
            "min_price": min(prices), "max_price": max(prices), "count": len(rows),
        }
    finally:
        conn.close()


if (DIST / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")

    @app.get("/")
    def index():
        return FileResponse(DIST / "index.html")
