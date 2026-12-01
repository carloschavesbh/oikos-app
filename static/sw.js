const CACHE_NAME = 'oikos-static-v3';
const STATIC_URLS = [
  '/manifest.json',
  '/static/app-icon.png',
  '/static/icon-192.png',
  '/static/icon-512.png'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => cache.addAll(STATIC_URLS))
  );
  self.skipWaiting();
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys => Promise.all(
      keys.filter(k => k !== CACHE_NAME).map(k => caches.delete(k))
    ))
  );
  self.clients.claim();
});

self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return;
  const url = new URL(event.request.url);
  const ehStatic = url.pathname.startsWith('/static/') || url.pathname === '/manifest.json';

  if (!ehStatic) {
    // Rede sempre para páginas HTML e /api/* (nunca servir dado financeiro velho do cache)
    event.respondWith(fetch(event.request));
    return;
  }

  // Estáticos: rede primeiro com fallback de cache versionado
  event.respondWith(
    fetch(event.request)
      .then(response => {
        if (response && response.status === 200) {
          const clone = response.clone();
          caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
        }
        return response;
      })
      .catch(() => caches.match(event.request))
  );
});
