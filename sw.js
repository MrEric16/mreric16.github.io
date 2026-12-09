// Service worker for Mr Eric's Lounge — caches the app shell so it still opens with no signal.
// Live data (weather, on-this-day, news links, videos) still needs a connection — the app
// already shows a "couldn't load" message gracefully in those spots when offline.
//
// STRATEGY: network-first, cache as fallback. This matters — cache-first would mean every
// push takes an extra reload to actually show up, since the stale cached copy would always
// win on the first load after a change. Network-first means you always get the latest push
// immediately when there's a connection; the cache only kicks in when there's genuinely none.

const CACHE_NAME = 'erics-lounge-v237';
const SHELL_FILES = [
  './',
  './index.html',
  './vocabulary.html',
  './book.html',
  './board.html',
  './board.js',
  './books/academic-vocabulary-book2.pdf',
  './books/academic-vocabulary-book1.pdf',
  './lib/pdfjs/pdf.min.js',
  './lib/pdfjs/pdf.worker.min.js',
  './grammar.html',
  './connections.html',
  './spellingbee.html',
  './writing.html',
  './contrast-guard.js',
  './navbar.js',
  './me-theme.js',
  './sounds/me-monkey-1.mp3',
  './sounds/me-monkey-2.mp3',
  './sounds/me-monkey-3.mp3',
  './sounds/me-monkey-4.mp3',
  './sounds/me-monkey-5.mp3',
  './sounds/me-monkey-6.mp3',
  './sounds/me-donkey-1.mp3',
  './sounds/me-donkey-2.mp3',
  './sounds/me-donkey-3.mp3',
  './sounds/me-donkey-4.mp3',
  './sounds/me-donkey-5.mp3',
  './sounds/me-monkey-7.mp3',
  './sounds/me-monkey-8.mp3',
  './sounds/me-monkey-9.mp3',
  './sounds/me-monkey-10.mp3',
  './sounds/me-monkey-11.mp3',
  './sounds/me-monkey-12.mp3',
  './sounds/me-monkey-13.mp3',
  './sounds/me-monkey-14.mp3',
  './sounds/me-monkey-15.mp3',
  './sounds/me-monkey-16.mp3',
  './sounds/me-monkey-17.mp3',
  './sounds/me-monkey-18.mp3',
  './sounds/me-donkey-6.mp3',
  './sounds/me-donkey-7.mp3',
  './sounds/me-donkey-8.mp3',
  './sounds/me-donkey-9.mp3',
  './sounds/me-donkey-10.mp3',
  './sounds/me-donkey-11.mp3',
  './sounds/me-donkey-12.mp3',
  './writing-hub.html',
  './writing-models.html',
  './writing-band9.html',
  './mocktimer.html',
  './speaking-timer.html',
  './namewheel.html',
  './headsortails.html',
  './calculator.html',
  './collocations.html',
  './wordforms.html',
  './speaking.html',
  './safina.html',
  './languages.html',
  './lib/hanzi/hanzi-writer.min.js',
  './lib/stroke-trace.js',
  './listening.html',
  './tashkent-today.html',
  './lounge-core.js',
  './backnav.js',
  './presence.js',
  './theme-pages.css',
  './manifest.json',
  './icon-192.png',
  './icon-512.png',
];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => {
      // Heavy files (books, pdf.js, sounds) are cached in the background so a phone on mobile data is not
      // choked by a multi-MB install while it is still downloading the page itself.
      const heavy = (f) => /^\.\/(books|lib\/pdfjs|sounds)\//.test(f);
      SHELL_FILES.filter(heavy).forEach((f) => { cache.add(f).catch(() => {}); });
      return Promise.all(SHELL_FILES.filter((f) => !heavy(f)).map((f) => cache.add(f).catch(() => {})));
    })
  );
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((names) =>
      Promise.all(names.filter((n) => n !== CACHE_NAME && n !== 'erics-lounge-v4').map((n) => caches.delete(n)))
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;

  const url = new URL(req.url);
  const isShellFile = url.origin === self.location.origin;

  if (isShellFile) {
    // Same freshness as before (always checked with the server), but without throwing away the
    // browser's saved copy: pages and data files are revalidated (a tiny "unchanged" reply when
    // nothing moved, instead of re-downloading the whole file); images and audio may reuse the
    // browser cache. version.json stays strictly no-store - it is the update detector.
    const isVersion = url.pathname.endsWith('/version.json');
    const isMedia = /\.(png|jpe?g|gif|webp|svg|ico|mp3|m4a|ogg|wav|woff2?)$/i.test(url.pathname);
    // Grammar data is versioned by ?v=, so the browser's own copy is always right: reuse it.
    const isGrammarData = url.pathname.indexOf('/data/grammar/') !== -1;
    const mode = isVersion ? 'no-store' : ((isMedia || isGrammarData) ? 'default' : 'no-cache');
    // Network-first, but never wait longer than SLOW_MS for it: on a slow link the saved copy is shown and the
    // network request keeps going in the background to refresh the cache for next time.
    const SLOW_MS = 1500;
    const fromCache = () => caches.match(req, { ignoreSearch: true });
    const net = fetch(req, { cache: mode }).then((res) => {
      if (res && res.status === 200 && !req.headers.has('range')) {
        const copy = res.clone();
        caches.open(CACHE_NAME).then((cache) => cache.put(req, copy));
      }
      return res;
    });
    const canRace = !isVersion && !req.headers.has('range');
    event.respondWith(
      (canRace
        ? Promise.race([
            net,
            new Promise((resolve) => setTimeout(resolve, SLOW_MS)).then(() => fromCache().then((hit) => hit || net)),
          ])
        : net
      ).catch(() =>
        fromCache().then((hit) =>
          hit || (req.mode === 'navigate' ? caches.match('./index.html', { ignoreSearch: true }) : undefined)
        )
      )
    );
    event.waitUntil(net.catch(() => {}));
  }
  // Everything else (weather API, Wikipedia, YouTube, news sites) — just let it
  // hit the network normally. No point caching data that changes every visit.
});
