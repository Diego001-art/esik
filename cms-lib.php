<?php
// Редактор сайта: хранение правок, сборка cms.css и подстановка текстов в index.html.
// Данные лежат уровнем выше папки сайта (../cms-data), выкладка из GitHub их не трогает.

function cms_dir() { return dirname(__DIR__) . '/cms-data'; }

function cms_fonts() {
    return array(
        'unbounded' => 'Unbounded, system-ui, sans-serif',
        'system'    => 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif',
        'arial'     => 'Arial, Helvetica, sans-serif',
        'verdana'   => 'Verdana, Geneva, sans-serif',
        'trebuchet' => '"Trebuchet MS", Tahoma, sans-serif',
        'georgia'   => 'Georgia, "Times New Roman", serif',
        'times'     => '"Times New Roman", Times, serif',
        'courier'   => '"Courier New", Courier, monospace',
    );
}

function cms_load() {
    $f = cms_dir() . '/edits.json';
    $d = is_file($f) ? json_decode((string)file_get_contents($f), true) : null;
    if (!is_array($d)) $d = array();
    foreach (array('texts', 'styles', 'global') as $k) {
        if (!isset($d[$k]) || !is_array($d[$k])) $d[$k] = array();
    }
    return $d;
}

// Проверка и очистка присланных правок: только известные поля и безопасные значения
function cms_clean($in) {
    $fonts = cms_fonts();
    $out = array('texts' => array(), 'styles' => array(), 'global' => array());
    $key = '/^(e[0-9a-f]{8}|slide-(title|text|word)|slide[0-9]-(title|text|word))$/';
    foreach ((isset($in['texts']) && is_array($in['texts'])) ? $in['texts'] : array() as $k => $v) {
        if (!preg_match($key, (string)$k) || !is_string($v)) continue;
        $v = trim(preg_replace('/[\x00-\x1F\x7F]+/u', ' ', $v));
        if ($v === '' || mb_strlen($v) > 600) continue;
        $out['texts'][$k] = $v;
    }
    foreach ((isset($in['styles']) && is_array($in['styles'])) ? $in['styles'] : array() as $k => $st) {
        if (!preg_match($key, (string)$k) || !is_array($st)) continue;
        $c = array();
        if (isset($st['font']) && isset($fonts[$st['font']])) $c['font'] = $st['font'];
        if (isset($st['size'])) { $n = (int)$st['size']; if ($n >= 10 && $n <= 160) $c['size'] = $n; }
        if (isset($st['color']) && preg_match('/^#[0-9a-fA-F]{6}$/', (string)$st['color'])) $c['color'] = strtolower($st['color']);
        if (isset($st['bold'])) $c['bold'] = (bool)$st['bold'];
        if (isset($st['italic'])) $c['italic'] = (bool)$st['italic'];
        if (isset($st['align']) && in_array($st['align'], array('left', 'center', 'right'), true)) $c['align'] = $st['align'];
        if ($c) $out['styles'][$k] = $c;
    }
    $g = (isset($in['global']) && is_array($in['global'])) ? $in['global'] : array();
    if (isset($g['headFont']) && isset($fonts[$g['headFont']])) $out['global']['headFont'] = $g['headFont'];
    if (isset($g['bodyFont']) && isset($fonts[$g['bodyFont']])) $out['global']['bodyFont'] = $g['bodyFont'];
    if (isset($g['accent']) && preg_match('/^#[0-9a-fA-F]{6}$/', (string)$g['accent'])) $out['global']['accent'] = strtolower($g['accent']);
    return $out;
}

function cms_ink($hex) { // чёрный или белый текст поверх цвета
    $r = hexdec(substr($hex, 1, 2)); $g = hexdec(substr($hex, 3, 2)); $b = hexdec(substr($hex, 5, 2));
    return (0.299 * $r + 0.587 * $g + 0.114 * $b) > 150 ? '#000' : '#fff';
}

