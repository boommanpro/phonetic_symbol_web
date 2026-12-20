// 读取 data/symbols.json，整理成页面各处直接使用的形状。
// 这是全站唯一的数据来源：音标、例词、发音要点、易混对、例词音标都在这一个文件里。

export async function loadData(url = 'data/symbols.json') {
  let res;
  try {
    res = await fetch(url);
  } catch (err) {
    throw new Error(location.protocol === 'file:' ? 'file' : 'network');
  }
  if (!res.ok) throw new Error('http');
  return build(await res.json());
}

export function build(raw) {
  const symbols = raw.symbols.map(s => ({ ...s }));
  const byId = new Map(symbols.map(s => [s.id, s]));
  const categories = raw.categories.map(c => ({ ...c }));
  const catOf = new Map(categories.flatMap(c => c.symbols.map(id => [id, c])));

  // 一个音标最易混淆的另一个音标：取 pairs 里第一次出现的那一对
  const partner = new Map();
  for (const p of raw.pairs) {
    if (!partner.has(p.a)) partner.set(p.a, { id: p.b, self: p.aDesc, other: p.bDesc });
    if (!partner.has(p.b)) partner.set(p.b, { id: p.a, self: p.bDesc, other: p.aDesc });
  }

  const ipa = raw.transcriptions;
  const wordsOf = word => symbols.filter(s => s.words.includes(word)).map(s => s.id);
  const used = [...new Set(symbols.flatMap(s => s.words))];

  return {
    symbols, byId, categories, catOf, partner, ipa, used,
    owners: new Map(used.map(w => [w, wordsOf(w)])),
    soundsIn(word) {           // 例词的音标里出现了哪些音标（按最长匹配拆分）
      const rest = ipa[word] || '';
      const tokens = symbols.map(s => s.symbol).sort((a, b) => b.length - a.length);
      const out = [];
      let text = rest;
      while (text) {
        const hit = tokens.find(t => text.startsWith(t));
        if (!hit) break;
        out.push(hit);
        text = text.slice(hit.length);
      }
      return out;
    },
  };
}
