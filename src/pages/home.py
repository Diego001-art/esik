"""Главная и политика персональных данных."""
import json
import zlib
import re
import math
from urllib.parse import quote

try:
    from layout import render, lead_form, PHONE, PHONE_TEXT
except ImportError:
    from src.layout import render, lead_form, PHONE, PHONE_TEXT

TITLE = "Замена лобового стекла в Москве от 6230 ₽ | Новое Автостекло"
DESCRIPTION = "Замена лобового стекла в Москве под ключ от 6230 ₽, заднего — от 5530 ₽, бокового — от 4130 ₽. Установочные центры по районам и выезд мастера. Гарантия 5 лет."

CENTERS = {
    "Север": ["Дмитровское шоссе 110б", "Белозерская 10", "Полярная 39 с1", "Алтуфьевское шоссе 31с5", "Новокуркинское шоссе 1", "Бескудниковский бул. 19а"],
    "Юг": ["Каширка АТЦ", "6-я Радиальная 17с1", "Варшавское шоссе 122а", "Южнопортовая 13", "Днепропетровский проезд 5", "Каширское шоссе 148к3"],
    "Запад": ["Рябиновая 28 стр. 2", "Рябиновая 21 стр. 1", "Сколковское ш. 33 стр. 1", "Кунцево, МКАД 55-й км с26", "Сергея Эйзенштейна 1", "Рябиновая 15", "Рябиновая 41а"],
    "Восток": ["Реутов, проспект Мира 67а", "ТЦ «Шоколад», 2-й км МКАД", "Кетчерская 13", "Поречная 10", "ТЦ «Драйв», 8-й км МКАД"],
    "Северо-Запад": ["2-й Митинский переулок 2", "Зелёная 70а", "Василия Петушкова 3к3с1"],
}

# Карта центров из Конструктора Яндекс Карт (точки правятся там же, код менять не нужно)
MAP_UM = "constructor:684a618a285aee57648debc391084636d8ef92953f82b9cf5b93279de29554c1"

OFFERS = [
    ("Лобовое", "Лобовое под ключ", "от 6230 ₽"),
    ("Боковое", "Боковое под ключ", "от 4130 ₽"),
    ("Заднее", "Заднее под ключ", "от 5530 ₽"),
]

