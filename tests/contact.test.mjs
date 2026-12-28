// Test für api/contact.php: startet PHP (eingebauter Server) und eine Attrappe der Resend-API.
// Aufruf: node --test tests/*.test.mjs   (braucht PHP mit curl-Erweiterung)
import test, { before, after } from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const PHP_PORT = 18081, PHP_PORT_NOKEY = 18082, MOCK_PORT = 18083, PHP_PORT_NOTO = 18084, PHP_PORT_GLOBAL = 18085;
const TO = 'vorstand@example.org', FROM = 'FWG Oelde Website <kontakt@example.org>';
const tmp = mkdtempSync(join(tmpdir(), 'fwg-test-'));
const procs = [];
let mock, resendCalls = [], resendStatus = 200;

function startPhp(port, env) {
  const p = spawn('php', ['-S', `127.0.0.1:${port}`, '-t', ROOT], { env: { ...process.env, TMPDIR: tmp, ...env }, stdio: 'ignore' });
  procs.push(p);
  return p;
}
const waitFor = async (port) => {
  for (let i = 0; i < 50; i++) {
    try { await new Promise((ok, no) => http.get({ port, host: '127.0.0.1', path: '/index.html' }, (r) => { r.resume(); ok(); }).on('error', no)); return; }
    catch { await new Promise((r) => setTimeout(r, 100)); }
  }
  throw new Error('PHP-Server startet nicht');
};

before(async () => {
  mock = http.createServer((req, res) => {
    let body = '';
    req.on('data', (c) => (body += c));
    req.on('end', () => {
      resendCalls.push({ headers: req.headers, body: JSON.parse(body) });
      res.writeHead(resendStatus, { 'Content-Type': 'application/json' }).end('{"id":"1"}');
    });
  }).listen(MOCK_PORT, '127.0.0.1');
  const mockUrl = `http://127.0.0.1:${MOCK_PORT}/emails`;
  startPhp(PHP_PORT, { RESEND_API_KEY: 're_test', RESEND_API_URL: mockUrl, CONTACT_TO: TO, CONTACT_FROM: FROM });
  startPhp(PHP_PORT_NOKEY, { RESEND_API_KEY: '', RESEND_API_URL: mockUrl, CONTACT_TO: TO, CONTACT_FROM: FROM });
  startPhp(PHP_PORT_NOTO, { RESEND_API_KEY: 're_test', RESEND_API_URL: mockUrl, CONTACT_TO: '', CONTACT_FROM: '' });
  startPhp(PHP_PORT_GLOBAL, { RESEND_API_KEY: 're_test', RESEND_API_URL: mockUrl, CONTACT_TO: 'to@example.org', CONTACT_FROM: 'Test <from@example.org>', CONTACT_MAX_GLOBAL_PER_HOUR: '2', TMPDIR: mkdtempSync(join(tmp, 'global-')) });
  await Promise.all([waitFor(PHP_PORT), waitFor(PHP_PORT_NOKEY), waitFor(PHP_PORT_NOTO), waitFor(PHP_PORT_GLOBAL)]);
});
after(() => { procs.forEach((p) => p.kill()); mock.close(); rmSync(tmp, { recursive: true, force: true }); });

let ipCounter = 0;
const nextIp = () => `203.0.113.${++ipCounter}`;
const valid = () => ({ form: 'kontakt', name: 'Erika Muster', email: 'erika@example.com', message: 'Hallo FWG, tolle Arbeit', privacy: '1', ts: String(Date.now() - 10000), website: '' });

function post(fields, { port = PHP_PORT, headers = {}, method = 'POST' } = {}) {
  return new Promise((ok, no) => {
    const data = new URLSearchParams(fields).toString();
    const req = http.request({ host: '127.0.0.1', port, path: '/api/contact.php', method, headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'Content-Length': Buffer.byteLength(data), 'X-Forwarded-For': nextIp(), ...headers } }, (res) => {
      let b = ''; res.on('data', (c) => (b += c)); res.on('end', () => ok({ status: res.statusCode, json: JSON.parse(b || '{}') }));
    });
    req.on('error', no); req.end(method === 'POST' ? data : undefined);
  });
}

test('gültige Nachricht geht an Resend und nutzt Antwortadresse des Absenders', async () => {
  resendCalls = []; resendStatus = 200;
  const r = await post(valid());
  assert.equal(r.status, 200); assert.equal(r.json.ok, true);
  assert.equal(resendCalls.length, 1);
  const c = resendCalls[0];
  assert.equal(c.headers.authorization, 'Bearer re_test');
  assert.deepEqual(c.body.to, [TO]);
  assert.equal(c.body.from, FROM);
  assert.equal(c.body.reply_to, 'erika@example.com');
  assert.match(c.body.subject, /Kontaktformular von Erika Muster/);
  assert.match(c.body.text, /Hallo FWG, tolle Arbeit/);
});

