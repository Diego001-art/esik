# lobash.ru — «Новое Автостекло»
Статический сайт без зависимостей. Нужен только Python 3.9+.

## Сборка
```sh
python3 build.py                        # пересоздаёт docs/
python3 -m http.server -d docs 8000     # просмотр: http://localhost:8000
```
`docs/` генерируется целиком (кроме `docs/CNAME`): руками в ней ничего не правьте.
Ссылки относительные, поэтому сайт работает в подпапке и при открытии файла.

- Тексты главной: `src/pages/home.py`; шапка, подвал: `src/layout.py`; стили и скрипты: `src/assets/`.
- Каталог: `data/*.json`, см. [STRUCTURE.md](STRUCTURE.md).
- Форма: пока `FORM_ENDPOINT` в `src/assets/main.js` пуст, заявка открывается в WhatsApp;
  если задать URL, она отправляется туда POST-запросом с JSON.
- Перед публикацией добавьте текст политики персональных данных (страница `privacy/`).

## GitHub Pages
1. Соберите сайт и закоммитьте репозиторий вместе с `docs/`.
2. Settings → Pages → Deploy from a branch → ветка `main`, папка `/docs`.
3. Домен: там же Custom domain → `www.lobash.ru`; GitHub сам создаст `docs/CNAME`
   (сделайте `git pull`). В DNS: CNAME `www` → `<аккаунт>.github.io`, для `lobash.ru` без www —
   A-записи GitHub Pages из его документации. Затем включите Enforce HTTPS.

## Обычный хостинг
Соберите и загрузите **содержимое** `docs/` в корень сайта (`public_html`, `www`) по FTP/SFTP
или через файловый менеджер. PHP и база данных не нужны. Включите SSL и редирект на `https://www.`.

`sitemap.xml` и `robots.txt` рассчитаны на `https://www.lobash.ru` (константа `DOMAIN` в `build.py`).
В подпапке или на другом домене поисковики `robots.txt`/sitemap из этих настроек использовать не должны:
для боевого сайта поменяйте `DOMAIN`.
После переезда проверьте, какие адреса старого сайта есть в поиске, и настройте редиректы 301
(на GitHub Pages серверных редиректов нет).
