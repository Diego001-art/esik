"""Координаты установочных центров через Nominatim (OpenStreetMap). Запускается в GitHub Actions."""
import json, time, urllib.parse, urllib.request

src = open("src/pages/home.py", encoding="utf-8").read()
ns = {}
exec(src[src.index("CENTERS = {"):src.index("OFFERS = [")], ns)
CENTERS = ns["CENTERS"]

EXTRA = {  # запасные написания для адресов, которые не нашлись с первого раза
    "Полярная 39 с1": ["Полярная улица, 39 с1, Москва", "Полярная улица, 39, Москва"],
    "6-я Радиальная 17с1": ["6-я Радиальная улица, 17 с1, Москва", "6-я Радиальная улица, 17, Москва", "6-я Радиальная улица, Москва"],
    "Рябиновая 28 стр. 2": ["Рябиновая улица, 28 с2, Москва", "Рябиновая улица, 28, Москва"],
    "Рябиновая 21 стр. 1": ["Рябиновая улица, 21 с1, Москва", "Рябиновая улица, 21, Москва"],
    "Сколковское ш. 33 стр. 1": ["Сколковское шоссе, 33 с1, Москва", "Сколковское шоссе, 33, Москва", "Сколковское шоссе, 31, Москва"],
    "Южнопортовая 13": ["Южнопортовая улица, 13, Москва", "Южнопортовая улица, 13 с1, Москва"],
    "Зелёная 70а": ["Зелёная улица, 70А, Москва", "Зеленая улица 70А", "Зелёная улица, 70А, Химки"],
    "Каширка АТЦ": ["Каширское шоссе автотехцентр, Москва"],
    "ТЦ «Драйв», 8-й км МКАД": ["Драйв, МКАД, Москва", "МКАД, 8-й километр, Москва"],
    "Кунцево, МКАД 55-й км с26": ["МКАД, 55-й километр, 26, Москва"],
}
ONLY = list(EXTRA)


def search(q):
    url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
        {"q": q, "format": "jsonv2", "limit": 1, "countrycodes": "ru", "viewbox": "36.8,56.1,38.2,55.3", "bounded": 1})
    req = urllib.request.Request(url, headers={"User-Agent": "glashub.ru centers geocode (github actions)"})
    res = json.load(urllib.request.urlopen(req, timeout=20))
    time.sleep(1.2)  # правила Nominatim: не чаще 1 запроса в секунду
    return res[0] if res else None


out = {}
for area, addrs in CENTERS.items():
    for a in addrs:
        if a not in ONLY:
            continue
        hit = None
        for q in EXTRA[a]:
            r = search(q)
            if r:
                hit = {"lat": round(float(r["lat"]), 6), "lon": round(float(r["lon"]), 6), "q": q, "type": r.get("type"), "found": r["display_name"]}
                break
        out[a] = hit
        print(f"{area} | {a} -> {json.dumps(hit, ensure_ascii=False)}", flush=True)
print("JSON=" + json.dumps(out, ensure_ascii=False))
