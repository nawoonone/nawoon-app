/* 나운명리 PWA — Service Worker (오프라인 캐시)
 *
 * - install: 핵심 파일을 미리 캐시(precache)하고 곧바로 대기 해제(skipWaiting)
 * - activate: 이전 버전 캐시를 지우고 열려 있는 페이지를 새 버전으로 인계(clients.claim)
 * - fetch: 같은 출처(same-origin)의 GET 요청만 cache-first 로 처리
 *          캐시에 없으면 네트워크 → 그래도 안 되면 저장된 index.html → 503
 * - 외부 도메인(다른 origin) 요청은 손대지 않습니다.
 *
 * CACHE_NAME 뒤의 10자리 해시는 build_pwa.py 가 index.html 내용 기준으로
 * 자동 갱신합니다. (페이지가 바뀌면 새 캐시 이름 → 새 버전 자동 활성화)
 */
const CACHE_NAME = 'nawoon-pwa-988b763cf0';
const PRECACHE_URLS = [
  './',
  './index.html',
  './manifest.webmanifest',
  './icon-192.png',
  './icon-512.png',
  './apple-touch-icon.png',
  './nawoon_mark.png'
];
const SCOPE_PATH = new URL(self.registration.scope).pathname;

self.addEventListener('install', function (event) {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(function (cache) {
        return cache.addAll(PRECACHE_URLS.map(function (url) {
          return new Request(url, { cache: 'reload' });
        }));
      })
      .then(function () {
        return self.skipWaiting();
      })
  );
});

self.addEventListener('activate', function (event) {
  event.waitUntil(
    caches.keys()
      .then(function (keys) {
        return Promise.all(keys.filter(function (key) {
          return key.indexOf('nawoon-pwa-') === 0 && key !== CACHE_NAME;
        }).map(function (key) {
          return caches.delete(key);
        }));
      })
      .then(function () {
        return self.clients.claim();
      })
  );
});

self.addEventListener('message', function (event) {
  if (event.data === 'SKIP_WAITING') self.skipWaiting();
});

self.addEventListener('fetch', function (event) {
  var req = event.request;
  if (req.method !== 'GET') return;

  var url = new URL(req.url);
  /* 외부 도메인 요청은 브라우저 기본 동작에 맡깁니다. */
  if (url.origin !== self.location.origin) return;
  if (url.protocol !== 'http:' && url.protocol !== 'https:') return;
  if (url.pathname.indexOf(SCOPE_PATH) !== 0) return;

  event.respondWith(handleRequest(req));
});

async function handleRequest(req) {
  var cache = await caches.open(CACHE_NAME);
  var isNavigate = req.mode === 'navigate';

  var cached = await cache.match(req, { ignoreSearch: isNavigate });
  if (cached) return cached;

  try {
    var res = await fetch(req);
    if (res && res.ok && res.type === 'basic') {
      cache.put(req, res.clone());
    }
    return res;
  } catch (e) {
    if (isNavigate) {
      var fallback = await cache.match('./index.html');
      if (fallback) return fallback;
    }
    return new Response('오프라인 상태입니다. 인터넷에 연결된 뒤 다시 열어 주세요.', {
      status: 503,
      headers: { 'Content-Type': 'text/plain; charset=utf-8' }
    });
  }
}
