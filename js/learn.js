// 学习页：音标表、分类筛选、搜索、右侧详情面板和窄屏的底部面板。
//
// 桌面：悬停 = 循环播放并在面板里预览；点击 = 选中，面板里出现口型视频。
// 窄屏：点按 = 选中，从底部弹出详情。

import { player } from './audio.js';
import { icon, esc } from './ui.js';
import { welcomeHtml, detailHtml, mountDetail, stopMedia, startVideo, loopVideo } from './detail.js';
import { mastered } from './mastered.js';
import { createSearch } from './search.js';

export function mount(ctx, model) {
  const { chart, panel, sheet, chips, searchBox, searchInput, searchToggle, onlyBtn, empty, resetBtn } = ctx;
  const canHover = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  const wide = window.matchMedia('(min-width: 1024px)');

  let pointer = null;        // 鼠标最后所在的位置
  let selected = 0;          // 被点击选中的音标
  let hushed = false;        // 从搜索结果或测验跳过来之后，鼠标真正移动过之前，不让悬停抢面板

  for (const type of ['pointermove', 'pointerdown']) {
    document.addEventListener(type, e => {
      if (e.pointerType !== 'mouse') return;
      // 页面滚动之后浏览器会自己补一个坐标没变的「移动」，那不算用户动了鼠标
      if (type === 'pointermove' && pointer && pointer.x === e.clientX && pointer.y === e.clientY) return;
      pointer = { x: e.clientX, y: e.clientY };
      hushed = false;
    }, { passive: true });
  }
  let shown = 0;             // 面板里此刻显示的音标
  let filter = null;         // 只看某一个分类
  let onlyNew = false;       // 只看未掌握

  // ---------- 音标表 ----------
  chart.innerHTML = model.categories.map(cat => {
    const cards = cat.symbols.map(id => cardHtml(model, id, cat.id)).join('');
    return `<section data-cat="${cat.id}" aria-labelledby="h-${cat.id}">`
      + `<h2 id="h-${cat.id}"><i class="bar"></i>${esc(cat.name)}<span data-count="${cat.id}"></span></h2>`
      + `<div class="grid">${cards}</div></section>`;
  }).join('');
  chart.querySelectorAll('.card')[0].tabIndex = 0;

  chips.innerHTML = model.categories.map(c => `<button type="button" class="chip" data-cat="${c.id}" aria-pressed="false">`
    + `<i></i>${esc(c.name)}<b data-chip="${c.id}"></b></button>`).join('');

  const cards = () => [...chart.querySelectorAll('.card')];
  const cardOf = id => chart.querySelector(`.card[data-id="${id}"]`);
  const visible = () => cards().filter(c => !c.hidden);

  function setTabStop(card) {
    for (const c of cards()) c.tabIndex = c === card ? 0 : -1;
  }

  // ---------- 筛选与进度 ----------
  function applyFilter() {
    const { q, hits } = search.run();
    const hitSet = new Set(hits);
    const cat = q ? null : filter;          // 搜索时不管分类筛选，否则别的分类里的结果看不见
    for (const section of chart.querySelectorAll('section')) {
      let shown_n = 0;
      for (const card of section.querySelectorAll('.card')) {
        const hide = (cat && card.dataset.cat !== cat) || (onlyNew && mastered.has(Number(card.dataset.id)));
        card.hidden = hide;
        card.classList.toggle('is-dim', !hide && !!q && !hitSet.has(Number(card.dataset.id)));
        if (!hide) shown_n += 1;
      }
      section.hidden = shown_n === 0;
    }
    const anySection = !!chart.querySelector('section:not([hidden])');
    empty.hidden = anySection && (!q || hitSet.size > 0);     // 筛选后一个不剩，或者搜索没有命中，才提示
  }

  function refreshProgress() {
    const n = mastered.size;
    const c = 2 * Math.PI * 12;
    ctx.ringFg.setAttribute('stroke-dasharray', `${(c * n / 48).toFixed(2)} ${c.toFixed(2)}`);
    ctx.masteredCount.textContent = n;
    resetBtn.hidden = n === 0;                  // 有进度才给「清空」
    for (const cat of model.categories) {
      const done = cat.symbols.filter(id => mastered.has(id)).length;
      chips.querySelector(`[data-chip="${cat.id}"]`).textContent = `${done}/${cat.symbols.length}`;
      const label = chart.querySelector(`[data-count="${cat.id}"]`);
      if (label) label.textContent = `${cat.symbols.length} 个音标 · 已掌握 ${done}`;
    }
    for (const card of cards()) card.classList.toggle('is-ok', mastered.has(Number(card.dataset.id)));
  }

  function syncChips() {
    chips.querySelectorAll('.chip').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.cat === filter)));
    onlyBtn.setAttribute('aria-pressed', String(onlyNew));
  }

  chips.addEventListener('click', e => {
    const b = e.target.closest('.chip');
    if (!b) return;
    filter = filter === b.dataset.cat ? null : b.dataset.cat;
    syncChips();
    applyFilter();
  });
  onlyBtn.addEventListener('click', () => {
    onlyNew = !onlyNew;
    syncChips();
    applyFilter();
  });
  resetBtn.addEventListener('click', () => {
    if (mastered.size && window.confirm(`清空 ${mastered.size} 个音标的掌握进度？`)) mastered.clear();
  });

  // ---------- 搜索 ----------
  const search = createSearch(model, {
    input: searchInput,
    box: searchBox,
    onSelect: id => {
      select(id, { gesture: true, scroll: true });
      searchInput.blur();
      closeMobileSearch();
    },
  });
  searchInput.addEventListener('input', applyFilter);

  // 窄屏上搜索框平时收起，点放大镜把它展开到顶栏下面一行
  function openMobileSearch() {
    searchBox.classList.add('is-on');
    searchToggle.setAttribute('aria-expanded', 'true');
    search.focus();
  }
  function closeMobileSearch() {
    searchBox.classList.remove('is-on');
    searchToggle.setAttribute('aria-expanded', 'false');
  }
  searchToggle.addEventListener('click', () => {
    if (searchBox.classList.contains('is-on')) closeMobileSearch();
    else openMobileSearch();
  });

  // ---------- 详情面板 ----------
  function render(target, id, opts) {
    stopMedia(target);
    target.innerHTML = detailHtml(model, id, opts);
    shown = id;
  }

  function showWelcome() {
    stopMedia(panel);
    panel.innerHTML = welcomeHtml({ hover: canHover });
    shown = 0;
  }

  function preview(id) {
    if (!wide.matches || id === selected || shown === id) return;
    render(panel, id, { video: false });        // 只看不取视频
  }

  function showSelected() {
    render(panel, selected, { video: true });
    loopVideo(panel);                           // 之前点开过，就继续无声循环
  }

  function openSheet(id, sound) {
    stopMedia(sheet);
    sheet.innerHTML = `<div class="grab" aria-hidden="true"></div>` + detailHtml(model, id, { video: true, close: true });
    if (!sheet.open) sheet.showModal();
    if (sound) startVideo(sheet, id, true);
  }

  const onSelectInDetail = id => select(id, { gesture: true, scroll: true });
  mountDetail(panel, model, { onSelect: onSelectInDetail });
  mountDetail(sheet, model, { onSelect: onSelectInDetail });
  sheet.addEventListener('detailclose', () => sheet.close());
  sheet.addEventListener('close', () => {
    stopMedia(sheet);
    player.stop();
    if (wide.matches) showSelected();
    else if (selected) cardOf(selected).focus({ preventScroll: true });
  });
  sheet.addEventListener('click', e => { if (e.target === sheet) sheet.close(); });   // 点面板以外的空白处
  // 按住顶部的小横条往下拉，关掉面板
  let pullY = null;
  sheet.addEventListener('pointerdown', e => {
    if (!e.target.closest('.grab')) return;
    pullY = e.clientY;
  });
  sheet.addEventListener('pointermove', e => {
    if (pullY !== null && e.clientY - pullY > 70) {
      pullY = null;
      sheet.close();
    }
  });
  sheet.addEventListener('pointerup', () => { pullY = null; });
  sheet.addEventListener('pointercancel', () => { pullY = null; });

  function select(id, { gesture = false, scroll = false } = {}) {
    const card = cardOf(id);
    if (!card) return;
    if (card.hidden) {                          // 选中的音标被筛掉了：取消筛选，让它出现
      filter = null;
      onlyNew = false;
      syncChips();
      applyFilter();
    }
    selected = id;
    for (const c of cards()) {
      c.classList.toggle('is-sel', c === card);
      c.setAttribute('aria-pressed', String(c === card));
    }
    setTabStop(card);
    if (scroll) {
      card.scrollIntoView({ block: 'center', behavior: 'smooth' });
      // 从搜索结果或测验跳过来时，滚动之后鼠标底下正好是另一张卡片：它不该抢走面板，也不该出声盖住这个音标
      hushed = true;
    }
    player.stop();
    if (wide.matches) {
      render(panel, id, { video: true });
      if (gesture) startVideo(panel, id, true);
    } else {
      openSheet(id, gesture);
    }
  }

  // ---------- 卡片上的操作 ----------
  function leave(card) {
    card.classList.remove('is-hover');
    player.stop();
    if (!wide.matches) return;
    if (selected) { if (shown !== selected) showSelected(); }
    else showWelcome();                           // 还没有选中任何音标：预览跟着鼠标走，移开就回到欢迎说明
  }

  for (const card of cards()) {
    card.addEventListener('pointerenter', e => {
      if (e.pointerType !== 'mouse' || !canHover || hushed) return;
      card.classList.add('is-hover');
      preview(Number(card.dataset.id));
      player.playSequence(player.sequence(model, Number(card.dataset.id)), { loop: true });
    });
    card.addEventListener('pointerleave', e => {
      if (e.pointerType !== 'mouse') return;
      leave(card);
    });
    card.addEventListener('focus', () => {
      if (wide.matches) preview(Number(card.dataset.id));
    });
    card.addEventListener('click', () => select(Number(card.dataset.id), { gesture: true }));
  }

  // 方向键在音标之间移动；上下移动的距离等于一行里的卡片数
  chart.addEventListener('keydown', e => {
    const card = e.target.closest('.card');
    if (!card) return;
    const list = visible();
    const i = list.indexOf(card);
    if (i < 0) return;
    const row = [...card.parentElement.children].filter(c => !c.hidden && c.offsetTop === card.offsetTop).length || 1;
    let j = i;
    if (e.key === 'ArrowRight') j = i + 1;
    else if (e.key === 'ArrowLeft') j = i - 1;
    else if (e.key === 'ArrowDown') j = i + row;
    else if (e.key === 'ArrowUp') j = i - row;
    else if (e.key === 'Home') j = 0;
    else if (e.key === 'End') j = list.length - 1;
    else return;
    e.preventDefault();
    j = (j + list.length) % list.length;
    setTabStop(list[j]);
    list[j].focus();
    list[j].scrollIntoView({ block: 'nearest' });
  });

  wide.addEventListener('change', () => {
    if (wide.matches) {
      if (sheet.open) sheet.close();
      if (selected) showSelected();
      else showWelcome();
    } else if (selected) {
      openSheet(selected, false);
    }
  });

  function focusSearch() {
    if (wide.matches) search.focus();
    else openMobileSearch();
  }

  mastered.on(() => {
    refreshProgress();
    applyFilter();
  });

  showWelcome();
  refreshProgress();
  syncChips();
  applyFilter();

  // 去测验模式：停掉声音和视频；回来时把面板恢复成原样
  function suspend() {
    player.stop();
    stopMedia(panel);
    if (sheet.open) sheet.close();
  }
  function resume() {
    if (selected) showSelected();
    else showWelcome();
  }

  return { select, focusSearch, suspend, resume, get selected() { return selected; } };
}

function cardHtml(model, id, cat) {
  const s = model.byId.get(id);
  const label = `/${s.symbol}/，例词 ${s.words.join('、')}`;
  const words = s.words.map(esc).join('&nbsp;· ');
  return `<button type="button" class="card" data-id="${id}" data-cat="${cat}" tabindex="-1" aria-pressed="false" `
    + `aria-label="${esc(label)}"><span class="sym ipa">/${esc(s.symbol)}/</span><span class="words">${words}</span>`
    + `<span class="badge spk" aria-hidden="true">${icon('speaker', 16)}</span>`
    + `<span class="badge ok" aria-hidden="true">${icon('check', 14, 2.8)}</span></button>`;
}
