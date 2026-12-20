// 「已掌握」：练会的音标记在本机浏览器里，不上传。

import { store } from './store.js';

const KEY = 'mastered';
let ids = new Set((store.get(KEY, []) || []).filter(n => Number.isInteger(n)));
const listeners = new Set();

function save() {
  store.set(KEY, [...ids].sort((a, b) => a - b));
}

export const mastered = {
  has: id => ids.has(id),
  all: () => [...ids],
  get size() { return ids.size; },
  set(id, on) {
    if (on) ids.add(id);
    else ids.delete(id);
    save();
    for (const fn of listeners) fn();
  },
  clear() {
    ids = new Set();
    save();
    for (const fn of listeners) fn();
  },
  on(fn) { listeners.add(fn); },
};
