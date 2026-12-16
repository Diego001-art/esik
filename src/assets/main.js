(() => {
  'use strict';
  const FORM_ENDPOINT = '';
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

  $$('.lead-form').forEach(form => {
    const status = form.querySelector('.form-status');
    if (FORM_ENDPOINT) status.textContent = '';
    form.addEventListener('submit', async e => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(form));
      if (!FORM_ENDPOINT) {
        const text = ['Заявка с сайта (скидка 10%)', `Автомобиль: ${data.car}`, `Стекло: ${data.glass}`, `Телефон: ${data.phone}`].join('\n');
        const url = `${WA}?text=${encodeURIComponent(text)}`;
        const win = open(url, '_blank');
        if (win) win.opener = null; else location.href = url;
        return;
      }
      const button = form.querySelector('button');
      button.disabled = true;
      try {
        const res = await fetch(FORM_ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
        if (!res.ok) throw new Error(res.status);
        form.reset();
        status.textContent = 'Заявка отправлена. Менеджер свяжется с вами в ближайшее время.';
      } catch {
        status.textContent = 'Не удалось отправить. Позвоните нам: 8 (968) 581-81-41';
      } finally { button.disabled = false; }
    });
  });
})();
