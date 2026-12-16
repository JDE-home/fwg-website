// Prüft die Auffindbarkeit: Titel, Beschreibungen, Canonical-Links, Sitemap, robots.txt, llms.txt, strukturierte Daten, interne Links.
// Aufruf: node --test tests/*.test.mjs   (liest die erzeugten Dateien im Hauptordner)
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, readdirSync, existsSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const read = (f) => readFileSync(resolve(ROOT, f), 'utf8');
const pages = readdirSync(ROOT).filter((f) => f.endsWith('.html'));
const isNoindex = (html) => /<meta name="robots" content="noindex/.test(html);
const indexable = pages.filter((f) => !isNoindex(read(f)));
const noindex = pages.filter((f) => isNoindex(read(f)));
const attr = (html, re) => (html.match(re) || [])[1];
const unescape = (t) => t.replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>');

const sitemap = read('sitemap.xml');
const locs = [...sitemap.matchAll(/<loc>(.*?)<\/loc>/g)].map((m) => m[1]);
const base = new URL(locs[0]).origin;
const urlOf = (f) => (f === 'index.html' ? base + '/' : `${base}/${f}`);

test('nur die versteckte Kandidatenseite und die 404-Seite sind noindex', () => {
  assert.deepEqual(noindex.sort(), ['404.html', 'kandidaten-2025.html']);
  assert.ok(indexable.length >= 15, `${indexable.length} indexierbare Seiten`);
});

