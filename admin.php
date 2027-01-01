<?php header('X-Robots-Tag: noindex'); header('Cache-Control: no-store'); ?><!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Вход в редактор сайта</title>
<style>
body{margin:0;min-height:100vh;display:grid;place-items:center;background:#0c0c0c;color:#eee;font:16px/1.4 system-ui,sans-serif}
form{width:min(360px,calc(100% - 32px));padding:28px;border-radius:18px;background:#161616;border:1px solid #2a2a2a;display:grid;gap:14px}
h1{margin:0;font-size:22px}input{padding:12px 14px;border-radius:10px;border:1px solid #333;background:#0a0a0a;color:#fff;font:inherit}
button{padding:12px;border:0;border-radius:10px;background:#ff9000;color:#000;font:inherit;font-weight:700;cursor:pointer}
p{margin:0;color:#999;font-size:14px}.err{color:#ff6b6b;min-height:1.2em}
</style></head><body>
<form id="f"><h1>Редактор сайта</h1><p>Введите пароль, чтобы менять тексты и шрифты на главной.</p>
<input type="password" name="password" autocomplete="current-password" placeholder="Пароль" required autofocus>
<button type="submit">Войти</button><p class="err" id="e" role="alert"></p></form>
<script>
document.getElementById('f').addEventListener('submit', async function (ev) {
  ev.preventDefault();
  var e = document.getElementById('e'); e.textContent = '';
  try {
    var r = await fetch('cms.php?a=login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ password: this.password.value }) });
    var d = await r.json();
    if (d.ok) location.href = './?edit=1'; else e.textContent = d.error || 'Ошибка входа';
  } catch (x) { e.textContent = 'Нет связи с сервером'; }
});
</script></body></html>
