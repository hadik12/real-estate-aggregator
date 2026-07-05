from dataclasses import dataclass, field


@dataclass
class Listing:
    district: str
    rooms: int
    area: float
    price: int
    address: str
    photo: str
    raw_description: str
    sources: list[str] = field(default_factory=list)
    source_ids: list[str] = field(default_factory=list)
    summary: str = ""
    description: str = ""
    id: int | None = None

    def to_api(self) -> dict:
        return {
            "id": self.id, "district": self.district, "rooms": self.rooms,
            "area": self.area, "price": self.price, "address": self.address,
            "photo": self.photo, "summary": self.summary, "description": self.description,
            "sources": self.sources,
        }
