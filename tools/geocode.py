"""Координаты установочных центров через Nominatim (OpenStreetMap). Запускается в GitHub Actions."""
import json, time, urllib.parse, urllib.request

src = open("src/pages/home.py", encoding="utf-8").read()
ns = {}
exec(src[src.index("CENTERS = {"):src.index("OFFERS = [")], ns)
CENTERS = ns["CENTERS"]

EXTRA = {  # запасные варианты для неточных адресов
    "Каширка АТЦ": ["Каширское шоссе, Москва"],
    "ТЦ «Шоколад», 2-й км МКАД": ["Шоколад, Реутов", "МКАД 2-й километр, Реутов"],
    "ТЦ «Драйв», 8-й км МКАД": ["МКАД 8-й километр, Москва"],
    "Кунцево, МКАД 55-й км с26": ["МКАД 55-й километр, Москва"],
    "Реутов, проспект Мира 67а": ["проспект Мира 67А, Реутов", "проспект Мира 67, Реутов"],
    "Новокуркинское шоссе 1": ["Новокуркинское шоссе 1, Химки"],
}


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
        hit = None
        for q in [f"{a}, Москва"] + EXTRA.get(a, []):
            r = search(q)
            if r:
                hit = {"lat": round(float(r["lat"]), 6), "lon": round(float(r["lon"]), 6), "q": q, "type": r.get("type"), "found": r["display_name"]}
                break
        out[a] = hit
        print(f"{area} | {a} -> {json.dumps(hit, ensure_ascii=False)}", flush=True)
print("JSON=" + json.dumps(out, ensure_ascii=False))
