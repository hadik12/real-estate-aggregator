from models import Listing

AREA_TOLERANCE = 2.0
PRICE_TOLERANCE = 0.05


def _same(a: Listing, b: Listing) -> bool:
    if a.district.lower() != b.district.lower() or a.rooms != b.rooms:
        return False
    if abs(a.area - b.area) > AREA_TOLERANCE:
        return False
    ref = max(min(a.price, b.price), 1)
    return abs(a.price - b.price) / ref <= PRICE_TOLERANCE


def deduplicate(listings: list[Listing]) -> list[Listing]:
    merged: list[Listing] = []
    for lst in listings:
        for m in merged:
            if _same(m, lst):
                m.sources += lst.sources
                m.source_ids += lst.source_ids
                m.raw_description = f"{m.raw_description}  ||  {lst.raw_description}"
                m.price = min(m.price, lst.price)
                if not m.photo:
                    m.photo = lst.photo
                break
        else:
            merged.append(lst)
    return merged
