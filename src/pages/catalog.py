"""Каталог: auto/ -> марка -> модель -> модификация -> услуга. Данные в data/*.json."""
import json
import re
from html import escape as e
from pathlib import Path

from layout import lead_form, render

DATA = Path(__file__).resolve().parents[2] / "data"
BRAND = "Новое Автостекло"
INSTALL = "установка от 2000 ₽"


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def published(items):
    found = [i for i in items if i.get("publish")]
    for item in found:
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", item["slug"]):
            raise ValueError(f"Недопустимый slug: {item['slug']!r}")
    return found


def card(title, meta="", href=None, name=""):
    tag, link = ("a", f' href="{e(href)}"') if href else ("div", "")
    data = f' data-name="{e(name.lower())}"' if name else ""
    meta = f'<p class="card-meta">{e(meta)}</p>' if meta else ""
    return (f'<{tag} class="card"{link}{data} data-reveal>'
            f'<h3 class="card-title">{e(title)}</h3>{meta}</{tag}>')


def section(title, inner):
    return (f'<section class="section"><div class="container">'
            f'<h2 class="section-title">{e(title)}</h2>{inner}</div></section>')


def grid(cards, ident=""):
    ident = f' id="{ident}"' if ident else ""
    return f'<div class="grid"{ident}>{"".join(cards)}</div>'


def page(path, h1, description, lead, content, crumbs, title=None,
         car="", glass="", noindex=False):
    """crumbs: [(название, путь_от_docs | None)] — пути переводятся в относительные."""
    root = "../" * path.count("/")
    crumbs = [(n, None if p is None else root + p) for n, p in crumbs]
    body = (f'<section class="page-hero"><div class="container"><h1>{e(h1)}</h1>'
            f'<p class="lead">{e(lead)}</p>'
            f'<a class="btn btn-primary" href="#order">Рассчитать стоимость</a>'
            f'</div></section>{content}'
            f'<section class="section" id="order"><div class="container">'
            f'<h2 class="section-title">Подберите стекло сейчас</h2>'
            f'{lead_form(car, glass)}</div></section>')
    return path, render(title or f"{h1} | {BRAND}", description, body, root,
                        noindex=noindex, breadcrumbs=crumbs)


def price(service):
    value = service.get("price_from")
    return f"Стекло от {value} ₽, {INSTALL}" if value else "Стоимость по запросу"


def pages():
    brands = load("cars.json")["brands"]
    services = [s for s in load("services.json")["services"] if not s.get("draft")]
    home, auto = ("Главная", "index.html"), ("Каталог авто", "auto/index.html")
    out = []

    cards = []
    for b in brands:
        href = f"{b['slug']}/index.html" if b.get("publish") else None
        cards.append(card(b["name"], "Модели" if href else "Скоро", href,
                          f"{b['name']} {b.get('name_ru', '')}"))
    search = ('<input class="search" type="search" data-filter="#brands" '
              'placeholder="Марка автомобиля" aria-label="Поиск по марке">')
    out.append(page(
        "auto/index.html", "Подбор автостекла по автомобилю",
        "Подбор и замена автостекла по марке и модели автомобиля в Москве.",
        "Выберите марку автомобиля или оставьте заявку.",
        section("Марки", search + grid(cards, "brands")),
        [home, ("Каталог авто", None)]))

    for b in published(brands):
        bpath = f"auto/{b['slug']}/"
        models = published(b.get("models", []))
        out.append(page(
            f"{bpath}index.html", f"Автостёкла {b['name']}",
            f"Замена автостекла {b['name']} в Москве: выберите модель.",
            "Выберите модель автомобиля.",
            section("Модели", grid([card(m["name"], href=f"{m['slug']}/index.html")
                                    for m in models])),
            [home, auto, (b["name"], None)], car=b["name"]))

        for m in models:
            mpath = f"{bpath}{m['slug']}/"
            car = f"{b['name']} {m['name']}"
            mods = published(m.get("modifications", []))
            out.append(page(
                f"{mpath}index.html", f"Автостёкла {car}",
                f"Замена автостекла {car} в Москве: выберите поколение.",
                "Выберите поколение автомобиля.",
                section("Модификации", grid([
                    card(x["name"], f"{x['body']}, {x['years']}", f"{x['slug']}/index.html")
                    for x in mods])),
                [home, auto, (b["name"], f"{bpath}index.html"), (m["name"], None)],
                car=car))

            for x in mods:
                out += modification(b, m, x, services, [
                    home, auto, (b["name"], f"{bpath}index.html"),
                    (m["name"], f"{mpath}index.html")], f"{mpath}{x['slug']}/")
    return out


def modification(b, m, x, services, crumbs, path):
    car = f"{b['name']} {m['name']}"
    full = f"{car} {x['name']}"
    sample = x.get("sample", False)
    note = ('<p class="note">Это образец структуры каталога: страница услуги '
            'закрыта от индексации.</p>') if sample else ""
    out = [page(
        f"{path}index.html", f"Автостёкла {full} {x['years']}",
        f"Замена автостекла {full} ({x['body']}, {x['years']}) в Москве.",
        f"{x['body']}, {x['years']}. Выберите услугу.",
        section("Услуги", grid([card(s["name"], price(s), f"{s['slug']}/index.html")
                                for s in services])),
        crumbs + [(x["name"], None)], car=f"{full}, {x['years']}")]

    for s in services:
        h1 = s["title_template"].format(brand=b["name"], model=m["name"], years=x["years"])
        others = "".join(
            f'<a class="chip" href="../{o["slug"]}/index.html">{e(o["name"])}</a>'
            for o in services if o is not s)
        content = section("Стоимость", (
            f'<p class="price">{e(price(s))}</p>{note}'
            f'<p>Окончательную стоимость уточнит менеджер после заявки.</p>'))
        content += section("Другие услуги", f'<div class="chips">{others}</div>')
        out.append(page(
            f"{path}{s['slug']}/index.html", h1,
            f"{h1} в Москве. {price(s)}.", f"{full}, {x['body']}.", content,
            crumbs + [(x["name"], f"{path}index.html"), (s["name"], None)],
            car=f"{full}, {x['years']}", glass=s.get("glass") or "", noindex=sample))
    return out