test('Mitmachen-Formular setzt Vor- und Nachname zusammen', async () => {
  resendCalls = [];
  const f = valid(); delete f.name; delete f.message;
  const r = await post({ ...f, form: 'mitmachen', vorname: 'Max', nachname: 'Beispiel', topic: 'Mitglied werden' });
  assert.equal(r.status, 200);
  assert.match(resendCalls[0].body.subject, /Anfrage Mitmachen von Max Beispiel/);
  assert.match(resendCalls[0].body.text, /Anliegen: Mitglied werden/);
});

test('Zeilenumbrüche im Namen landen nicht im Betreff, ungültige E-Mail wird abgelehnt', async () => {
  resendCalls = [];
  const r1 = await post({ ...valid(), name: 'Eve\r\nBcc: x@evil.de' });
  assert.equal(r1.status, 200);
  assert.ok(!resendCalls[0].body.subject.includes('\n'));
  assert.equal(resendCalls[0].body.reply_to, 'erika@example.com');
  resendCalls = [];
  const r2 = await post({ ...valid(), email: 'a@b.de\r\nBcc: x@evil.de' });
  assert.equal(r2.status, 422); assert.ok(r2.json.errors.email);
  assert.equal(resendCalls.length, 0);
});

test('Pflichtangaben: Datenschutz-Zustimmung, Nachricht, Name', async () => {
  const r = await post({ ...valid(), privacy: '', message: 'x', name: '' });
  assert.equal(r.status, 422);
  for (const k of ['privacy', 'message', 'name']) assert.ok(r.json.errors[k], k);
});

test('Bot-Schutz: zu schnell, Honeypot, fremde Herkunft, falsche Methode', async () => {
  resendCalls = [];
  assert.equal((await post({ ...valid(), ts: String(Date.now()) })).status, 400);
  const hp = await post({ ...valid(), website: 'http://spam.example' });
  assert.equal(hp.status, 200); // wird still geschluckt
  assert.equal((await post(valid(), { headers: { Origin: 'https://evil.example' } })).status, 403);
  assert.equal((await post({}, { method: 'GET' })).status, 405);
  assert.equal(resendCalls.length, 0);
});

test('Hinter dem Proxy: Origin mit https und eigenem Host ist erlaubt', async () => {
  resendCalls = [];
  const r = await post(valid(), { headers: { Host: 'www.fwg-oelde.de', Origin: 'https://www.fwg-oelde.de', 'X-Forwarded-Proto': 'https' } });
  assert.equal(r.status, 200);
  assert.equal(resendCalls.length, 1);
});

test('Rate-Limit zählt pro Client-IP (rechtester X-Forwarded-For-Eintrag), Fälschungen helfen nicht', async () => {
  const ip = '198.51.100.7';
  for (let i = 0; i < 5; i++) assert.equal((await post(valid(), { headers: { 'X-Forwarded-For': ip } })).status, 200);
  assert.equal((await post(valid(), { headers: { 'X-Forwarded-For': ip } })).status, 429);
  // Angreifer setzt links eine fremde IP, der Proxy hängt die echte rechts an
  assert.equal((await post(valid(), { headers: { 'X-Forwarded-For': `1.2.3.4, ${ip}` } })).status, 429);
  // andere Person ist nicht betroffen
  assert.equal((await post(valid(), { headers: { 'X-Forwarded-For': '198.51.100.8' } })).status, 200);
});

test('Fehler bei Resend ergibt 502 und verbraucht kein Kontingent', async () => {
  resendStatus = 500;
  const ip = '198.51.100.20';
  for (let i = 0; i < 7; i++) {
    const r = await post(valid(), { headers: { 'X-Forwarded-For': ip } });
    assert.equal(r.status, 502); assert.match(r.json.message, /später erneut/); assert.ok(!/@/.test(r.json.message), 'keine Mailadresse in der Meldung');
  }
  resendStatus = 200;
  assert.equal((await post(valid(), { headers: { 'X-Forwarded-For': ip } })).status, 200);
});

test('Ohne RESEND_API_KEY antwortet das Formular mit 503, ohne eine Mailadresse zu nennen', async () => {
  const r = await post(valid(), { port: PHP_PORT_NOKEY });
  assert.equal(r.status, 503); assert.match(r.json.message, /noch nicht eingerichtet/); assert.ok(!/@/.test(r.json.message));
});

test('Ohne CONTACT_TO und CONTACT_FROM wird nichts versendet (kein Standardempfänger)', async () => {
  resendCalls = [];
  const r = await post(valid(), { port: PHP_PORT_NOTO });
  assert.equal(r.status, 503); assert.match(r.json.message, /noch nicht eingerichtet/);
  assert.equal(resendCalls.length, 0);
});

test('Gesamtgrenze pro Stunde greift auch bei wechselnden IPs', async () => {
  for (const ip of ['203.0.113.1', '203.0.113.2']) assert.equal((await post(valid(), { port: PHP_PORT_GLOBAL, headers: { 'X-Forwarded-For': ip } })).status, 200);
  assert.equal((await post(valid(), { port: PHP_PORT_GLOBAL, headers: { 'X-Forwarded-For': '203.0.113.3' } })).status, 429);
});
