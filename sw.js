// Nät först, cache som reserv – så appen öppnas även utan nät och visar senaste kända läge.
// Cachenamnet innehåller byggstämpeln, så varje publicering ger en ny cache och de gamla rensas.
// Utan det kunde en kopia bli kvar hur länge som helst (appen satt fast på 26 nov 2026).
const C = 'modell-d-20261212115722';
const FILES = ['./', 'index.html', 'signal.json', 'spx.json', 'lib/backtest.json', 'manifest.webmanifest'];
self.addEventListener('install', (e) => { self.skipWaiting(); e.waitUntil(caches.open(C).then((c) => c.addAll(FILES)).catch(() => {})); });
self.addEventListener('activate', (e) => e.waitUntil(
  caches.keys().then((ks) => Promise.all(ks.filter((k) => k !== C).map((k) => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET') return;
  e.respondWith(fetch(e.request).then((r) => { const cp = r.clone(); caches.open(C).then((c) => c.put(e.request, cp)); return r; })
    .catch(() => caches.match(e.request, { ignoreSearch: true })));
});
