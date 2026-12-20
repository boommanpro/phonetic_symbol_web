// 入口：主题、数据加载、学习页、搜索快捷键、「开启声音」的提示。

import { loadData } from './data.js';
import { player } from './audio.js';
import { toast, hideToast, icon } from './ui.js';
import { initTheme } from './theme.js';
import { mount as mountLearn } from './learn.js';

const $ = id => document.getElementById(id);

initTheme($('themeToggle'));
$('searchToggle').innerHTML = icon('search', 18);
$('searchKbd').textContent = /Mac|iPhone|iPad/.test(navigator.platform) ? '⌘ K' : 'Ctrl K';

const unlock = () => toast('点按任意位置开启声音', { hint: '浏览器要求先有一次点击，只需一次', sticky: true });
player.on(type => (type === 'activate' ? hideToast() : unlock()));
if (!player.activated) unlock();

// Ctrl+K / ⌘K 或 / 直接到搜索框
document.addEventListener('keydown', e => {
  const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName);
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault();
    if (learn) learn.focusSearch();
  } else if (e.key === '/' && !typing) {
    e.preventDefault();
    if (learn) learn.focusSearch();
  }
});

let learn = null;

async function main() {
  let model;
  try {
    model = await loadData();
  } catch (err) {
    const why = err.message === 'file'
      ? '这个页面需要通过 HTTP 打开。请在仓库目录运行 <code>python3 scripts/serve.py</code>，不要直接双击 index.html。'
      : '音标数据加载失败，请检查网络后刷新页面。';
    $('chart').innerHTML = `<div class="load-error"><b>页面没有加载完整</b><p>${why}</p></div>`;
    return;
  }
  learn = mountLearn({
    chart: $('chart'),
    panel: $('panel'),
    sheet: $('sheet'),
    chips: $('chips'),
    searchBox: $('desktopSearch'),
    searchInput: $('search'),
    searchToggle: $('searchToggle'),
    onlyBtn: $('onlyBtn'),
    empty: $('empty'),
    ringFg: $('ringFg'),
    masteredCount: $('masteredCount'),
    resetBtn: $('resetBtn'),
  }, model);
  // 空闲时先把 48 段音标音频取回来，之后一悬停就有声音
  player.prefetch(model.symbols.map(s => ({ kind: 'symbol', key: s.id })));
}

main();
