"""Generiert die statische FWG-Oelde-Website: python3 build.py (Teamfotos: python3 tools_teamfotos.py)"""
import json, os, re, html
P = {p["id"]: p for p in json.load(open("people.json", encoding="utf-8"))}
TEAM = [p for p in P.values() if p.get("ausschuesse")]  # Team-Seite: Reihenfolge wie in people.json
NAV = [("index.html","Start"),("ueber-uns.html","Über uns"),("ratsmitglieder.html","Unser Team"),("programm.html","Programm"),("aktuelles.html","Aktuelles"),("termine.html","Termine")]
MOTTO = "Gemeinschaft fördern. Bürgernähe leben. Zukunft gestalten."
CAND = json.load(open("candidates.json", encoding="utf-8"))
cand_themes = sorted({t for c in CAND["kandidaten"] for t in c.get("themes", [])})
cand_count = len(CAND["kandidaten"]); cand_won = sum(1 for c in CAND["kandidaten"] if c.get("gewaehlt"))
# Seiten, die nicht in der Navigation auftauchen und nicht indexiert werden sollen
NOINDEX = {"kandidaten-2025.html", "404.html"}
NAV_ACTIVE = {"kandidaten-2025.html": "programm.html"}  # welcher Menüpunkt dabei markiert wird

# ---------- Suchmaschinen und KI: Adresse, Titel, Beschreibungen, strukturierte Daten
SITE_URL = os.environ.get("SITE_URL", "https://fwg-oelde.de").rstrip("/")   # kanonische Adresse; per Umgebungsvariable SITE_URL änderbar
OG_IMAGE = "assets/img/og-image.jpg"
# Kontaktdaten (zentral, werden auf Kontaktseite, in strukturierten Daten und in llms.txt verwendet)
ADRESSE = ("FWG Oelde e. V.", "Johannesstraße 23", "59302 Oelde")
INSTAGRAM_URL = "https://www.instagram.com/fwg_oelde/"
FACEBOOK_URL = "https://www.facebook.com/FWGOelde/"
ORG_ID = SITE_URL + "/#organization"
SEO_FULL = {"index.html": "FWG Oelde – Freie Wählergemeinschaft | Bürgernah in Oelde"}   # vollständiger Titel ohne Zusatz
SEO = {  # Seite: (Titel ohne Zusatz " – FWG Oelde", Beschreibung 70–160 Zeichen)
    "index.html": ("", "Die FWG Oelde: unabhängig, überparteilich, bürgernah seit 1994. Programm, Ratsmitglieder und Aktuelles für Oelde, Lette, Stromberg und Sünninghausen."),
    "ueber-uns.html": ("Über uns: Wählergemeinschaft seit 1994", "Die Freie Wählergemeinschaft Oelde e. V. ist unabhängig und überparteilich, ohne Fraktionszwang. Geschichte, Vorstand und Selbstverständnis der FWG."),
    "ratsmitglieder.html": ("Unser Team: Ratsmitglieder und Ausschüsse", "Alle Gesichter der FWG Oelde: Ratsmitglieder und sachkundige Bürger mit ihren Ausschüssen, filterbar nach Gruppe und Thema."),
    "programm.html": ("Wahlprogramm 2025 und Rückblick 2020", "Das Wahlprogramm der FWG Oelde: solide Finanzen, Bildung, Wirtschaft, Klima, Ortsteile und Bürgernähe, dazu Rückblick auf 2020 und die Haushaltsvoten."),
    "aktuelles.html": ("Aktuelles aus dem Rat und der FWG", "Neuigkeiten der FWG Oelde: Haushaltsrede 2027, Haushaltsberatung, Marienhospital, Mitgliederversammlung und Rückblick auf den Wahlkampf 2025."),
    "termine.html": ("Termine und Veranstaltungen", "Sprechstunden, Infostände, Haushaltsberatungen und Mitgliederversammlungen der FWG Oelde: So treffen Sie uns."),
    "mitmachen.html": ("Mitglied werden und spenden", "Mitglied der FWG Oelde werden, mitreden oder spenden: So unterstützen Sie die unabhängige Wählergemeinschaft in Oelde."),
    "kontakt.html": ("Kontakt", "Schreiben Sie der FWG Oelde über das Kontaktformular oder erreichen Sie uns bei Instagram und Facebook. Wir freuen uns auf Ihre Anregungen."),
    "impressum.html": ("Impressum", "Impressum der FWG Oelde e. V., Freie Wählergemeinschaft Oelde: Anbieterkennzeichnung, Vertretungsberechtigte und Kontakt."),
    "datenschutz.html": ("Datenschutz", "Datenschutzerklärung der FWG Oelde e. V.: Verarbeitung von Kontaktanfragen, Hosting, Schriftarten und Ihre Rechte."),
    "jahreshauptversammlung-2026.html": ("Bernhard Poppenberg neuer Vorsitzender", "Die FWG Oelde wählt Bernhard Poppenberg einstimmig zum Vorsitzenden. Friedhelm Hoberg gibt nach fast 17 Jahren ab. Bericht aus Lette."),
    "marienhospital-2026.html": ("Marienhospital Oelde: Stellungnahme zur Schließung", "Die FWG Oelde zur Schließung des Marienhospitals: Transparenz, ein Versorgungskonzept und gemeinsames Handeln aller Fraktionen."),
    "haushaltsrede-2027.html": ("Haushaltsrede 2027: Zustimmung, aber kein Freibrief", "Die Haushaltsrede der FWG-Fraktion Oelde zum Haushalt 2027: Personalkosten, Masterplan Finanzen, Axtbacharena, OGS-Beförderung und Zustimmung mit klaren Erwartungen."),
    "haushaltsberatung-2026.html": ("Haushaltsberatung zum Haushalt 2027", "Die FWG Oelde berät den Haushaltsentwurf 2027: rund sechs Millionen Euro Finanzierungslücke, Gewerbesteuer und Kreisumlage im Blick."),
    "wahlkampf-wir-sind-bereit.html": ("Kommunalwahl 2025: Wir sind bereit", "Das Team der FWG Oelde steht in den Startlöchern für den Wahlkampf zur Kommunalwahl 2025 und freut sich auf den Austausch mit Ihnen."),
    "wahlkampf-smi.html": ("Besuch bei SMI: starker Mittelstand", "Die FWG Oelde besucht die Firma SMI im Gewerbegebiet A2: Einblicke in Fachkräfte, Digitalisierung und Nachhaltigkeit am Standort Oelde."),
    "wahlkampf-wochenmarkt.html": ("Im Dialog auf dem Wochenmarkt", "Gespräche der FWG Oelde auf dem Wochenmarkt über Verschuldung, Hochbeete, Leerstand, Geiststraße und bezahlbaren Wohnraum."),
    "wahlkampf-wahlaufruf.html": ("Wahlaufruf: Gehen Sie wählen", "Die FWG Oelde ruft alle Bürgerinnen und Bürger auf, an der Kommunalwahl am 14. September 2025 teilzunehmen. Es ist Ihre Stadt."),
}
ARTICLES = {  # Artikelseite: (Veröffentlichungsdatum oder None, Bild oder None)
    "haushaltsrede-2027.html": ("2026-12-21", None),
    "jahreshauptversammlung-2026.html": ("2026-07-23", "assets/img/news/gruppe.jpg"),
    "marienhospital-2026.html": (None, None),
    "haushaltsberatung-2026.html": ("2026-11-15", "assets/img/news/haushaltsberatungen-2026.jpg"),
    "wahlkampf-wir-sind-bereit.html": ("2025-07-16", None),
    "wahlkampf-smi.html": ("2025-08-02", None),
    "wahlkampf-wochenmarkt.html": ("2025-08-24", None),
    "wahlkampf-wahlaufruf.html": ("2025-08-27", None),
}
AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-User", "Claude-SearchBot", "anthropic-ai", "PerplexityBot",
           "Perplexity-User", "Google-Extended", "Applebot-Extended", "CCBot", "Bingbot", "Googlebot"]

def page_url(fn): return SITE_URL + "/" if fn == "index.html" else f"{SITE_URL}/{fn}"
def abs_url(path): return f"{SITE_URL}/{path}"
def attr(t): return html.escape(html.unescape(t), quote=True)

def org_node():
    return {"@type": "Organization", "@id": ORG_ID, "name": "FWG Oelde", "legalName": "Freie Wählergemeinschaft Oelde e. V.",
            "url": SITE_URL + "/", "logo": abs_url("assets/img/logo.jpg"), "foundingDate": "1994-02-09",
            "slogan": "Bürgernah in Oelde",
            "description": "Unabhängige, überparteiliche Wählergemeinschaft im Rat der Stadt Oelde (Kreis Warendorf, NRW), seit 1994 ohne Fraktionszwang aktiv.",
            "areaServed": {"@type": "City", "name": "Oelde"},
            "address": {"@type": "PostalAddress", "streetAddress": ADRESSE[1], "addressLocality": "Oelde", "postalCode": "59302", "addressCountry": "DE"},
            "sameAs": [FACEBOOK_URL, INSTAGRAM_URL]}

def jsonld(fn, full_title, desc):
    url = page_url(fn)
    graph = [org_node(), {"@type": "WebSite", "@id": SITE_URL + "/#website", "url": SITE_URL + "/", "name": "FWG Oelde", "inLanguage": "de-DE", "publisher": {"@id": ORG_ID}}]
    base = {"@id": url + "#webpage", "url": url, "name": full_title, "description": html.unescape(desc), "inLanguage": "de-DE",
            "isPartOf": {"@id": SITE_URL + "/#website"}, "publisher": {"@id": ORG_ID}, "primaryImageOfPage": {"@type": "ImageObject", "url": abs_url(OG_IMAGE)}}
    if fn in ARTICLES:
        datum, bild = ARTICLES[fn]
        if datum:
            base = {"@type": "NewsArticle", "@id": url + "#article", "mainEntityOfPage": {"@id": url + "#webpage"}, "headline": html.unescape(full_title.replace(" – FWG Oelde", "")),
                    "description": html.unescape(desc), "inLanguage": "de-DE", "datePublished": datum, "dateModified": datum,
                    "image": [abs_url(bild or OG_IMAGE)], "author": {"@id": ORG_ID}, "publisher": {"@id": ORG_ID}}
            graph.append({"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": full_title, "isPartOf": {"@id": SITE_URL + "/#website"}})
        else:
            base["@type"] = "WebPage"
    elif fn == "kontakt.html": base["@type"] = "ContactPage"
    elif fn == "ratsmitglieder.html":
        base["@type"] = "CollectionPage"
        base["mainEntity"] = {"@type": "ItemList", "name": "Ratsmitglieder und sachkundige Bürger der FWG Oelde", "numberOfItems": len(TEAM), "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "item": {k: v for k, v in {"@type": "Person", "name": p["name"], "jobTitle": html.unescape(p["role"]),
             "image": abs_url(photo(p)) if photo(p) and photo(p).endswith(".jpg") else None, "memberOf": {"@id": ORG_ID}}.items() if v}} for i, p in enumerate(TEAM)]}
    else: base["@type"] = "WebPage"
    graph.append(base)
    if fn != "index.html":
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Start", "item": SITE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": html.unescape(full_title.replace(" – FWG Oelde", "")), "item": url}]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

def seo_head(fn, full_title, desc):
    """Kanonische Adresse, Link-Vorschau (Open Graph, Twitter) und strukturierte Daten. Seiten mit noindex bekommen nichts davon."""
    if fn in NOINDEX: return ""
    url, t, d = page_url(fn), attr(full_title), attr(desc)
    img = abs_url(ARTICLES.get(fn, (None, None))[1] or OG_IMAGE)
    kind = "article" if fn in ARTICLES else "website"
    return (f'\n<link rel="canonical" href="{url}">'
            f'\n<meta property="og:type" content="{kind}"><meta property="og:site_name" content="FWG Oelde"><meta property="og:locale" content="de_DE">'
            f'<meta property="og:title" content="{t}"><meta property="og:description" content="{d}"><meta property="og:url" content="{url}">'
            f'<meta property="og:image" content="{img}"><meta property="og:image:alt" content="FWG Oelde – Bürgernah in Oelde">'
            f'\n<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{t}"><meta name="twitter:description" content="{d}"><meta name="twitter:image" content="{img}">'
            f'\n<script type="application/ld+json">{jsonld(fn, full_title, desc)}</script>')


