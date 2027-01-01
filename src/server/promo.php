<?php
// Скидка 10% на 1 час с первого визита, привязанная к IP-адресу (хранится только хеш, не дольше 2 суток).
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

$dir = dirname(__DIR__) . '/leads-data';
if (!is_dir($dir)) @mkdir($dir, 0700, true);
$key = substr(hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . '|promo'), 0, 20);
$file = "$dir/promo-$key";
$nowMs = (int)round(microtime(true) * 1000);

$end = is_file($file) ? (int)file_get_contents($file) : 0;
if ($end <= 0) {
    $end = $nowMs + 3600 * 1000;
    @file_put_contents($file, (string)$end);
}
// Изредка чистим старые записи
if (random_int(1, 50) === 1) {
    foreach (glob("$dir/{promo,rl}-*", GLOB_BRACE) ?: [] as $f) {
        if (filemtime($f) < time() - 2 * 86400) @unlink($f);
    }
}
echo json_encode(['end' => $end]);
