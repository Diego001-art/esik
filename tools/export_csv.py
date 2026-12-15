#!/usr/bin/env python3
"""Список всех машин: раздел, марка, модель, модификация, годы, стёкла -> spisok-mashin.csv"""
import csv, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "src"))
from pages import catalog  # noqa: E402

rows = []
for kind, brands in catalog.catalog().items():
    glass = "лобовое, заднее, боковое" + (", кузовное" if kind == "car" else "")
    for b in sorted(brands, key=lambda b: b["name"].lower()):
        for m in sorted(b["models"], key=lambda m: m["name"].lower()):
            for name, a, z, body in m["gens"] or [("", m["from"], m["to"], "")]:
                rows.append([catalog.SECTIONS[kind][1], b["name"], m["name"], name or "поколения не заполнены",
                             a or "", "" if not z or z >= catalog.NOW else z, body, glass])
with open(ROOT / "spisok-mashin.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, delimiter=";")
    w.writerow(["Раздел", "Марка", "Модель", "Модификация", "Год с", "Год по (пусто = выпускается)", "Кузов", "Стёкла"])
    w.writerows(rows)
print(len(rows), "строк;", sum(r[3] == "поколения не заполнены" for r in rows), "без поколений")
