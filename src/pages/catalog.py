"""Каталог: раздел -> марка -> модель -> поколение -> стекло.
data/db.json — легковые (импорт), data/gen/*.json — поколения, data/commercial/*.json — грузовые и автобусы.
Все страницы каталога закрыты от поиска (INDEX=False), пока данные не проверены."""
import json
import re
from html import escape as e
from pathlib import Path

from layout import lead_form, render
from pages import seo

DATA = Path(__file__).resolve().parents[2] / "data"
SITE = "Новое Автостекло"
INDEX = False
NOW = 2026

# slug, название, род. формулировка для заголовка, ключ текста, значение в форме, цена стекла
SERVICES = [
    ("zamena-lobovogo", "Замена лобового стекла", "lob", "Лобовое", 2730),
    ("zamena-zadnego", "Замена заднего стекла", "zad", "Заднее", 2030),
    ("zamena-bokovogo", "Замена бокового стекла", "bok", "Боковое", 1050),
    ("zamena-kuzovnogo", "Замена кузовного стекла", "kuz", "Боковое", 1050),
]
SECTIONS = {"car": ("auto", "Легковые"), "truck": ("gruzovye", "Грузовые"), "bus": ("avtobusy", "Автобусы")}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def years(a, b):
    if not a:
        return ""
    if not b or b >= NOW:
        return f"с {a}"
    return str(a) if a == b else f"{a}–{b}"


def slugify(text, used):
    table = dict(zip("абвгдеёжзийклмнопрстуфхцчшщъыьэюя",
                     "a b v g d e e zh z i y k l m n o p r s t u f h c ch sh sch _ y _ e yu ya".split()))
    s = "".join(table.get(c, c) for c in text.lower()).replace("_", "").replace("+", "-plus")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "x"
    base, i = s, 2
    while s in used:
        s, i = f"{base}-{i}", i + 1
    used.add(s)
    return s


def gens_of(raw):
    """[[код, год_от, год_до, кузов], ...] -> проверенный список."""
    out = []
    for g in raw or []:
        name, a, b, body = (list(g) + [None] * 4)[:4]
        if name and isinstance(a, int) and 1950 <= a <= NOW + 1 and (b is None or (isinstance(b, int) and b >= a)):
            out.append((str(name), a, b, body or ""))
    return sorted(out, key=lambda g: g[1])


def catalog():
    """Единая структура всех разделов."""
    extra = {}
    for f in sorted((DATA / "gen").glob("*.json")):
        extra.update(read(f))
    result = {k: [] for k in SECTIONS}
    for b in read(DATA / "db.json"):
        x = extra.get(b["id"], {})
        for m in b["models"]:
            m["gens"] = gens_of(x.get("models", {}).get(m["name"]))
        result["car"].append(dict(b, intro=x.get("intro", "")))
    used = {"truck": set(), "bus": set()}
    for f in sorted((DATA / "commercial").glob("*.json")):
        for b in read(f).values():
            kind, taken = b["type"], set()
            models = []
            for name, raw in b["models"].items():
                g = gens_of(raw)
                models.append({"slug": slugify(name, taken), "name": name, "ru": name, "cls": None, "gens": g,
                               "from": min((i[1] for i in g), default=None),
                               "to": None if any(i[2] is None for i in g) else max((i[2] for i in g), default=None)})
            result[kind].append({"slug": slugify(b["name"], used[kind]), "name": b["name"], "ru": b.get("ru") or b["name"],
                                 "country": b.get("country", ""), "popular": b.get("popular", 0),
                                 "intro": b.get("intro", ""), "models": models})
    for brands in result.values():
        brands.sort(key=lambda b: (not b["popular"], b["name"].lower()))
    return result


def card(title, meta="", href=None, name=""):
    data = f' data-name="{e(name.lower())}"' if name else ""
    meta = f'<p class="card-meta">{e(meta)}</p>' if meta else ""
    return f'<a class="card" href="{e(href)}"{data}><h3 class="card-title">{e(title)}</h3>{meta}</a>'


def listing(title, cards, ident, search=""):
    field = (f'<input class="search" type="search" data-filter="#{ident}" placeholder="{e(search)}" '
             f'aria-label="{e(search)}">') if search else ""
    return (f'<section class="section"><div class="container"><h2 class="section-title">{e(title)}</h2>'
            f'{field}<div class="grid compact" id="{ident}">{"".join(cards)}</div></div></section>')


def page(path, h1, description, lead, content, crumbs, car="", glass=""):
    root = "../" * path.count("/")
    crumbs = [(n, None if p is None else root + p) for n, p in crumbs]
    body = (f'<section class="page-hero"><div class="container"><h1>{e(h1)}</h1><p class="lead">{e(lead)}</p>'
            f'<a class="btn btn-primary" href="#order">Узнать цену</a></div></section>{content}'
            f'<section class="section alt" id="order"><div class="container">'
            f'<h2 class="section-title">Узнайте цену со скидкой 10%</h2><div class="panel">{lead_form(car, glass)}</div>'
            f'</div></section>')
    return path, render(f"{h1} | {SITE}", description, body, root, noindex=not INDEX, breadcrumbs=crumbs)