def layout(fn, title, body, desc):
    title, desc = SEO.get(fn, (title, desc))
    full_title = SEO_FULL.get(fn) or f"{title} – FWG Oelde"
    active = NAV_ACTIVE.get(fn, fn)
    nav = "".join(f'<li><a href="{h}"{" aria-current=page" if h==active else ""}>{t}</a></li>' for h,t in NAV)
    nav += f'<li><a class="cta" href="mitmachen.html"{" aria-current=page" if fn=="mitmachen.html" else ""}>Mitmachen</a></li>'
    logo = '<span class="logo"><img src="assets/img/logo.jpg" alt=""></span>'
    return f'''<!doctype html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{full_title}</title><meta name="description" content="{desc}">
<meta name="theme-color" content="#29488b">{'<base href="/">' if fn=="404.html" else ""}{'<meta name="robots" content="noindex, nofollow">' if fn in NOINDEX else ""}{seo_head(fn, full_title, desc)}
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/inter-latin-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/css/fonts.css">
<link rel="stylesheet" href="assets/css/style.css"></head><body>
<a class="skip" href="#main">Zum Inhalt springen</a>
<header class="site-header"><div class="container nav">
<a class="brand" href="index.html" aria-label="FWG Oelde Startseite">{logo}<span>FWG Oelde<small>Bürgernah in Oelde</small></span></a>
<button class="burger" aria-label="Menü" aria-expanded="false"><span></span></button>
<ul class="menu">{nav}</ul></div></header>
<main id="main">{body}</main>
<footer><div class="container"><div class="cols">
<div><a class="brand" href="index.html" style="color:#fff">{logo}<span>FWG Oelde</span></a><p style="margin-top:1rem">Unabhängig, überparteilich, bürgernah – seit 1994 im Rat der Stadt Oelde.</p></div>
<div><h4>Entdecken</h4><a href="ueber-uns.html">Über uns</a><a href="ratsmitglieder.html">Unser Team</a><a href="programm.html">Programm</a></div>
<div><h4>Aktiv werden</h4><a href="aktuelles.html">Aktuelles</a><a href="termine.html">Termine</a><a href="mitmachen.html">Mitmachen &amp; Spenden</a><a href="kontakt.html">Kontakt</a></div>
<div><h4>Rechtliches</h4><a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a></div>
</div><div class="bottom"><span>© 2026 FWG Oelde e. V.</span><span>lokal engagiert</span></div></div></footer>
<script src="assets/js/main.js"></script></body></html>'''

def hero(eyebrow, h, p): return f'<div class="page-hero"><div class="container"><span class="eyebrow">{eyebrow}</span><h1>{h}</h1><p>{p}</p></div></div>'
def contact_line(p):
    c = []
    if p.get("phone"): c.append(f'<a href="tel:{p["phone"].replace(" ","").replace("/","")}">📞 {p["phone"]}</a>')
    if p.get("email"): c.append(f'<a href="mailto:{p["email"]}">✉️ {p["email"]}</a>')
    return f'<div class="contact-line">{"".join(c)}</div>' if c else ""
def photo(p):
    """Foto (assets/img/team/foto/<id>.jpg), sonst None (dann erscheinen Initialen)."""
    f = f"assets/img/team/foto/{p['id']}.jpg"
    if os.path.exists(f): return f
    return None
def initials(name):
    w = name.split()
    return (w[0][0] + w[-1][0]).upper()
def portrait(p):
    src = photo(p)
    if src: return f'<img src="{src}" alt="{p["name"]}">'
    return f'<div class="ph-init" role="img" aria-label="{p["name"]}, Foto folgt"><span class="ph-ini">{initials(p["name"])}</span><span class="ph-sub">Foto folgt</span></div>'
def person(p):
    tag = f'<span class="tag">{p["tag"]}</span>' if p.get("tag") else ""
    bio = f'<p>{p["bio"]}</p>' if p.get("bio") else ""
    return f'<article class="person reveal"><div class="ph">{portrait(p)}{tag}</div><div class="info"><h3>{p["name"]}</h3><div class="role">{p["role"]}</div>{bio}{contact_line(p)}</div></article>'

# Weiche Trennzeichen, damit lange Wörter in schmalen Karten umbrechen statt überzustehen
SHY = {"Fraktionsvorsitzender": "Fraktions&shy;vorsitzender", "Rechnungsprüfung": "Rechnungs&shy;prüfung", "Sünninghausen": "Sünning&shy;hausen",
       "Hauptausschuss": "Haupt&shy;ausschuss", "Wahlausschuss": "Wahl&shy;ausschuss", "Wahlprüfung": "Wahl&shy;prüfung",
       "Volkshochschule": "Volks&shy;hoch&shy;schule", "Jugendhilfe": "Jugend&shy;hilfe", "Kirchspiel": "Kirch&shy;spiel", "Sachkundiger": "Sach&shy;kundiger"}
def shy(text):
    for k, v in SHY.items(): text = text.replace(k, v)
    return text
def ausschuss_pill(a):
    _, label, art = a
    label = shy(label)
    if art == "vorsitz": return f'<span class="pill info">{label} (Vorsitz)</span>'
    if art == "vertretung": return f'<span class="pill vert">{label} (Vertretung)</span>'
    return f'<span class="pill info">{label}</span>'
def team_card(p):
    keys = " ".join(dict.fromkeys(a[0] for a in p["ausschuesse"]))
    pills = "".join(ausschuss_pill(a) for a in p["ausschuesse"])
    return (f'<article class="tcard reveal" data-gruppe="{p["gruppe"]}" data-keys="{keys}"><div class="tph">{portrait(p)}</div>'
            f'<div class="tbody"><h3>{p["name"]}</h3><div class="role">{shy(p["role"])}</div><div class="tpills">{pills}</div>{contact_line(p)}</div></article>')
TEAM_FILTER = [("Alle", "", ""), ("Im Rat", "rat", ""), ("Sachkundige Bürger", "skb", ""), ("Soziales", "", "sozial"), ("Schule", "", "schule"),
               ("Planung", "", "planung"), ("Umwelt", "", "umwelt"), ("Finanzen", "", "finanzen"), ("Ortsteile", "", "lette stromberg suenn kirch")]
def team_filter_buttons():
    return "".join(f'<button type="button" class="chip{" on" if i == 0 else ""}" aria-pressed="{"true" if i == 0 else "false"}" data-gruppe="{g}" data-keys="{k}">{label}</button>'
                   for i, (label, g, k) in enumerate(TEAM_FILTER))
def band(t, s, href, label): return f'<section style="padding-top:0"><div class="container"><div class="band reveal"><div><h2>{t}</h2><p style="margin:.5rem 0 0">{s}</p></div><a class="btn btn-dark" href="{href}">{label} →</a></div></div></section>'
def card(i,t,d,l=None): return f'<div class="card reveal"><div class="icon">{i}</div><h3>{t}</h3><p>{d}</p>{f"<a class=more href={l}>Mehr erfahren →</a>" if l else ""}</div>'
def ul(items): return '<ul class="checks">'+"".join(f"<li>{i}</li>" for i in items)+"</ul>"

topics=[("gemeinschaft","🤝","Gemeinschaft &amp; Bürgernähe","Ehrenamt, Kultur und Beteiligung stärken – transparent und nah an den Menschen.",
 ["Ehrenamt und Seniorenarbeit fördern","Kultur für Jung und Alt","Transparente Entscheidungen und Bürgerbeteiligung","Digitale Services und Live-Übertragung von Rats- und Ausschusssitzungen","Bürgersprechstunden der Bürgermeisterin bzw. des Bürgermeisters","Jugendparlament"]),
("finanzen","💶","Solide Finanzen","Schuldenabbau und sparsamer Mitteleinsatz – für kommende Generationen.",
 ["Schuldenabbau und sparsamer Mitteleinsatz","Investitionen nur mit Kosten-Nutzen-Bewertung","Keine Prestigeprojekte – „Trinkwasserspender statt künstlicher Wasserläufe“","Sach- und Personalkosten kritisch prüfen"]),
("bildung","🎒","Bildung","Wohnortnahe Kitas und starke Schulen in allen Ortsteilen.",
 ["Wohnortnahe Kitaplätze","Erhalt und Ausbau der Schulen","Mehr Schulsozialarbeit","Unterstützung der VHS"]),
("wirtschaft","🏭","Wirtschaftsstandort","Aktive Wirtschaftsförderung für Handel, Handwerk und Gewerbe.",
 ["Aktive Wirtschaftsförderung und Citymanagement","Leerstände reduzieren","Maßvolle Entwicklung von Wohn- und Gewerbeflächen, auch für Kleingewerbe und Handwerk","Niedriger Gewerbesteuersatz"]),
("klima","🌳","Klimaschutz","Nachvollziehbare Maßnahmen gegen Hochwasser und Hitze.",
 ["Hochwasser- und Hitzeschutz","Radwege ausbauen und instand halten","Mehr Fahrradstellplätze in der Innenstadt","Erhalt der Hochbeete in der Fußgängerzone"]),
("ortsteile","🏘️","Ortsteile","Lette, Stromberg und Sünninghausen sind mehr als Randlagen.",
 ["Kitas und Schulen erhalten","Bauplätze bereitstellen","Straßen, Rad- und Wirtschaftswege sowie Sportanlagen erhalten"]),
("stadt","🏙️","Lebenswerte Stadt","Bezahlbar, barrierefrei und mit guter Infrastruktur.",
 ["Bezahlbarer und barrierefreier Wohnraum","Sanierung der Geiststraße","Barrierefreiheit in der Innenstadt","Wiederaufbau der Gläsernen Küche im Park","Gutes Freizeit- und Sportstättenangebot"])]


def contact_form(kind, submit_cls="btn-primary"):
    """Echtes Formular -> api/contact.php (siehe assets/js/main.js)."""
    if kind == "mitmachen":
        top = '<div class="row2"><label>Vorname<input required name="vorname" autocomplete="given-name" maxlength="60"></label><label>Nachname<input required name="nachname" autocomplete="family-name" maxlength="60"></label></div>'
        mid = '<label>E-Mail<input type="email" required name="email" autocomplete="email" maxlength="200"></label><label>Ich möchte<select name="topic"><option>Mitglied werden</option><option>Mehr Informationen</option><option>Spenden</option><option>Sonstiges</option></select></label><label>Nachricht (optional)<textarea rows="4" name="message" maxlength="5000"></textarea></label>'
    else:
        top = '<div class="row2"><label>Name<input required name="name" autocomplete="name" maxlength="120"></label><label>Telefon (optional)<input type="tel" name="phone" autocomplete="tel" maxlength="50"></label></div>'
        mid = '<label>E-Mail<input type="email" required name="email" autocomplete="email" maxlength="200"></label><label>Nachricht<textarea rows="5" required minlength="5" name="message" maxlength="5000"></textarea></label>'
    return f'''<form data-contact action="api/contact.php" method="post" novalidate>
<input type="hidden" name="form" value="{kind}"><input type="hidden" name="ts" value="">
<div class="hp" aria-hidden="true"><label>Bitte leer lassen<input name="website" tabindex="-1" autocomplete="off"></label></div>
{top}{mid}
<label class="check"><input type="checkbox" name="privacy" value="1" required><span>Ich habe die <a href="datenschutz.html" target="_blank" rel="noopener">Datenschutzerklärung</a> gelesen und bin einverstanden, dass meine Angaben zur Bearbeitung meiner Anfrage verwendet und dazu über den E-Mail-Dienst Resend in die USA übermittelt werden.</span></label>
<button class="btn {submit_cls}" type="submit">Absenden</button>
<div class="form-status" role="status" aria-live="polite"></div></form>'''

VORSTAND = [dict(P[i], tag="Vorstand", role=r, bio=b) for i,r,b in [
 ("poppenberg","1. Vorsitzender","Seit 2026 einstimmig gewählt, Nachfolger von Friedhelm Hoberg. Ratsmitglied mit Schwerpunkt Umwelt, Energie und Mobilität."),
 ("hakenholt","Stellv. Vorsitzender","Beisitzer, jetzt stellvertretender Vorsitzender. Sachkundiger Bürger aus Lette."),
 ("fertich","Kassierer","Verwaltet die Vereinsfinanzen. Vertretung im Planungsausschuss."),
 ("soldat","Schriftführer","Führt das Protokoll des Vereins.")]]
THUMB_ALT = {"assets/img/news/gruppe.jpg": "Gruppenfoto der Teilnehmenden der Mitgliederversammlung vor dem Sportlerheim Lette", "assets/img/news/haushaltsberatungen-2026.jpg": "Gruppenbild vor einem Gebäude, eine Person hält den Entwurf des Produkthaushalts 2027"}
def thumb(e,c):
    if e.startswith("assets/"):
        return f'<div class="thumb thumbimg"><img src="{e}" alt="{THUMB_ALT.get(e,"")}" loading="lazy"></div>'
    return f'<div class="thumb {c}">{e}</div>'
