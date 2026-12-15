"""Главная и политика персональных данных."""
import json
from urllib.parse import quote

try:
    from layout import render, lead_form, PHONE, PHONE_TEXT
except ImportError:
    from src.layout import render, lead_form, PHONE, PHONE_TEXT

TITLE = "Замена лобового стекла в Москве | Новое Автостекло"
DESCRIPTION = "Купить лобовое стекло в Москве с заменой для автомобиля недорого! Автостекла с установкой и заменой. Гарантия 5 лет."

CENTERS = {
    "Север": ["Дмитровское шоссе 110б", "Белозерская 10", "Полярная 39 с1", "Алтуфьевское шоссе 31с5", "Новокуркинское шоссе 1", "Бескудниковский бул. 19а"],
    "Юг": ["Каширка АТЦ", "6-я Радиальная 17с1", "Варшавское шоссе 122а", "Южнопортовая 13", "Днепропетровский проезд 5", "Каширское шоссе 148к3"],
    "Запад": ["Рябиновая 28 стр. 2", "Рябиновая 21 стр. 1", "Сколковское ш. 33 стр. 1", "Кунцево, МКАД 55-й км с26", "Сергея Эйзенштейна 1", "Рябиновая 15", "Рябиновая 41а"],
    "Восток": ["Реутов, проспект Мира 67а", "ТЦ «Шоколад», 2-й км МКАД", "Кетчерская 13", "Поречная 10", "ТЦ «Драйв», 8-й км МКАД"],
    "Северо-Запад": ["2-й Митинский переулок 2", "Зелёная 70а", "Василия Петушкова 3к3с1"],
}

OFFERS = [
    ("Лобовое", "Лобовое под ключ", "8900 ₽"),
    ("Боковое", "Боковое под ключ", "5900 ₽"),
    ("Заднее", "Заднее под ключ", "7900 ₽"),
]

TIERS = [
    ("Эконом", 3900, "Россия: SpektrGlass, KMK, Steklolux, Lemson, BSG"),
    ("Оптимальное", 4900, "Китай, Турция: XYG, Benson, FYG, SAT, Olimpia"),
    ("Премиум", 6900, "Европа, Япония: Pilkington, Sekurit, Splintex, AGC, NordGlass"),
]

STEPS = [
    ("Оставьте заявку", "Марка, модель, год и телефон."),
    ("Узнайте цену", "Менеджер свяжется, подберёт стекло и назовёт стоимость."),
    ("Замените стекло", "В установочном центре или с выездом к вам. Гарантия 5 лет."),
]


def _section(ident, title, lead, content, cls=""):
    lead = f'<p class="lead">{lead}</p>' if lead else ""
    return (f'<section id="{ident}" class="section {cls}"><div class="container">'
            f'<h2 class="section-title">{title}</h2>{lead}{content}</div></section>')


def _home():
    hero = f'''<section id="hero" class="hero"><div class="container">
<div class="hero-text">
<h1>Замена лобового стекла <em>8900&nbsp;₽</em> под&nbsp;ключ</h1>
<p class="lead">Стекло, установка и расходные материалы уже в цене.</p>
<ul class="checks hero-checks"><li>Гарантия 5 лет</li><li>17 установочных центров в Москве</li><li>Выезд мастера к вам</li><li>Более 70 000 стёкол в наличии</li></ul>
<p class="actions"><a class="btn btn-ghost" href="tel:{PHONE}">Позвонить: {PHONE_TEXT}</a></p>
</div>
<div class="panel"><h2>Узнайте цену для вашего авто</h2>{lead_form()}</div>
</div></section>'''

    offers = '<div class="grid offers">' + "".join(
        f'<article class="card price-card" data-reveal><h3 class="card-title">{name}</h3><p class="price">{price}</p>'
        f'<a class="btn btn-primary" href="#order" data-glass="{glass}">Заказать</a></article>'
        for glass, name, price in OFFERS) + "</div>"
    tiers = '<h3 class="sub">Только лобовое стекло, без установки</h3><ul class="tiers">' + "".join(
        f'<li><b>{name}</b><span>{brands}</span><em>от {value} ₽</em></li>' for name, value, brands in TIERS) + \
        '</ul><p class="card-meta">Отдельно: боковые от 1500 ₽, задние с подогревом от 2900 ₽, установка от 2000 ₽. ' \
        '<a href="auto/index.html">Подбор по марке автомобиля</a></p>'

    steps = '<ol class="grid steps">' + "".join(
        f'<li class="card" data-reveal><h3 class="card-title">{t}</h3><p>{d}</p></li>' for t, d in STEPS) + "</ol>"

    visit = '''<div class="split"><div data-reveal><h2 class="section-title">Приедем и заменим на месте</h2>
<p class="lead">Не нужно ехать в сервис и стоять в очереди. Инструмент у мастера с собой.</p>
<ul class="checks"><li>Выезд по Москве от 1000 ₽, за МКАД по согласованию</li>
<li>От +10 °C без осадков или в гараже, паркинге</li><li>Та же гарантия 5 лет</li></ul>
<p class="actions"><a class="btn btn-primary" href="#order">Вызвать мастера</a></p></div>
<img class="photo" src="assets/img/vyezd.webp" alt="Выездная замена лобового стекла на Audi" width="1280" height="949" loading="lazy" data-reveal></div>'''

    centers = '<div class="grid centers">' + "".join(
        f'<details class="card"><summary>{area}<small>адресов: {len(addresses)}</small></summary><ul>' + "".join(
            f'<li><a href="https://yandex.ru/maps/?text={quote("Москва, " + a)}" target="_blank" rel="noopener">{a}</a></li>'
            for a in addresses) + "</ul></details>" for area, addresses in CENTERS.items()) + "</div>"

    order = f'<div class="panel" data-reveal>{lead_form()}</div>'

    ld = json.dumps({
        "@context": "https://schema.org", "@type": "AutoGlass", "name": "Новое Автостекло",
        "url": "https://www.lobash.ru/", "telephone": PHONE, "description": DESCRIPTION,
        "address": {"@type": "PostalAddress", "addressLocality": "Москва", "addressCountry": "RU"},
    }, ensure_ascii=False)

    return "".join([
        hero,
        _section("prices", "Цены под ключ", "Стекло, установка и материалы включены.", offers + tiers, "alt"),
        _section("how", "Как заменить стекло", "", steps),
        f'<section id="visit" class="section dark"><div class="container">{visit}</div></section>',
        _section("centers", "17 установочных центров по Москве", "Выберите свой округ.", centers),
        _section("order", "Получите цену и скидку 10%", "Менеджер свяжется с вами в ближайшее время.", order, "alt order"),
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
