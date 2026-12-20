// 搜索：按音标或例词找卡片。输入时把不匹配的卡片变暗，回车选中第一个结果。
// 输入 /æ/、æ、:、ː 都能找到同一个音标。

export function createSearch(model, { input, box, onSelect }) {
  const count = box.querySelector('.count');
  let hits = [];

  const norm = q => q.trim().toLowerCase().replace(/[\/\s]/g, '').replace(/:/g, 'ː');

  function run() {
    const q = norm(input.value);
    if (!q) hits = [];
    else {
      const rank = s => s.symbol === q ? 0 : s.symbol.includes(q) ? 1 : s.words.some(w => w.includes(q)) ? 2 : 9;
      hits = model.symbols.map(s => [rank(s), s.id]).filter(([r]) => r < 9).sort((a, b) => a[0] - b[0]).map(([, id]) => id);
    }
    box.classList.toggle('has-count', !!q);
    count.textContent = q ? (hits.length ? `${hits.length} 个结果` : '没有匹配的音标') : '';
    return { q, hits };
  }

  input.addEventListener('input', run);
  input.addEventListener('keydown', e => {
    if (e.key === 'Enter') {
      e.preventDefault();
      if (hits.length) onSelect(hits[0]);
    } else if (e.key === 'Escape' && input.value) {
      input.value = '';
      input.dispatchEvent(new Event('input', { bubbles: true }));   // 让音标表跟着恢复
      input.blur();
      e.stopPropagation();
    }
  });

  return {
    run,
    clear() { input.value = ''; return run(); },
    focus() { input.focus(); input.select(); },
  };
}
