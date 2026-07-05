from pathlib import Path

OUT = Path(__file__).parent / "demo_sources"

SHARED = [
    dict(district="Yunusabad", rooms=3, area=78, price_a=62000, price_b=63500,
         address="Yunusabad 12 kvartal",
         desc_a="Prodaetsya 3 komnatnaya kvartira, 78 kv.m, 5/9 etaj, remont sdelan, mebel ostaetsya. Ryadom metro.",
         desc_b="3-x комн квартира Юнусабад, 78 м2, среднеэтажка, хороший ремонт, вся мебель, рядом станция метро и школа."),
    dict(district="Chilanzar", rooms=2, area=54, price_a=45000, price_b=45000,
         address="Chilanzar 19 kvartal",
         desc_a="2 komn, 54m2, 3/4, kirpich, chistaya prodaja, dokumenty gotovy.",
         desc_b="Двухкомнатная, Чиланзар, 54 кв, 3 этаж кирпичного дома, свободна, документы в порядке, торг."),
    dict(district="Mirzo Ulugbek", rooms=1, area=42, price_a=38000, price_b=37500,
         address="Mirzo Ulugbek, Buyuk Ipak Yuli",
         desc_a="1-komnatnaya 42 kv m, novostroyka, 7/16, panoramnye okna, parkovka.",
         desc_b="1 комн 42м2 новостройка Мирзо Улугбек, 7 этаж, панорамные окна, подземный паркинг, свежий ремонт."),
]

A_ONLY = [
    dict(district="Yakkasaray", rooms=4, area=110, price=95000, address="Yakkasaray, Shota Rustaveli",
         desc="4 komnaty, 110 kv m, 2/5, evроремонт, dva sanuzla, kladovka, tikhiy dvor, shkola i sadik ryadom."),
    dict(district="Sergeli", rooms=2, area=58, price=41000, address="Sergeli 7 kvartal",
         desc="2 komn 58m2 4/9 srochno prodaю, nujen kosmetichesky remont, tsena dogovornaya."),
    dict(district="Chilanzar", rooms=3, area=70, price=58000, address="Chilanzar 24 kvartal",
         desc="3 komnatnaya 70 kv, 6/9, remont, konditsioner, ryadom bazar Chilanzar."),
    dict(district="Uchtepa", rooms=1, area=36, price=29500, address="Uchtepa, Katartal",
         desc="1 komn 36m2 malosemeyka 1 etaj, podhodit pod biznes ili jile, uglovaya."),
    dict(district="Yunusabad", rooms=2, area=60, price=52000, address="Yunusabad 4 kvartal",
         desc="2 komn 60 kv m 8/9 svejaya novostroyka, tёplye poly, vstroennaya kuhnya."),
]

B_ONLY = [
    dict(district="Mirzo Ulugbek", rooms=3, area=85, price=72000, address="Mirzo Ulugbek, Feruza",
         desc="Трёхкомнатная 85 м2, 4/7, новый дом, автономное отопление, два балкона, closed территория с охраной."),
    dict(district="Shaykhantahur", rooms=2, area=50, price=39000, address="Шайхантахур, Кукча",
         desc="2 комн 50 кв старый фонд, 2 этаж, требует ремонта, зато самый центр и низкая цена."),
    dict(district="Yakkasaray", rooms=1, area=45, price=44000, address="Яккасарай, Бабура",
         desc="1 комнатная 45 м2 6/9 премиум ремонт, кондиционер, встроенная техника, до центра 10 минут."),
    dict(district="Sergeli", rooms=4, area=100, price=68000, address="Сергели, Янги Сергели",
         desc="4-х комнатная 100 квадратов, 2 уровня, свой двор, гараж, идеально для большой семьи."),
]

CARD_A = """\
    <div class="listing" data-id="A-{i}">
      <img class="thumb" src="https://picsum.photos/seed/re{seed}/400/300" alt="">
      <span class="price">${price:,}</span>
      <span class="rooms">{rooms}-комн</span>
      <span class="area">{area} м²</span>
      <span class="district">{district}</span>
      <span class="addr">{address}</span>
      <p class="descr">{desc}</p>
    </div>"""

ROW_B = """\
    <article class="property" id="B-{i}">
      <figure><img src="https://picsum.photos/seed/re{seed}/400/300"></figure>
      <table class="specs">
        <tr><th>Цена</th><td class="cost">{price} у.е.</td></tr>
        <tr><th>Комнат</th><td class="beds">{rooms}</td></tr>
        <tr><th>Площадь</th><td class="sqm">{area}</td></tr>
        <tr><th>Район</th><td class="region">{district}</td></tr>
        <tr><th>Адрес</th><td class="loc">{address}</td></tr>
      </table>
      <div class="about">{desc}</div>
    </article>"""


def _page(title: str, body: str) -> str:
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{title}</title></head><body>\n{body}\n</body></html>\n"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    seed = 1
    cards_a = []
    for i, s in enumerate(SHARED):
        cards_a.append(CARD_A.format(i=f"s{i}", seed=seed, price=s["price_a"], rooms=s["rooms"],
                                     area=s["area"], district=s["district"], address=s["address"], desc=s["desc_a"]))
        seed += 1
    for i, a in enumerate(A_ONLY):
        cards_a.append(CARD_A.format(i=i, seed=seed, price=a["price"], rooms=a["rooms"],
                                     area=a["area"], district=a["district"], address=a["address"], desc=a["desc"]))
        seed += 1
    (OUT / "source_a.html").write_text(_page("CityHomes", '<div class="results">\n' + "\n".join(cards_a) + "\n</div>"), encoding="utf-8")

    rows_b = []
    for i, s in enumerate(SHARED):
        rows_b.append(ROW_B.format(i=f"s{i}", seed=i + 1, price=s["price_b"], rooms=s["rooms"],
                                   area=s["area"], district=s["district"], address=s["address"], desc=s["desc_b"]))
    for i, b in enumerate(B_ONLY):
        rows_b.append(ROW_B.format(i=i, seed=seed, price=b["price"], rooms=b["rooms"],
                                   area=b["area"], district=b["district"], address=b["address"], desc=b["desc"]))
        seed += 1
    (OUT / "source_b.html").write_text(_page("KvartiraPortal", '<main class="listings">\n' + "\n".join(rows_b) + "\n</main>"), encoding="utf-8")
    print(f"Wrote {OUT/'source_a.html'} and {OUT/'source_b.html'}")


if __name__ == "__main__":
    main()
