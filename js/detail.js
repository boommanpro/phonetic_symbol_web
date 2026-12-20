// 音标详情：发音、口型视频、例词、发音要点、常见错误、易混对比、掌握度。
// 桌面端渲染进右侧面板，窄屏渲染进底部面板。内容都由 detailHtml 生成，行为由 mountDetail 统一接管。

import { player } from './audio.js';
import { icon, esc } from './ui.js';
import { mastered } from './mastered.js';

export function welcomeHtml({ hover }) {
  const rows = hover
    ? [['悬停', '循环播放：音标读 3 遍，再依次读例词；移开就停'],
       ['点击', '把它固定在这里：看口型视频、发音要点和易混对比'],
       ['键盘', '方向键在音标之间移动，Enter 选中，Ctrl+K 搜索']]
    : [['点按', '任意音标：读一遍，并弹出它的详情'],
       ['详情', '口型视频、例词、发音要点、常见错误、易混对比都在里面'],
       ['标记', '练会的音标点「已掌握」，进度只保存在本机']];
  return `<div class="welcome">
    <h2>48 个音标，${hover ? '悬停即读' : '点按即读'}</h2>
    <ul>${rows.map(([k, v]) => `<li><b>${k}</b>${v}</li>`).join('')}</ul>
    <p class="dim">练会的音标点一下「已掌握」，分类那一行的进度会跟着走。进度只保存在这台设备的浏览器里。</p>
  </div>`;
}

/**
 * video=false 时只画一个占位（悬停预览用，不去取视频）；video=true 时放真正的 <video>。
 * close=true 时右上角带关闭按钮（底部面板用）。
 */
export function detailHtml(model, id, { video = false, close = false } = {}) {
  const s = model.byId.get(id);
  const cat = model.catOf.get(id);
  const p = model.partner.get(id);
  const other = p ? model.byId.get(p.id) : null;
  const done = mastered.has(id);
  const chip = w => `<button type="button" class="wchip" data-word="${esc(w)}">${icon('speaker', 16, 2)}<span>${esc(w)}</span>`
    + `<span class="ipa wipa">/${esc(model.ipa[w] || '')}/</span></button>`;
  const vid = video
    ? `<div class="vid" data-act="video" aria-label="口型视频，点击带声音重播"><video preload="metadata" playsinline></video>`
      + `<span class="vplay">${icon('play', 13)}</span><span class="vcap">口型视频</span><span class="vexp" data-act="expand" role="button" aria-label="放大或还原口型视频">${icon('expand', 14, 2)}</span></div>`
    : `<div class="vid vid-ph" aria-hidden="true">${icon('play', 24)}<span class="vcap">口型视频</span></div>`;
  return `
<div class="detail" data-id="${id}" data-cat="${cat.id}">
  <div class="detail-bar">
    <span class="tag"><i></i>${esc(cat.name)}<span class="idx">第 ${id} / 48 个</span></span>
    ${close ? `<button type="button" class="iconbtn" data-act="close" aria-label="关闭">${icon('x', 16, 2)}</button>` : ''}
  </div>
  <div class="hero">
    <div class="big ipa">/${esc(s.symbol)}/</div>${vid}
  </div>
  <div class="player">
    <button type="button" class="play" data-act="sequence">${icon('play', 22)}<span><b>播放发音</b><small>音标 ×3 → 再读例词</small></span></button>
    <button type="button" class="pill" data-act="slow" aria-pressed="${player.isSlow()}" title="慢速播放，音高不变">${icon('turtle', 17, 1.6)}0.75× 慢速</button>
  </div>
  <div class="lab">例词 · 点击跟读</div>
  <div class="words">${s.words.map(chip).join('')}</div>
  <div class="lab">发音要点</div>
  <div class="note tip">${icon('bulb', 18, 1.6)}<div>${esc(s.tip)}。</div></div>
  <div class="lab">常见错误</div>
  <div class="note warn">${icon('warn', 18, 1.6)}<div><b>中文母语者</b>：${esc(s.mistake)}。</div></div>
  ${other ? `
  <div class="lab">易混对比</div>
  <div class="pair">
    <button type="button" class="pc a" data-symbol="${id}"><b class="ipa">/${esc(s.symbol)}/</b><span class="pw">${esc(s.words.slice(0, 2).join(' · '))}</span><span class="pd">${esc(p.self)}</span></button>
    <button type="button" class="pc" data-symbol="${p.id}"><b class="ipa">/${esc(other.symbol)}/</b><span class="pw">${esc(other.words.slice(0, 2).join(' · '))}</span><span class="pd">${esc(p.other)}</span></button>
  </div>
  <button type="button" class="alt" data-act="alt">${icon('swap', 17, 1.7)}交替播放，听清区别</button>` : ''}
  <div class="mark">
    <button type="button" class="no${done ? '' : ' is-on'}" data-act="unmaster" aria-pressed="${!done}">还不熟</button>
    <button type="button" class="yes${done ? ' is-on' : ''}" data-act="master" aria-pressed="${done}">${icon('check', 16, 2.8)}已掌握</button>
  </div>
</div>`;
}

