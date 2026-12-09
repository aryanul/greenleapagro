<?php
// Enquiry handler for all site forms. Replies JSON to fetch(), redirects plain form posts.
$TO   = '';                              // TODO: client's receiving inbox, e.g. 'enquiries@greenleapagro.com'
$FROM = 'no-reply@greenleapagro.com';    // must be a mailbox on this domain for Hostinger to deliver

$wantsJson = str_contains($_SERVER['HTTP_ACCEPT'] ?? '', 'application/json');
function done(bool $ok, string $err = '', int $code = 200) {
    global $wantsJson;
    http_response_code($code);
    if ($wantsJson) { header('Content-Type: application/json'); echo json_encode(['ok' => $ok, 'error' => $err]); exit; }
    $back = strtok($_SERVER['HTTP_REFERER'] ?? '/contact.html', '?');
    header('Location: ' . $back . ($ok ? '?sent=1' : '?error=1') . '#enquiry');
    exit;
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') done(false, 'method', 405);
if (!empty($_POST['company'])) done(true);   // honeypot: pretend success to bots
if ($TO === '') done(false, 'inbox not configured', 503);

$clean = fn($v) => trim(str_replace(["\r", "\n"], ' ', strip_tags((string)$v)));
$fields = ['name', 'phone', 'email', 'organisation', 'location', 'crop', 'product', 'quantity', 'timeline', 'page'];
$d = [];
foreach ($fields as $f) $d[$f] = mb_substr($clean($_POST[$f] ?? ''), 0, 200);
$msg = mb_substr(trim(strip_tags((string)($_POST['message'] ?? ''))), 0, 5000);

if ($d['name'] === '' || $msg === '') done(false, 'missing fields', 422);
if (!preg_match('/^[0-9 +()\-]{7,20}$/', $d['phone'])) done(false, 'phone', 422);
if ($d['email'] !== '' && !filter_var($d['email'], FILTER_VALIDATE_EMAIL)) done(false, 'email', 422);

$body = "New enquiry from greenleapagro.com\n\n";
foreach ($d as $k => $v) if ($v !== '') $body .= str_pad(ucfirst($k) . ':', 14) . $v . "\n";
$body .= "\nMessage:\n$msg\n";

$headers = "From: GreenLeap Website <$FROM>\r\nContent-Type: text/plain; charset=UTF-8\r\n";
if ($d['email'] !== '') $headers .= "Reply-To: {$d['email']}\r\n";
$subject = '=?UTF-8?B?' . base64_encode('Enquiry: ' . ($d['product'] ?: 'General') . ' — ' . $d['name']) . '?=';

done(mail($TO, $subject, $body, $headers), 'mail failed', 200);
