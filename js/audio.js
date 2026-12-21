// 音频引擎：把一串音频按顺序播完，可以循环；新的播放请求随时打断旧的。
//
// 浏览器不允许页面在用户操作之前出声，而且各内核的规则不一样，所以这里按最严的情况处理：
//   · 页面还没有被点击或按键之前，不调用 play()，由界面提示「点按任意位置开启声音」
//   · 由点击或点按触发的一串播放，先在手势里把要用到的音频元素各「解锁」一次（iOS 对每个元素单独算）
//   · 播放被拦截时回到「未解锁」状态，不往控制台抛错

import { store } from './store.js';

const probe = document.createElement('audio');
const canWebm = probe.canPlayType('audio/webm; codecs="opus"');
// 能播 WebM 就用 WebM（体积约为 MP3 的一半）；播不了或文件损坏时自动换 MP3
let preferred = canWebm ? 'webm' : 'mp3';

const srcOf = (kind, key, ext) => (kind === 'symbol' ? `audio/phonetic-${key}.${ext}` : `audio/word-${key}.${ext}`);

const pool = new Map();          // "symbol:8" / "word:mass" -> HTMLAudioElement
let ticket = 0;                  // 每次新的播放请求加一，旧的请求看到号码变了就自己退出
let current = null;
let rate = store.get('slow', false) ? 0.75 : 1;     // 慢速播放：0.75 倍，音高不变
let activated = false;
const listeners = new Set();

function element(kind, key) {
  const id = `${kind}:${key}`;
  let a = pool.get(id);
  if (!a) {
    a = document.createElement('audio');
    a.preload = 'auto';
    a.dataset.fallback = srcOf(kind, key, 'mp3');
    a.src = srcOf(kind, key, preferred);
    pool.set(id, a);
  }
  return a;
}

function emit(type) {
  for (const fn of listeners) fn(type);
}

// 监听状态变化：回调收到 'activate'（用户已经操作过页面）或 'blocked'（播放被浏览器拦截）
function on(fn) {
  listeners.add(fn);
}

function deactivate() {
  if (!activated) return;
  activated = false;
  stop();
  emit('blocked');
}

function activate() {
  if (activated) return;
  activated = true;
  emit('activate');
}

for (const type of ['pointerdown', 'keydown', 'touchend']) {
  document.addEventListener(type, activate, { capture: true, passive: true });
}

function stop() {
  ticket += 1;
  if (current) {
    current.onended = null;
    current.onerror = null;
    current.pause();
    current = null;
  }
}

// 在用户手势里先播放再立刻暂停，这个元素之后就可以被程序任意播放
function prime(a) {
  if (a.dataset.primed || !a.play) return;
  a.dataset.primed = '1';
  const p = a.play();
  if (p && p.catch) p.catch(() => {});
  a.pause();
}

function playOne(a, mine) {
  return new Promise((resolve, reject) => {
    current = a;
    const retry = () => {
      a.onended = null;
      a.onerror = null;
      if (preferred === 'webm') {           // 这一条 WebM 播不了：这一条换 MP3 再试一次
        preferred = 'mp3';
        for (const el of pool.values()) {
          if (el.dataset.fallback) el.src = el.dataset.fallback;
        }
        playOne(a, mine).then(resolve, reject);
      } else {
        resolve();                          // 文件缺失等问题：跳过这一条，不让整串播放卡住
      }
    };
    a.onended = () => {
      a.onended = null;
      a.onerror = null;
      resolve();
    };
    a.onerror = retry;
    try {
      a.currentTime = 0;
    } catch (err) { /* 还没加载完时忽略 */ }
    a.playbackRate = rate;
    if ('preservesPitch' in a) a.preservesPitch = true;     // 慢速时音高不变
    const p = a.play();
    if (p && p.catch) p.catch(err => {
      a.onended = null;
      a.onerror = null;
      if (mine !== ticket) return;          // 是被新请求打断的，不算失败
      if (err && err.name === 'NotAllowedError') { deactivate(); resolve(); }
      else if (err && err.name === 'AbortError') resolve();
      else retry();
    });
  });
}

/**
 * 按顺序播放。items: [{kind:'symbol', key: 8}, {kind:'word', key:'mass'}, …]
 * opts.loop    播完一遍再来一遍，直到 stop()
 * opts.gesture 这串播放是在点击或点按的处理函数里发起的
 */
export function playSequence(items, { loop = false, gesture = false } = {}) {
  if (!activated) return;                   // 页面还没被操作过：不出声，也不去碰 play()
  const els = items.map(it => element(it.kind, it.key));
  if (gesture) els.forEach(prime);
  stop();
  const mine = ticket;
  (async () => {
    try {
      do {
        for (const a of els) {
          if (mine !== ticket) return;
          await playOne(a, mine);
          if (mine !== ticket) return;
        }
      } while (loop);
    } catch (err) {
      if (mine === ticket) stop();
    }
  })();
}

export function sequence(model, id) {
  // 悬停时的循环：音标读三遍，再依次读例词
  const s = model.byId.get(id);
  return [1, 2, 3].map(() => ({ kind: 'symbol', key: id })).concat(s.words.map(w => ({ kind: 'word', key: w })));
}

export function setSlow(on) {
  rate = on ? 0.75 : 1;
  store.set('slow', on);
  if (current) current.playbackRate = rate;
}

export const isSlow = () => rate !== 1;
export const getRate = () => rate;

export function prefetch(list) {
  // 空闲时把音标音频先取回来，之后悬停一碰就响；每次只取一条，不抢带宽
  let i = 0;
  const next = () => {
    if (i >= list.length) return;
    element(list[i].kind, list[i].key);
    i += 1;
    setTimeout(next, 120);
  };
  if ('requestIdleCallback' in window) requestIdleCallback(next, { timeout: 2000 });
  else setTimeout(next, 800);
}

export const player = {
  playSequence, sequence, setSlow, isSlow, getRate, prefetch, stop, on,
  get activated() { return activated; },
  get ext() { return preferred; },                 // 'webm' 或 'mp3'
  videoUrl: id => `video/phonetic-${id}.mp4`,
};