def post_card(d,e,c,t,x,k,l):
    more = f'<a class="more" href="{l}">Bericht lesen →</a>' if l else ""
    return f'<article class="card news reveal">{thumb(e,c)}<span class="meta">{d} · <b>{k}</b></span><h3>{t}</h3><p>{x}</p>{more}</article>'
def news_card(d,e,c,t,x,l):
    href = l or "aktuelles.html"; label = "Bericht lesen" if l else "Alle Beiträge"
    return f'<article class="card news reveal">{thumb(e,c)}<span class="meta">{d}</span><h3>{t}</h3><p>{x}</p><a class="more" href="{href}">{label} →</a></article>'


# ---------- Programm 2020 (Rückblick)
prog2020 = [
 ("p20-finanzen","💶","Solide Finanzen",["Erfolgreichen Weg der Entschuldung nach der Corona-Krise fortsetzen","Beteiligungen wie die Stadtwerke Ostmünsterland erhalten","Gebühren und Steuern so niedrig wie möglich halten"]),
 ("p20-wirtschaft","🏭","Wirtschaftsförderung",["Gewerbegebiet A2 schrittweise entwickeln","Erweiterung des Gewerbegebiets AUREA kritisch prüfen","Niedrige Hebesätze als Anreiz für Unternehmen erhalten","Mietwohnungsbau, damit Beschäftigte der Oelder Betriebe vor Ort bleiben können"]),
 ("p20-schulen","🎒","Schulen und Kitas",["Bedarfsgerechter Ausbau der Offenen Ganztagsschulen (OGS) an den Grundschulen","Sanierungsstau an den Grundschulen abbauen","Mehr Digitalisierung im Primarbereich"]),
 ("p20-klima","🌳","Klimaschutz und Klimaanpassung",["Ausbau des Radverkehrs","Flächensparendes Bauen durch konsequente Nachverdichtung","Intelligente Regenwasserrückhaltung","Ausbau der Solarenergienutzung","Nachhaltigkeitsstandards in den Bebauungsplänen","Sanierungskonzepte für den Gebäudebestand"]),
 ("p20-energie","☀️","Regenerative Energie",["Ausbau regenerativer Energie für öffentliche Gebäude","Die Förderung privater Haushalte dabei nicht aus dem Blick verlieren"]),
 ("p20-ortsteile","🏘️","Lebenswerte Ortsteile",["Vorhandene Kindergärten und Schulen in Lette, Stromberg und Sünninghausen unbedingt erhalten","Sportvereine bei ihren Anlagen unterstützen","Bessere Anbindung durch den ÖPNV"]),
 ("p20-hausarzt","🩺","Hausärztliche Versorgung",["Maßnahmenpaket gegen eine drohende Unterversorgung, denn viele niedergelassene Oelder Allgemeinmediziner sind bereits älter","Standortvorteile Oeldes bei der Anwerbung medizinischen Personals offensiver kommunizieren"]),
 ("p20-weitere","🧭","Weitere Themen",["Leben und Wohnen im Alter","Städtepartnerschaft in Europa"]),
]
done2020 = [
 ("2017 → 2021","Erreicht","ok","Ökostrom für städtische Gebäude: von der FWG 2017 gefordert, ab 2021 zu 100 % umgesetzt."),
 ("2019","Haltung","info","Stellungnahme gegen die AUREA-Erweiterung: hoher Flächenverbrauch, wenig Gewerbesteuer, leerer Arbeitsmarkt."),
 ("Mai 2020","Antrag","act","Antrag „Seebrücke – sicherer Hafen“ im Rat der Stadt."),
 ("Wahlkampf 2020","Aktion","info","Notfalldosen statt Werbegeschenken, die Telefonaktion „FWG im Dialog“ und die Laufaktion „FWG informiert laufend“; dazu Betriebsbesuche, etwa im Autohaus Schlüter + Weinekötter und bei Verhoff’s Tierfachmarkt."),
 ("Haushalt 2020","Zustimmung","ok","Die FWG stimmt dem Haushalt 2020 zu, ohne dass die Hebesätze steigen. Investiert werden rund 35 Mio. €, vor allem in Schulen. Die AUREA-Erweiterung lehnt die FWG ab."),
 ("Haushalt 2020","Antrag","act","Anträge: Busse zu den Stadtfesten, Klimaprojekt-Budgets für Schulen, mehr Fahrradstellplätze, ein „Tag der offenen Tür in der Verwaltung“ und das Pflegeprojekt in Lette."),
 ("November 2020","Fraktion","info","Neue Fraktionsspitze mit Wolfgang Bovekamp als Vorsitzendem und Manuela Steuer als Stellvertreterin. Die Fraktion hat damals sechs Ratsmitglieder."),
 ("Haushalt 2021","Antrag","act","Anträge: Lastenradprämie für Privatpersonen (10.000 €), mobiles Grün auf dem Marktplatz (10.000 €) und Mittel für die Städtepartnerschaft (5.000 €)."),
 ("Haushalt 2023","Antrag","act","Mehr Geld für Photovoltaik (von 100.000 auf 300.000 €), Ziel Klimaneutralität 2035 und ein gemeinsamer Antrag mit SPD und Grünen zum städtischen Wohnungsbau."),
]
changes = [
 ("Finanzen","Entschuldung nach Corona fortsetzen, Beteiligungen wie die Stadtwerke erhalten","Schuldenabbau, Investitionen nur mit Kosten-Nutzen-Bewertung, keine Prestigeprojekte","Schärfer","mid"),
 ("Wirtschaft","Gewerbegebiet A2 entwickeln, AUREA-Erweiterung prüfen","Citymanagement, Leerstände abbauen, Raum für Handwerk und Kleingewerbe","Neu gewichtet","info"),
 ("Bildung","OGS-Ausbau, Sanierungsstau, Digitalisierung","Wohnortnahe Kitaplätze, mehr Schulsozialarbeit, Unterstützung der VHS","Neu gewichtet","info"),
 ("Klima","Klimaschutz, Solarenergie, Nachhaltigkeitsstandards in Bebauungsplänen","Konkreter Hochwasser- und Hitzeschutz, Radwege, Fahrradstellplätze","Konkreter","info"),
 ("Energie","Eigene Rubrik: regenerative Energie für öffentliche Gebäude","Keine eigene Rubrik mehr","Entfallen","no"),
 ("Ortsteile","Kitas und Schulen erhalten, Sportvereine unterstützen","Zusätzlich Bauplätze, Straßen, Rad- und Wirtschaftswege","Fortgeführt","ok"),
 ("Gesundheit und Alter","Hausärztliche Versorgung, Leben und Wohnen im Alter","Seniorenarbeit unter „Gemeinschaft“, kein eigener Gesundheitspunkt","Entfallen","no"),
 ("Beteiligung","–","Livestream der Sitzungen, Jugendparlament, Bürgersprechstunden, digitale Services","Neu","ok"),
 ("Wohnen und Stadt","Mietwohnungsbau für Beschäftigte","Bezahlbarer, barrierefreier Wohnraum, Geiststraße, Gläserne Küche","Erweitert","info"),
 ("Europa","Städtepartnerschaft in Europa","Nicht mehr im Programm","Entfallen","no"),
]
prog2020_html = f'''<section class="alt" id="programm2020"><div class="container">
<div class="section-head reveal"><span class="eyebrow">Rückblick</span><h2>Programm 2020: Was wir uns vorgenommen und was wir getan haben.</h2><p class="lead">Zur Kommunalwahl am 13. September 2020 trat die FWG mit acht Schwerpunkten an. Hier steht, was im Programm stand und was daraus in Rat und Wahlkampf wurde.</p></div>
<div class="split" style="align-items:start;gap:2.2rem">
<div><h3 class="reveal" style="margin-bottom:1rem">Das Programm 2020</h3>{"".join(f'<details id="{k}" class="reveal"><summary><span>{i} {t}</span></summary><div>{ul(items)}</div></details>' for k,i,t,items in prog2020)}</div>
<div><h3 class="reveal" style="margin-bottom:1rem">Was daraus wurde</h3><div class="timeline">{"".join(f'<div class="item reveal"><b>{y}</b> <span class="pill {c}">{k}</span><p>{t}</p></div>' for y,k,c,t in done2020)}</div></div></div>
<div class="section-head reveal" style="margin-top:3.5rem"><h3>Was sich 2025 geändert hat</h3><p class="lead" style="font-size:1.05rem">Unsere Einordnung nach einem Vergleich der beiden Programmtexte: Die Finanzen stehen schärfer im Mittelpunkt, Bürgernähe ist neu, einige Themen sind entfallen.</p></div>
<div class="table-wrap reveal"><table class="fin stack"><thead><tr><th>Thema</th><th>2020</th><th>2025</th><th>Änderung</th></tr></thead><tbody>{"".join(f'<tr><td data-label="Thema"><b>{a}</b></td><td data-label="2020">{b}</td><td data-label="2025">{c}</td><td data-label="Änderung"><span class="pill {p}">{k}</span></td></tr>' for a,b,c,k,p in changes)}</tbody></table></div>
</div></section>'''

wk_posts = [
 ("16. Juli 2025","🙋","t2","Wir sind bereit – und freuen uns auf den Austausch!","Unser Team steht in den Startlöchern. Die Kandidatinnen und Kandidaten für alle Wahlbezirke stehen fest.","Wahlkampf","wahlkampf-wir-sind-bereit.html"),
 ("2. August 2025","🏭","t1","Besuch bei SMI: starker Mittelstand in Oelde","Die FWG besucht die SMI Service GmbH &amp; Co. KG im Gewerbegebiet A2 und informiert sich über Fachkräfte, Digitalisierung und Nachhaltigkeit.","Wahlkampf","wahlkampf-smi.html"),
 ("24. August 2025","🛒","t3","FWG im Dialog auf dem Wochenmarkt","Gespräche über Verschuldung, Wasserspender statt Wasserläufe, Hochbeete, Leerstand, Geiststraße und bezahlbaren Wohnraum.","Wahlkampf","wahlkampf-wochenmarkt.html"),
 ("27. August 2025","🗳️","t2","Wahlaufruf: Gehen Sie wählen!","Der Aufruf der FWG zur Beteiligung an der Kommunalwahl am 14. September 2025.","Wahlaufruf","wahlkampf-wahlaufruf.html"),
]

pages = {}
# ---------- Start
home_cards = "".join(card(i,t,d,f"programm.html#{k}") for k,i,t,d,_ in [topics[1],topics[2],topics[3],topics[6],topics[5],topics[0]])
news = [("21. Dezember 2026","🎤","t1","Haushaltsrede 2027","Die FWG stimmt dem Haushalt 2027 zu – aber nicht ohne klare Erwartungen an Einsparungen und Ergebnisse.","haushaltsrede-2027.html"),
("15. November 2026","assets/img/news/haushaltsberatungen-2026.jpg","t3","Haushaltsberatung der FWG","Verantwortungsvoll mit den Finanzen umgehen und wichtige Angebote der Stadt erhalten.","haushaltsberatung-2026.html"),
("Juli 2026","assets/img/news/gruppe.jpg","t2","Neuer Vorsitzender gewählt","Bernhard Poppenberg wird einstimmig zum neuen Vorsitzenden gewählt – Friedhelm Hoberg gibt nach knapp 17 Jahren ab.","jahreshauptversammlung-2026.html")]
pages["index.html"] = ("Start","Die Freie Wählergemeinschaft Oelde: unabhängig, überparteilich und bürgernah – seit 1994 im Stadtrat.", f'''
<div class="hero"><span class="blob b1"></span><span class="blob b2"></span><div class="container hero-grid">
<div><span class="eyebrow">Freie Wählergemeinschaft · seit 1994</span>
<h1><em>Bürgernah</em> in Oelde.</h1>
<p>Unabhängig, überparteilich und ohne Fraktionszwang: Wir sind Bürgerinnen und Bürger, die Oelde, Lette, Stromberg und Sünninghausen mit Sachverstand und Herz mitgestalten.</p>
<div class="actions"><a class="btn btn-primary" href="programm.html">Unser Programm →</a><a class="btn btn-ghost" href="ratsmitglieder.html">Das Team kennenlernen</a></div><span class="motto">{MOTTO}</span></div>
<div class="hero-stack">{portrait(P["retzlaff"])}{portrait(P["steuer"])}{portrait(P["knop"])}{portrait(P["populoh"])}{portrait(P["poppenberg"])}<div class="badge"><b>30+</b>Jahre im Rat</div></div>
</div></div>
<div class="container"><div class="stats">
<div class="stat"><b>1994</b><span>gegründet</span></div><div class="stat"><b data-count="5">0</b><span>Sitze im Stadtrat</span></div><div class="stat"><b data-count="4">0</b><span>Stadtteile im Blick</span></div><div class="stat"><b>0</b><span>Fraktionszwang</span></div></div></div>
<section><div class="container"><div class="section-head reveal"><span class="eyebrow">Wofür wir stehen</span><h2>Politik, die bei den Menschen ankommt.</h2><p class="lead">Die Schwerpunkte aus unserem Wahlprogramm 2025.</p></div>
<div class="grid g3">{home_cards}</div></div></section>
<section><div class="container"><div class="split"><div class="reveal"><span class="eyebrow">Unser Team</span><h2>Gesichter, die Sie kennen.</h2><p class="lead">Fünf Ratsmitglieder und viele sachkundige Bürgerinnen und Bürger aus allen Ortsteilen – Nachbarn, Unternehmer, Eltern, Vereinsmenschen.</p><a class="btn btn-dark" href="ratsmitglieder.html">Alle ansehen →</a></div>
<div class="grid" style="grid-template-columns:repeat(2,1fr)">{person(P["retzlaff"])}{person(P["knop"])}</div></div></div></section>
<section class="alt"><div class="container"><div class="section-head reveal"><span class="eyebrow">Aktuelles</span><h2>Was uns gerade bewegt.</h2></div><div class="grid g3">
{"".join(news_card(*n) for n in news)}</div></div></section>
{band("Oelde gestalten – gemeinsam.","Mitglied werden, mitreden, unterstützen: Wir freuen uns auf Sie.","mitmachen.html","Jetzt mitmachen")}''')

