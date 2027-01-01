#!/usr/bin/env python3
"""Сборка сайта в docs/:  python3 build.py"""
import json
import re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
DOMAIN = "https://glashub.ru"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "src"))

from pages import catalog, home  # noqa: E402


# Адреса без расширений: ссылки на «…/index.html» становятся «…/»
_INDEX_LINK = re.compile(r'href="([^"#]*?)index\.html(#[^"]*)?"')


def clean_links(html):
    return _INDEX_LINK.sub(lambda m: f'href="{m.group(1) or "./"}{m.group(2) or ""}"', html)


def main():
    import itertools
    pages = itertools.chain(home.pages(), catalog.pages())

    # CNAME создаёт GitHub при подключении домена: пересборка не должна его стирать
    cname = OUT / "CNAME"
    keep = cname.read_bytes() if cname.exists() else None
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "src" / "assets", OUT / "assets")
    # список машин для выбора в форме: [популярный, марка, [[модель, с, по, по-русски], ...], по-русски]
    brands = json.loads((ROOT / "data" / "db.json").read_text(encoding="utf-8"))
    cars = [[b["popular"], b["name"], [[m["name"], m["from"], m["to"], m.get("ru") or ""] for m in b["models"]], b["ru"]]
            for b in sorted(brands, key=lambda b: b["name"].lower()) if b["models"]]
    (OUT / "assets" / "cars.js").write_text(
        "window.CARS=" + json.dumps(cars, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    if keep is not None:
        cname.write_bytes(keep)

    urls, seen = [], set()
    for path, html in pages:
        if path in seen:
            sys.exit(f"Ошибка: повторяющийся путь {path}")
        seen.add(path)
        file = OUT / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(clean_links(html), encoding="utf-8")
        if not re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', html):
            urls.append(f"{DOMAIN}/{path.removesuffix('index.html')}")

    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls)
        + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nDisallow: /admin$\nDisallow: /cms$\nDisallow: /send$\nDisallow: /promo$\n\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
    (OUT / ".nojekyll").touch()
    # обработчики для хостинга REG.RU (на GitHub Pages не выполняются и не мешают)
    for f in (ROOT / "src" / "server").iterdir():
        shutil.copy(f, OUT / f.name)
    # правки из редактора сайта: на хостинге этот файл пишет cms.php, выкладка его не перезаписывает
    (OUT / "cms.css").write_text("/* правки из редактора сайта */\n", encoding="utf-8")
    print(f"Готово: {len(seen)} страниц, в sitemap {len(urls)} -> {OUT}")


if __name__ == "__main__":
    main()
