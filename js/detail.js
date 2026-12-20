// 音标详情：发音、例词、发音要点、常见错误、易混对比。
// 桌面端放在右侧面板，窄屏放在底部弹层；内容都由 detailHtml 生成。

import { player } from './audio.js';
import { icon, esc } from './ui.js';

export function detailHtml(model, id) {
  const s = model.byId.get(id);
  const cat = model.catOf.get(id);
  const p = model.partner.get(id);
  const other = p ? model.byId.get(p.id) : null;
  const chip = w => `<button type="button" class="wchip" data-word="${esc(w)}">${icon('speaker', 16, 2)}<span>${esc(w)}</span>`
    + `<span class="ipa wipa">/${esc(model.ipa[w] || '')}/</span></button>`;
  return `
<div class="detail" data-id="${id}">
  <div class="detail-bar">
    <span class="tag"><i></i>${esc(cat.name)}<span class="idx">第 ${id} / 48 个</span></span>
  </div>
  <div class="detail-big ipa">/${esc(s.symbol)}/</div>
  <div class="detail-player">
    <button type="button" class="play" data-act="symbol">${icon('play', 22)}<span>播放发音</span></button>
    <button type="button" class="pill" data-act="loop" aria-pressed="false">${icon('speaker', 16)}循环播放</button>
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
    <div class="pc a"><b class="ipa">/${esc(s.symbol)}/</b><span class="pw">${esc(s.words.slice(0, 2).join(' · '))}</span><span class="pd">${esc(p.self)}</span></div>
    <div class="pc"><b class="ipa">/${esc(other.symbol)}/</b><span class="pw">${esc(other.words.slice(0, 2).join(' · '))}</span><span class="pd">${esc(p.other)}</span></div>
  </div>` : ''}
</div>`;
}

// 给 detailHtml 的输出接上行为。hover 为 true 时，鼠标掠过例词也会读。
export function wireDetail(container, model, id, { hover = true } = {}) {
  container.addEventListener('click', e => {
    const act = e.target.closest('[data-act]');
    if (act) {
      const loop = act.dataset.act === 'loop';
      player.playSequence(loop ? player.sequence(model, id) : [{ kind: 'symbol', key: id }], { loop, gesture: true });
      return;
    }
    const word = e.target.closest('[data-word]');
    if (word) player.playSequence([{ kind: 'word', key: word.dataset.word }], { gesture: true });
  });
  if (hover) {
    container.addEventListener('pointerover', e => {
      const word = e.target.closest('[data-word]');
      if (word && e.pointerType === 'mouse') player.playSequence([{ kind: 'word', key: word.dataset.word }]);
    });
  }
}

let dialog = null;
let opener = null;

// 窄屏或旧界面下用原生 <dialog> 展示详情：自带焦点管理和 Esc 关闭
export function openDetail(model, id, trigger) {
  if (!dialog) {
    dialog = document.createElement('dialog');
    dialog.id = 'detail';
    dialog.className = 'detail-dialog';
    dialog.setAttribute('aria-label', '音标详情');
    document.body.appendChild(dialog);
    dialog.addEventListener('close', () => {
      player.stop();
      dialog.innerHTML = '';
      if (opener) opener.focus();
    });
    dialog.addEventListener('click', e => {
      if (e.target === dialog) dialog.close();
    });
  }
  opener = trigger || null;
  dialog.innerHTML = `<form method="dialog" class="detail-close"><button type="submit" class="iconbtn" value="close" aria-label="关闭">${icon('x', 16, 2)}</button></form>`
    + detailHtml(model, id);
  wireDetail(dialog, model, id);
  dialog.showModal();
}