# ---------- Über uns
tl=[("09.02.1994","Gründung der FWG Oelde. Ziel: eine absolute Mehrheit einer Partei im Stadtrat verhindern."),
("2005","Die heutige Vereinssatzung wird beschlossen."),
("2011–2013","Die Zahl der Mitglieder verdreifacht sich."),
("2009","Karl-Friedrich Knop, Gründungsmitglied der FWG, wird zum Bürgermeister der Stadt Oelde gewählt und 2014 im Amt bestätigt – bis 2020."),
("2017","Klausurtagung „FWG 2020“: Finanzen, Schule, Familie und Soziales, Bauvorhaben und Wohnungsbau im Fokus."),
("2019","25 Jahre FWG Oelde."),
("2024","30 Jahre FWG: Feier und Mitgliederehrung im Heimathaus Lette."),
("2025","Kommunalwahl: Die FWG behält ihre 5 Sitze im auf 50 Mitglieder gewachsenen Rat."),
("2026","Bernhard Poppenberg wird einstimmig zum Vorsitzenden gewählt – Nachfolger von Friedhelm Hoberg nach knapp 17 Jahren.")]
pages["ueber-uns.html"] = ("Über uns","Die FWG Oelde: unabhängige Wählergemeinschaft im Rat der Stadt seit 1994.", hero("Über uns","Lokal engagiert. Unabhängig. Überparteilich.","Die Freie Wählergemeinschaft Oelde e. V. ist nur in Oelde und im Kreis Warendorf aktiv – ohne „Mutterpartei“, ohne Fraktionszwang.")+f'''
<section><div class="container split"><div class="reveal prose"><span class="eyebrow">Unser Selbstverständnis</span><h2>Sachlich. Bürgernah. Unabhängig.</h2>
<p>Unsere Entscheidungen richten sich allein nach dem Wohl der Menschen in Oelde und den Ortsteilen Lette, Stromberg und Sünninghausen.</p>
{ul(["Kommunalpolitik ohne Bundes- oder Landespartei im Rücken","Kein Fraktionszwang","Sachkundige Bürger arbeiten in den städtischen Ausschüssen mit","Typische Politikfelder: Finanzen, Schule, Familie und Soziales, Senioren, Bauvorhaben, Wohnungsbau"])}</div>
<div class="panel reveal"><h3>Gründungsmitglied &amp; Altbürgermeister</h3><img src="{photo(P["knopkf"])}" alt="Karl-Friedrich Knop" style="width:170px;border-radius:22px;margin:0 0 1rem;border:4px solid rgba(255,255,255,.8)"><p><b>Karl-Friedrich Knop</b> gehört zu den Gründern der FWG Oelde und war von 2009 bis 2020 Bürgermeister der Stadt Oelde.</p><blockquote class="panel-quote">„Die FWG Oelde steht schon immer für den sparsamen Umgang mit Steuergeldern. Dies ist auch eine Frage der Generationengerechtigkeit. Größtmögliche Transparenz bei politischen Entscheidungen und Bürgernähe tragen dazu bei, dass der Bürger sich ernst genommen fühlt.“<cite>Karl-Friedrich Knop</cite></blockquote></div></div></section>
<section class="alt"><div class="container"><div class="section-head reveal"><span class="eyebrow">Meilensteine</span><h2>Unsere Geschichte.</h2></div><div class="timeline">{"".join(f'<div class="item reveal"><b>{y}</b><p>{t}</p></div>' for y,t in tl)}</div></div></section>
<section><div class="container"><div class="section-head reveal"><span class="eyebrow">Vorstand</span><h2>Wer den Verein führt.</h2><p class="lead">Der engere Vorstand der FWG Oelde e. V. – gewählt auf der Mitgliederversammlung 2026 in Lette.</p></div>
<div class="team">{"".join(person(v) for v in VORSTAND)}</div>
<div class="card reveal" style="margin-top:1.6rem"><h3>Weitere Vorstandsmitglieder (Beisitzer)</h3><ul class="mini-list"><li>Hubert Bleß</li><li>Harald Herklotz</li><li>Friedhelm Hoberg</li><li>Ludger Lücke</li><li>Thomas Populoh</li><li>Thorsten Retzlaff</li><li>Manuela Steuer</li></ul></div>
<div class="grid g2" style="margin-top:1.4rem">{card("📜","Satzung in Kürze","Eingetragener Verein (VR 70744). Zweck ist die Teilnahme an Kommunal- und Kreistagswahlen mit eigenen Wahlvorschlägen. Mitglied wird, wer mindestens 16 Jahre alt ist und das Grundgesetz anerkennt. Der Vorstand wird für zwei Jahre ehrenamtlich gewählt.")}{card("🏛️","Auch im Kreistag","Dorothea Nienkemper ist Fraktionsvorsitzende der FWG im Kreistag Warendorf. Für die Lokalpolitik in Oelde hat das keine Auswirkungen: Unsere Entscheidungen im Rat der Stadt treffen wir unabhängig.")}</div></div></section>
{band("Lernen Sie uns kennen.","Persönlich, am Infostand oder bei einem unserer Formate.","termine.html","Treffen &amp; Formate")}''')

# ---------- Team (filterbare Personenübersicht, Daten aus people.json)
pages["ratsmitglieder.html"] = ("Unser Team", "Die Personen der FWG Oelde im Rat und in den Ausschüssen.", hero("Unser Team", "Ihre Vertreter im Rat.", "Alle Gesichter der FWG auf einen Blick: wer im Rat sitzt und wer in den Ausschüssen mitarbeitet.") + f'''
<section><div class="container">
<div class="section-head reveal"><span class="eyebrow">Rat und Ausschüsse</span><h2>Lernen Sie uns kennen.</h2><p class="lead">Jede Person steht genau einmal hier, mit allen Ausschüssen, in denen sie mitarbeitet.</p></div>
<div class="team-filter" role="group" aria-label="Personen filtern">{team_filter_buttons()}</div>
<p class="team-count" role="status" aria-live="polite">{len(TEAM)} Personen</p>
<div class="team-grid">{"".join(team_card(p) for p in TEAM)}</div>
</div></section>''')

# ---------- Programm
fin=[("2015","Ablehnung","no","Streit um die Grundsteuererhöhung; Haushalt von CDU und SPD beschlossen."),
("2016","Zustimmung „ohne gutes Gefühl“","mid","Defizit 2015 von über 5 Mio. € trotz Haushaltssperre."),
("2019","Zustimmung","ok","Oelde „auf gutem Weg“, Warnung vor einer Schuldenverdopplung auf 67 Mio. €."),
("2020","Zustimmung","ok","Investitionen von rund 35 Mio. €, vor allem in Schulen; Ablehnung der AUREA-Erweiterung."),
("2023","Zustimmung","ok","Priorisierung und Transparenz; Wohnungsbau-Antrag mit SPD und Grünen; PV-Mittel von 100.000 auf 300.000 €."),
("2024","Ablehnung","no","Multifunktionshalle von 19,13 auf 22,8 Mio. € gestiegen, Wasserspiel im Kreisverkehr, zu optimistische Gewerbesteuerprognose."),
("2025","Zustimmung unter starken Vorbehalten","mid","Defizit von 12,36 Mio. €; Schulden steigen bis 2027 auf 73,73 Mio. €. „Planung muss dem Budget folgen.“")]
pages["programm.html"] = ("Programm","Das Wahlprogramm 2025 der FWG Oelde und der Rückblick auf das Programm 2020: Finanzen, Bildung, Wirtschaft, Klima, Ortsteile.", hero("Programm 2025",MOTTO,"Unser Wahlprogramm zur Kommunalwahl vom 14. September 2025 – klar, machbar und finanzierbar.")+f'''
<section id="programm2025"><div class="container" style="max-width:860px">{"".join(f'<details id="{k}" class="reveal"{" open" if n==0 else ""}><summary><span>{i} {t}</span></summary><div><p>{d}</p>{ul(items)}</div></details>' for n,(k,i,t,d,items) in enumerate(topics))}
<div class="card reveal" style="margin-top:2rem;display:flex;gap:1.2rem;align-items:center;justify-content:space-between;flex-wrap:wrap"><div><h3 style="margin:0 0 .3rem">Wer hinter dem Programm steht</h3><p style="margin:0">Unsere Kandidatinnen und Kandidaten aus allen {cand_count} Wahlbezirken und ihre Schwerpunkte.</p></div><a class="btn btn-dark" href="kandidaten-2025.html">Zur Kandidatenübersicht →</a></div></div></section>
{prog2020_html}
<section id="haushalt"><div class="container"><div class="section-head reveal"><span class="eyebrow">Haushalt im Fokus</span><h2>Wie die FWG zum Haushalt stimmt.</h2><p class="lead">Unsere Linie: generationengerechtes Kostenbewusstsein, Schuldenabbau, Transparenz. Zustimmen, wenn es trägt – ablehnen, wenn nicht.</p></div>
<div class="table-wrap reveal"><table class="fin"><thead><tr><th>Jahr</th><th>Votum</th><th>Begründung</th></tr></thead><tbody>{"".join(f'<tr><td><b>{y}</b></td><td><span class="pill {c}">{v}</span></td><td>{t}</td></tr>' for y,v,c,t in fin)}</tbody></table></div></div></section>
{band("Ihre Idee fehlt?","Sagen Sie uns, was Oelde braucht – wir nehmen es mit in den Rat.","kontakt.html","Kontakt aufnehmen")}''')

# ---------- Aktuelles
posts=[("21. Dezember 2026","🎤","t1","Haushaltsrede 2027: Zustimmung, aber kein Freibrief","Die FWG-Fraktion stimmt dem Haushalt 2027 zu und fordert konkrete Einsparungen: Personalkosten sind seit 2021 um rund 38 Prozent gestiegen, der Masterplan Finanzen muss endlich liefern.","Rede","haushaltsrede-2027.html"),
("15. November 2026","assets/img/news/haushaltsberatungen-2026.jpg","t3","Haushaltsberatung der FWG: Verantwortungsvoll mit den Finanzen umgehen","Die FWG berät den Haushaltsentwurf 2027: rund sechs Millionen Euro Finanzierungslücke, Gewerbesteuer von 413 auf 430 Punkte und eine höhere Kreisumlage. Wichtige Angebote der Stadt sollen erhalten bleiben.","Bericht","haushaltsberatung-2026.html"),
("2026","🏥","t3","Marienhospital Oelde: Schließung trifft die Stadt","Die Katholische Hospitalvereinigung Ostwestfalen schließt das Marienhospital zum Jahresende 2026. Die FWG fordert Transparenz über die wirtschaftlichen Gründe, ein Konzept für die wohnortnahe Versorgung und mehr als ein bloßes Bekenntnis zum Standort.","Stellungnahme","marienhospital-2026.html"),
("Juli 2026","assets/img/news/gruppe.jpg","t2","FWG wählt Bernhard Poppenberg zum neuen Vorsitzenden","Nach fast 17 Jahren gibt Friedhelm Hoberg den Vorsitz ab. Bei der Mitgliederversammlung im Sportlerheim Lette wurde Bernhard Poppenberg einstimmig zum Nachfolger gewählt. Dazu Berichte aus Kreistag und Rat und große Sorgen um die Stadtfinanzen.","Bericht","jahreshauptversammlung-2026.html"),
("Haushalt 2026","🎤","t1","Haushaltsrede von Thorsten Retzlaff","Die letzte Haushaltsrede unseres Fraktionsvorsitzenden Thorsten Retzlaff. Der Rat verabschiedete den Etat 2026 mit den Stimmen von CDU, FWG, FDP, Volt und Linken. Die Rede im Wortlaut wird hier veröffentlicht.","Rede","")]
pages["aktuelles.html"] = ("Aktuelles","Neuigkeiten, Besuche und Positionen der FWG Oelde.", hero("Aktuelles 2026","Neuigkeiten aus Oelde.","Berichte und Positionen der FWG aus dem laufenden Jahr.")+f'''
<section><div class="container"><div class="grid g3">{"".join(post_card(*p) for p in posts)}</div></div></section>
<section class="alt" id="wahlkampf2025"><div class="container"><div class="section-head reveal"><span class="eyebrow">Rückblick</span><h2>Wahlkampf 2025</h2><p class="lead">Aktionen und Beiträge zur Kommunalwahl am 14. September 2025.</p></div><div class="grid g3">{"".join(post_card(*p) for p in reversed(wk_posts))}</div></div></section>''')