test('jede indexierbare Seite hat Titel, Beschreibung, Canonical, Open Graph und genau eine Überschrift 1', () => {
  for (const f of indexable) {
    const h = read(f);
    const title = unescape(attr(h, /<title>(.*?)<\/title>/));
    const desc = unescape(attr(h, /<meta name="description" content="(.*?)">/));
    assert.ok(title.length >= 14 && title.length <= 70, `${f}: Titel ${title.length} Zeichen: ${title}`);
    assert.ok(desc.length >= 70 && desc.length <= 170, `${f}: Beschreibung ${desc.length} Zeichen`);
    assert.equal(attr(h, /<link rel="canonical" href="(.*?)">/), urlOf(f), `${f}: Canonical`);
    assert.equal(attr(h, /<meta property="og:url" content="(.*?)">/), urlOf(f), `${f}: og:url`);
    assert.ok(/<meta property="og:title"/.test(h) && /<meta property="og:image" content="https?:\/\//.test(h), `${f}: Open Graph`);
    assert.ok(/<meta name="twitter:card" content="summary_large_image">/.test(h), `${f}: Twitter Card`);
    assert.ok(/<html lang="de">/.test(h), `${f}: lang`);
    assert.equal((h.match(/<h1[ >]/g) || []).length, 1, `${f}: genau eine h1`);
  }
});

test('Titel und Beschreibungen sind seitenweit eindeutig', () => {
  const titles = indexable.map((f) => attr(read(f), /<title>(.*?)<\/title>/));
  const descs = indexable.map((f) => attr(read(f), /<meta name="description" content="(.*?)">/));
  assert.equal(new Set(titles).size, titles.length, 'doppelte Titel');
  assert.equal(new Set(descs).size, descs.length, 'doppelte Beschreibungen');
});

test('noindex-Seiten haben weder Canonical noch strukturierte Daten und stehen nicht in der Sitemap', () => {
  for (const f of noindex) {
    const h = read(f);
    assert.ok(!/rel="canonical"/.test(h) && !/application\/ld\+json/.test(h), `${f}: SEO-Tags trotz noindex`);
    assert.ok(!locs.includes(urlOf(f)), `${f} steht in der Sitemap`);
  }
});

test('Sitemap enthält genau die indexierbaren Seiten, einmal, mit gleicher Adresse wie der Canonical', () => {
  assert.deepEqual([...locs].sort(), indexable.map(urlOf).sort());
  assert.equal(new Set(locs).size, locs.length);
  for (const m of sitemap.matchAll(/<lastmod>(.*?)<\/lastmod>/g)) assert.match(m[1], /^\d{4}-\d{2}-\d{2}$/);
});

test('robots.txt erlaubt Suchmaschinen und KI-Crawler, sperrt nur die API und nennt die Sitemap', () => {
  const r = read('robots.txt');
  for (const bot of ['*', 'Googlebot', 'Bingbot', 'GPTBot', 'ClaudeBot', 'PerplexityBot', 'Google-Extended']) assert.ok(r.includes(`User-agent: ${bot}\n`), bot);
  assert.ok(/^Allow: \/$/m.test(r) && /^Disallow: \/api\/$/m.test(r));
  assert.ok(!/^Disallow: \/$/m.test(r), 'darf nicht alles sperren');
  assert.ok(!r.includes('kandidaten'), 'versteckte Seite darf nicht verraten werden');
  assert.ok(r.includes(`Sitemap: ${base}/sitemap.xml`));
});

test('llms.txt fasst die Seite zusammen und verlinkt alle indexierbaren Seiten', () => {
  const l = read('llms.txt');
  assert.ok(l.startsWith('# ') && /^> /m.test(l));
  for (const f of indexable) assert.ok(l.includes(`(${urlOf(f)})`), `${f} fehlt in llms.txt`);
  assert.ok(!l.includes('kandidaten-2025'));
});

test('strukturierte Daten sind gültiges JSON und enthalten Organisation, Webseite und Seitentyp', () => {
  for (const f of indexable) {
    const m = read(f).match(/<script type="application\/ld\+json">(.*?)<\/script>/s);
    assert.ok(m, `${f}: JSON-LD fehlt`);
    const g = JSON.parse(m[1])['@graph'];
    const types = g.map((n) => n['@type']);
    for (const t of ['Organization', 'WebSite']) assert.ok(types.includes(t), `${f}: ${t}`);
    assert.ok(types.some((t) => ['WebPage', 'ContactPage', 'CollectionPage', 'NewsArticle'].includes(t)), `${f}: Seitentyp`);
    if (f !== 'index.html') assert.ok(types.includes('BreadcrumbList'), `${f}: Breadcrumb`);
  }
  const art = JSON.parse(read('haushaltsberatung-2026.html').match(/<script type="application\/ld\+json">(.*?)<\/script>/s)[1])['@graph'].find((n) => n['@type'] === 'NewsArticle');
  assert.equal(art.datePublished, '2026-11-15');
  const team = JSON.parse(read('ratsmitglieder.html').match(/<script type="application\/ld\+json">(.*?)<\/script>/s)[1])['@graph'].find((n) => n['@type'] === 'CollectionPage');
  assert.equal(team.mainEntity.itemListElement.length, 17);
});

test('interne Links und Bilder zeigen auf vorhandene Dateien', () => {
  for (const f of pages) {
    const h = read(f);
    for (const m of h.matchAll(/(?:href|src)="([^"#?]+)(?:[#?][^"]*)?"/g)) {
      const t = m[1];
      if (/^(https?:|mailto:|tel:|\/\/|data:)/.test(t)) continue;
      const path = t.startsWith('/') ? t.slice(1) : t;
      assert.ok(path === '' || existsSync(resolve(ROOT, path)), `${f}: ${t} existiert nicht`);
    }
  }
});

test('Team-Seite zeigt keine Quellenzeile mehr', () => {
  assert.ok(!/Quelle:/.test(read('ratsmitglieder.html')));
  assert.ok(!/team-source/.test(readFileSync(resolve(ROOT, 'assets/css/style.css'), 'utf8')));
});

test('Dockerfile gibt die Indexierung standardmäßig frei', () => {
  assert.match(read('Dockerfile'), /^ENV ALLOW_INDEXING=true$/m);
});

test('Apache lässt Indexierung nur auf der kanonischen Domain zu (Host stimmt mit SITE_URL überein)', () => {
  const conf = readFileSync(resolve(ROOT, 'docker/apache.conf'), 'utf8');
  const host = new URL(base).hostname.replace(/^www\./, '');
  assert.ok(conf.includes(`m#^(www\\.)?${host.replace(/\./g, '\\.')}(:[0-9]+)?$#i`), `Host ${host} fehlt in der X-Robots-Tag-Regel`);
  assert.ok(/X-Robots-Tag "noindex, nofollow" "expr=%\{ENV:ALLOW_INDEXING\} != 'true' \|\| /.test(conf));
});
