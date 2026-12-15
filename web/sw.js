// پوسته‌ی برنامه هنگام نصب ذخیره می‌شود؛ داده‌ی سوره‌ها با دکمه‌ی «ذخیره برای آفلاین» در nry-data-v1.
const SHELL = 'nry-shell-v2';
const FILES = ['./', 'index.html', 'style.css', 'app.js', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png', 'data/index.json',
  'fonts/amiri_quran.ttf', 'fonts/noto_naskh_arabic_regular.ttf', 'fonts/vazirmatn_regular.ttf', 'fonts/vazirmatn_bold.ttf'];
self.addEventListener('install', e => { e.waitUntil(caches.open(SHELL).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('nry-shell') && k !== SHELL).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  const shell = !u.pathname.includes('/data/s');
  e.respondWith((async () => {
    const hit = await caches.match(e.request, { ignoreSearch: true });
    if (hit) {
      if (shell) e.waitUntil(fetch(e.request).then(r => r.ok && caches.open(SHELL).then(c => c.put(e.request, r))).catch(() => {}));
      return hit;
    }
    const r = await fetch(e.request);
    if (r.ok) { const c = await caches.open(shell ? SHELL : 'nry-data-v1'); c.put(e.request, r.clone()); }
    return r;
  })());
});
