"""Общий каркас страниц и форма заявки."""
import zlib
from pathlib import Path
from html import escape

PHONE, PHONE_TEXT = "+79685818141", "8 (968) 581-81-41"
WA, TG = "https://wa.me/79685818141", "https://t.me/NovoeAvtosteklo"
PARTNER = "http://lobovoe.su/"

_ICONS = {
    "phone": '<path d="M6.6 10.8a15 15 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.2.4 2.4.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1C10.600 21 3 13.400 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.2.2 2.500.6 3.600.1.3 0 .7-.2 1z"/>',
    "wa": '<path d="M12 2a10 10 0 0 0-8.600 15L2 22l5.200-1.400A10 10 0 1 0 12 2zm0 18.200c-1.500 0-3-.4-4.200-1.200l-.3-.2-3 .8.8-2.900-.2-.3A8.200 8.200 0 1 1 12 20.200zm4.500-6.100c-.2-.1-1.500-.7-1.700-.8s-.4-.1-.6.100l-.8 1c-.1.200-.3.200-.5.100a6.700 6.700 0 0 1-3.300-2.900c-.3-.4.200-.4.700-1.300.1-.2 0-.3 0-.5l-.8-1.800c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.5.100-.7.300a3 3 0 0 0-.9 2.200c0 1.300.9 2.500 1.100 2.700.1.200 1.900 2.900 4.600 4 1.700.7 2.400.8 3.200.7.500-.1 1.500-.6 1.700-1.200s.2-1.100.2-1.200z"/>',
    "tg": '<path d="M21.900 4.300 18.700 19.400c-.2 1.100-.9 1.300-1.800.8l-4.900-3.600-2.400 2.300c-.3.300-.5.500-1 .5l.4-5 9.100-8.200c.4-.4-.1-.6-.6-.2L6.300 13.100l-4.800-1.500c-1-.3-1.1-1 .2-1.5L20.500 2.800c.9-.3 1.7.2 1.4 1.500z"/>',
}


def icon(name):
    return f'<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">{_ICONS[name]}</svg>'


def _logo(root):
    return (f'<a class="logo" href="{root}index.html"><svg viewBox="0 0 40 28" aria-hidden="true">'
            '<path d="M8 3h24l6 22H2z"/><path d="m12 20 10-12m-3 14 7-8"/></svg>'
            '<span>НОВОЕ <b>АВТОСТЕКЛО</b></span></a>')


def lead_form(car_prefill='', glass_prefill=''):
    """Форма заявки. __ROOT__ заменяется в render()."""
    glasses = ["Лобовое", "Боковое", "Заднее"]
    chosen = glass_prefill.strip().capitalize()
    if chosen and chosen not in glasses:
        glasses.append(chosen)

    def options(items, selected=''):
        return ''.join(f'<option{" selected" if i == selected else ""}>{escape(i)}</option>' for i in items)

    return f'''<form class="lead-form" action="{WA}" method="get">
<label class="wide car-text">Марка, модель и год<input name="car" value="{escape(car_prefill)}" placeholder="Например, Toyota Camry 2019" required></label>
<label class="wide">Какое стекло<select name="glass">{options(glasses, chosen)}</select></label>
<label class="wide">Телефон<input name="phone" type="tel" autocomplete="tel" placeholder="+7 (___) ___-__-__" pattern="[0-9+() \\-]{{10,20}}" required></label>
<label class="hp" aria-hidden="true">Сайт<input name="website" tabindex="-1" autocomplete="off"></label>
<button class="btn btn-primary wide" type="submit">Узнать цену со скидкой 10%</button>
<p class="form-status wide" role="status">Заявка откроется в WhatsApp</p>
<p class="consent wide">Отправляя заявку, вы даёте согласие на <a href="__ROOT__privacy/index.html">обработку персональных данных</a>.</p>
</form>'''


# Метрика загружается только после согласия на cookie (см. cookieConsent в main.js)
_METRIKA = '''<script>window.loadMetrika=function(){if(window.ym)return;(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();
for(var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return;}}
k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})
(window,document,"script","https://mc.yandex.ru/metrika/tag.js","ym");
ym(90028859,"init",{clickmap:true,trackLinks:true,accurateTrackBounce:true,webvisor:true});};
try{if(localStorage.getItem("cookieConsent")==="all")loadMetrika()}catch(e){}</script>'''


def _ver(name):
    data = (Path(__file__).resolve().parent / "assets" / name).read_bytes()
    return f"{name}?v={zlib.crc32(data):08x}"


_CSS, _JS = _ver("style.css"), _ver("main.js")


