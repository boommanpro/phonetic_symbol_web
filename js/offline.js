// 离线可用。
// sw.js 把页面外壳预先缓存好，发音和口型视频听过、看过一次就留在本机。
// 这里负责注册它、有新版本时提示刷新，以及页脚那两个「全部缓存」的按钮。

import { toast } from './ui.js';
import { player } from './audio.js';

const supported = 'serviceWorker' in navigator && 'caches' in window && location.protocol !== 'file:';
const KINDS = { audio: '个发音', video: '个口型视频' };

export function initOffline(model) {
  const statusEls = [...document.querySelectorAll('[data-offstatus]')];
  const buttons = [...document.querySelectorAll('[data-offline]')];
  if (!supported) {
    statusEls.forEach(el => { el.textContent = '当前地址不能离线缓存（需要 HTTPS 或 localhost）'; });
    buttons.forEach(b => { b.hidden = true; });
    return { supported: false };
  }

  // 只缓存浏览器自己会用的那一种音频格式
  const urlsOf = kind => (kind === 'video'
    ? model.symbols.map(s => player.videoUrl(s.id))
    : [...model.symbols.map(s => `audio/phonetic-${s.id}.${player.ext}`), ...model.used.map(w => `audio/word-${w}.${player.ext}`)]);
  const isCached = url => caches.match(url).then(hit => !!hit);
  // 以缓存里的为准：写进去了才算数。sw.js 对这些请求是写完才回复；万一没有，稍等再看，最多等 2 秒
  async function lands(url) {
    for (let i = 0; i < 5; i++) {
      if (await isCached(url)) return true;
      await new Promise(resolve => setTimeout(resolve, 400));
    }
    return false;
  }

  async function refreshStatus() {
    for (const kind of Object.keys(KINDS)) {
      const list = urlsOf(kind);
      const hits = await Promise.all(list.map(isCached));
      const n = hits.filter(Boolean).length;
      statusEls.filter(el => el.dataset.offstatus === kind)
        .forEach(el => { el.textContent = `已缓存 ${n} / ${list.length}`; });
    }
  }

  // 页面归 sw.js 管之后，它发出的请求才会经过 sw.js 被缓存下来
  function whenControlled() {
    if (navigator.serviceWorker.controller) return Promise.resolve();
    return new Promise(resolve => navigator.serviceWorker.addEventListener('controllerchange', resolve, { once: true }));
  }

  let running = null;
  function cacheAll(kind, button) {
    if (running) return running;
    const label = button.textContent;
    running = (async () => {
      button.disabled = true;
      let done = 0;
      let list = [];
      try {
        await navigator.serviceWorker.ready;
        await whenControlled();
        list = urlsOf(kind);
        for (let i = 0; i < list.length; i += 4) {           // 一次四条，不抢带宽
          const results = await Promise.all(list.slice(i, i + 4).map(async url => {
            if (await isCached(url)) return true;
            const res = await fetch(url, { cache: 'reload' });
            return res.ok && lands(url);
          }));
          done += results.filter(Boolean).length;
          button.textContent = `正在缓存 ${done} / ${list.length}`;
        }
        toast(done === list.length ? `全部 ${list.length} ${KINDS[kind]}已缓存，断网也能用` : `缓存了 ${done} / ${list.length} ${KINDS[kind]}，其余的没有取到`,
              { iconName: done === list.length ? 'check' : 'warn' });
      } catch (err) {
        toast('缓存中断了，检查网络后再试一次', { iconName: 'warn' });
      } finally {
        button.disabled = false;
        button.textContent = label;
        await refreshStatus();
        setTimeout(refreshStatus, 1500);           // 稍后再数一遍，以防最后几条还没落盘
      }
    })();
    return running.finally(() => { running = null; });
  }

  navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then(reg => {
    // 页面正开着的时候装好了新版本：只提示，不替用户决定什么时候打断
    reg.addEventListener('updatefound', () => {
      const worker = reg.installing;
      if (!worker) return;
      worker.addEventListener('statechange', () => {
        if (worker.state === 'installed' && navigator.serviceWorker.controller) {
          toast('网站有新版本', { iconName: 'refresh', hint: '刷新后生效', sticky: true,
                                  action: { label: '刷新', run: () => location.reload() } });
        }
      });
    });
  }).catch(() => { /* 注册失败（比如隐私模式）：在线照常能用 */ });

  navigator.serviceWorker.addEventListener('controllerchange', refreshStatus);
  buttons.forEach(b => b.addEventListener('click', () => cacheAll(b.dataset.offline, b)));
  refreshStatus();
  return { supported: true, refreshStatus, cacheAll };
}
