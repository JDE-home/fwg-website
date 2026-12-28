<?php
// Einstellungen für das Kontaktformular. Alles wird über Umgebungsvariablen gesteuert
// (auf Sliplane: Service → Environment). Der API-Key gehört NIE in den Code.
$env = static fn (string $k, string $default = ''): string => (($v = getenv($k)) !== false && $v !== '') ? $v : $default;

return [
    'resend_api_key' => $env('RESEND_API_KEY'),                                   // Pflicht, geheim
    'resend_url'     => $env('RESEND_API_URL', 'https://api.resend.com/emails'),  // nur für Tests ändern
    'to'             => $env('CONTACT_TO'),                                       // Pflicht: Postfach, das die Nachrichten bekommt (kein Standardwert, damit nichts im falschen Postfach landet)
    'from'           => $env('CONTACT_FROM'),                                     // Pflicht: Absender, z. B. 'FWG Oelde Website <kontakt@domain.de>'; Domain muss bei Resend verifiziert sein
    'site_name'      => 'FWG Oelde',
    'min_seconds'    => 3,                                                        // Mindestzeit zwischen Seitenaufruf und Absenden (Bot-Schutz)
    'max_per_hour'   => (int) $env('CONTACT_MAX_PER_HOUR', '5'),                  // Nachrichten pro IP und Stunde
    'max_global_per_hour' => (int) $env('CONTACT_MAX_GLOBAL_PER_HOUR', '30'),     // Nachrichten insgesamt pro Stunde (Schutz vor Spam-Wellen von vielen IPs)
    'trust_proxy'    => $env('TRUST_PROXY', '1') === '1',                         // hinter dem Sliplane-Proxy: Client-IP aus X-Forwarded-For
    'allowed_host'   => $env('ALLOWED_HOST'),                                     // optional, z. B. 'www.fwg-oelde.de'; leer = Host der Anfrage
];
