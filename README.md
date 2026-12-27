# FWG Oelde – Website

Statische, responsive Website mit einem PHP-Kontaktformular, als Docker-Container für [Sliplane](https://sliplane.io).

- Seiten: Start, Über uns, Unser Team, Programm, Aktuelles, Termine, Mitmachen, Kontakt, Impressum, Datenschutz, dazu Artikelseiten und die versteckte Kandidatenübersicht
- Kein Passwortschutz mehr. Die Seite ist öffentlich erreichbar, aber standardmäßig per `noindex` für Suchmaschinen gesperrt (siehe „Livegang“).

**Hinweis:** Die Porträts auf der Team-Seite sind Ausschnitte aus den Kandidatenfotos der Kommunalwahl 2025; die Nutzungsrechte sind vor dem Livegang zu klären. Für drei Personen fehlt noch ein Foto, dort stehen Initialen. Impressum und Datenschutz sind Entwürfe und müssen vor der Veröffentlichung rechtlich geprüft werden (Platzhalter in eckigen Klammern).

## Inhalte pflegen

Die HTML-Seiten werden aus `build.py` erzeugt und sind im Repo eingecheckt:

```
python3 build.py
```

Personen stehen in `people.json`, Kandidaten 2025 in `candidates.json`. Nach Änderungen neu bauen und die geänderten `.html`-Dateien mit committen. Der Container liefert nur die fertigen Dateien aus, Python wird dort nicht gebraucht.

### Team-Seite pflegen

`ratsmitglieder.html` zeigt jede Person aus `people.json` genau einmal, in der Reihenfolge der Datei. Quelle für Ausschüsse und Rollen ist das Ratsinformationssystem der Stadt Oelde (Stand 15.12.2026). Pro Person:

- `gruppe`: `rat` (im Rat), `skb` (Sachkundiger Bürger) oder `vertretung` (Vertretung im Ausschuss)
- `role`: Rolle, wie sie auf der Karte steht
- `ausschuesse`: Liste von `[Filterschlüssel, Anzeigename, Art]`, Art ist `mitglied`, `vorsitz` oder `vertretung`. Gleiche Schlüssel erscheinen im selben Filter (z. B. `suenn` für Sünninghausen). Neue Filter ergänzt man in `TEAM_FILTER` in `build.py`.
- optional `phone`, `email` (erscheinen auf der Karte), `bio`, `tag` (nur für Start- und Über-uns-Seite)

Ein **Foto** ergänzt man als `assets/img/team/foto/<id>.jpg` (440 × 520 px, Hochformat, Gesicht im oberen Drittel). `build.py` nimmt es automatisch, sonst erscheinen die Initialen mit „Foto folgt“. `python3 tools_teamfotos.py` erzeugt die Ausschnitte aus den Kandidatenbildern (`pip install opencv-python-headless numpy`), auch für Ralf Niebusch, der kein Teammitglied ist und nur auf der Kandidatenseite erscheint. Das Halbporträt von Karl-Friedrich Knop (`knopkf.jpg`, bis zum Bauch ausgeschnitten) steht im Zitat-Feld auf „Über uns“.

### Kandidatenübersicht 2025 (versteckte Seite)

`kandidaten-2025.html` erscheint nicht in Navigation oder Footer und ist per `noindex` ausgenommen. Erreichbar ist sie nur über die Karte „Wer hinter dem Programm steht“ im Abschnitt „Programm 2025“. Daten: Wahlbezirk, Name, Kernaussage, Themen, `gewaehlt` (true/false) und `photo` (Pfad zu einem Porträt aus `assets/img/team/foto/`). 15 von 19 Kandidaturen haben ein Foto; für WB 2, 6, 8 und 17 gibt es nur Textkacheln, dort zeigt die Karte die Wahlbezirk-Nummer und „Foto folgt“.

## Deployment auf Sliplane

Das `Dockerfile` baut auf `php:8.3-apache` auf. Es liefert die Seiten aus, führt `api/contact.php` aus und setzt Sicherheits-Header, Kompression und Caching (`docker/apache.conf`). Interne Dateien (`config.php`, Skripte, JSON-Rohdaten) werden weder ins Image kopiert (`.dockerignore`) noch ausgeliefert.

**Einrichten (die Bezeichnungen in der Oberfläche können leicht abweichen):**

1. Sliplane → Service aus dem **GitHub-Repository** `JDE-home/fwg-website` anlegen, Branch `main`, Dockerfile `Dockerfile`.
2. **Port: `80`** (der Container lauscht dort) und **Health-Check-Pfad `/`**.
3. **Umgebungsvariablen** setzen (siehe Tabelle).
4. Eigene Domain im Service eintragen und beim Domain-Anbieter per DNS auf Sliplane zeigen lassen.
5. Das Kontaktformular einrichten (siehe Abschnitt „Kontaktformular einrichten“): Bei [Resend](https://resend.com) die eigene Domain verifizieren und `RESEND_API_KEY`, `CONTACT_TO` und `CONTACT_FROM` in Sliplane setzen.

| Variable | Pflicht | Bedeutung |
|---|---|---|
| `RESEND_API_KEY` | ja | API-Key von Resend. Nur in Sliplane eintragen, nie ins Repo. |
| `CONTACT_TO` | ja | Postfach, das die Nachrichten aus den Formularen bekommt. Bewusst ohne Standardwert. |
| `CONTACT_FROM` | ja | Absender, z. B. `FWG Oelde Website <kontakt@deine-domain.de>`. Die Domain muss bei Resend verifiziert sein. |
| `ALLOW_INDEXING` | nein | Standard `true`. Suchmaschinen und KI-Systeme dürfen aber nur die endgültige Domain `fwg-oelde.de` indexieren, jede andere Adresse bekommt `X-Robots-Tag: noindex, nofollow` (siehe „Domains und Umzug“). `false` sperrt die Indexierung auch dort. |
| `ALLOWED_HOST` | nein | Erlaubter Host für Formular-Anfragen, falls er vom Aufruf-Host abweicht |
| `TRUST_PROXY` | nein | Standard `1`: Client-IP für das Rate-Limit aus dem letzten `X-Forwarded-For`-Eintrag (der Proxy hängt ihn an) |
| `CONTACT_MAX_PER_HOUR` | nein | Nachrichten pro IP und Stunde, Standard `5` |
| `CONTACT_MAX_GLOBAL_PER_HOUR` | nein | Nachrichten insgesamt pro Stunde über alle IPs, Standard `30` |

Änderungen an Variablen wirken nach einem Neustart bzw. neuen Deployment des Services.

### Domains und Umzug auf fwg-oelde.de

Die Seite läuft zunächst unter einer Übergangsdomain (`fwg-oel.de`) und zieht Anfang des Jahres auf die endgültige Domain `fwg-oelde.de` um. Dafür ist alles vorbereitet:

- **Kanonische Adresse** (Canonical-Links, Sitemap, `robots.txt`, strukturierte Daten) ist schon `https://fwg-oelde.de` (`SITE_URL` in `build.py`).
- **Indexierung:** `docker/apache.conf` sendet `X-Robots-Tag: noindex, nofollow` auf jeder Adresse außer `fwg-oelde.de` und `www.fwg-oelde.de`. Die Übergangsdomain, die Sliplane-Adresse und Vorschauen bleiben dadurch automatisch außerhalb von Google und KI-Suchen, und nach dem Umzug greift die Freigabe ohne Handgriff. Ändert sich die endgültige Domain, müssen `SITE_URL` in `build.py` und der Host in `docker/apache.conf` zusammen angepasst werden (ein Test prüft, dass beide übereinstimmen).
- **Kontaktformular auf der Übergangsdomain:** `CONTACT_FROM` muss zu einer bei Resend verifizierten Domain gehören, also zunächst `fwg-oel.de`. Nach dem Umzug `fwg-oelde.de` bei Resend verifizieren und `CONTACT_FROM` anpassen.

**Checkliste für den Umzug:**

1. Impressum und Datenschutz vorher mit echten Angaben füllen (Platzhalter in eckigen Klammern).
2. In Sliplane beim Service die Domains `fwg-oelde.de` und `www.fwg-oelde.de` eintragen.
3. Beim DNS-Anbieter nur die Einträge für die Website (A/AAAA bzw. CNAME) auf Sliplane umstellen, vorher die TTL senken. **MX-, SPF-, DKIM- und sonstige TXT-Einträge nicht anfassen**, sonst funktionieren bestehende Mailadressen wie `info@fwg-oelde.de` nicht mehr.
4. Bei Resend `fwg-oelde.de` verifizieren und `CONTACT_FROM` in Sliplane anpassen.
5. Prüfen: `https://fwg-oelde.de/robots.txt`, `/sitemap.xml` und eine Seite aufrufen. Die Antwort darf keinen `X-Robots-Tag` enthalten (`curl -sI https://fwg-oelde.de/ | grep -i x-robots`).
6. In der **Google Search Console** und den **Bing Webmaster Tools** die Domain bestätigen und `https://fwg-oelde.de/sitemap.xml` einreichen.

## Auffindbarkeit (Google und KI)

`build.py` erzeugt bei jedem Lauf alles, was Suchmaschinen und KI-Systeme brauchen:

- **Pro Seite:** eindeutiger Titel und Beschreibung (`SEO` in `build.py`), kanonische Adresse, Link-Vorschau (Open Graph und Twitter, Bild `assets/img/og-image.jpg`, erzeugt mit `python3 tools_ogbild.py`) und strukturierte Daten als JSON-LD (Organisation, Webseite, Breadcrumb, Artikel mit Datum, Personenliste auf der Team-Seite).
- **`robots.txt`:** erlaubt alle Crawler, nennt gängige KI-Crawler (GPTBot, ClaudeBot, PerplexityBot, Google-Extended u. a.) ausdrücklich und verweist auf die Sitemap. Gesperrt ist nur `/api/`.
- **`sitemap.xml`:** alle öffentlichen Seiten, Artikel mit `lastmod`.
- **`llms.txt`:** kurze Zusammenfassung der Seite mit Links für KI-Assistenten.
- Die Seiten sind statisches HTML und brauchen kein JavaScript zum Lesen. `kandidaten-2025.html` und `404.html` bleiben per `noindex` draußen und stehen nicht in der Sitemap.

**Kanonische Adresse:** Standard ist `https://fwg-oelde.de`. Für eine andere Adresse (z. B. mit `www`) vor dem Bauen setzen: `SITE_URL=https://www.fwg-oelde.de python3 build.py`, danach die erzeugten Dateien einchecken und den Host in `docker/apache.conf` anpassen (siehe „Domains und Umzug“).

Neue Seiten oder Artikel: in `build.py` in `SEO` (Titel, Beschreibung) und bei Artikeln in `ARTICLES` (Datum, Bild) eintragen. `tests/seo.test.mjs` prüft Titel, Beschreibungen, Canonical-Links, Sitemap, robots.txt, strukturierte Daten und interne Links.

## Kontaktformular einrichten

Die Formulare auf `kontakt.html` und `mitmachen.html` senden per `fetch` an `api/contact.php`. Die Funktion prüft die Eingaben und verschickt die Nachricht über die Resend-API an `CONTACT_TO`; es werden keine Nachrichten gespeichert. Schutz: Honeypot-Feld, Mindestzeit, Rate-Limit pro IP (nur gehasht im Temp-Verzeichnis des Containers), Herkunftsprüfung, Datenschutz-Checkbox. Fehler stehen ohne Nachrichteninhalt im Container-Log. Fehlt `RESEND_API_KEY`, `CONTACT_TO` oder `CONTACT_FROM`, antwortet das Formular mit „noch nicht eingerichtet“ und das Log nennt die fehlende Variable.

**Einrichten (einmalig, ca. 20 Minuten):**

1. Kostenloses Konto bei [Resend](https://resend.com) anlegen (der Gratisplan reicht für ein Vereinsformular).
2. In Resend unter **Domains** die eigene Domain hinzufügen. Resend zeigt DNS-Einträge (DKIM sowie SPF/MX auf einer Unterdomain wie `send`). Diese beim DNS-Anbieter der Domain eintragen und in Resend auf **Verify** klicken. Bestehende MX-Einträge der Hauptdomain werden dadurch nicht berührt.
3. In Resend unter **API Keys** einen Key mit der Berechtigung „Sending access“ erstellen.
4. In Sliplane beim Service unter den Umgebungsvariablen setzen: `RESEND_API_KEY` (der Key), `CONTACT_TO` (das Postfach, das die Anfragen bekommen soll, z. B. eine Adresse, die jemand im Vorstand regelmäßig liest) und `CONTACT_FROM` (z. B. `FWG Oelde Website <kontakt@deine-domain.de>`). Service neu starten.
5. Testen: Auf `kontakt.html` eine Nachricht absenden. Sie kommt bei `CONTACT_TO` an, „Antworten“ geht an die Adresse der absendenden Person.

## E-Mail-Adresse für die Domain

Die Website selbst braucht kein Postfach auf der Domain (das Formular genügt), aber eine Adresse wie `info@deine-domain.de` ist für Impressum und Absender sinnvoll. Kostenlose Möglichkeiten:

- **Nur empfangen und weiterleiten:** [Cloudflare Email Routing](https://developers.cloudflare.com/email-routing/) (kostenlos, die DNS-Verwaltung der Domain muss bei Cloudflare liegen) oder [ImprovMX](https://improvmx.com) (Gratisplan: 1 Domain, 25 Adressen, funktioniert mit jedem DNS-Anbieter). `info@…` leitet dann an ein bestehendes Postfach weiter. Senden „als“ diese Adresse ist im Gratisplan nicht enthalten.
- **Echtes Postfach:** [Zoho Mail „Forever Free“](https://www.zoho.com/mail/) (laut Anbieter 1 Domain, bis zu 5 Postfächer à 5 GB, nur Weboberfläche und App, kein IMAP/POP; Verfügbarkeit und Bedingungen vor der Anmeldung prüfen).
- **Nicht zu erwarten:** Die Förderprogramme von Microsoft und Google für gemeinnützige Organisationen schließen politische Organisationen nach den vorliegenden Angaben aus.

Beim Anlegen der Adresse in den DNS-Einträgen nur die MX-/SPF-Einträge des Mailanbieters eintragen. Die Resend-Einträge für das Formular liegen auf Unterdomains und stören nicht.

## Lokal testen

Tests (braucht Node ≥ 20 und PHP mit curl, keine Abhängigkeiten): `node --test tests/*.test.mjs`. Sie starten PHP und eine Attrappe der Resend-API und prüfen das Formular (Validierung, Bot-Schutz, Rate-Limit, Proxy-Header, Fehlerfälle).

Image bauen und starten:

```
docker build -t fwg-website .
docker run --rm -p 8080:80 -e RESEND_API_KEY=re_xxx -e CONTACT_TO=vorstand@example.org -e CONTACT_FROM="FWG Oelde Website <kontakt@example.org>" fwg-website
```

Danach unter <http://localhost:8080> öffnen. Nur zum Anschauen ohne Formular reicht auch `python3 -m http.server`.