# ---------- Artikel: Jahreshauptversammlung 2026
pages["jahreshauptversammlung-2026.html"] = ("Neuer Vorsitzender","FWG wählt Bernhard Poppenberg zum neuen Vorsitzenden: Bericht von der Mitgliederversammlung in Lette.", hero("Aktuelles · Juli 2026","FWG wählt Bernhard Poppenberg zum neuen Vorsitzenden","Mitgliederversammlung im Sportlerheim Lette: Friedhelm Hoberg gibt nach fast 17 Jahren den Vorsitz ab.")+f'''
<section><div class="container article">
<figure class="photo reveal"><img src="assets/img/news/gruppe.jpg" alt="Gruppenfoto der Teilnehmenden der Mitgliederversammlung vor dem Sportlerheim Lette" width="1400" height="1050"><figcaption>Erste Reihe, 4. v. r.: Bernhard Poppenberg, daneben Dorothea Nienkemper.</figcaption></figure>
<div class="prose">
<p class="lead">Bei der ordentlichen Mitgliederversammlung im Sportlerheim Lette hat die FWG Oelde die Weichen neu gestellt: Nach fast 17 Jahren an der Spitze gab Friedhelm Hoberg den Vorsitz ab. Sein Nachfolger ist Bernhard Poppenberg.</p>
<h2>Berichte aus Kreis und Rat</h2>
<p><b>Kreistag:</b> Fraktionsvorsitzende Dorothea Nienkemper berichtete vom Streit mit den Krankenkassen um die Finanzierung von Fehlfahrten der Krankenwagen und vom Ausbau des Bevölkerungsschutzes. Mit den Anträgen anderer Fraktionen setze man sich im Kreishaus sachlich und konstruktiv auseinander. Von der AfD sei bislang kein einziger Antrag zur Beratung vorgelegt worden.</p>
<p><b>Rückblick:</b> Friedhelm Hoberg blickte auf die Kommunalwahl 2025 zurück. Obwohl drei neue Parteien in den Rat eingezogen sind, sei man mit dem Ergebnis zufrieden: Die FWG-Fraktion bleibt mit fünf Mitgliedern vertreten. Er lobte die hervorragende Zusammenarbeit von Vorstand und Fraktion.</p>
<p><b>Ratsarbeit:</b> Fraktionsvorsitzender Thorsten Retzlaff betonte, dass die Flut an Anträgen die Arbeit für jedes Ratsmitglied extrem aufwendig mache, und dankte seinem Team und den Unterstützern im Hintergrund. Mit 50 Mitgliedern sei der Stadtrat im Verhältnis zur Einwohnerzahl zu groß.</p>
<h2>Sorge um die Stadtfinanzen</h2>
<p>Die Haushaltslage sei extrem angespannt, für das laufende Jahr plane die Stadt erneut mit einem deutlichen Defizit. Die Rücklagen, das „Sparkonto für schlechte Zeiten“, seien bald fast aufgebraucht. Vom „Masterplan Finanzen“ ist die FWG bisher wenig überzeugt. Aus der Versammlung kam der Wunsch nach einer <b>öffentlichen Veranstaltung zu den städtischen Finanzen</b> im Herbst, zu der alle interessierten Bürgerinnen und Bürger eingeladen werden sollen.</p>
<h2>Abschied und Neuwahl</h2>
<p>Friedhelm Hoberg bedankte sich bei seinen Mitstreitern für den langjährigen, vertrauensvollen Weg. Karl-Friedrich Knop würdigte im Namen der FWG sein außerordentliches Engagement. Beide waren sich einig: Gerade heute sei es wichtiger denn je, die Demokratie vor Ort durch bürgernahe und sachorientierte Politik zu stärken.</p>
<figure class="photo reveal"><img src="assets/img/news/dank-hoberg.jpg" alt="Drei Personen vor dem Tennisplatz, eine hält einen Blumenstrauß, eine ein Geschenk" width="1400" height="1050" loading="lazy"><figcaption>Karl-Friedrich Knop bedankt sich bei Friedhelm und Inge Hoberg.</figcaption></figure>
<p>Bei den anschließenden Neuwahlen wurde der kommunalpolitisch erfahrene Bernhard Poppenberg <b>einstimmig</b> zum neuen 1. Vorsitzenden gewählt. Er bedankte sich für das Vertrauen und freue sich sehr auf die neue Aufgabe.</p>
<div class="card reveal"><h3>Der neue Vorstand</h3><ul class="mini-list"><li>Bernhard Poppenberg<small>Vorsitzender</small></li><li>Achim Hakenholt<small>Stellv. Vorsitzender</small></li><li>Alexander Fertich<small>Kassierer</small></li><li>Wolf-Rüdiger Soldat<small>Schriftführer</small></li><li>Hubert Bleß<small>Beisitzer</small></li><li>Friedhelm Hoberg<small>Beisitzer</small></li><li>Ludger Lücke<small>Beisitzer</small></li><li>Thomas Populoh<small>Beisitzer</small></li><li>Thorsten Retzlaff<small>Beisitzer</small></li><li>Manuela Steuer<small>Beisitzerin</small></li><li>Harald Herklotz<small>Beisitzer</small></li></ul></div>
<p style="margin-top:1.5rem">Im Anschluss an den offiziellen Teil klang der Abend bei Grillwurst und kühlen Getränken aus. Organisiert wurde dieser Teil von Achim Hakenholt und Thomas Populoh, denen die Versammlung ein großes Lob aussprach.</p>
<p><a class="btn btn-dark" href="aktuelles.html">← Alle Beiträge</a></p>
</div></div></section>''')

# ---------- Artikel: Marienhospital
pages["marienhospital-2026.html"] = ("Marienhospital","Die FWG Oelde zur Schließung des Marienhospitals: Transparenz, ein Versorgungskonzept und gemeinsames Handeln aller Fraktionen.", hero("Aktuelles · Stellungnahme","Marienhospital Oelde: Die Schließung trifft die ganze Stadt","Die FWG fordert Transparenz über die Hintergründe und ein tragfähiges Konzept für die medizinische Versorgung vor Ort.")+f'''
<section><div class="container article"><div class="prose">
<p class="lead">Die Katholische Hospitalvereinigung Ostwestfalen (KHO) hat angekündigt, das Marienhospital in Oelde zum Jahresende 2026 zu schließen. Betroffen sind rund 400 Beschäftigte. Die ambulanten Angebote (MVZ und AOZ) sollen ab Januar 2027 weitergeführt werden, eine stationäre Versorgung wird es danach nicht mehr geben.</p>
<h2>Gemeinsam für die Versorgung vor Ort</h2>
<p>Alle Fraktionen im Rat und Bürgermeisterin Karin Rodeheger haben dazu eine gemeinsame Stellungnahme abgegeben, für die FWG unterzeichnet von Fraktionsvorsitzendem Thorsten Retzlaff. Darin bekennen sie sich geschlossen zu einer starken, wohnortnahen und verlässlichen medizinischen Versorgung. Von der KHO-Geschäftsführung erwarten sie, ihrer Verantwortung gegenüber den Beschäftigten gerecht zu werden. Von Land und Kreis erwarten sie Konzepte für die wohnortnahe Versorgung.</p>
<h2>Unsere Position</h2>
<p>Ein Bekenntnis zum Standort allein reicht der FWG nicht. Wir fordern:</p>
{ul(["Transparenz über die wesentlichen wirtschaftlichen Fakten und die Gründe für die Entwicklung","Offenlegung, welche Unterstützung die Träger bisher geleistet haben und welchen Beitrag sie künftig leisten wollen","Klarheit darüber, welche Gesundheitsversorgung Oelde langfristig braucht und wie sie gesichert werden kann"])}
<h2>Kein neues Thema für die FWG</h2>
<p>Schon in unserem Wahlprogramm 2020 haben wir ein Maßnahmenpaket gegen eine drohende Unterversorgung gefordert und dafür geworben, die Standortvorteile Oeldes bei der Anwerbung medizinischen Personals offensiver zu kommunizieren. <a href="programm.html#programm2020">Zum Programm 2020</a></p>
<div class="card reveal"><h3>Quellen</h3><ul class="checks"><li><a href="https://www.oelde.de/de/rathaus/veroeffentlichungen/gut-zu-wissen/gemeinsame-stellungnahme-der-fraktionen-und-von-buergermeisterin-karin-rodeheger/" target="_blank" rel="noopener">Gemeinsame Stellungnahme der Fraktionen und der Bürgermeisterin (Stadt Oelde)</a></li><li><a href="https://www.die-glocke.de/kreis-warendorf/oelde/artikel/marienhospital-oelde-bekenntnis-zum-standort-reicht-nicht-1786288223" target="_blank" rel="noopener">„Bekenntnis zum Standort reicht nicht“ (Die Glocke)</a></li><li><a href="https://www.bibliomedmanager.de/news/marienhospital-oelde-schliessung-medizinische-versorgung" target="_blank" rel="noopener">Stadt fordert Versorgungskonzept (bibliomedmanager.de)</a></li></ul></div>
<p style="margin-top:1.5rem"><a class="btn btn-dark" href="aktuelles.html">← Alle Beiträge</a></p>
</div></div></section>''')

# ---------- Rückblick: Kandidaten 2025 (nur über das Programm erreichbar)
def cand_card(c):
    n = c["wahlbezirk"]
    badge = '<span class="cand-won">In den Rat gewählt</span>' if c.get("gewaehlt") else ""
    media = (f'<img src="{c["photo"]}" alt="{c["name"]}" loading="lazy" decoding="async">' if c.get("photo")
             else f'<span class="cand-num" aria-hidden="true">{n}</span><span class="cand-nofoto">Foto folgt</span>')
    pills = "".join(f'<span class="pill info">{t}</span>' for t in c.get("themes", []))
    text = c["statement"] if c.get("statement") else '<em class="muted">Zu diesem Wahlbezirk liegt keine Kernaussage vor.</em>'
    data = " ".join(c.get("themes", []))
    return f'<article class="cand reveal" data-themes="{data}"><div class="cand-media">{media}<span class="cand-wb">Wahlbezirk {n}</span>{badge}</div><div class="cand-body"><h3>{c["name"]}</h3><p>{text}</p><div class="cand-pills">{pills}</div></div></article>'
pages["kandidaten-2025.html"] = ("Kandidaten 2025","Rückblick: Die Kandidatinnen und Kandidaten der FWG Oelde zur Kommunalwahl 2025.", hero("Rückblick · Kommunalwahl "+CAND["wahltag"],"Unsere Kandidatinnen und Kandidaten 2025",f"{cand_count} Wahlbezirke, {cand_count} Kandidaturen: Wer für die FWG angetreten ist und wofür die Einzelnen standen.")+f'''
<section><div class="container">
<p><a href="programm.html#programm2025">← Zurück zum Programm 2025</a></p>
<div class="stats stats3" style="margin-top:1rem"><div class="stat"><b>{cand_count}</b><span>Wahlbezirke</span></div><div class="stat"><b>{cand_won}</b><span>Mandate im Stadtrat</span></div><div class="stat"><b>{len(cand_themes)}</b><span>Themenschwerpunkte</span></div></div>
<div class="chips reveal" role="group" aria-label="Nach Thema filtern"><button class="chip on" data-filter="">Alle</button>{"".join(f'<button class="chip" data-filter="{t}">{t}</button>' for t in cand_themes)}</div>
<div class="cands">{"".join(cand_card(c) for c in CAND["kandidaten"])}</div>
<p class="note cand-empty" hidden>Zu diesem Thema gibt es keine Kandidaturen.</p>
<p class="note">Rückblick auf die Kandidaturen zur Kommunalwahl am {CAND["wahltag"]}. Die Aussagen geben den Stand zum Wahlkampf wieder.</p>
</div></section>''')

