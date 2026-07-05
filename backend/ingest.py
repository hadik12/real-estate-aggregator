import sys
from pathlib import Path

from dotenv import load_dotenv

import db
import description_generator
import scraper
from dedup import deduplicate
from gemini_client import RotatingClient, api_keys


def main() -> None:
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8")
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")
    raw = scraper.scrape_all()
    print(f"Scraped {len(raw)} raw listings from {len(scraper.SOURCES)} sources.")

    unique = deduplicate(raw)
    merged = sum(1 for l in unique if len(set(l.sources)) > 1)
    print(f"After dedup: {len(unique)} unique listings ({merged} merged across sources).")

    client = RotatingClient(api_keys())
    print(f"Generating descriptions (batched, {client.key_count} key(s))...")
    description_generator.generate(client, unique)

    conn = db.connect()
    db.replace_all(conn, unique)
    print(f"Stored {db.count(conn)} listings in {db.DB_PATH.name}.")
    print("\nSample:")
    for l in unique[:3]:
        print(f"  ${l.price:,} · {l.rooms}-room · {l.district} · {l.area:g}m² · sources={sorted(set(l.sources))}")
        print(f"    {l.summary}")


if __name__ == "__main__":
    main()
