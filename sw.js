// Sri Hari Sattva Jnana: lets the app open without internet, for people who saved files offline.
// Pages always come from the website first. The kept copy is used only when the website cannot be reached.
const KEEP = 'sattva-app-1';
const LIBRARY = /^https:\/\/(www\.gstatic\.com\/firebasejs|cdnjs\.cloudflare\.com|cdn\.jsdelivr\.net|fonts\.googleapis\.com|fonts\.gstatic\.com)\//;
const pageKey = url => { const u = new URL(url); return u.origin + u.pathname; };
const isPage = url => { const u = new URL(url); return u.origin === location.origin && /(\/|\.html)$/.test(u.pathname); };
async function put(key, res) {
  const copy = res.redirected ? new Response(await res.clone().blob(), { headers: res.headers }) : res.clone();
  await (await caches.open(KEEP)).put(key, copy);
}
async function page(req) {
  const key = pageKey(req.url);
  let res = null, failed = null;
  try { res = await fetch(req); } catch (e) { failed = e; }
  if (res && res.ok) { await put(key, res).catch(() => {}); return res; }
  const old = await caches.match(key);
  if (old) return old;
  if (res) return res;
  throw failed;
}
async function library(url) {
  const old = await caches.match(url);
  if (old) return old;
  const res = await fetch(url, { mode: 'cors', credentials: 'omit' });
  if (res.ok) await put(url, res).catch(() => {});
  return res;
}
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('message', e => {
  const urls = (e.data && e.data.keep) || [];
  e.waitUntil(Promise.allSettled(urls.map(async u => {
    if (isPage(u)) { const res = await fetch(u); if (res.ok) await put(pageKey(u), res); }
    else if (LIBRARY.test(u)) await library(u);
  })));
});
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET') return;
  if (isPage(e.request.url)) e.respondWith(page(e.request));
  else if (LIBRARY.test(e.request.url)) e.respondWith(library(e.request.url));
});
// A notification was pressed: go to the open app, or open it.
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const d = e.notification.data || {};
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(list => {
    const app = list.find(c => c.frameType === 'top-level' && pageKey(c.url) === d.url);
    if (!app) return self.clients.openWindow(d.url || self.registration.scope);
    if (d.doubt || d.page) app.postMessage({ openDoubt: d.doubt, openPage: d.page });
    return app.focus();
  }));
});