# ---------- Wahlkampf 2025: Beiträge von der bisherigen Website
def article(fn, title, desc, eyebrow, h1, lead, body):
    pages[fn] = (title, desc, hero(eyebrow, h1, lead)+f'''<section><div class="container article"><div class="prose">{body}<p style="margin-top:1.5rem"><a class="btn btn-dark" href="aktuelles.html#wahlkampf2025">← Zurück zum Rückblick</a></p></div></div></section>''')

article("wahlkampf-wir-sind-bereit.html","Wir sind bereit","Unser Team steht in den Startlöchern für den Wahlkampf in Oelde.","Wahlkampf 2025 · 16. Juli 2025","Wir sind bereit – und freuen uns auf den Austausch!","Unser Team steht in den Startlöchern für den Wahlkampf in Oelde.",
 '''<p>In den kommenden Wochen wollen wir mit Ihnen ins Gespräch kommen, zuhören, diskutieren und gemeinsam herausfinden, was Oelde bewegt.</p>
<h2>Unsere Kandidaten</h2><p>Unsere Kandidatinnen und Kandidaten für Oelde stehen fest! In allen Wahlbezirken sind wir mit engagierten Menschen vertreten, die sich mit Herz und Verstand für unsere Stadt einsetzen wollen. In den nächsten Wochen stellen wir hier unser Team und ihre Themen genauer vor.</p>''')

article("wahlkampf-smi.html","Besuch bei SMI","Die FWG Oelde besucht die Firma SMI im Gewerbegebiet A2: starker Mittelstand in Oelde.","Wahlkampf 2025 · 2. August 2025","FWG zu Besuch bei SMI – starker Mittelstand in Oelde","Im Rahmen der regelmäßigen Unternehmensbesuche war die FWG bei SMI (Service, Montage, Inbetriebnahme) im Gewerbegebiet A2.",
 '''<p>Der Austausch mit lokalen Betrieben ist der FWG ein wichtiges Anliegen, um sich über aktuelle Entwicklungen und Herausforderungen vor Ort zu informieren und den Wirtschaftsstandort Oelde zu stärken.</p>
<p>Nadine Schneider, Geschäftsführer Benedikt Wallschlag und Prokuristin Maike Hiegemann gaben der FWG einen umfassenden Einblick in die Abläufe des Unternehmens. Die 1999 gegründete Firma bezog 2024 ihren modernen Neubau im Gewerbegebiet A2.</p>
<p>Im Mittelpunkt des Betriebs stehen innovative Lösungen rund um Tür- und Fensterautomatik, Rauchabzug, Fluchtwegsicherung und Zutrittskontrolle. Bei der Planung des neuen Standorts legte Firmengründer Ulrich Schneider besonderen Wert auf digitalisierte und effiziente Prozesse. Die Gäste der FWG zeigten sich beeindruckt von den lichtdurchfluteten, nahezu papierlos organisierten Büros sowie der technisch modernen Fertigung mit CNC-gesteuerten Maschinen.</p>
<p>Aktuell sind rund 40 Mitarbeiterinnen und Mitarbeiter bei SMI beschäftigt. Die Geschäftsführung legt großen Wert auf ein gutes, familiäres Betriebsklima, das als wichtige Grundlage für Mitarbeiterzufriedenheit und langfristige Bindung gesehen wird. Denn auch die Gewinnung und Entwicklung von Fachkräften ist ein zentrales Thema bei SMI. Man setzt im technischen Bereich auf kontinuierliche Schulungen und Zertifizierungen. Nachhaltigkeit wird im Unternehmen ebenfalls großgeschrieben: Eine Solaranlage versorgt das Gebäude mit Strom für Heizung und Kühlung und schafft ein angenehmes Raumklima.</p>
<p>Die Geschäftsführung lobte die gute Unterstützung durch Rat und Verwaltung beim Umzug an den neuen Standort. Die FWG Oelde zeigte sich beeindruckt von der professionellen Aufstellung des Unternehmens und wünschte SMI weiterhin viel Erfolg.</p>
<div class="card reveal"><h3>Beim Besuch dabei</h3><p style="margin:0">Für die FWG: Thorsten Retzlaff, Bernhard Poppenberg, Thomas Populoh, Achim Hakenholt, Hubert Bleß, Manuela Steuer, Andreas Sumkötter, Ludger Lücke und Alexander Fertich. Für die SMI Service GmbH &amp; Co. KG: Benedikt Wallschlag, Maike Hiegemann und Nadine Schneider.</p></div>''')

article("wahlkampf-wochenmarkt.html","FWG im Dialog auf dem Wochenmarkt","Die FWG im Gespräch mit den Bürgerinnen und Bürgern auf dem Oelder Wochenmarkt.","Wahlkampf 2025 · 24. August 2025","FWG im Dialog auf dem Wochenmarkt","Vertreterinnen und Vertreter der FWG waren auf dem Oelder Wochenmarkt präsent, um mit den Bürgerinnen und Bürgern ins Gespräch zu kommen.",
 '''<p>Ziel der Aktion war der direkte Austausch über Themen, die die Menschen in Oelde bewegen, sowohl im Hinblick auf das, was bereits gut läuft, als auch auf Bereiche mit Verbesserungsbedarf.</p>
<p>Ein zentrales Thema war die hohe Verschuldung der Stadt. Viele Marktbesucher äußerten Sorgen über die langfristige finanzielle Entwicklung Oeldes. Die FWG stellte in diesem Zusammenhang eigene Vorschläge vor, wie die Schuldenspirale durchbrochen werden könnte, unter anderem durch sparsame, aber kreative Lösungen in der Stadtgestaltung. So sprach man sich beispielsweise für den Einsatz von Wasserspendern als nützliche Gestaltungselemente im Stadtbild aus, anstelle teurer künstlicher Wasserläufe.</p>
<p>Auch der Erhalt der Hochbeete in der Fußgängerzone wurde thematisiert. Diese tragen aus Sicht der FWG nicht nur zur Aufenthaltsqualität bei, sondern fördern auch das Stadtgrün und das Klima in der Innenstadt. Schlecht für die Innenstadt ist der Leerstand von Immobilien, vor allem wenn sie zentral gelegen sind und verfallen. Kritisch wurde auch der schlechte Zustand der Geiststraße (vor Rossmann) gesehen, die für Auto und Radfahrer bereits seit langem schwer zu befahren ist.</p>
<p>Ein weiteres wichtiges Anliegen war bezahlbarer Wohnraum. Die Gesprächspartner waren sich einig, dass hier dringend Handlungsbedarf besteht. Das Thema Bürgernähe kam ebenfalls zur Sprache. Sprechstunden im Rathaus für alle Bürgergruppen, ein FWG-Anliegen, fanden viele gut; die Forderung nach digitaler Übertragung der Rats- und Ausschusssitzungen fand ebenfalls Zustimmung. Neben diesen Schwerpunktthemen wurden viele weitere Fragen und Ideen offen und engagiert diskutiert.</p>
<p>Die FWG zeigte sich erfreut über das große Interesse und die konstruktiven Gespräche. Der direkte Kontakt mit den Menschen vor Ort bleibt für sie ein zentraler Bestandteil ihrer politischen Arbeit.</p>
<p><b>Weitere Gesprächsangebote</b> auf dem Wochenmarkt in Oelde, in den Ortsteilen und am Telefon folgen.</p>''')

article("wahlkampf-wahlaufruf.html","Wahlaufruf","Die FWG Oelde bittet alle Bürgerinnen und Bürger, an der Kommunalwahl am 14. September teilzunehmen.","Wahlkampf 2025 · 27. August 2025","Engagement in Oelde: Gehen Sie wählen!","Die FWG Oelde bittet alle Bürgerinnen und Bürger der Stadt, an der Kommunalwahl am 14. September teilzunehmen. Demokratie braucht Engagement!",
 '''<p>Nehmen Sie Ihr Recht auf Beteiligung wahr und gehen Sie bitte wählen.</p>
<p class="quote" style="margin:1.5rem 0">Gehen Sie wählen, denn es ist Ihre Stadt.</p>
<p>Unser Programm zur Wahl finden Sie unter <a href="programm.html">Programm</a>.</p>''')


# ---------- Artikel: Haushaltsberatung der FWG (15.11.2026)
pages["haushaltsberatung-2026.html"] = ("Haushaltsberatung 2026","Haushaltsberatung der FWG Oelde: Verantwortungsvoll mit den Finanzen umgehen und wichtige Angebote der Stadt erhalten.", hero("Aktuelles · 15. November 2026","Haushaltsberatung der FWG: Verantwortungsvoll mit den Finanzen umgehen und wichtige Angebote der Stadt erhalten","Die FWG Oelde berät den Haushaltsentwurf 2027 der Stadt gemeinsam mit der Verwaltungsspitze.")+f'''
<section><div class="container article">
<figure class="photo reveal"><img src="assets/img/news/haushaltsberatungen-2026.jpg" alt="Gruppenbild vor einem Gebäude, eine Person hält den Entwurf des Produkthaushalts 2027" width="1400" height="1050"><figcaption>Die Haushaltsberatungen der FWG Oelde mit dem Entwurf des Produkthaushalts 2027.</figcaption></figure>
<div class="stats stats4 reveal" style="margin:0 0 2rem"><div class="stat"><b>~6 Mio. €</b><span>Finanzierungslücke 2027</span></div><div class="stat"><b>413 → 430</b><span>Gewerbesteuer-Hebesatz (Vorschlag)</span></div><div class="stat"><b>38,5 %</b><span>Kreisumlage (voraussichtlich)</span></div><div class="stat"><b>&gt; 400.000 €</b><span>Schulsozialarbeit</span></div></div>
<div class="prose">
<p class="lead">Zu ihren traditionellen Haushaltsberatungen traf sich die FWG Oelde an diesem Wochenende im Landhotel Meier-Gresshoff. Neben Ratsmitgliedern, sachkundigen Bürgern und weiteren Mitgliedern der FWG nahm auch die Verwaltungsspitze mit Bürgermeisterin Karin Rodeheger, dem Ersten Beigeordneten und Kämmerer Michael Jathe, dem Technischen Beigeordneten André Leson sowie Fachbereichsleiter Jakob Schmidt teil.</p>
<h2>Der Haushaltsentwurf der Stadt</h2>
<p>Im Mittelpunkt des Vormittags stand der intensive Austausch über den Haushaltsentwurf der Stadt Oelde für 2027. Ziel sei es, so die Bürgermeisterin, den Haushalt noch im Dezember im Rat zu verabschieden. Trotz eigener Sparbemühungen, relativ hoher Einnahmen und einer im Kreisvergleich noch recht guten finanziellen Ausgangslage bleibt eine Finanzierungslücke von rund sechs Millionen Euro. Als Maßnahme zur Verbesserung der Einnahmen schlägt die Verwaltung eine Erhöhung des derzeitigen Gewerbesteuerhebesatzes von 413 auf 430 Punkten vor. Der Kämmerer verwies insbesondere auf steigende Energiekosten, eine höhere Kreisumlage, wachsende Personalausgaben und steigende Ausgaben im sozialen Bereich.</p>
<h2>Die Bewertung der FWG</h2>
<p>Am Nachmittag beschäftigte sich die FWG mit ihrer eigenen Bewertung des Haushalts. Oberstes Ziel muss sein, die finanzielle Handlungsfähigkeit der Stadt und wichtige städtische Angebote auch künftig zu sichern.</p>
<p>Bei den freiwilligen Leistungen sieht die FWG nur geringe Einsparmöglichkeiten. Kürzungen bei Vereinen und im Ehrenamt sind wenig sinnvoll, sogar kontraproduktiv, und würden das Haushaltsdefizit kaum verringern. Auch die Schulsozialarbeit, mit über 400.000 Euro der größte Posten bei den freiwilligen Ausgaben, muss aufgrund ihrer gesellschaftlichen Bedeutung erhalten bleiben.</p>
<p>Künftige städtische Investitionen sollten allerdings konsequenter auf ihre Folgekosten geprüft und stärker priorisiert werden. Für das Oelder Forum sieht die FWG in den kommenden Jahren beispielsweise keinen zusätzlichen Investitionsbedarf, da dort in jüngerer Vergangenheit bereits viel investiert worden ist. Auf eigene kostenträchtige Anträge will man angesichts der angespannten Haushaltslage verzichten. Eine Ausnahme sind Trinkwasserspender für Grund- und weiterführende Schulen angesichts der zunehmenden Hitzeperioden.</p>
<h2>Kreisumlage und Gewerbesteuer</h2>
<p>Kritisch bewertet die FWG die geplante Erhöhung der Kreisumlage auf voraussichtlich 38,5 Prozent, die Oelde mit knapp einer Million Euro zusätzlich belasten würde. Hier erwartet die FWG vom Kreis deutlich engagiertere Bemühungen um Sparsamkeit und eine konsequentere Überprüfung der eigenen Ausgaben, bevor die finanzielle Belastung weiter an die Städte und Gemeinden weitergegeben wird. Eine unpopuläre Gewerbesteuererhöhung, die jetzt nach 13 Jahren angedacht ist, würde die FWG notfalls mittragen, die konkrete Höhe jedoch von den weiteren Beratungsergebnissen abhängig machen.</p>
<p class="quote" style="margin:2rem 0 1rem">Oelde muss auch in Zukunft finanziell eigenverantwortlich handlungsfähig bleiben.</p>
<p class="muted" style="font-size:.9rem">Sd., 15.11.2026</p>
<p style="margin-top:1.5rem"><a class="btn btn-dark" href="aktuelles.html">← Alle Beiträge</a></p>
</div></div></section>''')

