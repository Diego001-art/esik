#!/usr/bin/env python3
"""Импорт базы github.com/blanzh/carsBase (cars.json) -> data/db.json.  python3 tools/import_carsbase.py cars.json"""
import json, re, sys
from pathlib import Path

T = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
             "a b v g d e e zh z i y k l m n o p r s t u f h c ch sh sch _ y _ e yu ya".split()))


def slug(text, used):
    s = "".join(T.get(c, c) for c in text.lower()).replace("_", "").replace("+", "-plus")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "x"
    base, i = s, 2
    while s in used:
        s, i = f"{base}-{i}", i + 1
    used.add(s)
    return s


out, brands = [], set()
for b in json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")):
    used, models = set(), []
    for m in b["models"]:
        if (m["year_to"] or 2026) < 1995:   # старше — почти не встречаются на дорогах
            continue
        models.append({"slug": slug(m["name"], used), "name": m["name"], "ru": m["cyrillic_name"],
                       "cls": m["class"], "from": m["year_from"], "to": m["year_to"]})
    if models:
        out.append({"id": b["id"], "slug": slug(b["id"], brands), "name": b["name"], "ru": b["cyrillic_name"],
                    "country": b["country"], "popular": b["popular"], "models": models})
Path(__file__).resolve().parents[1].joinpath("data/db.json").write_text(
    json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(len(out), "марок,", sum(len(b["models"]) for b in out), "моделей")
