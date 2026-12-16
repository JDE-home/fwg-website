# FWG Oelde – Website

Statische, responsive Website mit einem PHP-Kontaktformular, als Docker-Container für [Sliplane](https://sliplane.io).

- Seiten: Start, Über uns, Unser Team, Programm, Aktuelles, Termine, Mitmachen, Kontakt, Impressum, Datenschutz, dazu Artikelseiten und die versteckte Kandidatenübersicht
- Kein Passwortschutz mehr. Die Seite ist öffentlich erreichbar, aber standardmäßig per `noindex` für Suchmaschinen gesperrt (siehe „Livegang“).

**Hinweis:** Die Porträts auf der Team-Seite sind Ausschnitte aus den Kandidatenfotos der Kommunalwahl 2025; die Nutzungsrechte sind vor dem Livegang zu klären. Für drei Personen fehlt noch ein Foto, dort stehen Initialen. Impressum und Datenschutz sind Entwürfe und müssen vor der Veröffentlichung rechtlich geprüft werden (Platzhalter in eckigen Klammern).

## Inhalte pflegen

Die HTML-Seiten werden aus `build.py` erzeugt und sind im Repo eingecheckt:

```
python3 tools_avatars.py && python3 build.py
```

Personen stehen in `people.json`, Kandidaten 2025 in `candidates.json`. Nach Änderungen neu bauen und die geänderten `.html`-Dateien mit committen. Der Container liefert nur die fertigen Dateien aus, Python wird dort nicht gebraucht.

### Team-Seite pflegen

`ratsmitglieder.html` zeigt jede Person aus `people.json` genau einmal, in der Reihenfolge der Datei. Quelle für Ausschüsse und Rollen ist das Ratsinformationssystem der Stadt Oelde (Stand 15.12.2026). Pro Person:

- `gruppe`: `rat` (im Rat), `skb` (Sachkundiger Bürger) oder `vertretung` (Vertretung im Ausschuss)
- `role`: Rolle, wie sie auf der Karte steht
- `ausschuesse`: Liste von `[Filterschlüssel, Anzeigename, Art]`, Art ist `mitglied`, `vorsitz` oder `vertretung`. Gleiche Schlüssel erscheinen im selben Filter (z. B. `suenn` für Sünninghausen). Neue Filter ergänzt man in `TEAM_FILTER` in `build.py`.
- optional `phone`, `email` (erscheinen auf der Karte), `bio`, `tag` (nur für Start- und Über-uns-Seite)

Ein **Foto** ergänzt man als `assets/img/team/foto/<id>.jpg` (440 × 520 px, Hochformat, Gesicht im oberen Drittel). `build.py` nimmt es automatisch, sonst erscheinen die Initialen mit „Foto folgt“. `python3 tools_teamfotos.py` erzeugt die Ausschnitte aus den Kandidatenbildern (`pip install opencv-python-headless numpy`), auch für Ralf Niebusch, der kein Teammitglied ist und nur auf der Kandidatenseite erscheint. Die Zeichnung von Karl-Friedrich Knop (`look` in `people.json`) erzeugt `python3 tools_avatars.py`.

### Kandidatenübersicht 2025 (versteckte Seite)

`kandidaten-2025.html` erscheint nicht in Navigation oder Footer und ist per `noindex` ausgenommen. Erreichbar ist sie nur über die Karte „Wer hinter dem Programm steht“ im Abschnitt „Programm 2025“. Daten: Wahlbezirk, Name, Kernaussage, Themen, `gewaehlt` (true/false) und `photo` (Pfad zu einem Porträt aus `assets/img/team/foto/`). 15 von 19 Kandidaturen haben ein Foto; für WB 2, 6, 8 und 17 gibt es nur Textkacheln, dort zeigt die Karte die Wahlbezirk-Nummer und „Foto folgt“.

## Deployment auf Sliplane

Das `Dockerfile` baut auf `php:8.3-apache` auf. Es liefert die Seiten aus, führt `api/contact.php` aus und setzt Sicherheits-Header, Kompression und Caching (`docker/apache.conf`). Interne Dateien (`config.php`, Skripte, JSON-Rohdaten) werden weder ins Image kopiert (`.dockerignore`) noch ausgeliefert.

**Einrichten (die Bezeichnungen in der Oberfläche können leicht abweichen):**

1. Sliplane → Service aus dem **GitHub-Repository** `JDE-home/fwg-website` anlegen, Branch `main`, Dockerfile `Dockerfile`.
2. **Port: `80`** (der Container lauscht dort) und **Health-Check-Pfad `/`**.
3. **Umgebungsvariablen** setzen (siehe Tabelle).
4. Eigene Domain im Service eintragen und beim Domain-Anbieter per DNS auf Sliplane zeigen lassen.
5. Bei [Resend](https://resend.com) die Domain `fwg-oelde.de` verifizieren, damit `CONTACT_FROM` als Absender erlaubt ist.

| Variable | Pflicht | Bedeutung |
|---|---|---|
| `RESEND_API_KEY` | ja | API-Key von Resend. Ohne ihn antwortet das Formular mit „noch nicht eingerichtet“. Nur in Sliplane eintragen, nie ins Repo. |
| `CONTACT_TO` | nein | Empfänger der Nachrichten, Standard `info@fwg-oelde.de` |
| `CONTACT_FROM` | nein | Absender, Standard `FWG Oelde Website <kontakt@fwg-oelde.de>` (Domain muss bei Resend verifiziert sein) |
| `ALLOW_INDEXING` | nein | Standard `true`: Suchmaschinen und KI-Systeme dürfen die Seite finden. `false` sendet `X-Robots-Tag: noindex, nofollow` (nur für Testumgebungen). |
| `ALLOWED_HOST` | nein | Erlaubter Host für Formular-Anfragen, falls er vom Aufruf-Host abweicht |
| `TRUST_PROXY` | nein | Standard `1`: Client-IP für das Rate-Limit aus dem letzten `X-Forwarded-For`-Eintrag (der Proxy hängt ihn an) |
| `CONTACT_MAX_PER_HOUR` | nein | Nachrichten pro IP und Stunde, Standard `5` |

Änderungen an Variablen wirken nach einem Neustart bzw. neuen Deployment des Services.

### Livegang

1. Inhalte prüfen (Platzhalter in Impressum, Datenschutz und Kontakt, echte Fotos, Texte). Die Seite ist standardmäßig für Suchmaschinen freigegeben, die Platzhalter in Impressum und Datenschutz müssen vorher ersetzt sein.
2. Die Seite muss unter der Adresse erreichbar sein, die in `SITE_URL` steht (siehe unten), sonst zeigen Canonical-Links und Sitemap auf die falsche Adresse.
3. In der **Google Search Console** und den **Bing Webmaster Tools** die Domain bestätigen und `https://<Domain>/sitemap.xml` einreichen. Das beschleunigt die Aufnahme deutlich.

## Auffindbarkeit (Google und KI)

`build.py` erzeugt bei jedem Lauf alles, was Suchmaschinen und KI-Systeme brauchen:

- **Pro Seite:** eindeutiger Titel und Beschreibung (`SEO` in `build.py`), kanonische Adresse, Link-Vorschau (Open Graph und Twitter, Bild `assets/img/og-image.jpg`, erzeugt mit `python3 tools_ogbild.py`) und strukturierte Daten als JSON-LD (Organisation, Webseite, Breadcrumb, Artikel mit Datum, Personenliste auf der Team-Seite).
- **`robots.txt`:** erlaubt alle Crawler, nennt gängige KI-Crawler (GPTBot, ClaudeBot, PerplexityBot, Google-Extended u. a.) ausdrücklich und verweist auf die Sitemap. Gesperrt ist nur `/api/`.
- **`sitemap.xml`:** alle öffentlichen Seiten, Artikel mit `lastmod`.
- **`llms.txt`:** kurze Zusammenfassung der Seite mit Links für KI-Assistenten.
- Die Seiten sind statisches HTML und brauchen kein JavaScript zum Lesen. `kandidaten-2025.html` und `404.html` bleiben per `noindex` draußen und stehen nicht in der Sitemap.

**Kanonische Adresse:** Standard ist `https://fwg-oelde.de`. Für eine andere Adresse (z. B. mit `www`) vor dem Bauen setzen: `SITE_URL=https://www.fwg-oelde.de python3 build.py`, danach die erzeugten Dateien einchecken.

Neue Seiten oder Artikel: in `build.py` in `SEO` (Titel, Beschreibung) und bei Artikeln in `ARTICLES` (Datum, Bild) eintragen. `tests/seo.test.mjs` prüft Titel, Beschreibungen, Canonical-Links, Sitemap, robots.txt, strukturierte Daten und interne Links.

## Kontaktformular

Die Formulare auf `kontakt.html` und `mitmachen.html` senden per `fetch` an `api/contact.php`. Die Funktion prüft die Eingaben und verschickt die Nachricht über die Resend-API an `CONTACT_TO`, es werden keine Nachrichten gespeichert. Schutz: Honeypot-Feld, Mindestzeit, Rate-Limit pro IP (nur gehasht im Temp-Verzeichnis des Containers), Herkunftsprüfung, Datenschutz-Checkbox. Fehler stehen ohne Nachrichteninhalt im Container-Log.

## Lokal testen

Tests (braucht Node ≥ 20 und PHP mit curl, keine Abhängigkeiten): `node --test tests/*.test.mjs`. Sie starten PHP und eine Attrappe der Resend-API und prüfen das Formular (Validierung, Bot-Schutz, Rate-Limit, Proxy-Header, Fehlerfälle).

Image bauen und starten:

```
docker build -t fwg-website .
docker run --rm -p 8080:80 -e RESEND_API_KEY=re_xxx fwg-website
```

Danach unter <http://localhost:8080> öffnen. Nur zum Anschauen ohne Formular reicht auch `python3 -m http.server`.