# ---------- Artikel: Haushaltsrede 2027
REDE_2027 = '<p>Sehr geehrte Frau Bürgermeisterin Rodeheger, sehr geehrte Kolleginnen und Kollegen, sehr geehrte Damen und Herren,</p><p>auch in diesem Jahr stehen wir vor der Herausforderung, einen Haushalt zu verabschieden, der uns insbesondere in den kommenden Jahren einiges abverlangen wird.</p><p>Die Vielzahl der politischen Anträge in den vergangenen Wochen lässt die Frage aufkommen, ob es immer um die Sache geht oder gelegentlich auch darum, sich öffentlichkeitswirksam zu positionieren – insbesondere wenn bereits im Vorfeld absehbar ist, dass einzelne Anträge kaum eine Mehrheit finden werden.</p><p>Wir wünschen uns weniger Aktionismus und mehr Entscheidungen, die unsere Stadt tatsächlich voranbringen.</p><p>Unser Ziel muss eine langfristig tragfähige Finanzpolitik sein. Strukturelle Haushaltsprobleme durch den Verkauf städtischer Grundstücke zu lösen, halten wir nicht für zielführend.</p><p>Wir sind nicht grundsätzlich gegen Grundstücksverkäufe. Allerdings sollten wir genau abwägen, welche Grundstücke für die zukünftige Entwicklung Oeldes und seiner Ortsteile im städtischen Besitz bleiben sollten.</p><p>Denn Verkaufserlöse sind einmalige Einnahmen, während unsere strukturellen Ausgaben bestehen bleiben.</p><p>Auch die FWG-Fraktion hat drei Anträge eingereicht, die aufgrund einer Überschreitung der Einreichungsfrist um lediglich drei Tage in der heutigen Ratssitzung keine Berücksichtigung finden.</p><p>Zum einen geht es um die gemeinsam mit der CDU beantragte Rückbeförderung der OGS-Kinder von Stromberg nach Sünninghausen. Was nützt ein gesetzlich vorgesehenes Betreuungsangebot, wenn die Kinder anschließend nicht nach Hause kommen?</p><p>Zum anderen haben wir den Abbau von 15 Verwaltungsstellen bis zum Jahr 2030 beantragt, um frühzeitig einen konkreten und sozialverträglichen Beitrag zur Haushaltskonsolidierung zu leisten.</p><p>Die Personalkosten sind von 21 Millionen Euro im Jahr 2021 auf geplante 29 Millionen Euro im Jahr 2027 gestiegen – ein Anstieg um rund 38 Prozent.</p><p>Auch unter Berücksichtigung von Tarifsteigerungen und zusätzlichen Stellen bei Feuerwehr und Jugendhilfe ist diese Entwicklung für uns nur schwer nachvollziehbar.</p><p>Während die IT-Abteilung von großen Fortschritten bei der Digitalisierung berichtet, hält sie sich aus unserer Sicht bei konkreten Aussagen zu möglichen Personaleinsparungen mehr als bedeckt.</p><p>Digitalisierung sollte nicht nur Arbeitsabläufe verbessern, sondern langfristig auch zu einer finanziellen Entlastung des Haushalts beitragen.</p><p>Was die Bürgermeister an Einsparungen vom Kreis fordern, sollte auch Maßstab für die eigene Verwaltung sein. Wer Bürgern und Unternehmen höhere Steuern abverlangt, muss auch selbst erkennbaren Sparwillen zeigen.</p><p>Die Kosten für die Beförderung der OGS-Kinder würden durch diese Einsparungen mehr als ausgeglichen.</p><p>Unser dritter Antrag betrifft die Einrichtung von Trinkwasserspendern im gesamten Stadtgebiet einschließlich aller Ortsteile.</p><p>Natürlich sind Einreichungsfristen einzuhalten. Wenn Tagesordnungen allerdings noch am Sitzungstag ergänzt werden können, hätten wir uns auch bei unseren Anträgen mehr Flexibilität und Gleichbehandlung gewünscht.</p><p>Entscheidend sollte letztlich der Inhalt eines Antrages sein.</p><p>Interessant fanden wir die Stellungnahme der Verwaltung zum Antrag von Volt zur Reduzierung der Reinigungskosten.</p><p>Sinngemäß wurde darauf hingewiesen, dass aufgrund der hohen Folgekosten der neuen Axtbacharena an anderer Stelle keine weiteren Einsparungen möglich seien.</p><p>Frau Bürgermeisterin Rodeheger, das ist eine bemerkenswerte Erkenntnis!</p><p>Genau davor hat die FWG bereits während der Planungsphase gewarnt.</p><p>Wir waren ausdrücklich für den Bau einer modernen Dreifachhalle, haben aber die zusätzliche Multifunktionalität und die damit verbundenen Mehrkosten von Anfang an kritisch gesehen.</p><p>Nun erhalten wir die Bestätigung aus dem Rathaus. Schade, dass unsere Bedenken damals nicht stärker berücksichtigt wurden.</p><p>Der Masterplan Finanzen muss deshalb jetzt endlich liefern!</p><p>Wir brauchen konkrete Einsparvorschläge und Entscheidungen statt weiterer Diskussionen und Arbeitsgruppen.</p><p>Wenn weiterhin keine Ergebnisse kommen, müssen wir uns fragen, ob wir diesen Masterplan überhaupt noch benötigen. Dann können wir ihn auch auflösen.</p><p>Die Entscheidung der KHO in der vergangenen Woche zur sektorenübergreifenden Versorgung (SüV) in Oelde bewertet die FWG als positives Signal für die zukünftige medizinische Versorgung unserer Stadt.</p><p>Wir freuen uns auf die weiteren Informationen der Verwaltung und insbesondere auf belastbare, faktenbasierte Zahlen, die uns eine sachliche Bewertung der weiteren Entwicklung ermöglichen.</p><p>Wir bedanken uns bei der Verwaltung für die gute und konstruktive Zusammenarbeit sowie ausdrücklich für die ausführlichen Erläuterungen zum Haushaltsplan.</p><p>Eine Bitte haben wir noch: Bitte bedenken Sie, dass die meisten Ratsmitglieder ehrenamtlich und neben ihrem Beruf tätig sind.</p><p>Umfangreiche Tagesordnungen, kurzfristige Änderungen und zusätzliche Unterlagen erschweren eine gründliche Vorbereitung.</p><p>Deshalb unser Appell: etwas mehr Augenmaß – denn weniger ist manchmal mehr.</p><p>Die FWG-Fraktion wird dem vorliegenden Haushalt zustimmen.</p><p>Diese Zustimmung ist jedoch kein Freibrief. Wir erwarten, dass Einsparmöglichkeiten konsequent verfolgt werden und aus Ankündigungen endlich konkrete Ergebnisse entstehen.</p><p>Unser Ziel bleibt, Oelde finanziell handlungsfähig zu halten und die richtigen Weichen für die Zukunft zu stellen.</p><p>Denn entscheidend ist nicht, wer die meisten Anträge stellt, sondern was wir für unsere Stadt tatsächlich erreichen.</p><p>Vielen Dank.</p>'
pages["haushaltsrede-2027.html"] = ("Haushaltsrede 2027","Haushaltsrede der FWG-Fraktion Oelde zum Haushalt 2027: Zustimmung, aber kein Freibrief.", hero("Aktuelles · 21. Dezember 2026","Haushaltsrede 2027: Zustimmung, aber kein Freibrief","Die FWG-Fraktion stimmt dem Haushalt 2027 zu und erwartet konkrete Einsparungen statt weiterer Ankündigungen.")+f'''
<section><div class="container article">
<div class="stats stats4 reveal" style="margin:0 0 2rem"><div class="stat"><b>21 → 29 Mio. €</b><span>Personalkosten 2021 bis 2027</span></div><div class="stat"><b>+38 %</b><span>Anstieg der Personalkosten</span></div><div class="stat"><b>15</b><span>Verwaltungsstellen weniger bis 2030 (Antrag)</span></div><div class="stat"><b>3</b><span>Anträge der FWG</span></div></div>
<div class="prose">
<p class="lead">In der Ratssitzung am 21. Dezember 2026 hat die FWG-Fraktion ihre Position deutlich gemacht: Sie stimmt dem Haushalt zu, verbindet das aber mit klaren Erwartungen. Einsparmöglichkeiten sollen konsequent verfolgt werden, aus Ankündigungen müssen endlich Ergebnisse werden.</p>
<h2>Tragfähige Finanzen statt Einmaleffekte</h2>
<p>Strukturelle Haushaltsprobleme lassen sich aus Sicht der FWG nicht durch den Verkauf städtischer Grundstücke lösen. Verkaufserlöse sind einmalige Einnahmen, die laufenden Ausgaben bleiben. Grundstücksverkäufe lehnt die FWG nicht grundsätzlich ab, will aber genau abwägen, welche Flächen für die Entwicklung Oeldes und der Ortsteile in städtischer Hand bleiben sollten.</p>
<h2>Drei Anträge der FWG</h2>
<ul><li><b>OGS-Rückbeförderung:</b> Gemeinsam mit der CDU beantragt die FWG die Rückbeförderung der OGS-Kinder von Stromberg nach Sünninghausen. Ein Betreuungsangebot nützt wenig, wenn die Kinder danach nicht nach Hause kommen.</li>
<li><b>Personalkosten:</b> Die FWG beantragt den sozialverträglichen Abbau von 15 Verwaltungsstellen bis 2030. Die Personalkosten sind von 21 Millionen Euro (2021) auf geplante 29 Millionen Euro (2027) gestiegen. Die Digitalisierung der Verwaltung soll sich langfristig auch finanziell auszahlen. Die Einsparungen würden die Kosten der OGS-Beförderung mehr als ausgleichen.</li>
<li><b>Trinkwasserspender:</b> Die FWG möchte Trinkwasserspender im gesamten Stadtgebiet einschließlich aller Ortsteile.</li></ul>
<p>Die Anträge wurden in der Sitzung nicht beraten, weil sie drei Tage nach Ablauf der Einreichungsfrist eingegangen waren. Die FWG hätte sich hier mehr Flexibilität gewünscht, zumal Tagesordnungen teils noch am Sitzungstag ergänzt werden.</p>
<h2>Axtbacharena und Masterplan Finanzen</h2>
<p>Die Verwaltung hat eingeräumt, dass wegen der hohen Folgekosten der neuen Axtbacharena an anderer Stelle kaum noch Einsparungen möglich sind. Davor hatte die FWG schon in der Planungsphase gewarnt: Sie war für eine moderne Dreifachhalle, sah die zusätzliche Multifunktionalität und ihre Mehrkosten aber von Anfang an kritisch. Vom Masterplan Finanzen erwartet die FWG jetzt konkrete Einsparvorschläge und Entscheidungen statt weiterer Arbeitsgruppen.</p>
<h2>Medizinische Versorgung und Ehrenamt</h2>
<p>Die Entscheidung der KHO zur sektorenübergreifenden Versorgung (SüV) in Oelde wertet die FWG als positives Signal für die medizinische Versorgung der Stadt. An die Verwaltung richtete die Fraktion zudem eine Bitte: Die meisten Ratsmitglieder arbeiten ehrenamtlich neben dem Beruf. Umfangreiche Tagesordnungen und kurzfristige Änderungen erschweren eine gründliche Vorbereitung.</p>
<p class="quote" style="margin:2rem 0 1rem">Entscheidend ist nicht, wer die meisten Anträge stellt, sondern was wir für unsere Stadt tatsächlich erreichen.</p>
<details class="reveal" style="margin-top:2rem"><summary><span>🎤 Die Rede im Wortlaut</span></summary><div style="color:var(--ink)">{REDE_2027}</div></details>
<p style="margin-top:1.5rem"><a class="btn btn-dark" href="aktuelles.html">← Alle Beiträge</a></p>
</div></div></section>''')

