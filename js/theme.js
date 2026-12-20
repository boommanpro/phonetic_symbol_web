// 深色模式：默认跟随系统，手动切换后记在本机。
// 页面一打开时的主题由 index.html 里的一段内联脚本先设好，避免闪一下白屏。

import { icon } from './ui.js';
import { store } from './store.js';

const root = document.documentElement;
const systemDark = window.matchMedia('(prefers-color-scheme: dark)');
export const isDark = () => root.dataset.theme === 'dark';

export function initTheme(button) {
  const apply = dark => {
    if (dark) root.dataset.theme = 'dark';
    else delete root.dataset.theme;
    button.innerHTML = icon(dark ? 'sun' : 'moon', 18);
    const label = dark ? '切换到浅色模式' : '切换到深色模式';
    button.title = label;
    button.setAttribute('aria-label', label);
    button.setAttribute('aria-pressed', String(dark));
  };
  apply(isDark());
  button.addEventListener('click', () => {
    const next = !isDark();
    store.set('theme', next ? 'dark' : 'light');
    apply(next);
  });
  // 没有手动选过的话，系统切换时跟着变
  systemDark.addEventListener('change', e => { if (!store.get('theme', null)) apply(e.matches); });
}