function cms_css($d) {
    $fonts = cms_fonts();
    $css = "/* правки из редактора сайта */\n";
    $g = $d['global'];
    if (!empty($g['bodyFont'])) {
        $css .= 'body,body :where(p,li,a,label,input,select,button,small,summary,span,.lead){font-family:' . $fonts[$g['bodyFont']] . "!important}\n";
    }
    if (!empty($g['headFont'])) {
        $css .= 'body :where(h1,h2,h3,.section-title,.word,.trust b,.quick h2,.page-hero h1,.header .logo,.dseg){font-family:' . $fonts[$g['headFont']] . "!important}\n";
    }
    if (!empty($g['accent'])) {
        $a = $g['accent']; $ink = cms_ink($a);
        $css .= "html body{--accent:$a;--orange:$a;--yellow:$a;--rim:$a;--hot1:$a;--hot2:$a;--dot-on:$a;--cap-btn:$a}\n";
        $css .= "html body :is(.btn-primary,.lead-form .btn-primary,.showroom .caption .btn-primary,.header-cta,.fab-call,.bottombar .btn-primary){background:$a!important;color:$ink!important}\n";
        $css .= "html body :is(.trust b,.tiers em,.offers .price,.cookie a,.quick-trust li::before){color:$a!important}\n";
        $css .= "html body .section-title::after{background:$a!important}\n";
    }
    foreach ($d['styles'] as $k => $st) {
        $sel = 'html body [data-edit="' . $k . '"]';
        $r = '';
        if (!empty($st['font'])) $r .= 'font-family:' . $fonts[$st['font']] . '!important;';
        if (!empty($st['size'])) $r .= 'font-size:' . $st['size'] . 'px!important;line-height:1.2!important;';
        if (!empty($st['color'])) $r .= 'color:' . $st['color'] . '!important;-webkit-text-fill-color:' . $st['color'] . '!important;';
        if (isset($st['bold'])) $r .= 'font-weight:' . ($st['bold'] ? 700 : 400) . '!important;';
        if (isset($st['italic'])) $r .= 'font-style:' . ($st['italic'] ? 'italic' : 'normal') . '!important;';
        if (!empty($st['align'])) $r .= 'text-align:' . $st['align'] . '!important;';
        if ($r) $css .= "$sel{{$r}}\n";
        if (!empty($st['size']) && $st['size'] > 18) {
            $css .= "@media(max-width:600px){{$sel}{font-size:" . max(16, (int)round($st['size'] * 0.62)) . "px!important}}\n";
        }
    }
    return $css;
}

function cms_esc($s) { return htmlspecialchars($s, ENT_QUOTES, 'UTF-8'); }

// Подставить тексты в главную страницу. Берём исходник из cms-data/index.orig.html
function cms_patch_html($html, $d) {
    foreach ($d['texts'] as $k => $text) {
        $e = cms_esc($text);
        if (preg_match('/^slide([0-9])-(title|text|word)$/', $k, $m)) {
            $i = $m[1]; $attr = 'data-' . $m[2];
            $html = preg_replace_callback('/<g\b[^>]*\bdata-i="' . $i . '"[^>]*>/', function ($t) use ($attr, $e) {
                return preg_replace_callback('/\b' . $attr . '="[^"]*"/', function () use ($attr, $e) { return $attr . '="' . $e . '"'; }, $t[0]);
            }, $html);
            if ($i === '0') $k = 'slide-' . $m[2]; else continue;
        }
        $html = preg_replace_callback('/(<([a-z0-9]+)\b[^>]*\bdata-edit="' . preg_quote($k, '/') . '"[^>]*>)[^<]*(<\/\2>)/',
            function ($t) use ($e) { return $t[1] . $e . $t[3]; }, $html);
    }
    return $html;
}

// Применить правки к сайту: cms.css и index.html
function cms_apply($d) {
    $root = __DIR__;
    $dir = cms_dir();
    if (!is_dir($dir)) @mkdir($dir, 0700, true);
    $orig = "$dir/index.orig.html";
    if (!is_file($orig)) @copy("$root/index.html", $orig);
    $ok = file_put_contents("$root/cms.css", cms_css($d)) !== false;
    $src = is_file($orig) ? (string)file_get_contents($orig) : '';
    if ($src !== '') $ok = file_put_contents("$root/index.html.tmp", cms_patch_html($src, $d) . "\n<!-- cms -->\n") !== false
        && rename("$root/index.html.tmp", "$root/index.html") && $ok;
    return $ok;
}

function cms_save($d) {
    $dir = cms_dir();
    if (!is_dir($dir)) @mkdir($dir, 0700, true);
    $f = "$dir/edits.json";
    if (is_file($f)) { // история: 20 последних версий
        @copy($f, "$dir/edits-" . date('Ymd-His') . '.json');
        $old = glob("$dir/edits-*.json") ?: array();
        sort($old);
        foreach (array_slice($old, 0, max(0, count($old) - 20)) as $o) @unlink($o);
    }
    return file_put_contents($f, json_encode($d, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT)) !== false && cms_apply($d);
}
