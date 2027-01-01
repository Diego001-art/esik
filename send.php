<?php
// Приём заявки с сайта: отправка в Telegram и/или на почту, копия в leads.csv вне папки сайта.
// Настройки лежат в ../form-config.json (создаёт выкладка из секретов GitHub), в папку сайта не попадают.
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

function reply(int $code, array $data): void {
    http_response_code($code);
    echo json_encode($data, JSON_UNESCAPED_UNICODE);
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') reply(405, ['ok' => false]);

$base = dirname(__DIR__);
$cfgFile = $base . '/form-config.json';
$cfg = is_file($cfgFile) ? (json_decode((string)file_get_contents($cfgFile), true) ?: []) : [];

$in = json_decode((string)file_get_contents('php://input'), true);
if (!is_array($in)) $in = $_POST;
$field = static function (string $key, int $max) use ($in): string {
    $v = preg_replace('/[\x00-\x1F\x7F]+/u', ' ', (string)($in[$key] ?? '')) ?? '';
    return mb_substr(trim($v), 0, $max);
};
$car = $field('car', 120);
$glass = $field('glass', 40);
$phone = $field('phone', 30);
$page = $field('page', 200);
$promo = !empty($in['promo']);

if ($field('website', 100) !== '') reply(200, ['ok' => true]); // ловушка для ботов
if ($car === '' || strlen(preg_replace('/\D/', '', $phone) ?? '') < 10) reply(422, ['ok' => false, 'error' => 'invalid']);

// Не больше 5 заявок в час с одного адреса
$dir = $base . '/leads-data';
if (!is_dir($dir)) @mkdir($dir, 0700, true);
$ipKey = substr(hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . '|lobash'), 0, 20);
$rlFile = "$dir/rl-$ipKey";
$now = time();
$hits = is_file($rlFile) ? array_filter(array_map('intval', file($rlFile) ?: []), static fn($t) => $t > $now - 3600) : [];
if (count($hits) >= 5) reply(429, ['ok' => false, 'error' => 'rate']);
$hits[] = $now;
@file_put_contents($rlFile, implode("\n", $hits));

$text = 'Заявка с сайта' . ($promo ? ' (скидка 10%)' : '') . "\nАвтомобиль: $car\nСтекло: $glass\nТелефон: $phone" . ($page !== '' ? "\nСтраница: $page" : '');

if ($fh = @fopen("$dir/leads.csv", 'ab')) {
    fputcsv($fh, [date('Y-m-d H:i:s'), $car, $glass, $phone, $promo ? 'скидка' : '', $page]);
    fclose($fh);
}

$delivered = false;
if (!empty($cfg['tg_token']) && !empty($cfg['tg_chat']) && function_exists('curl_init')) {
    $ch = curl_init('https://api.telegram.org/bot' . $cfg['tg_token'] . '/sendMessage');
    curl_setopt_array($ch, [
        CURLOPT_POST => true,
        CURLOPT_POSTFIELDS => http_build_query(['chat_id' => $cfg['tg_chat'], 'text' => $text]),
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_TIMEOUT => 10,
    ]);
    curl_exec($ch);
    $delivered = curl_getinfo($ch, CURLINFO_HTTP_CODE) === 200;
    curl_close($ch);
}
if (!empty($cfg['mail_to'])) {
    $host = preg_replace(['/^www\./', '/:\d+$/'], '', $_SERVER['HTTP_HOST'] ?? 'glashub.ru');
    $subject = '=?UTF-8?B?' . base64_encode('Заявка с сайта: ' . $car) . '?=';
    $headers = "From: site@$host\r\nContent-Type: text/plain; charset=UTF-8\r\nContent-Transfer-Encoding: 8bit";
    $delivered = @mail((string)$cfg['mail_to'], $subject, $text, $headers) || $delivered;
}

// Никуда не ушло: браузер откроет WhatsApp, чтобы заявка не потерялась
if (!$delivered) reply(503, ['ok' => false, 'error' => 'not_delivered']);
reply(200, ['ok' => true]);
