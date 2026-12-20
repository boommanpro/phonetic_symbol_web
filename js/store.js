// 本机存储的薄封装：隐私模式或禁用 localStorage 时静默降级，不影响页面其它功能。

const PREFIX = 'psw.';

function available() {
  try {
    const k = PREFIX + 'test';
    localStorage.setItem(k, '1');
    localStorage.removeItem(k);
    return true;
  } catch (err) {
    return false;
  }
}
const ok = available();

export const store = {
  get(name, fallback) {
    if (!ok) return fallback;
    try {
      const raw = localStorage.getItem(PREFIX + name);
      return raw === null ? fallback : JSON.parse(raw);
    } catch (err) {
      return fallback;
    }
  },
  set(name, value) {
    if (!ok) return false;
    try {
      localStorage.setItem(PREFIX + name, JSON.stringify(value));
      return true;
    } catch (err) {
      return false;
    }
  },
};
