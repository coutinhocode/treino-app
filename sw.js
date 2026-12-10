// Offline support: serve the app shell from cache, refresh it in the background.
const CACHE = 'treino-v4';
const EXERCISE_IDS = [
  'lat-pulldown', 'chest-press', 't-bar-row', 'incline-press', 'lateral-raise', 'ab-crunch',
  'incline-curl', 'single-pushdown', 'wrist-curl', 'overhead-ext', 'shoulder-press',
  'leg-extension', 'back-extension', 'hamstring-curl', 'calf-raise', 'hip-adduction',
];
const ASSETS = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icons/icon-180.png',
  './icons/icon-192.png',
  './icons/icon-512.png',
  ...EXERCISE_IDS.flatMap(id => [`./img/${id}-0.jpg`, `./img/${id}-1.jpg`]),
];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;

  event.respondWith(
    caches.open(CACHE).then(async cache => {
      const key = req.mode === 'navigate' ? './index.html' : req;
      const cached = await cache.match(key, { ignoreSearch: true });
      const network = fetch(req)
        .then(res => {
          if (res && res.ok) cache.put(key, res.clone());
          return res;
        })
        .catch(() => null);
      if (cached) {
        event.waitUntil(network);
        return cached;
      }
      return (await network) || new Response('Offline', { status: 503 });
    })
  );
});
