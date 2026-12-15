"""Главная и политика персональных данных."""
import json
from urllib.parse import quote

try:
    from layout import render, lead_form, PHONE
except ImportError:
    from src.layout import render, lead_form, PHONE

TITLE = "Замена лобового стекла в Москве | Новое Автостекло"
DESCRIPTION = "Купить лобовое стекло в Москве с заменой для автомобиля недорого! Автостекла с установкой и заменой. Гарантия 5 лет."

CENTERS = {
    "Север": ["Дмитровское шоссе 110б", "Белозерская 10", "Полярная 39 с1", "Алтуфьевское шоссе 31с5", "Новокуркинское шоссе 1", "Бескудниковский бул. 19а"],
    "Юг": ["Каширка АТЦ", "6-я Радиальная 17с1", "Варшавское шоссе 122а", "Южнопортовая 13", "Днепропетровский проезд 5", "Каширское шоссе 148к3"],
    "Запад": ["Рябиновая 28 стр. 2", "Рябиновая 21 стр. 1", "Сколковское ш. 33 стр. 1", "Кунцево, МКАД 55-й км с26", "Сергея Эйзенштейна 1", "Рябиновая 15", "Рябиновая 41а"],
    "Восток": ["Реутов, проспект Мира 67а", "ТЦ «Шоколад», 2-й км МКАД", "Кетчерская 13", "Поречная 10", "ТЦ «Драйв», 8-й км МКАД"],
    "Северо-Запад": ["2-й Митинский переулок 2", "Зелёная 70а", "Василия Петушкова 3к3с1"],
}

PRICES = [
    ("Лобовое эконом", 3900, "Российское производство", "SpektrGlass, KMK, Steklolux, Lemson, BSG"),
    ("Лобовое оптимальное", 4900, "Китай и Турция", "XYG, Benson, FYG (Fuyao), SAT, Olimpia"),
    ("Лобовое премиум", 6900, "Европа и Япония", "Pilkington, Saint-Gobain Sekurit, Splintex, AGC, NordGlass"),
    ("Боковые", 1500, "Передние, задние опускные и кузовные в наличии", ""),
    ("Задние", 2900, "С подогревом", ""),
    ("Установка", 2000, "Клеи, молдинги, уплотнения европейских производителей", ""),
]

WHY = [
    ("Специализация", "Замена лобового стекла — наша специализация, любая проблема со стеклом решается быстро, качественно, по выгодным ценам."),
    ("Работа под ключ", "Молдинги, скотч, датчики дождя — всё входит в стоимость."),
    ("Гарантия 5 лет", "Профессиональный инструмент, соблюдение технологии."),
    ("Выездная установка", "При +10 °C и выше без осадков или в тёплом помещении, паркинге, гараже."),
]

def _photo(name, alt, w, h):
    return f'<img class="photo" src="assets/img/{name}.webp" alt="{alt}" width="{w}" height="{h}" loading="lazy" data-reveal>'


def _section(ident, title, lead, content, cls=""):
    lead = f'<p class="lead">{lead}</p>' if lead else ""
    return (f'<section id="{ident}" class="section {cls}"><div class="container">'
            f'<h2 class="section-title">{title}</h2>{lead}{content}</div></section>')


def _cards(items, cls="grid"):
    return f'<div class="{cls}">' + "".join(
        f'<article class="card" data-reveal><h3 class="card-title">{t}</h3>{f"<p>{d}</p>" if d else ""}</article>' for t, d in items) + "</div>"


