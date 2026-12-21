// 零散的界面工具：内联图标、转义、底部轻提示。

const ICONS = {
  play: '<path d="M8.5 5.5v13l10.5-6.5z" fill="currentColor" stroke="none"/>',
  speaker: '<path d="M11 5 6.5 9H3.5v6h3L11 19z"/><path d="M15 9a4.2 4.2 0 0 1 0 6"/><path d="M18 6.3a8.2 8.2 0 0 1 0 11.4"/>',
  x: '<path d="M6 6l12 12M18 6 6 18"/>',
  swap: '<path d="M4 8h13l-3.2-3.2M20 16H7l3.2 3.2"/>',
  check: '<path d="M5 12.5l4.6 4.6L19 7.5"/>',
  bulb: '<path d="M9 18h6M10 21h4"/><path d="M8.2 14.3A6.6 6.6 0 1 1 15.8 14.3c-.9.8-1.3 1.5-1.3 2.7h-5c0-1.2-.4-1.9-1.3-2.7z"/>',
  warn: '<path d="M12 4 2.8 19.5h18.4z"/><path d="M12 10v4.6M12 17.2v.2"/>',
  turtle: '<path d="M5 13a7 6 0 0 1 14 0z"/><path d="M3.5 13h17M7 16.2l-1 1.6M12 16.6v2M17 16.2l1 1.6"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="M16.5 16.5 21 21"/>',
  moon: '<path d="M20.5 13.5A8.5 8.5 0 1 1 10.5 3.5a6.6 6.6 0 0 0 10 10z"/>',
  sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2.5M12 19v2.5M2.5 12H5M19 12h2.5M5 5l1.8 1.8M17.2 17.2 19 19M5 19l1.8-1.8M17.2 6.8 19 5"/>',
  filter: '<path d="M4 6h16M7 12h10M10 18h4"/>',
  expand: '<path d="M9 4H4v5M15 4h5v5M9 20H4v-5M15 20h5v-5"/>',
  keyboard: '<rect x="3" y="7" width="18" height="10" rx="2"/><path d="M7 10.5h.2M11 10.5h.2M15 10.5h.2M7 13.6h10"/>',
  arrow: '<path d="M5 12h13M13 6.5 18.5 12 13 17.5"/>',
  flame: '<path d="M12 3.5s1 3.2-1.3 5.6C8.7 11.2 7 12.5 7 15a5 5 0 0 0 10 0c0-1.9-1-3.1-1.8-4.2-.5 1.1-1.2 1.6-2 1.8.6-2.6.2-5.6-1.2-9.1z"/>',
  star: '<path d="M12 3.6l2.5 5.2 5.7.8-4.1 4 1 5.7L12 16.6l-5.1 2.7 1-5.7-4.1-4 5.7-.8z"/>',
  refresh: '<path d="M20 12a8 8 0 1 1-2.3-5.7M20 4v5h-5"/>',
};

export function icon(name, size = 18, stroke = 1.8) {
  return `<svg viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="${stroke}" `
    + `stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ''}</svg>`;
}

export function esc(text) {
  return String(text).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

let el = null;
let timer = 0;

export function toast(message, { iconName = 'speaker', hint = '', sticky = false, timeout = 3200, action = null } = {}) {
  if (!el) {
    el = document.createElement('div');
    el.className = 'toast';
    el.setAttribute('role', 'status');
    document.body.appendChild(el);
  }
  clearTimeout(timer);
  el.innerHTML = icon(iconName) + `<span>${esc(message)}</span>` + (hint ? `<small>${esc(hint)}</small>` : '')
    + (action ? `<button type="button" class="toastact">${esc(action.label)}</button>` : '');
  el.classList.toggle('has-action', !!action);          // 带按钮时提示本身要能点
  if (action) el.querySelector('.toastact').addEventListener('click', action.run);
  el.classList.add('is-on');
  if (!sticky) timer = setTimeout(hideToast, timeout);
}

export function hideToast() {
  clearTimeout(timer);
  if (el) el.classList.remove('is-on');
}
