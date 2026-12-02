// Checks the deployed site in a real headless Chromium through the DevTools protocol.
// Node 22+ only (built-in WebSocket and fetch), no packages. Browser and flags come from tools/browser.py.
//
//   node tests/live_check.mjs [https://yeraliyeva-anel-kbtu.wuaze.com]
//
// Results: docs/evidence/live-check.txt, screenshots: docs/evidence/deployed-*.png
import { spawn, execFileSync } from 'node:child_process';
import { mkdtempSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const BASE = (process.argv[2] || 'https://yeraliyeva-anel-kbtu.wuaze.com').replace(/\/$/, '');
const HOST = new URL(BASE).host;
const ISSUES = 'https://github.com/yeraliyeva/tsis01-24B031020/issues/new';
const PAGES = ['index', 'about', 'activities', 'projects', 'contact'];
const LANGS = ['kk', 'ru', 'en'];
const EVIDENCE = 'docs/evidence/';
const PORT = 9300 + Math.floor(Math.random() * 500);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const results = [];
function check(id, name, ok, detail = '') {
  results.push(`${ok ? 'PASS' : 'FAIL'}  ${id.padEnd(5)}  ${name}${ok || !detail ? '' : ' -- ' + detail}`);
}
const info = (id, name, detail) => results.push(`INFO  ${id.padEnd(5)}  ${name} -- ${detail}`);

// ---- start Chromium (headless, throw-away profile) and connect ----
const profile = mkdtempSync(join(tmpdir(), 'live-check-'));
const [bin, ...args] = JSON.parse(execFileSync('python3',
  ['tools/browser.py', profile, `--remote-debugging-port=${PORT}`, 'about:blank'], { encoding: 'utf8' }));
const chrome = spawn(bin, args, { stdio: 'ignore' });
let wsUrl;
for (let i = 0; i < 50 && !wsUrl; i++) {
  await sleep(200);
  try { wsUrl = (await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json()).webSocketDebuggerUrl; } catch { /* not up yet */ }
}
const ws = new WebSocket(wsUrl);
await new Promise((r) => ws.addEventListener('open', r));
let nextId = 0;
const pending = new Map();
const events = [];
ws.addEventListener('message', (e) => {
  const m = JSON.parse(e.data);
  if (m.id && pending.has(m.id)) {
    const { resolve, reject } = pending.get(m.id);
    pending.delete(m.id);
    m.error ? reject(new Error(m.error.message)) : resolve(m.result);
  } else events.push(m);
});
const send = (method, params = {}, sessionId) => new Promise((resolve, reject) => {
  const id = ++nextId;
  pending.set(id, { resolve, reject });
  ws.send(JSON.stringify({ id, method, params, sessionId }));
});
const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
const S = (method, params) => send(method, params, sessionId);
for (const domain of ['Page', 'Network', 'Runtime', 'Log']) await S(domain + '.enable');
await S('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });

const js = async (expression) => (await S('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })).result.value;
async function desktop() { await S('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false }); }
async function mobile() { await S('Emulation.setDeviceMetricsOverride', { width: 375, height: 812, deviceScaleFactor: 2, mobile: true }); }

// Opens a URL and waits until the real page (not the host's anti-bot page) has run i18n.js.
async function goto(url) {
  const from = events.length;
  await S('Page.navigate', { url });
  for (let i = 0; i < 100; i++) {
    await sleep(200);
    if (await js("document.readyState === 'complete' && !!window.STRINGS && document.querySelector('[data-lang][aria-pressed=\"true\"]') !== null").catch(() => false)) break;
  }
  await sleep(300);
  return events.slice(from);
}
const docResponse = (evs) => evs.filter((e) => e.method === 'Network.responseReceived' && e.params.type === 'Document').map((e) => e.params.response).pop();
async function shot(name) {
  const { data } = await S('Page.captureScreenshot', { format: 'png' });
  writeFileSync(EVIDENCE + name + '.png', Buffer.from(data, 'base64'));
}

// ---- D-T1: HTTP -> HTTPS, certificate, anti-bot cookie ----
await desktop();
let evs = await goto(`http://${HOST}/`);
const hops = evs.filter((e) => e.method === 'Network.requestWillBeSent' && e.params.type === 'Document')
  .map((e) => (e.params.redirectResponse ? e.params.redirectResponse.status + ' -> ' : '') + e.params.request.url);
info('D-T1', 'document requests for http://' + HOST + '/', hops.join(' | '));
const finalUrl = await js('location.href');
check('D-T1', 'http:// ends on https://', finalUrl.startsWith('https://'), finalUrl);
const sec = (docResponse(evs) || {}).securityDetails;
if (sec) {
  info('D-T1', 'certificate', `${sec.protocol}, subject ${sec.subjectName}, issuer ${sec.issuer}, valid to ${new Date(sec.validTo * 1000).toISOString().slice(0, 10)}`);
  check('D-T1', 'certificate is valid now and matches the host',
    sec.validTo * 1000 > Date.now() && sec.sanList.some((n) => n === HOST || (n.startsWith('*.') && HOST.endsWith(n.slice(1)))), sec.sanList.join(','));
} else check('D-T1', 'certificate details available', false, 'no securityDetails');
check('D-T1', 'host added ?i=1 on the first visit (anti-bot check)', hops.some((u) => u.includes('i=1')), hops.join(' | '));
const jar = (await S('Network.getCookies', { urls: [BASE + '/'] })).cookies;
const cookies = jar.map((c) => c.name);
info('D-T1', 'cookies set for the site', cookies.join(', ') || 'none');
// Chrome upgrades http:// by itself (internal 307 "HttpsUpgrades"), so ask the server directly,
// with the anti-bot cookie the browser just earned (without it the host drops the connection).
const userAgent = await js('navigator.userAgent');
const plain = await fetch(`http://${HOST}/about.html`, { redirect: 'manual',
  headers: { cookie: jar.map((c) => c.name + '=' + c.value).join('; '), 'user-agent': userAgent } })
  .then((r) => ({ status: r.status, location: r.headers.get('location') })).catch((e) => ({ status: 'error ' + e.message }));
check('D-T1', 'the server itself answers http:// with a 301 to https://',
  plain.status === 301 && String(plain.location).startsWith(`https://${HOST}/`), JSON.stringify(plain));

// ---- D-T2/D-T3/D-T4: every page, every language, desktop ----
const all = [];
for (const page of [...PAGES, 'nope-does-not-exist']) {
  for (const lang of LANGS) {
    evs = await goto(`${BASE}/${page}.html?lang=${lang}`);
    all.push(...evs);
    const state = await js(`(() => {
      const key = 'page.' + document.body.dataset.page + '.title';
      const empty = [...document.querySelectorAll('[data-i18n]')].filter((e) => e.offsetParent && !e.textContent.trim()).length;
      return { lang: document.documentElement.lang, titleOk: document.title === STRINGS['${lang}'][key], empty,
               facts: document.body.innerText.includes('[[FACT'), kazakh: /[әғқңөұүһі]/.test(document.body.innerText),
               overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth };
    })()`);
    const label = `${page}.html ${lang} 1280px`;
    check('D-T4', label + ': <html lang> and translated title',
      state.lang === lang && state.titleOk, JSON.stringify(state));
    check('D-T4', label + ': no empty text, no placeholders', state.empty === 0 && !state.facts, JSON.stringify(state));
    if (lang === 'kk') check('D-T4', label + ': Kazakh letters present in the page text', state.kazakh);
    check('D-T5', label + ': no horizontal scrolling', !state.overflow);
    if (page === 'index' && lang === 'kk') await shot('deployed-home-kk-desktop');
    if (page === 'about' && lang === 'ru') await shot('deployed-about-ru-desktop');
    if (page === 'projects' && lang === 'en') await shot('deployed-projects-en-desktop');
    if (page === 'nope-does-not-exist' && lang === 'kk') await shot('deployed-404-kk-desktop');
  }
}
const responses = all.filter((e) => e.method === 'Network.responseReceived').map((e) => e.params.response);
const broken = responses.filter((r) => r.status >= 400 && !r.url.includes('nope-does-not-exist'));
check('D-T2', `all assets load (${new Set(responses.map((r) => r.url.split('?')[0])).size} distinct URLs)`, broken.length === 0,
  broken.map((r) => r.status + ' ' + r.url).join(', '));
const external = [...new Set(responses.map((r) => new URL(r.url).host).filter((h) => h !== HOST))];
check('D-T2', 'no requests to other hosts', external.length === 0, external.join(', '));
check('D-T2', 'no http:// requests', !responses.some((r) => r.url.startsWith('http://')),
  responses.filter((r) => r.url.startsWith('http://')).map((r) => r.url).join(', '));

// ---- D-T3: headers and console ----
evs = await goto(`${BASE}/index.html?lang=en`);
const headers = Object.fromEntries(Object.entries((docResponse(evs) || {}).headers || {}).map(([k, v]) => [k.toLowerCase(), v]));
for (const name of ['content-security-policy', 'x-content-type-options', 'referrer-policy']) {
  check('D-T3', 'header ' + name, !!headers[name], 'missing');
}
info('D-T3', 'server', headers.server || '?');
const problems = events.filter((e) => (e.method === 'Log.entryAdded' && e.params.entry.level === 'error') || e.method === 'Runtime.exceptionThrown')
  .map((e) => e.params.entry ? e.params.entry.text + ' ' + (e.params.entry.url || '') : e.params.exceptionDetails.text);
check('D-T3', 'no console errors or CSP violations on any page', problems.filter((p) => !p.includes('nope-does-not-exist')).length === 0,
  [...new Set(problems)].join(' | '));

// ---- D-T5: mobile menu, 375 px ----
await mobile();
for (const page of PAGES) {
  for (const lang of LANGS) {
    await goto(`${BASE}/${page}.html?lang=${lang}`);
    const before = await js(`({ menu: getComputedStyle(document.querySelector('[data-testid="menu"]')).display !== 'none',
      navHidden: document.querySelector('#site-menu').offsetParent === null,
      overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth })`);
    await js(`document.querySelector('[data-testid="menu"]').click()`);
    await sleep(150);
    const after = await js(`({ expanded: document.querySelector('[data-testid="menu"]').getAttribute('aria-expanded'),
      links: [...document.querySelectorAll('nav a')].filter((a) => a.offsetParent).length,
      overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth })`);
    check('D-T5', `${page}.html ${lang} 375px: menu button shown, nav folded, opens with 5 links, no sideways scroll`,
      before.menu && before.navHidden && !before.overflow && after.expanded === 'true' && after.links === 5 && !after.overflow,
      JSON.stringify({ before, after }));
    if (page === 'index' && lang === 'ru') await shot('deployed-home-ru-375-menu');
    if (page === 'activities' && lang === 'kk') { await js(`document.querySelector('[data-testid="menu"]').click()`); await shot('deployed-activities-kk-375'); }
  }
}

// ---- AC-02 on the live site: language kept when following a link ----
await desktop();
await goto(`${BASE}/index.html?lang=en`);
await js(`document.querySelector('[data-testid="lang-kk"]').click()`);
await sleep(200);
await js(`document.querySelector('nav a[href^="projects.html"]').click()`);
await sleep(2500);
check('D-T4', 'KK chosen on Home, Projects opened from the menu is Kazakh', (await js('document.documentElement.lang')) === 'kk');

// ---- D-T6: contact form ----
await mobile();
await goto(`${BASE}/contact.html?lang=ru`);
await js(`window.__opened = []; window.open = (u, t, f) => { window.__opened.push([u, t, f]); return null; }`);
await js(`document.querySelector('#contact-form [type="submit"]').click()`);
await sleep(200);
const err = await js(`[document.getElementById('message-error').textContent, STRINGS.ru['error.message.required'], window.__opened.length]`);
check('D-T6', 'empty form (RU): Russian error, nothing opened', err[0] === err[1] && err[2] === 0, JSON.stringify(err));
await shot('deployed-contact-ru-375-error');
await js(`document.getElementById('name').value = 'Test'; document.getElementById('message').value = 'Сәлем! 1 & 2';
  document.querySelector('#contact-form [type="submit"]').click()`);
await sleep(200);
const opened = await js('window.__opened');
check('D-T6', 'valid form opens one pre-filled GitHub issue link in a new tab with noopener',
  opened.length === 1 && opened[0][0].startsWith(ISSUES + '?title=') && opened[0][1] === '_blank' && /noopener/.test(opened[0][2]), JSON.stringify(opened));
// The issues list is 404 both when the repository is missing and when Issues are switched off.
const repo = await fetch(ISSUES.replace('/new', ''), { redirect: 'follow' }).then((r) => r.status).catch((e) => 'error ' + e.message);
check('D-T6', 'the GitHub repository behind the issue link exists and has Issues enabled', repo === 200, ISSUES.replace('/new', '') + ' answered ' + repo);

// ---- D-T7: 404 pages ----
await desktop();
for (const path of ['/nope-does-not-exist.html', '/a/b/c']) {
  evs = await goto(`${BASE}${path}?lang=ru`);
  const status = (docResponse(evs) || {}).status;
  const page = await js(`({ page: document.body.dataset.page, styled: getComputedStyle(document.body).backgroundColor, title: document.title })`);
  check('D-T7', `${path}: status 404 and the translated, styled 404 page`,
    status === 404 && page.page === 'notfound' && page.styled !== 'rgba(0, 0, 0, 0)', JSON.stringify({ status, ...page }));
}

// ---- D-T8: no directory listing ----
for (const dir of ['/js/', '/css/', '/i18n/']) {
  evs = await goto(`${BASE}${dir}`);
  const status = (docResponse(evs) || {}).status;
  const listing = await js(`document.body.innerText.includes('Index of')`);
  check('D-T8', `${dir} does not list files`, !listing, `status ${status}, listing shown`);
  info('D-T8', `${dir} status`, String(status));
}

ws.close();
chrome.kill();
await new Promise((r) => chrome.once('exit', r));
try { rmSync(profile, { recursive: true, force: true }); } catch { /* Chrome may still be closing files */ }
const pass = results.filter((r) => r.startsWith('PASS')).length;
const fail = results.filter((r) => r.startsWith('FAIL')).length;
const report = [`Live check of ${BASE}, ${new Date().toISOString().slice(0, 16).replace('T', ' ')} UTC`, '', ...results, '',
  `${pass} passed, ${fail} failed`].join('\n') + '\n';
writeFileSync(EVIDENCE + 'live-check.txt', report);
process.stdout.write(report);
process.exit(fail ? 1 : 0);
