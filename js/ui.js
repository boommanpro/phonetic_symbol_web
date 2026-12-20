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

export function toast(message, { iconName = 'speaker', hint = '', sticky = false, timeout = 3200 } = {}) {
  if (!el) {
    el = document.createElement('div');
    el.className = 'toast';
    el.setAttribute('role', 'status');
    document.body.appendChild(el);
  }
  clearTimeout(timer);
  el.innerHTML = icon(iconName) + `<span>${esc(message)}</span>` + (hint ? `<small>${esc(hint)}</small>` : '');
  el.classList.add('is-on');
  if (!sticky) timer = setTimeout(hideToast, timeout);
}

export function hideToast() {
  clearTimeout(timer);
  if (el) el.classList.remove('is-on');
}
