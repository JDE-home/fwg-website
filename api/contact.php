<?php
/**
 * Kontaktformular der FWG Oelde.
 * Nimmt POST-Daten entgegen, prüft sie und verschickt sie über die Resend-API per E-Mail.
 * Es werden keine Nachrichten gespeichert.
 */
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');

$cfg = require __DIR__ . '/config.php';

function respond(int $code, string $msg, array $extra = []): never {
    http_response_code($code);
    echo json_encode(['ok' => $code < 300, 'message' => $msg] + $extra, JSON_UNESCAPED_UNICODE);
    exit;
}
function clean(string $v, int $max): string {
    $v = trim(preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $v) ?? '');
    return mb_substr($v, 0, $max);
}
function single_line(string $v): string { return trim(preg_replace('/\s+/u', ' ', $v) ?? ''); }

/** Client-IP: hinter dem Proxy der rechteste X-Forwarded-For-Eintrag (den hängt der Proxy selbst an, er ist nicht fälschbar). */
function client_ip(array $cfg): string {
    $ip = $_SERVER['REMOTE_ADDR'] ?? 'unknown';
    if ($cfg['trust_proxy'] && !empty($_SERVER['HTTP_X_FORWARDED_FOR'])) {
        $parts = array_map('trim', explode(',', (string) $_SERVER['HTTP_X_FORWARDED_FOR']));
        $last = end($parts);
        if ($last !== false && filter_var($last, FILTER_VALIDATE_IP)) $ip = $last;
    }
    return $ip;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') respond(405, 'Nur POST erlaubt.');

// Herkunft prüfen (Schutz gegen Fremdformulare). Nur der Host zählt, das Schema ist hinter dem TLS-Proxy nicht verlässlich.
$origin = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origin !== '') {
    $originHost = strtolower((string) parse_url($origin, PHP_URL_HOST));
    $ownHost = strtolower($cfg['allowed_host'] ?: preg_replace('/:\d+$/', '', (string) ($_SERVER['HTTP_HOST'] ?? '')));
    if ($originHost === '' || $originHost !== $ownHost) respond(403, 'Anfrage nicht erlaubt.');
}

// Honeypot und Zeitprüfung
if (clean((string)($_POST['website'] ?? ''), 200) !== '') respond(200, 'Danke für Ihre Nachricht!'); // Bots stillschweigend ignorieren
$ts = (int)($_POST['ts'] ?? 0);
if ($ts <= 0 || (time() - intdiv($ts, 1000)) < (int)$cfg['min_seconds']) respond(400, 'Bitte versuchen Sie es noch einmal.');

// Rate-Limit pro IP (nur gehashte IP im Temp-Verzeichnis des Containers)
$rl = sys_get_temp_dir() . '/fwg_rl_' . hash('sha256', client_ip($cfg) . 'fwg-oelde');
$hits = is_file($rl) ? array_values(array_filter(array_map('intval', file($rl, FILE_IGNORE_NEW_LINES) ?: []), fn($t) => $t > time() - 3600)) : [];
if (count($hits) >= (int)$cfg['max_per_hour']) respond(429, 'Zu viele Nachrichten. Bitte versuchen Sie es später erneut.');
// Gesamtgrenze über alle IPs
$rlAll = sys_get_temp_dir() . '/fwg_rl_global';
$hitsAll = is_file($rlAll) ? array_values(array_filter(array_map('intval', file($rlAll, FILE_IGNORE_NEW_LINES) ?: []), fn($t) => $t > time() - 3600)) : [];
if (count($hitsAll) >= (int)$cfg['max_global_per_hour']) respond(429, 'Zu viele Nachrichten. Bitte versuchen Sie es später erneut.');

// Felder
$name = single_line(clean((string)($_POST['name'] ?? trim(($_POST['vorname'] ?? '') . ' ' . ($_POST['nachname'] ?? ''))), 120));
$email = single_line(clean((string)($_POST['email'] ?? ''), 200));
$phone = single_line(clean((string)($_POST['phone'] ?? ''), 50));
$topic = single_line(clean((string)($_POST['topic'] ?? ''), 80));
$message = clean((string)($_POST['message'] ?? ''), 5000);
$privacy = ($_POST['privacy'] ?? '') === '1';
$form = single_line(clean((string)($_POST['form'] ?? 'kontakt'), 30));

$errors = [];
if ($name === '') $errors['name'] = 'Bitte geben Sie Ihren Namen an.';
if (!filter_var($email, FILTER_VALIDATE_EMAIL)) $errors['email'] = 'Bitte geben Sie eine gültige E-Mail-Adresse an.';
if ($form === 'kontakt' && mb_strlen($message) < 5) $errors['message'] = 'Bitte schreiben Sie uns eine Nachricht.';
if (!$privacy) $errors['privacy'] = 'Bitte stimmen Sie der Datenschutzerklärung zu.';
if ($errors) respond(422, 'Bitte prüfen Sie Ihre Eingaben.', ['errors' => $errors]);

// Ohne API-Key, Empfänger und Absender kann nichts verschickt werden
$missing = array_keys(array_filter(['RESEND_API_KEY' => $cfg['resend_api_key'], 'CONTACT_TO' => $cfg['to'], 'CONTACT_FROM' => $cfg['from']], fn($v) => $v === ''));
if ($missing) {
    error_log('contact: ' . implode(', ', $missing) . ' fehlt, Nachricht wurde nicht versendet');
    respond(503, 'Das Kontaktformular ist noch nicht eingerichtet. Bitte versuchen Sie es später erneut.');
}

// Mail über Resend. Kopfzeilen sind JSON-Felder, Header-Injection ist dadurch nicht möglich.
$subject = $cfg['site_name'] . ': ' . ($form === 'mitmachen' ? 'Anfrage Mitmachen' : 'Kontaktformular') . ' von ' . $name;
$body = "Neue Nachricht über die Website\n\n"
      . "Formular: $form\nName: $name\nE-Mail: $email\n"
      . ($phone !== '' ? "Telefon: $phone\n" : '')
      . ($topic !== '' ? "Anliegen: $topic\n" : '')
      . "\nNachricht:\n" . ($message !== '' ? $message : '(keine)') . "\n";
$payload = json_encode([
    'from' => $cfg['from'],
    'to' => [$cfg['to']],
    'reply_to' => $email,
    'subject' => $subject,
    'text' => $body,
], JSON_UNESCAPED_UNICODE);

$ch = curl_init($cfg['resend_url']);
curl_setopt_array($ch, [
    CURLOPT_POST => true,
    CURLOPT_POSTFIELDS => $payload,
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_CONNECTTIMEOUT => 5,
    CURLOPT_TIMEOUT => 10,
    CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . $cfg['resend_api_key'], 'Content-Type: application/json'],
]);
$result = curl_exec($ch);
$status = (int) curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
$curlError = curl_error($ch);
curl_close($ch);

if ($result === false || $status < 200 || $status >= 300) {
    // Kein Nachrichteninhalt im Log, nur der Grund
    error_log('contact: Versand über Resend fehlgeschlagen (HTTP ' . $status . ($curlError !== '' ? ', ' . $curlError : '') . ')');
    respond(502, 'Die Nachricht konnte nicht versendet werden. Bitte versuchen Sie es später erneut.');
}
$hits[] = time();
@file_put_contents($rl, implode("\n", $hits));
$hitsAll[] = time();
@file_put_contents($rlAll, implode("\n", $hitsAll), LOCK_EX);
respond(200, 'Vielen Dank! Ihre Nachricht ist bei uns angekommen. Wir melden uns bald bei Ihnen.');
