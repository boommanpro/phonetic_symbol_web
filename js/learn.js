// 学习页的音标表：悬停循环播放并弹出例词，点一下读一遍，双击（或 Shift+Enter）看详情。

import { player } from './audio.js';
import { esc } from './ui.js';
import { openDetail } from './detail.js';

export function mount(root, model) {
  root.innerHTML = model.categories.map(cat => {
    const cards = cat.symbols.map(id => {
      const s = model.byId.get(id);
      const label = `/${s.symbol}/，例词 ${s.words.join('、')}`;
      return `<button type="button" class="btn-phonetic ipa" data-id="${id}" aria-label="${esc(label)}" `
        + `title="悬停循环播放 · 双击查看发音要点">/${esc(s.symbol)}/</button>`;
    }).join('');
    return `<section class="block" aria-labelledby="cat-${cat.id}">`
      + `<h2 class="category-title" id="cat-${cat.id}">${esc(cat.group)} | ${esc(cat.name)}</h2>`
      + `<div class="grid">${cards}</div></section>`;
  }).join('');

  const tip = document.createElement('div');
  tip.className = 'word-tooltip';
  tip.hidden = true;
  tip.innerHTML = '<div class="tip-title">示例单词</div><div class="tip-words"></div>';
  document.body.appendChild(tip);
  const tipWords = tip.querySelector('.tip-words');

  let active = 0;          // 当前悬停并正在循环播放的音标
  let insideTip = false;
  let hideTimer = 0;

  function showTip(id, card) {
    clearTimeout(hideTimer);
    const s = model.byId.get(id);
    tipWords.innerHTML = s.words.map(w => `<button type="button" class="word-item" data-word="${esc(w)}">${esc(w)}</button>`)
      .join('<span class="sep">, </span>');
    const r = card.getBoundingClientRect();
    tip.style.left = `${Math.round(r.left + window.scrollX)}px`;
    tip.style.top = `${Math.round(r.bottom + window.scrollY - 5)}px`;
    tip.hidden = false;
    insideTip = false;
    active = id;
    card.classList.add('is-active');
    card.setAttribute('aria-expanded', 'true');
  }

  function hideTip() {
    clearTimeout(hideTimer);
    if (tip.hidden) return;
    tip.hidden = true;
    insideTip = false;
    const card = root.querySelector(`[data-id="${active}"]`);
    if (card) {
      card.classList.remove('is-active');
      card.removeAttribute('aria-expanded');
    }
    active = 0;
    player.stop();
  }

  function leave() {
    hideTimer = setTimeout(() => { if (!insideTip) hideTip(); }, 140);
  }

  tip.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') insideTip = true; });
  tip.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') hideTip(); });
  tip.addEventListener('click', e => {
    const w = e.target.closest('[data-word]');
    if (w) player.playSequence([{ kind: 'word', key: w.dataset.word }], { gesture: true });
  });
  tip.addEventListener('pointerover', e => {
    const w = e.target.closest('[data-word]');
    if (w && e.pointerType === 'mouse') player.playSequence([{ kind: 'word', key: w.dataset.word }]);
  });

  for (const card of root.querySelectorAll('.btn-phonetic')) {
    const id = Number(card.dataset.id);
    card.addEventListener('pointerenter', e => {
      if (e.pointerType !== 'mouse') return;         // 触屏没有悬停，点按走 click
      if (active === id && !tip.hidden) return;
      hideTip();
      showTip(id, card);
      player.playSequence(player.sequence(model, id), { loop: true });
    });
    card.addEventListener('pointerleave', e => { if (e.pointerType === 'mouse') leave(); });
    card.addEventListener('click', () => {
      hideTip();
      player.playSequence([{ kind: 'symbol', key: id }], { gesture: true });
    });
    card.addEventListener('dblclick', () => {
      hideTip();
      openDetail(model, id, card);
    });
    card.addEventListener('keydown', e => {
      if (e.key === 'Enter' && e.shiftKey) {
        e.preventDefault();
        openDetail(model, id, card);
      }
    });
  }
}