# ---------- Termine
fm=[("🗣️","Bürgersprechstunden","Ratsmitglieder vor Ort in den Ortsteilen – sprechen Sie uns an."),("🛒","Infostand Wochenmarkt","Kommen Sie ins Gespräch, wir hören zu."),("📊","Haushaltsberatungen","Jedes Jahr im Herbst beraten wir den städtischen Haushalt, bevor der Rat ihn im Dezember beschließt."),("🏢","Betriebsbesuche","Wir informieren uns vor Ort bei Unternehmen und Einrichtungen."),("📋","Mitgliederversammlung","Mindestens einmal im Jahr, Einladung mit zwei Wochen Frist."),("💶","Veranstaltung zu den Stadtfinanzen","Eine öffentliche Veranstaltung ist für den Herbst geplant.")]
pages["termine.html"] = ("Termine","Formate und Veranstaltungen der FWG Oelde.", hero("Termine","Treffen Sie uns.","Aktuell sind keine festen Termine veröffentlicht. So finden Sie den Kontakt zu uns:")+f'''
<section><div class="container"><div class="grid g3">{"".join(card(i,t,d) for i,t,d in fm)}</div><p class="note">Konkrete Termine werden hier ergänzt, sobald sie feststehen. Fragen Sie gern über das <a href="kontakt.html">Kontaktformular</a> nach.</p></div></section>
{band("Nichts verpassen.","Schreiben Sie uns, wir halten Sie auf dem Laufenden.","kontakt.html","Kontakt")}''')

# ---------- Mitmachen
pages["mitmachen.html"] = ("Mitmachen","Mitglied werden oder die FWG Oelde unterstützen.", hero("Mitmachen","Gestalten Sie Oelde mit.","Sie brauchen kein Parteibuch – nur Lust, etwas zu bewegen.")+f'''
<section><div class="container split" style="align-items:start"><div class="reveal"><h2>Mitglied werden</h2><p>Mitglied der FWG kann werden, wer mindestens 16 Jahre alt ist und das Grundgesetz anerkennt. Über die Aufnahme entscheidet der Vorstand, ein Austritt ist jederzeit schriftlich möglich.</p>
<div class="grid">{card("🧑‍🤝‍🧑","Mitreden","Bringen Sie Ihre Ideen in Vorstand, Fraktion und Gesprächsrunden ein.")}{card("❤️","Spenden","Unterstützen Sie unsere Arbeit: Sparkasse Münsterland Ost, <b>IBAN DE29 4005 0150 0042 6378 27</b>, BIC WELADED1MST. Für eine Zuwendungsbestätigung geben Sie bitte Ihre Anschrift im Verwendungszweck an.")}</div></div>
<div class="card reveal"><h3>Interesse? Schreiben Sie uns.</h3>{contact_form("mitmachen")}</div></div></section>''')

# ---------- Kontakt
pages["kontakt.html"] = ("Kontakt","Kontakt zur FWG Oelde.", hero("Kontakt","Wir sind für Sie da.","Anregungen, Kritik oder Lob? Schreiben Sie uns.")+f'''
<section><div class="container split" style="align-items:start"><div class="reveal"><ul class="contact-list">
<li><div class="icon">📍</div><div><b>{ADRESSE[0]}</b><br>{ADRESSE[1]}<br>{ADRESSE[2]}</div></li>
<li><div class="icon">📷</div><div><b>Instagram</b><br><a href="{INSTAGRAM_URL}" target="_blank" rel="noopener">@fwg_oelde</a></div></li>
<li><div class="icon">📘</div><div><b>Facebook</b><br><a href="{FACEBOOK_URL}" target="_blank" rel="noopener">facebook.com/FWGOelde</a></div></li></ul></div>
<div class="card reveal">{contact_form("kontakt","btn-dark")}</div></div></section>''')

pages["404.html"] = ("Seite nicht gefunden","Diese Seite gibt es nicht.", hero("Fehler 404","Seite nicht gefunden","Die gesuchte Seite gibt es nicht oder nicht mehr.")+'<section><div class="container"><p><a class="btn btn-dark" href="/index.html">← Zur Startseite</a></p></div></section>')
pages["impressum.html"] = ("Impressum","Impressum der FWG Oelde.", hero("Rechtliches","Impressum","")+f'<section><div class="container prose"><h2>Angaben gemäß § 5 DDG</h2><p>{ADRESSE[0]}<br>{ADRESSE[1]}<br>{ADRESSE[2]}</p><p>Vereinsregister: VR 70744</p><h2>Vertreten durch</h2><p>Bernhard Poppenberg, Vorsitzender</p><h2>Kontakt</h2><p>Sie erreichen uns schriftlich per Post unter der oben genannten Anschrift.</p><h2>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2><p>Bernhard Poppenberg<br>{ADRESSE[1]}<br>{ADRESSE[2]}</p></div></section>')
pages["datenschutz.html"] = ("Datenschutz","Datenschutzerklärung der FWG Oelde.", hero("Rechtliches","Datenschutz","")+f'<section><div class="container prose"><h2>Verantwortlicher</h2><p>Verantwortlich für die Datenverarbeitung auf dieser Website ist:<br>Bernhard Poppenberg, Vorsitzender<br>{ADRESSE[0]}, {ADRESSE[1]}, {ADRESSE[2]}<br>Kontakt: schriftlich per Post an diese Anschrift.</p><h2>Allgemeines</h2><p>Wir verarbeiten personenbezogene Daten nur, soweit es für den Betrieb der Website und die Bearbeitung Ihrer Anfragen erforderlich ist. Die Angabe Ihrer Daten in den Formularen ist freiwillig. Ohne die Pflichtfelder können wir Ihre Anfrage jedoch nicht bearbeiten.</p><h2>Server-Logdateien</h2><p>Beim Aufruf der Website verarbeitet der Webserver technisch notwendige Zugriffsdaten: IP-Adresse, Datum und Uhrzeit, aufgerufene Seite, Browserkennung und Referrer. Das ist für die Auslieferung der Seite und die Sicherheit erforderlich (Art. 6 Abs. 1 lit. f DSGVO, berechtigtes Interesse am sicheren und stabilen Betrieb). Die Logdaten werden nur kurzzeitig gespeichert und nicht mit anderen Daten zusammengeführt.</p><h2>Hosting</h2><p>Die Website wird bei Sliplane gehostet. Sliplane verarbeitet die beim Aufruf anfallenden Daten in unserem Auftrag auf Servern, die für dieses Projekt ausgewählt wurden.</p><h2>Kontaktformulare</h2><p>Wenn Sie uns über das Kontakt- oder Mitmachen-Formular schreiben, verarbeiten wir Ihren Namen, Ihre E-Mail-Adresse, optional Ihre Telefonnummer und Ihre Nachricht, um Ihre Anfrage zu beantworten (Art. 6 Abs. 1 lit. a und b DSGVO). Die Nachricht wird nicht auf dem Webserver gespeichert, sondern über den E-Mail-Dienst Resend (Resend, Inc., USA) an unser Postfach zugestellt. Dabei werden Ihre Angaben in die USA übermittelt. Rechtsgrundlage dafür ist Ihre ausdrückliche Einwilligung, die Sie mit dem Absenden des Formulars erteilen (Art. 49 Abs. 1 lit. a DSGVO). Wir löschen Ihre Anfrage, sobald sie erledigt ist und keine gesetzlichen Aufbewahrungspflichten bestehen. Zum Schutz vor Missbrauch wird kurzzeitig eine gekürzte Prüfsumme Ihrer IP-Adresse zur Mengenbegrenzung zwischengespeichert. Sie können Ihre Einwilligung jederzeit mit Wirkung für die Zukunft widerrufen, etwa schriftlich per Post.</p><h2>Schriftarten</h2><p>Die Schriften Inter und Poppins sind auf unserem eigenen Server gespeichert. Beim Aufruf der Seite wird keine Verbindung zu Google oder anderen Schriftanbietern aufgebaut.</p><h2>Cookies und Tracking</h2><p>Diese Website setzt keine Cookies und verwendet keine Analyse-, Tracking- oder Werbedienste. Es ist daher kein Einwilligungsbanner erforderlich.</p><h2>Links zu sozialen Netzwerken</h2><p>Wir verlinken auf unsere Auftritte bei Instagram und Facebook (Meta Platforms). Es handelt sich um einfache Links, es werden keine Inhalte eingebunden. Erst wenn Sie einem Link folgen, gelten die Datenschutzbestimmungen des jeweiligen Anbieters.</p><h2>Ihre Rechte</h2><p>Sie haben das Recht auf Auskunft (Art. 15 DSGVO), Berichtigung (Art. 16), Löschung (Art. 17), Einschränkung der Verarbeitung (Art. 18), Datenübertragbarkeit (Art. 20) und Widerspruch (Art. 21). Eine erteilte Einwilligung können Sie jederzeit widerrufen. Außerdem haben Sie das Recht auf Beschwerde bei einer Aufsichtsbehörde. Zuständig ist die Landesbeauftragte für Datenschutz und Informationsfreiheit Nordrhein-Westfalen, Postfach 20 04 44, 40102 Düsseldorf.</p></div></section>')

for fn,(t,d,b) in pages.items():
    open(fn,"w",encoding="utf-8").write(layout(fn,t,b,d))
open("assets/img/favicon.svg","w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="16" fill="#29488b"/><text x="32" y="41" font-family="Arial" font-weight="800" font-size="24" text-anchor="middle" fill="#fff">FWG</text><rect x="12" y="48" width="40" height="4" rx="2" fill="#ff984f"/></svg>')

# ---------- robots.txt, sitemap.xml, llms.txt (für Suchmaschinen und KI-Systeme)
INDEXED = [fn for fn in pages if fn not in NOINDEX]
open("robots.txt", "w", encoding="utf-8").write(
    "# FWG Oelde: Suchmaschinen und KI-Systeme sind willkommen.\n"
    + "".join(f"User-agent: {b}\n" for b in ["*"] + AI_BOTS)
    + "Allow: /\nDisallow: /api/\n\n"
    + f"Sitemap: {SITE_URL}/sitemap.xml\n")
urls = "".join(f"  <url><loc>{page_url(fn)}</loc>" + (f"<lastmod>{ARTICLES[fn][0]}</lastmod>" if fn in ARTICLES and ARTICLES[fn][0] else "") + "</url>\n" for fn in INDEXED)
open("sitemap.xml", "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
def llm_line(fn):
    t, d = SEO.get(fn, (pages[fn][0], pages[fn][1]))
    return f"- [{SEO_FULL.get(fn) or t}]({page_url(fn)}): {html.unescape(d)}\n"
llms = ("# FWG Oelde – Freie Wählergemeinschaft Oelde\n\n"
        "> Die FWG Oelde ist eine unabhängige, überparteiliche Wählergemeinschaft im Rat der Stadt Oelde (Kreis Warendorf, Nordrhein-Westfalen). "
        "Sie wurde am 9. Februar 1994 gegründet, arbeitet ohne Fraktionszwang und ist nur in Oelde und im Kreis Warendorf aktiv. "
        "Motto: Gemeinschaft fördern. Bürgernähe leben. Zukunft gestalten.\n\n"
        "## Hauptseiten\n" + "".join(llm_line(fn) for fn in ["index.html", "ueber-uns.html", "ratsmitglieder.html", "programm.html", "aktuelles.html", "termine.html", "mitmachen.html", "kontakt.html"])
        + "\n## Aktuelle Berichte\n" + "".join(llm_line(fn) for fn in ARTICLES if fn in INDEXED)
        + "\n## Rechtliches\n" + "".join(llm_line(fn) for fn in ["impressum.html", "datenschutz.html"])
        + "\n## Kontakt\n" + f"- Kontaktformular: {page_url('kontakt.html')}\n- Instagram: {INSTAGRAM_URL}\n- Facebook: {FACEBOOK_URL}\n- Anschrift: {ADRESSE[0]}, {ADRESSE[1]}, {ADRESSE[2]}\n")
open("llms.txt", "w", encoding="utf-8").write(llms)
print(len(pages),"Seiten")