// 换内容之前先把旧的视频停掉：脱离文档的 <video> 会继续出声
export function stopMedia(container) {
  container.querySelectorAll('video').forEach(v => {
    v.onended = null;
    v.onerror = null;
    v.pause();
    v.removeAttribute('src');
    v.load();
  });
}

// 播一遍带声音的口型视频，播完后无声循环，方便对着看口型
export function startVideo(container, id, sound) {
  const v = container.querySelector('video');
  if (!v) return;
  if (!v.getAttribute('src')) v.src = player.videoUrl(id);
  player.stop();                       // 音频和视频不叠在一起说话
  v.playbackRate = player.getRate();
  v.onended = () => {
    v.muted = true;
    v.loop = true;
    v.onended = null;
    v.play().catch(() => {});
  };
  v.muted = !sound;
  v.loop = false;
  try { v.currentTime = 0; } catch (err) { /* 还没加载完时忽略 */ }
  const p = v.play();
  if (p) p.catch(() => {});
}

// 之前已经点开过这个音标：继续无声循环
export function loopVideo(container) {
  const v = container.querySelector('video');
  if (!v || !v.getAttribute('src')) return;
  v.onended = null;
  v.muted = true;
  v.loop = true;
  v.playbackRate = player.getRate();
  v.play().catch(() => {});
}

export function syncSlow() {
  document.querySelectorAll('[data-act="slow"]').forEach(b => b.setAttribute('aria-pressed', String(player.isSlow())));
}

export function syncMarks() {
  document.querySelectorAll('.detail').forEach(d => {
    const on = mastered.has(Number(d.dataset.id));
    const no = d.querySelector('.mark .no');
    const yes = d.querySelector('.mark .yes');
    if (no && yes) {
      no.classList.toggle('is-on', !on);
      yes.classList.toggle('is-on', on);
      no.setAttribute('aria-pressed', String(!on));
      yes.setAttribute('aria-pressed', String(on));
    }
  });
}

/**
 * 给一个容器（面板或底部面板）接上详情里的全部行为，只需要调用一次。
 * handlers.onSelect(id)：点易混对比里的另一个音标时，请学习页切换过去。
 */
export function mountDetail(container, model, { onSelect } = {}) {
  container.addEventListener('click', e => {
    const wrap = e.target.closest('.detail');
    if (!wrap) return;
    const id = Number(wrap.dataset.id);
    const word = e.target.closest('[data-word]');
    if (word) {
      player.playSequence([{ kind: 'word', key: word.dataset.word }], { gesture: true });
      return;
    }
    const pair = e.target.closest('[data-symbol]');       // 易混对比里的两个音标，点了就切过去
    if (pair) {
      if (onSelect) onSelect(Number(pair.dataset.symbol));
      return;
    }
    const act = e.target.closest('[data-act]');
    if (!act) return;
    const other = model.partner.get(id);
    switch (act.dataset.act) {
      case 'sequence':
        player.playSequence(player.sequence(model, id), { gesture: true });
        break;
      case 'slow':
        player.setSlow(!player.isSlow());
        syncSlow();
        break;
      case 'alt':
        if (other) player.playSequence([id, other.id, id, other.id].map(k => ({ kind: 'symbol', key: k })), { gesture: true });
        break;
      case 'video':
        startVideo(container, id, true);
        break;
      case 'expand': {
        const hero = wrap.querySelector('.hero');
        const large = hero.classList.toggle('is-large');
        act.setAttribute('aria-label', large ? '还原口型视频' : '放大口型视频');
        break;
      }
      case 'master':
        mastered.set(id, true);
        break;
      case 'unmaster':
        mastered.set(id, false);
        break;
      case 'close':
        container.dispatchEvent(new CustomEvent('detailclose'));
        break;
      default:
        break;
    }
  });
  container.addEventListener('pointerover', e => {
    const word = e.target.closest('[data-word]');
    if (word && e.pointerType === 'mouse') player.playSequence([{ kind: 'word', key: word.dataset.word }]);
  });
}

mastered.on(syncMarks);
