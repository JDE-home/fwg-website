// Webserver für den Betrieb in Docker (z. B. Sliplane). Ersetzt die Vercel-Plattform:
// liefert die statischen Seiten aus, schützt sie wie middleware.js per Login-Cookie
// und beantwortet POST /api/login mit api/login.js. Keine Abhängigkeiten nötig.
import http from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { COOKIE, makeToken, safeEqual } from './auth.js';
import { POST as login } from './api/login.js';

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const PORT = Number(process.env.PORT) || 3000;

// Gleiche Ausnahmen wie in middleware.js: Login, Impressum, Datenschutz und assets/ sind öffentlich.
const PUBLIC = /^\/(login|api\/login|impressum|datenschutz|assets\/|favicon\.ico|healthz)/;

const TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.png': 'image/png',
  '.webp': 'image/webp',
  '.gif': 'image/gif',
  '.ico': 'image/x-icon',
  '.pdf': 'application/pdf',
  '.woff2': 'font/woff2',
};

// Header wie in vercel.json (noindex, solange die Seite passwortgeschützt ist)
const BASE_HEADERS = {
  'X-Robots-Tag': 'noindex, nofollow',
  'X-Content-Type-Options': 'nosniff',
};

function send(res, status, body, headers = {}) {
  res.writeHead(status, { ...BASE_HEADERS, ...headers });
  res.end(body);
}

async function isLoggedIn(req) {
  const password = process.env.SITE_PASSWORD;
  if (!password) return false;
  const cookie = (req.headers.cookie || '').split(/;\s*/).find((c) => c.startsWith(COOKIE + '='));
  const value = cookie ? cookie.slice(COOKIE.length + 1) : '';
  return value !== '' && safeEqual(value, await makeToken(password));
}

// Nur HTML-Dateien im Hauptordner und alles unter assets/ wird ausgeliefert,
// Quellcode, Rohdaten und Werkzeuge bleiben unerreichbar.
function resolveFile(pathname) {
  let p = pathname === '/' ? '/index.html' : pathname;
  if (!p.startsWith('/assets/') && !/^\/[\w.-]+$/.test(p)) return null;
  if (!p.startsWith('/assets/') && !p.endsWith('.html')) {
    if (p.includes('.')) return null;
    p += '.html'; // /impressum -> /impressum.html
  }
  const file = path.join(ROOT, p);
  if (!file.startsWith(ROOT + path.sep)) return null;
  return file;
}

async function handleLogin(req, res) {
  const chunks = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > 10_000) return send(res, 413, 'Zu groß');
    chunks.push(chunk);
  }
  const request = new Request(`http://${req.headers.host || 'localhost'}${req.url}`, {
    method: 'POST',
    headers: { 'content-type': req.headers['content-type'] || 'application/json' },
    body: Buffer.concat(chunks),
  });
  const response = await login(request);
  const headers = Object.fromEntries(response.headers);
  send(res, response.status, Buffer.from(await response.arrayBuffer()), headers);
}

const server = http.createServer(async (req, res) => {
  try {
    const url = new URL(req.url, 'http://localhost');
    let pathname;
    try {
      pathname = decodeURIComponent(url.pathname);
    } catch {
      return send(res, 400, 'Ungültige Adresse');
    }

    if (pathname === '/healthz') return send(res, 200, 'ok', { 'Content-Type': 'text/plain' });

    if (pathname === '/api/login') {
      if (req.method !== 'POST') return send(res, 405, 'Nur POST erlaubt', { Allow: 'POST' });
      return await handleLogin(req, res);
    }

    if (req.method !== 'GET' && req.method !== 'HEAD') {
      return send(res, 405, 'Methode nicht erlaubt', { Allow: 'GET, HEAD' });
    }

    if (!PUBLIC.test(pathname) && !(await isLoggedIn(req))) {
      const target = new URL('/login.html', 'http://localhost');
      if (pathname !== '/' || url.search) target.searchParams.set('next', pathname + url.search);
      return send(res, 302, '', { Location: target.pathname + target.search, 'Cache-Control': 'no-store' });
    }

    const file = resolveFile(pathname);
    const info = file && (await stat(file).catch(() => null));
    if (!info || !info.isFile()) return send(res, 404, 'Seite nicht gefunden', { 'Content-Type': 'text/plain; charset=utf-8' });

    const type = TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream';
    const cache = file.endsWith('.html') ? 'no-cache' : 'public, max-age=3600';
    const headers = { 'Content-Type': type, 'Content-Length': info.size, 'Cache-Control': cache };
    if (req.method === 'HEAD') return send(res, 200, undefined, headers);
    send(res, 200, await readFile(file), headers);
  } catch (err) {
    console.error(err);
    if (!res.headersSent) send(res, 500, 'Interner Fehler');
    else res.end();
  }
});

server.listen(PORT, '0.0.0.0', () => {
  console.log(`FWG-Website läuft auf Port ${PORT}`);
  if (!process.env.SITE_PASSWORD) console.warn('SITE_PASSWORD ist nicht gesetzt – alle geschützten Seiten bleiben gesperrt.');
});

for (const sig of ['SIGTERM', 'SIGINT']) process.on(sig, () => server.close(() => process.exit(0)));