TIERS = [
    ("Эконом", 2730, "Россия: SpektrGlass, KMK, Steklolux, Lemson, BSG"),
    ("Оптимальное", 3430, "Китай, Турция: XYG, Benson, FYG, SAT, Olimpia"),
    ("Премиум", 4830, "Европа, Япония: Pilkington, Sekurit, Splintex, AGC, NordGlass"),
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


# подсветка стёкол в координатах картинки машины (1460x700)
ZONES = {
    "front": ["M768 163L952 133Q1036 250 1028 350Q1036 450 952 578L768 541Q800 350 768 163Z"],
    "rear": ["M362 210L205 232Q142 262 142 352Q142 446 205 476L362 492Z"],
    "side": ["M398 158L520 120L945 128L765 156Z", "M398 546L765 544L945 578L520 586Z"],
}

# номер, кнопка, значок, крупное слово, заголовок, подпись, зона, стекло в форме
SLIDES = [
    ("01", "Лобовое от 6230 ₽", "front", "ЛОБОВОЕ", "Замена лобового стекла — от 6230&nbsp;₽ под ключ",
     "Стекло, установка и расходные материалы уже в цене.", "front", "Лобовое"),
    ("02", "Заднее от 5530 ₽", "rear", "ЗАДНЕЕ", "Замена заднего стекла — от 5530&nbsp;₽ под ключ",
     "Подберём стекло с подогревом на ваш автомобиль.", "rear", "Заднее"),
    ("03", "Боковое от 4130 ₽", "side", "БОКОВОЕ", "Замена бокового стекла — от 4130&nbsp;₽ под ключ",
     "Передние, задние опускные и кузовные стёкла.", "side", "Боковое"),
    ("04", "Выезд мастера", "van", "ВЫЕЗД", "Заменим стекло там, где удобно вам",
     "Выезд по Москве от 700&nbsp;₽. Нужно от +10&nbsp;°C без осадков или гараж.", "front", "Лобовое"),
    ("05", "Гарантия 5 лет", "shield", "ГАРАНТИЯ", "Гарантия на установку 5 лет",
     "Клеи, молдинги и уплотнения от европейских производителей.", "front", "Лобовое"),
]

_CAR_ICON = "M5 17l3-9Q9 6 12 6h16q3 0 4 2l3 9Q20 13 5 17z"
ICONS = {
    "front": f'<path d="{_CAR_ICON}"/><path d="M9 15l3-6h16l3 6"/>',
    "rear": f'<path d="{_CAR_ICON}"/><path d="M11 10h18M10 13h20"/>',
    "side": '<path d="M4 18L14 6h14q4 0 5 4l2 8z"/><path d="M22 6v12"/>',
    "van": '<path d="M3 6h21v12H3zM24 10h7l5 5v3H24"/><circle cx="10" cy="19" r="2.5"/><circle cx="29" cy="19" r="2.5"/>',
    "shield": '<path d="M20 2l12 4v6q-2 8-12 11Q10 20 8 12V6z"/><path d="M14 12l4 4 8-8"/>',
}


def _dial(kind, width, view, center, r_in, r_out, step):
    """Полукруг-«спидометр»: пять секторов, номера на красной кромке, точки на границах."""
    cx, cy = center
    wide = kind == "wide"

    def pt(r, deg):
        a = math.radians(deg)
        return f"{cx + r * math.sin(a):.1f} {cy + r * math.cos(a):.1f}"

    def place(r, deg):
        x, y = pt(r, deg).split()
        return f'translate({x} {y}) rotate({-deg})'

    top, bottom = view
    left, right = -width, 2 * width
    # тёмное поле снаружи окружности
    field = (f"M{left} {top - 900}H{right}V{bottom + 200}H{left}Z"
             f"M{cx - r_in} {cy}a{r_in} {r_in} 0 1 0 {2 * r_in} 0a{r_in} {r_in} 0 1 0 {-2 * r_in} 0Z")
    segs = ""
    for i, (num, label, ico, word, title, text, zone, glass) in enumerate(SLIDES):
        t = (i - 2) * step
        a, b = t - step / 2, t + step / 2
        wedge = (f"M{pt(r_in, a)}A{r_in} {r_in} 0 0 0 {pt(r_in, b)}L{pt(r_out, b)}"
                 f"A{r_out} {r_out} 0 0 1 {pt(r_out, a)}Z")
        first, second = label.split(" ", 1)
        if wide:
            inner = (f'<text class="num" text-anchor="middle" transform="{place(r_in + 34, t)}">{num}</text>'
                     f'<g transform="{place(r_in + 62, t)}"><g transform="translate(-24 -15) scale(1.2)" class="ico">{ICONS[ico]}</g></g>'
                     f'<g transform="{place(r_in + 102, t)}"><text class="lbl" text-anchor="middle">{first.upper()}</text>'
                     f'<text class="lbl" text-anchor="middle" y="18">{second.upper()}</text></g>')
        else:
            inner = (f'<text class="num" text-anchor="middle" transform="{place(r_in - 15, t)}">{num}</text>'
                     f'<g transform="{place(r_in + 27, t)}"><g transform="translate(-15 -9) scale(.75)" class="ico">{ICONS[ico]}</g></g>'
                     f'<g transform="{place(r_in + 51, t)}"><text class="lbl" text-anchor="middle">{first.upper()}</text>'
                     f'<text class="lbl" text-anchor="middle" y="11">{second.upper()}</text></g>')
        on = i == 0
        segs += (f'<g class="dseg{" on" if on else ""}" role="button" tabindex="0" aria-pressed="{str(on).lower()}" '
                 f'aria-label="{label}" data-i="{i}" data-angle="{-t}" data-word="{word}" data-title="{title}" '
                 f'data-text="{text}" data-target="{zone}" data-glass="{glass}"><path class="wedge" d="{wedge}"/>{inner}</g>')
    marks = "".join(f'<circle class="mark" cx="{pt(r_in, (i - 1.5) * step).split()[0]}" cy="{pt(r_in, (i - 1.5) * step).split()[1]}" r="{4 if wide else 2.5}"/>' for i in range(4))
    rays = "".join(f'<path class="ray" d="M{pt(r_in - (150 if wide else 60), (i - 1.5) * step)}L{pt(r_in, (i - 1.5) * step)}"/>' for i in range(4))
    nx, ny = pt(r_in, 0).split()
    return (f'<svg class="gauge {kind}" viewBox="0 {top} {width} {bottom - top}">'
            f'<defs><linearGradient id="hot-{kind}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d0121b"/>'
            f'<stop offset="1" stop-color="#3a1114"/></linearGradient></defs>{rays}'
            f'<path class="field" fill-rule="evenodd" d="{field}"/>{segs}'
            f'<circle class="rim" cx="{cx}" cy="{cy}" r="{r_in}"/>{marks}'
            f'<g class="needle" style="transform-origin:{cx}px {cy}px;transform:rotate({2 * step}deg)">'
            f'<circle cx="{nx}" cy="{ny}" r="{9 if wide else 3.5}"/></g></svg>')


def _showroom():
    zones = "".join(
        f'<g class="zone{" on" if key == "front" else ""}" data-zone="{key}">' +
        "".join(f'<path d="{d}"/>' for d in paths) + "</g>" for key, paths in ZONES.items())
    dial = _dial("wide", 1280, (300, 754), (640, -160), 766, 912, 12.6) + _dial("narrow", 375, (0, 190), (187.5, -150), 204, 330, 17)
    dots = "".join(f'<a href="#{i}" aria-label="{n}"></a>' for i, n in (
        ("hero", "Начало"), ("order", "Заявка"), ("prices", "Цены"), ("visit", "Выезд"), ("centers", "Адреса")))
    first = SLIDES[0]
    return f'''<section id="hero" class="showroom">
<nav class="dots" aria-label="Разделы страницы">{dots}</nav><span class="dots right" aria-hidden="true"><i></i><i></i><i></i><i></i></span>
<div class="stage">
<div class="plate"><span class="word" aria-hidden="true" data-edit="slide-word">{first[3]}</span></div>
<div class="car-view"><img src="assets/img/car.webp" alt="Красный спорткар, вид сверху" width="1460" height="700" fetchpriority="high">
<svg viewBox="0 0 1460 700" aria-hidden="true">{zones}</svg></div>
</div>
<div class="caption" aria-live="polite"><h1 data-edit="slide-title">{first[4]}</h1><p data-edit="slide-text">{first[5]}</p>
<a class="btn btn-primary" href="#order" data-glass="Лобовое">Узнать цену со скидкой 10%</a></div>
{dial}
</section>'''


def _home():
    hero = _showroom()

    offers = '<div class="grid offers">' + "".join(
        f'<article class="card price-card" data-reveal><h3 class="card-title">{name}</h3><p class="price">{price}</p>'
        f'<a class="btn btn-primary" href="#order" data-glass="{glass}">Заказать</a></article>'
        for glass, name, price in OFFERS) + "</div>"
    tiers = '<h3 class="sub">Только лобовое стекло, без установки</h3><ul class="tiers">' + "".join(
        f'<li><b>{name}</b><span>{brands}</span><em>от {value} ₽</em></li>' for name, value, brands in TIERS) + \
        '</ul><p class="card-meta">Отдельно: боковые от 1050 ₽, задние с подогревом от 2030 ₽, установка от 1400 ₽. ' \
        '<a href="auto/index.html">Подбор по марке автомобиля</a></p>'

    steps = '<ol class="grid steps">' + "".join(
        f'<li class="card" data-reveal><h3 class="card-title">{t}</h3><p>{d}</p></li>' for t, d in STEPS) + "</ol>"

    visit = '''<div class="split"><div data-reveal><h2 class="section-title">Приедем и заменим на месте</h2>
<p class="lead">Не нужно ехать в сервис и стоять в очереди. Инструмент у мастера с собой.</p>
<ul class="checks"><li>Выезд по Москве от 700 ₽, за МКАД по согласованию</li>
<li>От +10 °C без осадков или в гараже, паркинге</li><li>Та же гарантия 5 лет</li></ul>
<p class="actions"><a class="btn btn-primary" href="#order">Вызвать мастера</a></p></div>
<img class="photo" src="assets/img/vyezd.webp" alt="Выездная замена лобового стекла на Audi" width="1280" height="949" loading="lazy" data-reveal></div>'''

    centers = '<div class="grid centers">' + "".join(
        f'<details class="card"><summary>{area}<small>адресов: {len(addresses)}</small></summary><ul>' + "".join(
            f'<li><a href="https://yandex.ru/maps/?text={quote("Москва, " + a)}" target="_blank" rel="noopener">{a}</a></li>'
            for a in addresses) + "</ul></details>" for area, addresses in CENTERS.items()) + "</div>" + \
        f'<div class="centers-map" id="centers-map" data-um="{MAP_UM}" role="region" aria-label="Карта установочных центров">' \
        '<p class="centers-map-note">Карта загрузится при прокрутке</p></div>'

    order = f'<div class="panel" data-reveal>{lead_form()}</div>'

    ld = json.dumps({
        "@context": "https://schema.org", "@type": "AutoGlass", "name": "Новое Автостекло",
        "url": "https://glashub.ru/", "telephone": PHONE, "description": DESCRIPTION,
        "address": {"@type": "PostalAddress", "addressLocality": "Москва", "addressCountry": "RU"},
    }, ensure_ascii=False)

    return "".join([
        hero,
        '<section class="trust" aria-label="Почему мы"><div class="container"><ul>'
        '<li><b>5 лет</b><span>гарантия на работу</span></li><li><b>17</b><span>установочных центров по Москве</span></li>'
        '<li><b>от 700 ₽</b><span>выезд мастера к вам</span></li><li><b>Под ключ</b><span>стекло, установка и материалы в цене</span></li>'
        '</ul></div></section>',
        _section("order", "Получите цену и скидку 10%", "Менеджер свяжется с вами в ближайшее время.", order, "alt order"),
        _section("prices", "Цены под ключ", "Стекло, установка и материалы включены.", offers + tiers, "alt"),
        _section("how", "Как заменить стекло", "", steps),
        f'<section id="visit" class="section dark"><div class="container">{visit}</div></section>',
        _section("centers", "17 установочных центров по Москве", "Выберите свой округ.", centers),
        f'<script type="application/ld+json">{ld}</script>',
    ])


# Тексты, которые можно править в редакторе сайта (cms.php): у каждого свой ключ data-edit
_EDITABLE = re.compile(r'<(h1|h2|h3|p|li|b|em|a|small|summary|span)((?:\s[^>]*)?)>([^<]+)</\1>')
_NO_EDIT_TEXTS = {"Узнать цену со скидкой 10%", "Узнайте цену со скидкой 10%", "Получите цену и скидку 10%"}


def editable(page):
    start, end = page.index('<main id="main">'), page.index('</main>')
    main = page[start:end]
    skip = [m.span() for m in re.finditer(r'<(svg|form|script)\b.*?</\1>', main, re.S)]

    def tag(m):
        if any(a <= m.start() < b for a, b in skip):
            return m.group(0)
        name, attrs, text = m.groups()
        if 'data-edit' in attrs or not text.strip() or text.strip() in _NO_EDIT_TEXTS:
            return m.group(0)
        key = "e%08x" % zlib.crc32(f"{name}|{text.strip()}".encode())
        return f'<{name}{attrs} data-edit="{key}">{text}</{name}>'

    return page[:start] + _EDITABLE.sub(tag, main) + page[end:]


def pages():
    privacy = ('<section class="section"><div class="container"><h1 class="section-title">Политика обработки персональных данных</h1>'
               '<p class="note">Текст политики нужно добавить.</p>'
               '<p class="actions"><a class="btn btn-ghost" href="../index.html">На главную</a></p></div></section>')
    cookies = ('<section class="section"><div class="container prose"><h1 class="section-title">Политика использования cookie</h1>'
               '<p>Сайт хранит небольшие данные в вашем браузере: файлы cookie и локальное хранилище. Ниже — что именно и зачем.</p>'
               '<h2>Необходимые</h2><p>Работают всегда, без них сайт не сможет показать корректные условия:</p><ul>'
               '<li><b>cookieConsent</b> — ваш выбор в окне о cookie.</li>'
               '<li><b>promoEnd</b> — время окончания скидки 10% (действует 1 час с первого визита).</li></ul>'
               '<p>Эти данные остаются в вашем браузере и не используются для аналитики.</p>'
               '<p>Чтобы скидка не обнулялась при смене браузера, время её окончания также связывается с IP-адресом: на сервере хранится только его зашифрованный отпечаток (хеш), не дольше 2 суток.</p>'
               '<h2>Аналитика</h2><p>Яндекс Метрика (ООО «Яндекс») включается только если вы нажали «Принять». Она собирает сведения о посещении: '
               'какие страницы открыты, клики и действия на странице (включая запись сеанса — Вебвизор), тип устройства и браузера, '
               'примерное местоположение по IP-адресу. Мы используем эти данные, чтобы понимать, что на сайте удобно, а что нет.</p>'
               '<h2>Карта</h2><p>Карта установочных центров — сервис Яндекс Карт. Она загружается, только когда вы прокручиваете страницу до адресов, и Яндекс может при этом использовать свои cookie.</p>'
               '<h2>Как изменить выбор</h2><p>Нажмите «Настройки cookie» внизу любой страницы или очистите данные сайта в настройках браузера.</p>'
               '<p class="actions"><button class="btn btn-primary" type="button" data-cookie-settings>Настройки cookie</button> '
               '<a class="btn btn-ghost" href="../index.html">На главную</a></p></div></section>')
    return [
        ("cookies/index.html", render("Политика использования cookie | Новое Автостекло",
                                      "Какие cookie использует сайт «Новое Автостекло» и как изменить выбор.",
                                      cookies, "../", noindex=True)),
        ("index.html", editable(render(TITLE, DESCRIPTION, _home(), "", landing=True))),
        ("privacy/index.html", render("Политика обработки персональных данных | Новое Автостекло",
                                      "Политика обработки персональных данных сервиса «Новое Автостекло».",
                                      privacy, "../", noindex=True)),
    ]
