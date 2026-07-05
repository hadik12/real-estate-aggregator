from pydantic import BaseModel, Field

from models import Listing

SYSTEM = """\
You are a real-estate copywriter. You receive several apartment listings whose raw
text is messy and mixes Russian and transliteration, sometimes combined from two
sources. For EACH listing, using ONLY the facts given (never invent), write:
- summary: one short English line for a listing card (e.g. "Bright 3-room flat near
  the metro with a fresh renovation")
- description: a clean, professional English paragraph (2-4 sentences) describing
  the apartment and its selling points.
Return one item per listing, echoing its index."""


class ListingCopy(BaseModel):
    index: int
    summary: str
    description: str


class CopyBatch(BaseModel):
    items: list[ListingCopy] = Field(default_factory=list)


def generate(client, listings: list[Listing]) -> None:
    blocks = []
    for i, l in enumerate(listings):
        blocks.append(
            f"[{i}] {l.rooms}-room, {l.area:g} m2, {l.district}, {l.address}, "
            f"${l.price:,}. Raw: {l.raw_description}")
    prompt = "Listings:\n" + "\n".join(blocks)
    result = client.generate_structured(prompt, SYSTEM, CopyBatch)
    by_index = {item.index: item for item in result.items}
    for i, l in enumerate(listings):
        copy = by_index.get(i)
        if copy:
            l.summary, l.description = copy.summary.strip(), copy.description.strip()
        else:
            l.summary = f"{l.rooms}-room apartment in {l.district}, {l.area:g} m²"
            l.description = l.raw_description
