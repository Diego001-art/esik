// Редактор сайта: клик по тексту — правка прямо на странице, панель — шрифт, размер, цвет.
(() => {
  'use strict';
  const ROOT = new URL('..', document.currentScript.src);
  const api = (a, body) => fetch(new URL('cms.php?a=' + a, ROOT), body ? {
    method: 'POST', credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', 'X-CSRF': state.csrf }, body: JSON.stringify(body),
  } : { credentials: 'same-origin', cache: 'no-store' }).then(r => r.json());

  const FONTS = { unbounded: 'Unbounded', system: 'Системный', arial: 'Arial', verdana: 'Verdana', trebuchet: 'Trebuchet', georgia: 'Georgia', times: 'Times New Roman', courier: 'Courier' };
  const FONT_CSS = { unbounded: 'Unbounded, system-ui, sans-serif', system: 'system-ui, sans-serif', arial: 'Arial, sans-serif', verdana: 'Verdana, sans-serif',
    trebuchet: '"Trebuchet MS", sans-serif', georgia: 'Georgia, serif', times: '"Times New Roman", serif', courier: '"Courier New", monospace' };
  const state = { csrf: '', edits: { texts: {}, styles: {}, global: {} }, dirty: false, el: null };
  const fontOptions = (empty) => (empty ? `<option value="">— как было —</option>` : '') +
    Object.entries(FONTS).map(([k, n]) => `<option value="${k}" style="font-family:${FONT_CSS[k]}">${n}</option>`).join('');

  const bar = document.createElement('div');
  bar.className = 'cms-bar';
  bar.innerHTML = `<b>Редактор сайта</b>
    <label>Заголовки <select data-g="headFont">${fontOptions(true)}</select></label>
    <label>Текст <select data-g="bodyFont">${fontOptions(true)}</select></label>
    <label>Акцент <input type="color" data-g="accent"></label>
    <span class="cms-status" role="status">Кликните по любому тексту</span>
    <button type="button" class="cms-save" disabled>Сохранить</button>
    <button type="button" class="cms-exit">Выйти</button>`;

  const panel = document.createElement('div');
  panel.className = 'cms-panel';
  panel.hidden = true;
  panel.innerHTML = `<div class="cms-head"><b>Элемент</b><button type="button" class="cms-close" aria-label="Закрыть">×</button></div>
    <p class="cms-hint">Текст меняйте прямо на странице.</p>
    <label>Шрифт <select data-s="font">${fontOptions(true)}</select></label>
    <label>Размер <span><input type="range" min="10" max="120" data-s="size"> <output></output></span></label>
    <label>Цвет <input type="color" data-s="color"></label>
    <div class="cms-row"><button type="button" data-t="bold"><b>Ж</b></button><button type="button" data-t="italic"><i>К</i></button>
    <button type="button" data-a="left">⟸</button><button type="button" data-a="center">≡</button><button type="button" data-a="right">⟹</button></div>
    <button type="button" class="cms-reset">Вернуть как было</button>`;

  const status = t => { bar.querySelector('.cms-status').textContent = t; };
  const dirty = () => { state.dirty = true; bar.querySelector('.cms-save').disabled = false; status('Есть несохранённые правки'); };
  const slideIndex = () => (document.querySelector('.dseg.on') || {}).dataset?.i || '0';
  const textKey = el => el.dataset.edit.startsWith('slide-') ? `slide${slideIndex()}-${el.dataset.edit.slice(6)}` : el.dataset.edit;
  const same = key => document.querySelectorAll(`[data-edit="${key}"]`);
  const hex = c => { const m = c.match(/\d+/g); return m ? '#' + m.slice(0, 3).map(n => (+n).toString(16).padStart(2, '0')).join('') : '#000000'; };

  // Живой предпросмотр стилей: отдельный <style>, как будет в cms.css
  const live = document.createElement('style');
  document.head.append(live);
  const renderLive = () => {
    const g = state.edits.global;
    let css = '';
    if (g.bodyFont) css += `body,body :where(p,li,a,label,input,select,button,small,summary,span,.lead){font-family:${FONT_CSS[g.bodyFont]}!important}`;
    if (g.headFont) css += `body :where(h1,h2,h3,.section-title,.word,.trust b,.quick h2,.dseg){font-family:${FONT_CSS[g.headFont]}!important}`;
    if (g.accent) css += `html body{--accent:${g.accent};--orange:${g.accent};--rim:${g.accent};--hot1:${g.accent};--hot2:${g.accent}}html body :is(.btn-primary,.header-cta,.fab-call){background:${g.accent}!important}html body :is(.trust b,.tiers em,.offers .price){color:${g.accent}!important}html body .section-title::after{background:${g.accent}!important}`;
    for (const [k, s] of Object.entries(state.edits.styles)) {
      let r = '';
      if (s.font) r += `font-family:${FONT_CSS[s.font]}!important;`;
      if (s.size) r += `font-size:${s.size}px!important;line-height:1.2!important;`;
      if (s.color) r += `color:${s.color}!important;-webkit-text-fill-color:${s.color}!important;`;
      if ('bold' in s) r += `font-weight:${s.bold ? 700 : 400}!important;`;
      if ('italic' in s) r += `font-style:${s.italic ? 'italic' : 'normal'}!important;`;
      if (s.align) r += `text-align:${s.align}!important;`;
      if (r) css += `html body [data-edit="${k}"]{${r}}`;
    }
    live.textContent = css;
  };

  const fillPanel = el => {
    const s = state.edits.styles[el.dataset.edit] || {};
    const cs = getComputedStyle(el);
    panel.querySelector('[data-s=font]').value = s.font || '';
    const size = s.size || Math.round(parseFloat(cs.fontSize));
    panel.querySelector('[data-s=size]').value = size;
    panel.querySelector('output').textContent = size + ' px';
    panel.querySelector('[data-s=color]').value = s.color || hex(cs.color);
    panel.querySelector('[data-t=bold]').classList.toggle('on', 'bold' in s ? s.bold : +cs.fontWeight >= 600);
    panel.querySelector('[data-t=italic]').classList.toggle('on', 'italic' in s ? s.italic : cs.fontStyle === 'italic');
    panel.querySelectorAll('[data-a]').forEach(b => b.classList.toggle('on', s.align === b.dataset.a));
  };

  const select = el => {
    if (state.el === el) return;
    if (state.el) { state.el.classList.remove('cms-on'); state.el.removeAttribute('contenteditable'); }
    state.el = el;
    el.classList.add('cms-on');
    el.setAttribute('contenteditable', 'plaintext-only');
    if (el.contentEditable !== 'plaintext-only') el.setAttribute('contenteditable', 'true');
    panel.hidden = false;
    fillPanel(el);
    el.focus();
  };

  const setStyle = (prop, value) => {
    const k = state.el.dataset.edit;
    const s = state.edits.styles[k] = state.edits.styles[k] || {};
    s[prop] = value;
    renderLive(); fillPanel(state.el); dirty();
  };

  // Клики по текстам в режиме правки: не переходить по ссылкам и не открывать формы
  window.addEventListener('click', e => {
    if (e.target.closest('.cms-bar, .cms-panel')) return;
    const el = e.target.closest('[data-edit]');
    if (el) { e.preventDefault(); e.stopPropagation(); select(el); return; }
    if (e.target.closest('a[href], [data-quick]')) { e.preventDefault(); e.stopPropagation(); }
  }, true);

  document.addEventListener('input', e => {
    const el = e.target.closest && e.target.closest('[data-edit]');
    if (!el) return;
    const key = textKey(el), text = el.textContent;
    state.edits.texts[key] = text;
    same(el.dataset.edit).forEach(o => { if (o !== el) o.textContent = text; });
    if (el.dataset.edit.startsWith('slide-')) { // подписи слайдов: обновляем и данные сектора, чтобы не пропали при переключении
      const attr = el.dataset.edit.slice(6);
      document.querySelectorAll(`.dseg[data-i="${slideIndex()}"]`).forEach(g => { g.dataset[attr] = text; });
    }
    dirty();
  });
  document.addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.closest?.('[data-edit]')) { e.preventDefault(); e.target.blur(); } });

  panel.querySelector('[data-s=font]').addEventListener('change', e => setStyle('font', e.target.value || undefined));
  panel.querySelector('[data-s=size]').addEventListener('input', e => setStyle('size', +e.target.value));
  panel.querySelector('[data-s=color]').addEventListener('input', e => setStyle('color', e.target.value));
  panel.querySelectorAll('[data-t]').forEach(b => b.addEventListener('click', () => setStyle(b.dataset.t, !b.classList.contains('on'))));
  panel.querySelectorAll('[data-a]').forEach(b => b.addEventListener('click', () => setStyle('align', b.dataset.a)));
  panel.querySelector('.cms-close').addEventListener('click', () => { if (state.el) { state.el.classList.remove('cms-on'); state.el.removeAttribute('contenteditable'); } state.el = null; panel.hidden = true; });
  panel.querySelector('.cms-reset').addEventListener('click', () => {
    const k = state.el.dataset.edit;
    delete state.edits.styles[k];
    delete state.edits.texts[textKey(state.el)];
    renderLive(); fillPanel(state.el); dirty();
    status('Стиль сброшен. Исходный текст вернётся после сохранения и обновления страницы');
  });
  bar.querySelectorAll('[data-g]').forEach(i => i.addEventListener('input', () => {
    if (i.value) state.edits.global[i.dataset.g] = i.value; else delete state.edits.global[i.dataset.g];
    renderLive(); dirty();
  }));

  bar.querySelector('.cms-save').addEventListener('click', async () => {
    Object.values(state.edits.styles).forEach(s => Object.keys(s).forEach(k => s[k] === undefined && delete s[k]));
    status('Сохраняем…');
    try {
      const r = await api('save', state.edits);
      if (!r.ok) throw new Error(r.error || 'ошибка');
      state.edits = r.edits; state.dirty = false;
      bar.querySelector('.cms-save').disabled = true;
      status('Сохранено. Посетители уже видят изменения');
    } catch (err) { status('Не сохранилось: ' + err.message); }
  });
  bar.querySelector('.cms-exit').addEventListener('click', async () => {
    if (state.dirty && !confirm('Есть несохранённые правки. Выйти без сохранения?')) return;
    state.dirty = false;
    await api('logout').catch(() => {});
    location.href = location.pathname;
  });
  window.addEventListener('beforeunload', e => { if (state.dirty) { e.preventDefault(); e.returnValue = ''; } });

  api('me').then(r => {
    if (!r.ok) { location.href = new URL('admin.php', ROOT).href; return; }
    state.csrf = r.csrf;
    state.edits = { texts: r.edits.texts || {}, styles: r.edits.styles || {}, global: r.edits.global || {} };
    if (Array.isArray(state.edits.styles)) state.edits.styles = {};
    if (Array.isArray(state.edits.texts)) state.edits.texts = {};
    if (Array.isArray(state.edits.global)) state.edits.global = {};
    bar.querySelectorAll('[data-g]').forEach(i => { if (state.edits.global[i.dataset.g]) i.value = state.edits.global[i.dataset.g]; else if (i.type === 'color') i.value = '#ff9000'; });
    document.body.classList.add('cms-editing');
    document.body.append(bar, panel);
    document.querySelector('.cookie')?.setAttribute('hidden', '');
    renderLive();
  });
})();