def price(kind, value):
    # для грузовиков и автобусов цен на сайте нет
    return f"Стекло от {value} ₽, установка от 1400 ₽" if kind == "car" else ""


def pages():
    data = catalog()
    home = ("Главная", "index.html")
    for kind, brands in data.items():
        base, label = SECTIONS[kind]
        if not brands:
            continue
        root_crumb = (label, f"{base}/index.html")
        tabs = '<div class="container"><div class="chips">' + "".join(
            f'<a class="chip" href="../{SECTIONS[k][0]}/index.html">{SECTIONS[k][1]}</a>'
            for k in SECTIONS if data[k]) + "</div></div>"
        cards = [card(b["name"], f"моделей: {len(b['models'])}", f"{b['slug']}/index.html", f"{b['name']} {b['ru']}")
                 for b in brands]
        yield page(f"{base}/index.html", f"Автостёкла: {label.lower()}",
                   f"{label}: подбор и замена автостёкол по марке и модели в Москве.",
                   "Выберите марку: можно написать по-русски или по-английски.",
                   tabs + listing("Марки", cards, "brands", "Марка: Toyota или Тойота"),
                   [home, (label, None)])

        for b in brands:
            bp = f"{base}/{b['slug']}/"
            starts = [m["from"] for m in b["models"] if m["from"]]
            span = years(min(starts), None) if starts else "разные"
            models = sorted(b["models"], key=lambda m: m["name"].lower())
            cards = [card(m["name"], years(m["from"], m["to"]), f"{m['slug']}/index.html", f"{m['name']} {m['ru']}")
                     for m in models]
            bcrumb = (b["name"], f"{bp}index.html")
            yield page(f"{bp}index.html", f"Замена стёкол {b['name']}",
                       f"Замена лобовых, боковых и задних стёкол {b['name']} ({b['ru']}) в Москве. Подбор по модели и году.",
                       "Выберите модель.",
                       listing("Модели", cards, "models", "Модель")
                       + seo.brand_text(b["name"], b["ru"], b["country"], len(models), span, b["intro"], kind),
                       [home, root_crumb, (b["name"], None)], car=b["name"])

            for m in models:
                mp = f"{bp}{m['slug']}/"
                car = f"{b['name']} {m['name']}"
                span = years(m["from"], m["to"])
                used = set()
                # без данных о поколениях — одна «модификация» на все годы модели
                gens = m["gens"] or [("Все годы", m["from"], m["to"], "")]
                items = [(slugify(f"{n}-{a}" if a else n, used), n, years(a, z), body) for n, a, z, body in gens]
                known = [f"{n} ({y})" for _, n, y, _ in items] if m["gens"] else []
                cards = [card(n, ", ".join(x for x in (y, body) if x), f"{s}/index.html") for s, n, y, body in items]
                mcrumb = (m["name"], f"{mp}index.html")
                yield page(f"{mp}index.html", f"Замена стёкол {car}",
                           f"Замена автостёкол {car} ({m['ru']}) {span} в Москве: лобовое, заднее, боковое.",
                           "Выберите поколение и год.",
                           listing("Модификации и годы", cards, "gens") + seo.model_text(car, m["ru"], span, known),
                           [home, root_crumb, bcrumb, (m["name"], None)], car=car)

                for s, gname, y, body in items:
                    gp = f"{mp}{s}/"
                    label_g = "" if not m["gens"] else gname
                    full = f"{car} {label_g}".strip()
                    gcrumb = (label_g or "Все годы", f"{gp}index.html")
                    services = [x for x in SERVICES if kind == "car" or x[2] != "kuz"]
                    cards = [card(name, f"от {v} ₽" if kind == "car" else "цена по запросу", f"{slug}/index.html")
                             for slug, name, _, _, v in services]
                    yield page(f"{gp}index.html", f"Автостёкла {full} {y}".strip(),
                               f"Стёкла {full} {y} в Москве: замена лобового, заднего и бокового.",
                               body.capitalize() or "Выберите стекло.",
                               listing("Какое стекло нужно", cards, "glass")
                               + seo.gen_text(car, label_g, y, body),
                               [home, root_crumb, bcrumb, mcrumb, (gcrumb[0], None)], car=f"{full} {y}".strip())

                    for slug, name, gkey, form_glass, value in services:
                        h1 = f"{name} {full} {y}".strip()
                        others = '<div class="container"><div class="chips">' + "".join(
                            f'<a class="chip" href="../{o[0]}/index.html">{e(o[1])}</a>'
                            for o in services if o[0] != slug) + "</div></div>"
                        cost = price(kind, value)
                        yield page(f"{gp}{slug}/index.html", h1,
                                   f"{h1} ({b['ru']}) в Москве. {cost or 'Цена по запросу'}. Гарантия 5 лет, выезд.",
                                   cost or "Цена по запросу",
                                   seo.service_text(gp + slug, gkey, name, full, y, body, cost) + others,
                                   [home, root_crumb, bcrumb, mcrumb, gcrumb, (name, None)],
                                   car=f"{full} {y}".strip(), glass=form_glass)
