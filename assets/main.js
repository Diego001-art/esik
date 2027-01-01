(() => {
  'use strict';
  // На своём хостинге заявки и таймер скидки идут через сервер; на GitHub Pages и локально — без него
  const SERVER = /^https?:$/.test(location.protocol) && !location.hostname.endsWith('github.io');
  const ROOT_URL = new URL('..', (document.querySelector('script[src*="main.js"]') || {}).src || location.href);
  const FORM_ENDPOINT = SERVER ? new URL('send', ROOT_URL).href : '';
  const WA = 'https://wa.me/79685818141';
  const $$ = (s, c = document) => [...c.querySelectorAll(s)];
  document.documentElement.classList.add('js');

  const burger = document.querySelector('.burger');
  const header = document.querySelector('.header');
  const menu = open => { header.classList.toggle('open', open); burger.setAttribute('aria-expanded', open); };
  burger?.addEventListener('click', () => menu(!header.classList.contains('open')));
  $$('.nav a').forEach(a => a.addEventListener('click', () => menu(false)));
  addEventListener('keydown', e => e.key === 'Escape' && menu(false));

  // Прячем только то, что ниже экрана: без JS всё видно
  if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const io = new IntersectionObserver(list => list.forEach(e => {
      if (e.isIntersecting) { e.target.classList.remove('pre'); io.unobserve(e.target); }
    }));
    $$('[data-reveal]').filter(el => el.getBoundingClientRect().top > innerHeight)
      .forEach(el => { el.classList.add('pre'); io.observe(el); });
  }

  $$('input[data-filter]').forEach(input => input.addEventListener('input', () => {
    const q = input.value.trim().toLowerCase();
    $$(':scope > [data-name]', document.querySelector(input.dataset.filter) || document.createElement('div'))
      .forEach(el => { el.hidden = !el.dataset.name.toLowerCase().includes(q); });
  }));

  // Скидка 10% действует 1 час с первого визита (запоминается в этом браузере)
  const PROMO_MS = 60 * 60 * 1000;
  let promoEnd = (() => {
    let end = 0;
    try { end = +localStorage.getItem('promoEnd'); } catch (e) {}
    if (!end) { const m = document.cookie.match(/(?:^|; )promoEnd=(\d+)/); if (m) end = +m[1]; }
    if (!end) {
      end = Date.now() + PROMO_MS;
      try { localStorage.setItem('promoEnd', end); } catch (e) {}
      document.cookie = `promoEnd=${end}; max-age=31536000; path=/; SameSite=Lax`;
    }
    return end;
  })();
  const promoActive = () => Date.now() < promoEnd;
  const promoTexts = [
    ['Узнать цену со скидкой 10%', 'Узнать цену'],
    ['Узнайте цену со скидкой 10%', 'Узнайте цену'],
    ['Получите цену и скидку 10%', 'Узнайте цену'],
  ];
  const promoEls = $$('.btn, .section-title').filter(el => promoTexts.some(([on]) => el.textContent.trim() === on));
  promoEls.forEach(el => {
    el.dataset.promo = el.textContent.trim();
    if (el.classList.contains('btn')) {
      el.textContent = el.dataset.promo + ' ';
      const t = document.createElement('span');
      t.className = 'promo-timer';
      t.setAttribute('aria-label', 'До конца скидки');
      el.append(t);
    }
  });
  const tickPromo = () => {
    const left = promoEnd - Date.now();
    if (left <= 0) {
      promoEls.forEach(el => { el.textContent = promoTexts.find(([on]) => on === el.dataset.promo)[1]; });
      clearInterval(promoTimer);
      return;
    }
    const s = Math.floor(left / 1000), mm = String(Math.floor(s / 60)).padStart(2, '0'), ss = String(s % 60).padStart(2, '0');
    $$('.promo-timer').forEach(t => { t.textContent = `${mm}:${ss}`; });
  };
  const promoTimer = setInterval(tickPromo, 1000);
  tickPromo();
  // С сервером таймер привязан к IP: берём более раннее окончание
  if (SERVER) {
    fetch(new URL('promo', ROOT_URL), { cache: 'no-store' }).then(r => r.ok ? r.json() : null).then(d => {
      if (d && d.end && d.end < promoEnd) {
        promoEnd = d.end;
        try { localStorage.setItem('promoEnd', promoEnd); } catch (e) {}
        tickPromo();
      }
    }).catch(() => {});
  }

  // Первый экран: пункты дуги меняют слово, текст и подсветку стекла
  const room = document.querySelector('.showroom');
  if (room) {
    const word = room.querySelector('.word'), caption = room.querySelector('.caption');
    const select = () => document.querySelector('#order select[name=glass]');
    $$('.dseg', room).forEach(seg => seg.addEventListener('keydown', e => {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); seg.dispatchEvent(new MouseEvent('click')); }
    }));
    $$('.dseg', room).forEach(seg => seg.addEventListener('click', () => {
      $$('.dseg', room).forEach(x => { const on = x.dataset.i === seg.dataset.i; x.classList.toggle('on', on); x.setAttribute('aria-pressed', on); });
      // бегунок спидометра переезжает к выбранному сектору
      $$('.gauge', room).forEach(g => { const d = g.querySelector(`.dseg[data-i="${seg.dataset.i}"]`);
        g.querySelector('.needle').style.transform = `rotate(${d.dataset.angle}deg)`; });
      $$('.zone', room).forEach(z => z.classList.toggle('on', z.dataset.zone === seg.dataset.target));
      word.textContent = seg.dataset.word;
      caption.querySelector('h1').innerHTML = seg.dataset.title;
      caption.querySelector('p').innerHTML = seg.dataset.text;
      caption.querySelector('a').dataset.glass = seg.dataset.glass;
      [word, caption].forEach(el => { el.classList.remove('swap'); void el.offsetWidth; el.classList.add('swap'); });
      if (select()) select().value = seg.dataset.glass;
    }));
  }

  // Кнопка у цены сразу выбирает нужное стекло в форме
  $$('a[data-glass]').forEach(a => a.addEventListener('click', () => {
    const select = document.querySelector('#order select[name=glass]');
    if (select) select.value = a.dataset.glass;
  }));

  // Выбор машины: бренд → модель → год. Без скрипта остаётся обычное текстовое поле.
  const forms = $$('.lead-form').filter(f => f.querySelector('.car-text input') && !f.querySelector('.car-text input').value);
  if (forms.length) {
    const script = document.createElement('script');
    script.src = document.querySelector('script[src*="main.js"]').src.replace('main.js', 'cars.js');
    script.onload = () => forms.forEach(carPicker);
    document.head.append(script);
  }

  function carPicker(form) {
    const box = form.querySelector('.car-text'), input = box.querySelector('input');
    const norm = s => s.toLowerCase().replace(/ё/g, 'е').replace(/[^a-zа-я0-9]/g, '');
    const brandItems = window.CARS.map((c, i) => ({ value: String(i), name: c[1], keys: [norm(c[1]), norm(c[3] || '')].filter(Boolean), popular: c[0] }));
    const brand = combo(box, { label: 'Бренд', placeholder: 'Начните вводить бренд', msg: 'Выберите бренд из списка', extra: { value: 'other', name: 'Другая машина' } });
    brand.setItems([...brandItems.filter(b => b.popular), ...brandItems.filter(b => !b.popular)]);
    const model = combo(box, { label: 'Модель', placeholder: 'Сначала выберите бренд', msg: 'Укажите модель', free: true });
    model.setItems([]);
    const yearLabel = document.createElement('label'), year = document.createElement('select');
    yearLabel.className = 'car-pick';
    yearLabel.append('Год', year);
    year.required = true;
    box.before(yearLabel);
    const fillYears = (from, to) => {
      const opts = [];
      for (let y = to; from && y >= from; y--) opts.push(new Option(y));
      year.replaceChildren(new Option('Год', ''), ...opts);
      year.disabled = !opts.length;
    };
    fillYears();
    box.hidden = true;
    input.required = false;

    const sync = () => {
      input.value = brand.value && brand.value !== 'other' && model.text && year.value
        ? `${window.CARS[brand.value][1]} ${model.text} ${year.value}` : '';
    };
    brand.addEventListener('change', () => {
      const other = brand.value === 'other';
      box.hidden = !other;
      input.required = other;
      input.value = '';
      model.parentElement.hidden = yearLabel.hidden = other;
      model.required = year.required = !other;
      const list = other || !brand.value ? [] : window.CARS[brand.value][2].map((m, i) => ({ value: String(i), name: m[0], keys: [norm(m[0]), norm(m[3] || '')].filter(Boolean) }));
      model.setItems(list, brand.value && !other ? 'Начните вводить модель' : 'Сначала выберите бренд');
      fillYears();
    });
    model.addEventListener('change', () => {
      if (!model.value) fillYears();
      else if (model.value === 'free') fillYears(1980, new Date().getFullYear());
      else { const [, from, to] = window.CARS[brand.value][2][model.value]; fillYears(from, to); }
      sync();
    });
    year.addEventListener('change', sync);
  }

  // Поле с поиском по списку (бренд, модель): по латинице и по-русски; free — можно вписать своё
  function combo(box, opts) {
    const norm = s => s.toLowerCase().replace(/ё/g, 'е').replace(/[^a-zа-я0-9]/g, '');
    const id = 'combo-' + Math.random().toString(36).slice(2, 8);
    const wrap = document.createElement('div');
    wrap.className = 'car-pick brand-pick';
    wrap.innerHTML = `<label for="${id}">${opts.label}</label><input id="${id}" type="text" role="combobox" aria-expanded="false" aria-controls="${id}-list" aria-autocomplete="list" autocomplete="off" required><ul id="${id}-list" role="listbox" hidden></ul>`;
    box.before(wrap);
    const input = wrap.querySelector('input'), list = wrap.querySelector('ul');
    let all = [], shown = [], active = -1;
    const api = {
      value: '', text: '', parentElement: wrap,
      addEventListener: (type, fn) => wrap.addEventListener('pick', fn),
      set required(v) { input.required = v; validate(); },
      setItems(items, placeholder) {
        all = items;
        input.value = '';
        input.placeholder = placeholder || opts.placeholder;
        input.disabled = !items.length && !opts.extra;
        set('', '');
        close();
      },
    };

    const validate = () => input.setCustomValidity(api.value || !input.required || input.disabled ? '' : opts.msg);
    const close = () => { list.hidden = true; input.setAttribute('aria-expanded', 'false'); input.removeAttribute('aria-activedescendant'); };
    const set = (value, text) => {
      if (api.value === value && api.text === text) return;
      api.value = value; api.text = text;
      validate();
      wrap.dispatchEvent(new Event('pick'));
    };
    const pick = item => {
      const text = item.value === 'free' ? item.text : item.name;
      input.value = text; set(item.value, text); close();
    };
    const mark = i => {
      active = i;
      [...list.querySelectorAll('[role=option]')].forEach((li, n) => {
        li.setAttribute('aria-selected', n === i);
        if (n === i) { input.setAttribute('aria-activedescendant', li.id); li.scrollIntoView({ block: 'nearest' }); }
      });
    };
    const render = query => {
      const q = norm(query);
      const found = q
        ? all.filter(b => b.keys.some(k => k.includes(q))).sort((a, b) => b.keys.some(k => k.startsWith(q)) - a.keys.some(k => k.startsWith(q)))
        : all;
      shown = [...found];
      if (opts.free && q && !found.some(b => b.keys.includes(q))) shown.push({ value: 'free', name: `«${query.trim()}» — оставить как написано`, text: query.trim() });
      if (opts.extra) shown.push(opts.extra);
      list.replaceChildren(...shown.map((item, n) => {
        const li = document.createElement('li');
        li.id = `${id}-${n}`;
        li.setAttribute('role', 'option');
        li.textContent = item.name;
        li.addEventListener('click', () => pick(item));
        return li;
      }));
      list.hidden = !shown.length;
      list.scrollTop = 0;
      input.setAttribute('aria-expanded', String(!!shown.length));
      mark(q && shown.length ? 0 : -1);
    };

    list.addEventListener('mousedown', e => e.preventDefault());
    input.addEventListener('focus', () => { input.select(); render(''); });
    input.addEventListener('click', () => list.hidden && render(''));
    input.addEventListener('input', () => { set('', ''); render(input.value); });
    input.addEventListener('blur', () => {
      if (!api.value) {
        const exact = all.find(b => b.keys.includes(norm(input.value)));
        if (exact) pick(exact);
        else if (opts.free && input.value.trim()) pick({ value: 'free', text: input.value.trim() });
      }
      close();
    });
    input.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        if (list.hidden) return render('');
        mark((active + (e.key === 'ArrowDown' ? 1 : -1) + shown.length) % shown.length);
      } else if (e.key === 'Enter' && !list.hidden) {
        e.preventDefault();
        if (shown[active]) pick(shown[active]);
      } else if (e.key === 'Escape') close();
    });
    validate();
    return api;
  }

  // Карта центров (Конструктор Яндекс Карт): загружаем, когда до неё долистали
  const map = document.getElementById('centers-map');
  if (map) {
    const load = () => {
      const s = document.createElement('script');
      s.async = true;
      s.charset = 'utf-8';
      s.src = 'https://api-maps.yandex.ru/services/constructor/1.0/js/?um=' + encodeURIComponent(map.dataset.um) + '&height=100%25&lang=ru_RU&id=centers-map';
      map.replaceChildren();
      document.body.append(s);
    };
    if ('IntersectionObserver' in window) {
      const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); load(); } }, { rootMargin: '400px' });
      io.observe(map);
    } else load();
  }

  // Редактор сайта: /?edit после входа на /admin
  if (SERVER && new URLSearchParams(location.search).has('edit')) {
    const css = document.createElement('link');
    css.rel = 'stylesheet';
    css.href = new URL('assets/editor.css', ROOT_URL).href + '?' + Date.now();
    const js = document.createElement('script');
    js.src = new URL('assets/editor.js', ROOT_URL).href + '?' + Date.now();
    document.head.append(css, js);
  }

  // Согласие на cookie: Метрика загружается только после «Принять»
  const banner = document.querySelector('.cookie');
  const consent = () => { try { return localStorage.getItem('cookieConsent'); } catch (e) { return null; } };
  if (banner) {
    if (!consent()) banner.hidden = false;
    banner.addEventListener('click', e => {
      const b = e.target.closest('[data-cookie]');
      if (!b) return;
      const had = consent();
      try { localStorage.setItem('cookieConsent', b.dataset.cookie); } catch (err) {}
      banner.hidden = true;
      if (b.dataset.cookie === 'all') window.loadMetrika && loadMetrika();
      else if (had === 'all') location.reload(); // отключить уже запущенную Метрику
    });
    document.addEventListener('click', e => { if (e.target.closest('[data-cookie-settings]')) banner.hidden = false; });
  }

  // Цели Метрики: lead, call, whatsapp, telegram, open_form
  const goal = name => { try { window.ym && ym(90028859, 'reachGoal', name); } catch (e) {} };
  document.addEventListener('click', e => {
    const a = e.target.closest('a');
    if (!a) return;
    if (a.href.startsWith('tel:')) goal('call');
    else if (a.href.includes('wa.me')) goal('whatsapp');
    else if (a.href.includes('t.me')) goal('telegram');
  });

  // Быстрая заявка во всплывающем окне на посадочной
  const quick = document.getElementById('quick');
  if (quick && quick.showModal) {
    const glassSel = quick.querySelector('select[name=glass]');
    document.addEventListener('click', e => {
      const a = e.target.closest('a[href$="#order"], [data-quick]');
      if (!a || a.closest('#quick')) return;
      e.preventDefault();
      const g = a.dataset.glass || document.querySelector('.dseg.on')?.getAttribute('aria-label')?.split(' ')[0];
      if (g && [...glassSel.options].some(o => o.text === g)) glassSel.value = g;
      quick.showModal();
      goal('open_form');
    });
    quick.querySelector('.quick-close').addEventListener('click', () => quick.close());
    quick.addEventListener('click', e => { if (e.target === quick) quick.close(); });
  }

  $$('.lead-form').forEach(form => {
    const status = form.querySelector('.form-status');
    if (FORM_ENDPOINT) status.textContent = 'Перезвоним и назовём цену';
    const whatsapp = (data, fromServer) => {
      const text = [promoActive() ? 'Заявка с сайта (скидка 10%)' : 'Заявка с сайта', `Автомобиль: ${data.car}`, `Стекло: ${data.glass}`, `Телефон: ${data.phone}`].join('\n');
      const url = `${WA}?text=${encodeURIComponent(text)}`;
      const win = fromServer ? null : open(url, '_blank');
      if (win) win.opener = null; else location.href = url;
      status.innerHTML = 'Открываем WhatsApp. Если он не открылся, позвоните: <a href="tel:+79685818141">8 (968) 581-81-41</a>';
    };
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(form));
      if (!FORM_ENDPOINT) { goal('lead'); whatsapp(data); return; }
      const button = form.querySelector('button[type=submit]');
      button.disabled = true;
      status.textContent = 'Отправляем…';
      try {
        const res = await fetch(FORM_ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ ...data, promo: promoActive(), page: location.pathname }) });
        if (res.status === 422) { status.textContent = 'Проверьте машину и номер телефона.'; return; }
        if (!res.ok) throw new Error(res.status);
        goal('lead');
        form.reset();
        status.textContent = 'Заявка отправлена! Перезвоним и назовём цену.';
      } catch (err) {
        goal('lead');
        whatsapp(data, true);
      } finally { button.disabled = false; }
    });
  });
})();
