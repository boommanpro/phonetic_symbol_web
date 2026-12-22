// 入口：主题、GitHub 按钮的星标数、数据加载、学习页和测验页的切换、搜索快捷键、「开启声音」的提示、离线缓存。
// 测验模块（js/quiz.js）不挡首屏：页面空闲时再加载，用户点「测验」时如果还没加载完就等一下。

import { loadData } from './data.js';
import { player } from './audio.js';
import { toast, hideToast, icon } from './ui.js';
import { initTheme } from './theme.js';
import { mount as mountLearn } from './learn.js';
import { initOffline } from './offline.js';
import { initStars } from './stars.js';

const $ = id => document.getElementById(id);

initTheme($('themeToggle'));
initStars($('gh'));
$('searchToggle').innerHTML = icon('search', 18);
$('searchKbd').textContent = /Mac|iPhone|iPad/.test(navigator.platform) ? '⌘ K' : 'Ctrl K';

const unlock = () => toast('点按任意位置开启声音', { hint: '浏览器要求先有一次点击，只需一次', sticky: true });
player.on(type => (type === 'activate' ? hideToast() : unlock()));
if (!player.activated) unlock();

let learn = null;
let quiz = null;
let loadQuiz = () => Promise.resolve();     // main() 里换成真正的加载函数
let mode = 'learn';
let modeSeq = 0;

// 学习页和测验页二选一；地址栏的 #quiz 可以直接进测验
async function setMode(next) {
  const seq = ++modeSeq;
  const isQuiz = next === 'quiz';
  if (isQuiz) {
    try {
      await loadQuiz();
    } catch (err) {
      toast('测验没有加载出来，检查网络后再点一次', { iconName: 'warn' });
      return;
    }
    if (seq !== modeSeq) return;                 // 等待的工夫里用户又切走了
  }
  mode = next;
  document.querySelectorAll('.seg [data-mode]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.mode === next)));
  $('quiz').hidden = !isQuiz;
  $('layout').hidden = isQuiz;
  $('filterbar').hidden = isQuiz;
  $('desktopSearch').hidden = isQuiz;
  history.replaceState(null, '', isQuiz ? '#quiz' : location.pathname + location.search);
  if (isQuiz) {
    learn.suspend();
    quiz.start();
  } else {
    if (quiz) quiz.stop();
    learn.resume();
  }
}

document.querySelectorAll('.seg [data-mode]').forEach(b => b.addEventListener('click', () => setMode(b.dataset.mode)));
window.addEventListener('hashchange', () => setMode(location.hash === '#quiz' ? 'quiz' : 'learn'));

// Ctrl+K / ⌘K 或 / 直接到搜索框（测验页没有搜索框）
document.addEventListener('keydown', e => {
  const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName);
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault();
    if (learn && mode === 'learn') learn.focusSearch();
  } else if (e.key === '/' && !typing) {
    e.preventDefault();
    if (learn && mode === 'learn') learn.focusSearch();
  }
});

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
  let loading = null;
  loadQuiz = () => (loading ||= import('./quiz.js')
    .then(({ mountQuiz }) => (quiz ||= mountQuiz({
      wrap: $('quiz'),
      card: $('qcard'),
      side: $('qside'),
      // 测验里点「去学习」：回到学习页并选中那个音标
      onLearn: id => {
        setMode('learn');
        if (id) learn.select(id, { gesture: true, scroll: true });
      },
    }, model)))
    .catch(err => { loading = null; throw err; }));      // 失败了下次点还能再试
  if (location.hash === '#quiz') setMode('quiz');
  // 空闲时先把 48 段音标音频取回来，之后一悬停就有声音；测验模块也挑这个时候加载
  player.prefetch(model.symbols.map(s => ({ kind: 'symbol', key: s.id })));
  const idle = window.requestIdleCallback || (fn => setTimeout(fn, 1200));
  idle(() => { loadQuiz().catch(() => {}); }, { timeout: 4000 });
  initOffline(model);
}

main();