def _home():
    hero = f'''<section id="hero" class="hero"><div class="container">
<div class="hero-text">
<h1>Лобовое стекло с&nbsp;заменой <em>8900&nbsp;₽</em> под&nbsp;ключ!</h1>
<p class="lead">Боковое 5900&nbsp;₽, заднее 7900&nbsp;₽. В стоимость включено всё: автостекло, установка, расходные материалы премиум-класса.</p>
<p class="hero-note">Узнайте, подходит ли ваш автомобиль под спецпредложение!</p>
</div>
<div class="panel"><h2>Заполните форму и получите 10% скидку на услуги!</h2>{lead_form()}</div>
</div></section>'''

    centers = '<div class="grid centers">' + "".join(
        f'<article class="card" data-reveal><h3 class="card-title">{area}</h3><ul>' + "".join(
            f'<li><a href="https://yandex.ru/maps/?text={quote("Москва, " + a)}" target="_blank" rel="noopener">{a}</a></li>'
            for a in addresses) + "</ul></article>" for area, addresses in CENTERS.items()) + "</div>"

    prices = '<img class="glass" src="assets/img/steklo.webp" alt="Лобовое стекло" width="330" height="248" loading="lazy"><div class="grid">' + "".join(
        f'<article class="card price-card" data-reveal><h3 class="card-title">{name}</h3>'
        f'<p class="price">от {value} ₽</p><p>{note}</p>'
        + (f'<p class="card-meta">{brands}</p>' if brands else "") + "</article>"
        for name, value, note, brands in PRICES) + \
        '</div><p class="actions"><a class="btn btn-primary" href="#order">Рассчитать стоимость</a></p>'

    visit = '''<ul class="checks" data-reveal>
<li>Не ниже +10 °C без осадков или в помещении</li><li>Гарантия 5 лет</li>
<li>Выезд по Москве от 1000 ₽</li><li>Возможен выезд за МКАД — обсуждается с менеджером</li></ul>''' + _cards([
        ("Приедем сами", "Вам не придётся доставлять авто в сервис и тратить время на пробки и очередь."),
        ("Экономите время", "Плотный график и некогда ехать в автосервис? Мастер приедет к вам."),
        ("Сервис", "Инструмент с собой: лобовое, заднее, боковое."),
    ]) + '<p class="actions"><a class="btn btn-primary" href="#order">Оформить выезд</a></p>' + _photo("vyezd", "Выездная замена лобового стекла на Audi", 1280, 949)

    about = '''<div class="about" data-reveal><div><p>«Новое Автостекло» — профессиональный сервис по замене стёкол в Москве.
Более 70 000 стёкол в наличии на все модели, оригинальные и от Saint-Gobain Sekurit, Pilkington, AGC, Splintex, Guardian, Hanglass.</p>
<blockquote>«Ваше разбитое стекло — наша головная боль!»</blockquote></div>
<p class="stat"><b>70 000+</b>стёкол в наличии</p></div>''' + _photo("voditel", "Водитель за рулём", 1280, 855)

    catalog = '''<div class="container"><div class="teaser" data-reveal><div><h2 class="section-title">Подбор по автомобилю</h2>
</div><a class="btn btn-primary" href="auto/index.html">Открыть каталог</a></div></div>'''

    order = f'<div class="panel" data-reveal>{lead_form()}</div>'

    ld = json.dumps({
        "@context": "https://schema.org", "@type": "AutoGlass", "name": "Новое Автостекло",
        "url": "https://www.lobash.ru/", "telephone": PHONE, "description": DESCRIPTION,
        "address": {"@type": "PostalAddress", "addressLocality": "Москва", "addressCountry": "RU"},
    }, ensure_ascii=False)

    return "".join([
        hero,
        _section("centers", "17 установочных центров по Москве.",
                 "Удобное расположение. Запишитесь по телефону или оставьте заявку.", centers),
        _section("prices", "Стоимость",
                 "В наличии лобовые автостёкла на любой бюджет, а также боковые, кузовные и задние.", prices, "alt"),
        _section("why", "Почему выбирают нас?", "", _cards(WHY, "grid grid-4")),
        _section("visit", "Выездная установка", "", visit, "dark"),
        _section("about", "О нас", "", about),
        f'<section id="catalog" class="section">{catalog}</section>',
        _section("order", "Подберите стекло сейчас", "Менеджер свяжется с вами в ближайшее время.", order, "alt order"),
        f'<script type="application/ld+json">{ld}</script>',
    ])


def pages():
    privacy = ('<section class="section"><div class="container"><h1 class="section-title">Политика обработки персональных данных</h1>'
               '<p class="note">Текст политики нужно добавить.</p>'
               '<p class="actions"><a class="btn btn-ghost" href="../index.html">На главную</a></p></div></section>')
    return [
        ("index.html", render(TITLE, DESCRIPTION, _home(), "")),
        ("privacy/index.html", render("Политика обработки персональных данных | Новое Автостекло",
                                      "Политика обработки персональных данных сервиса «Новое Автостекло».",
                                      privacy, "../", noindex=True)),
    ]
