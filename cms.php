<?php
// API редактора сайта (адрес /cms). Пароль задаётся секретом CMS_PASSWORD в GitHub (хранится только хеш в ../cms-config.json).
require __DIR__ . '/cms-lib.php';
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Robots-Tag: noindex');

function out($code, $data) { http_response_code($code); echo json_encode($data, JSON_UNESCAPED_UNICODE); exit; }

$https = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') || (isset($_SERVER['HTTP_X_FORWARDED_PROTO']) && $_SERVER['HTTP_X_FORWARDED_PROTO'] === 'https');
session_name('cms');
session_set_cookie_params(0, '/', '', $https, true);
session_start();

$a = isset($_GET['a']) ? $_GET['a'] : '';
$post = ($_SERVER['REQUEST_METHOD'] ?? '') === 'POST';
$in = json_decode((string)file_get_contents('php://input'), true);
if (!is_array($in)) $in = array();
$logged = !empty($_SESSION['cms']);

if ($a === 'login' && $post) {
    $cfgFile = dirname(__DIR__) . '/cms-config.json';
    $cfg = is_file($cfgFile) ? json_decode((string)file_get_contents($cfgFile), true) : null;
    if (empty($cfg['hash'])) out(503, array('ok' => false, 'error' => 'Пароль редактора ещё не задан (секрет CMS_PASSWORD).'));
    $dir = cms_dir();
    if (!is_dir($dir)) @mkdir($dir, 0700, true);
    $lock = "$dir/login-" . substr(hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . '|cms'), 0, 16);
    $fails = is_file($lock) ? array_filter(array_map('intval', file($lock) ?: array()), function ($t) { return $t > time() - 900; }) : array();
    if (count($fails) >= 5) out(429, array('ok' => false, 'error' => 'Слишком много попыток. Подождите 15 минут.'));
    if (!password_verify((string)($in['password'] ?? ''), $cfg['hash'])) {
        $fails[] = time();
        @file_put_contents($lock, implode("\n", $fails));
        out(401, array('ok' => false, 'error' => 'Неверный пароль'));
    }
    @unlink($lock);
    session_regenerate_id(true);
    $_SESSION['cms'] = 1;
    $_SESSION['csrf'] = bin2hex(random_bytes(16));
    out(200, array('ok' => true));
}

if ($a === 'me') {
    if (!$logged) out(401, array('ok' => false));
    out(200, array('ok' => true, 'csrf' => $_SESSION['csrf'], 'edits' => cms_load(), 'fonts' => array_keys(cms_fonts())));
}

if ($a === 'logout') { $_SESSION = array(); session_destroy(); out(200, array('ok' => true)); }

if ($a === 'save' && $post) {
    if (!$logged) out(401, array('ok' => false, 'error' => 'Войдите заново'));
    if (!hash_equals((string)$_SESSION['csrf'], (string)($_SERVER['HTTP_X_CSRF'] ?? ''))) out(403, array('ok' => false, 'error' => 'Обновите страницу'));
    $d = cms_clean($in);
    if (!cms_save($d)) out(500, array('ok' => false, 'error' => 'Не удалось записать файлы'));
    out(200, array('ok' => true, 'edits' => $d));
}

out(404, array('ok' => false));
