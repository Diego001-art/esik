#!/usr/bin/env python3
"""Сборка сайта в docs/:  python3 build.py"""
import re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
DOMAIN = "https://www.lobash.ru"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "src"))

from pages import catalog, home  # noqa: E402


def main():
    pages = home.pages() + catalog.pages()
    paths = [p for p, _ in pages]
    if len(paths) != len(set(paths)):
        sys.exit("Ошибка: повторяющиеся пути страниц (проверьте slug в data/)")

    # CNAME создаёт GitHub при подключении домена: пересборка не должна его стирать
    cname = OUT / "CNAME"
    keep = cname.read_bytes() if cname.exists() else None
    shutil.rmtree(OUT, ignore_errors=True)
    shutil.copytree(ROOT / "src" / "assets", OUT / "assets")
    if keep is not None:
        cname.write_bytes(keep)

    urls = []
    for path, html in pages:
        file = OUT / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(html, encoding="utf-8")
        if not re.search(r'<meta[^>]+name=["\']robots["\'][^>]*noindex', html):
            urls.append(f"{DOMAIN}/{path.removesuffix('index.html')}")

    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls)
        + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
    (OUT / ".nojekyll").touch()
    print(f"Готово: {len(pages)} страниц, в sitemap {len(urls)} -> {OUT}")


if __name__ == "__main__":
    main()
