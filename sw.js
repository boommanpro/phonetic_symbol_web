// 英语音标学习 · Service Worker
//
// 页面外壳（HTML、样式、脚本、字体、数据）在安装时预先缓存，断网也能打开。
// 发音和口型视频第一次播放后留在缓存里；页脚的「缓存全部发音」可以把它们一次备齐。
// 发布新版本时改 VERSION，旧缓存会被整个换掉。
//
// 这个文件不能用 ES 模块（注册时没有写 type: 'module'），也不依赖任何其它文件。

const VERSION = 'v1.5.0';
const SHELL = `shell-${VERSION}`;
const MEDIA = `media-${VERSION}`;

// 必须和仓库里的文件一致：scripts/validate_data.py 会逐个检查
const SHELL_FILES = [
  './',
  'manifest.webmanifest',
  'css/style.css',
  'js/app.js',
  'js/audio.js',
  'js/data.js',
  'js/detail.js',
  'js/learn.js',
  'js/mastered.js',
  'js/offline.js',
  'js/quiz.js',
  'js/search.js',
  'js/stars.js',
  'js/store.js',
  'js/theme.js',
  'js/ui.js',
  'data/symbols.json',
  'fonts/noto-ipa-greek.woff2',
  'fonts/noto-ipa-latin-ext.woff2',
  'fonts/noto-ipa-latin.woff2',
  'docs/logo-256.png',
  'docs/favicon.svg',
  'docs/favicon-32x32.png',
  'docs/favicon-16x16.png',
  'docs/apple-touch-icon.png',
  'docs/icon-192.png',
  'docs/icon-512.png',
  'docs/icon-maskable-512.png',
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(SHELL)
      .then(cache => cache.addAll(SHELL_FILES))
      .then(() => self.skipWaiting())       // 立刻接管，第一次打开之后就能离线
  );
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== SHELL && k !== MEDIA).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

const isMedia = url => /\.(mp3|webm|mp4)$/.test(url.pathname);

self.addEventListener('fetch', event => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== location.origin) return;         // 只管自己站内的文件

  if (req.mode === 'navigate') {                      // 打开页面：先上网拿最新的，断网就用上次的
    event.respondWith(networkFirst(req));
    return;
  }
  if (isMedia(url)) {                                 // 发音和视频：有缓存就直接用
    if (req.headers.has('range')) event.waitUntil(cacheWhole(req.url));   // Safari 一上来只要一小段，另外把整个文件存好
    event.respondWith(mediaFirst(req));
    return;
  }
  event.respondWith(staleWhileRevalidate(req));       // 样式、脚本、字体、数据：先用旧的，同时更新
});

async function networkFirst(req) {
  const cache = await caches.open(SHELL);
  try {
    const res = await fetch(req);
    if (res.ok) cache.put(req, res.clone()).catch(() => {});
    return res;
  } catch (err) {
    return (await cache.match(req, { ignoreSearch: true })) || (await cache.match('./')) || offlinePage();
  }
}

async function mediaFirst(req) {
  const cache = await caches.open(MEDIA);
  const hit = await cache.match(req.url);
  if (hit) return slice(req, hit);
  const res = await fetch(req);
  if (res.status !== 200) return res;                      // 分段响应（206）不能存
  const stored = cache.put(req.url, res.clone()).catch(() => {});
  // 播放器的请求拿到响应头就开始播，缓存在后台写。页脚「缓存全部」的请求带 cache: 'reload'，
  // 页面按缓存里的文件计数，所以要等写完再回复
  if (req.cache === 'reload') await stored;
  return res;
}

async function cacheWhole(url) {
  const cache = await caches.open(MEDIA);
  if (await cache.match(url)) return;
  const res = await fetch(url, { cache: 'reload' });
  if (res.status === 200) await cache.put(url, res);
}

// 缓存里是整个文件；浏览器要「第几到第几字节」时，从里面切一段出来
async function slice(req, res) {
  const range = req.headers.get('range');
  if (!range) return res;
  const buf = await res.arrayBuffer();
  const total = buf.byteLength;
  const m = /^bytes=(\d*)-(\d*)$/.exec(range.trim());
  if (!m) return new Response(buf, { status: 200, headers: res.headers });
  let start;
  let end = total - 1;
  if (m[1]) {
    start = Number(m[1]);
    if (m[2]) end = Math.min(Number(m[2]), end);
  } else {
    start = Math.max(0, total - Number(m[2]));
  }
  if (start > end || start >= total) return new Response(null, { status: 416, headers: { 'content-range': `bytes */${total}` } });
  const headers = new Headers(res.headers);
  headers.set('content-range', `bytes ${start}-${end}/${total}`);
  headers.set('content-length', String(end - start + 1));
  headers.set('accept-ranges', 'bytes');
  return new Response(buf.slice(start, end + 1), { status: 206, headers });
}

async function staleWhileRevalidate(req) {
  const cache = await caches.open(SHELL);
  const hit = await cache.match(req, { ignoreSearch: true });
  const network = fetch(req)
    .then(res => {
      if (res.ok) cache.put(req, res.clone()).catch(() => {});
      return res;
    })
    .catch(() => null);
  return hit || (await network) || Response.error();
}

function offlinePage() {
  return new Response(
    '<!DOCTYPE html><html lang="zh-CN"><meta charset="utf-8"><title>断网了</title>'
    + '<body style="font:16px/1.6 system-ui,sans-serif;max-width:34rem;margin:15vh auto;padding:0 1.5rem;color:#171a26">'
    + '<h1 style="font-size:22px">还没有缓存这个页面</h1>'
    + '<p>英语音标学习需要联网打开一次，之后断网也能用。请连上网络后再试。</p></body></html>',
    { headers: { 'content-type': 'text/html; charset=utf-8' } });
}
