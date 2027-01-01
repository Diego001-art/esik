<?php
// Запускается выкладкой после копирования сайта: новая главная становится исходником, правки накладываются заново.
if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }
require __DIR__ . '/cms-lib.php';
$dir = cms_dir();
if (!is_dir($dir)) @mkdir($dir, 0700, true);
$html = (string)file_get_contents(__DIR__ . '/index.html');
if (strpos($html, '<!-- cms -->') === false) file_put_contents("$dir/index.orig.html", $html); // свежая главная после выкладки
echo cms_apply(cms_load()) ? "Правки редактора применены\n" : "Не удалось применить правки\n";
