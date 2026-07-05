import re
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from models import Listing

BASE = Path(__file__).parent

SOURCES = {
    "CityHomes": {
        "file": "demo_sources/source_a.html", "item": "div.listing", "id_attr": "data-id",
        "price": ".price", "rooms": ".rooms", "area": ".area", "district": ".district",
        "address": ".addr", "desc": ".descr", "img": "img.thumb",
    },
    "KvartiraPortal": {
        "file": "demo_sources/source_b.html", "item": "article.property", "id_attr": "id",
        "price": "td.cost", "rooms": "td.beds", "area": "td.sqm", "district": "td.region",
        "address": "td.loc", "desc": ".about", "img": "figure img",
    },
}


def _num(text: str) -> float:
    m = re.search(r"\d[\d\s,\.]*", text or "")
    return float(m.group(0).replace(" ", "").replace(",", "")) if m else 0


def _text(el, soup, sel: str) -> str:
    found = el.select_one(sel)
    return found.get_text(" ", strip=True) if found else ""


def _load(source: str) -> str:
    conf = SOURCES[source]
    ref = conf["file"]
    if ref.startswith(("http://", "https://")):
        r = requests.get(ref, headers={"User-Agent": "Mozilla/5.0 (RealEstateAgg/1.0)"}, timeout=20)
        r.raise_for_status()
        return r.text
    return (BASE / ref).read_text(encoding="utf-8")


def scrape(source: str) -> list[Listing]:
    conf = SOURCES[source]
    soup = BeautifulSoup(_load(source), "html.parser")
    listings = []
    for el in soup.select(conf["item"]):
        img = el.select_one(conf["img"])
        listings.append(Listing(
            district=_text(el, soup, conf["district"]),
            rooms=int(_num(_text(el, soup, conf["rooms"])) or 0),
            area=_num(_text(el, soup, conf["area"])),
            price=int(_num(_text(el, soup, conf["price"]))),
            address=_text(el, soup, conf["address"]),
            photo=img["src"] if img and img.has_attr("src") else "",
            raw_description=_text(el, soup, conf["desc"]),
            sources=[source],
            source_ids=[el.get(conf["id_attr"], "")],
        ))
    return listings


def scrape_all() -> list[Listing]:
    out = []
    for source in SOURCES:
        out.extend(scrape(source))
    return out