def render(title, description, body, root, noindex=False, breadcrumbs=None, landing=False):
    home = root + "index.html"
    links = [("Цены", home + "#prices"), ("Каталог авто", root + "auto/index.html"),
             ("Адреса", home + "#centers"), ("Выезд", home + "#visit")]
    foot_nav = ''.join(f'<a href="{href}">{name}</a>' for name, href in links)
    # на посадочной для рекламы в шапке нет ссылок, уводящих со страницы
    nav = foot_nav
    crumbs = ''
    if breadcrumbs:
        items = ''.join(
            f'<li><a href="{escape(h)}">{escape(n)}</a></li>' if h is not None
            else f'<li aria-current="page">{escape(n)}</li>' for n, h in breadcrumbs)
        crumbs = f'<nav class="breadcrumbs container" aria-label="Хлебные крошки"><ol>{items}</ol></nav>'
    robots = '<meta name="robots" content="noindex">\n' if noindex else ''
    call = f'href="tel:{PHONE}"'
    order = "#order" if 'id="order"' in body else home + "#order"
    quick = ''
    if landing:
        quick = f'''<dialog class="quick" id="quick" aria-labelledby="quick-title">
<button class="quick-close" type="button" aria-label="Закрыть">×</button>
<h2 id="quick-title">Узнайте цену для вашей машины</h2>
<p class="quick-lead">Выберите машину и оставьте телефон: назовём точную стоимость стекла с установкой.</p>
{lead_form().replace("__ROOT__", root)}
<p class="quick-or">Или позвоните: <a {call}>{PHONE_TEXT}</a></p>
<ul class="quick-trust"><li>Гарантия 5 лет</li><li>17 центров по Москве</li><li>Выезд мастера</li></ul>
</dialog>'''
    page = f'''<!doctype html>
<html lang="ru" data-theme="orange">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description)}">
<meta name="yandex-verification" content="368d9930246af13e">
<meta name="yandex-verification" content="9d7afa331b099f04">
{robots}<meta name="theme-color" content="#15191f">
<link rel="stylesheet" href="{root}assets/{_CSS}">
<link rel="stylesheet" href="{root}cms.css">
</head>
<body>
<a class="skip" href="#main">К содержимому</a>
<header class="header"><div class="container">
{_logo(root)}
<nav id="nav" class="nav" aria-label="Основное меню">{nav}</nav>
<a class="header-phone" {call}>{icon("phone")}<span>{PHONE_TEXT}</span></a>
<a class="btn btn-primary header-cta" href="{order}" data-quick>Узнать цену</a>
<button class="burger" type="button" aria-controls="nav" aria-expanded="false" aria-label="Меню"><i></i></button>
</div></header>
<main id="main">
{crumbs}
{body}
</main>
<footer class="footer"><div class="container">
<div>{_logo(root)}<p>Замена и продажа автостёкол в Москве.</p></div>
<nav aria-label="Меню в подвале">{foot_nav}</nav>
<div><a class="footer-phone" {call}>{PHONE_TEXT}</a><a href="{WA}">WhatsApp</a><a href="{TG}">Telegram</a>
<a href="{PARTNER}">Партнёр: lobovoe.su</a><a href="{root}privacy/index.html">Политика обработки персональных данных</a><a href="{root}cookies/index.html">Политика cookie</a><button class="linklike" type="button" data-cookie-settings>Настройки cookie</button></div>
</div></footer>
<div class="fab">
<a class="fab-call" {call} aria-label="Позвонить">{icon("phone")}</a>
<a class="fab-wa" href="{WA}" aria-label="WhatsApp">{icon("wa")}</a>
<a class="fab-tg" href="{TG}" aria-label="Telegram">{icon("tg")}</a>
</div>
<div class="bottombar"><a class="btn btn-primary" href="{order}" data-quick>Узнать цену</a><a class="btn btn-icon" {call} aria-label="Позвонить">{icon("phone")}</a><a class="btn btn-icon btn-wa" href="{WA}" aria-label="WhatsApp">{icon("wa")}</a></div>{quick}
<div class="cookie" role="dialog" aria-live="polite" aria-label="Согласие на cookie" hidden>
<p>Мы используем cookie и Яндекс Метрику, чтобы сайт работал и становился удобнее. Подробнее в <a href="{root}cookies/index.html">политике cookie</a>.</p>
<div class="cookie-actions"><button class="btn btn-primary" type="button" data-cookie="all">Принять</button><button class="btn btn-ghost" type="button" data-cookie="necessary">Только необходимые</button></div>
</div>
{_METRIKA}
<script src="{root}assets/{_JS}"></script>
</body>
</html>
'''
    return page.replace("__ROOT__", root)
