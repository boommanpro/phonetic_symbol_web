// 测验模式：听音选音标、听词选音标、哪个词含这个音。
// 答错马上讲解；错题记在本机，本轮末尾会再出现一次，也可以单独练错题。
// 设置和统计都只存在这台设备的浏览器里。

import { player } from './audio.js';
import { icon, esc, toast } from './ui.js';
import { store } from './store.js';
import { mastered } from './mastered.js';

const TYPES = [
  { id: 'symbol', name: '听音选音标', title: '听发音，选出正确的音标', sub: '空格键再听一次 · 干扰项取自同一分类' },
  { id: 'word', name: '听词选音标', title: '听单词，选出它含有的音标', sub: '空格键再听一次 · 四个选项只有一个在这个词里' },
  { id: 'which', name: '哪个词含这个音', title: '哪个单词含有', sub: '先听一遍这个音 · 四个词里只有一个含它' },
];
const COUNTS = [10, 20, 50];
const KEY = 'quiz';

const shuffle = arr => {
  const a = arr.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
};
const today = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
};

export function mountQuiz(ctx, model) {
  const { wrap, card, side } = ctx;

  // ---------- 设置与统计，都记在本机 ----------
  const saved = store.get(KEY, {}) || {};
  const settings = { scope: 'all', onlyNew: false, count: 10, types: TYPES.map(t => t.id), ...(saved.settings || {}) };
  settings.types = settings.types.filter(t => TYPES.some(x => x.id === t));
  if (!settings.types.length) settings.types = TYPES.map(t => t.id);
  if (!COUNTS.includes(settings.count)) settings.count = 10;
  if (!['all', 'vowel', 'consonant', 'wrong'].includes(settings.scope)) settings.scope = 'all';
  const stats = { day: today(), answered: 0, correct: 0, wrong: {}, ...(saved.stats || {}) };
  if (stats.day !== today()) {                  // 「今日练习」每天重新数；错题留着，直到用户清空
    stats.day = today();
    stats.answered = 0;
    stats.correct = 0;
  }
  const save = () => store.set(KEY, { settings, stats });

  let round = null;                             // 本轮
  let active = false;
  const allIds = model.symbols.map(s => s.id);
  const firstGroup = model.categories[0].group;
  const groups = {
    vowel: model.categories.filter(c => c.group === firstGroup).flatMap(c => c.symbols),
    consonant: model.categories.filter(c => c.group !== firstGroup).flatMap(c => c.symbols),
  };

  // ---------- 出题 ----------
  // 四个音标选项：正确答案、最易混的那个音、同一分类里的、其它分类里的
  function symbolOptions(answer, avoid) {
    const out = [answer];
    const take = id => {
      if (out.length < 4 && id && !out.includes(id) && !(avoid && avoid(id))) out.push(id);
    };
    const p = model.partner.get(answer);
    if (p) take(p.id);
    for (const id of shuffle(model.catOf.get(answer).symbols)) take(id);
    for (const id of shuffle(allIds)) take(id);
    return shuffle(out);
  }

  function makeQuestion(type, answer) {
    const s = model.byId.get(answer);
    if (type === 'word') {
      const word = s.words[Math.floor(Math.random() * s.words.length)];
      const inside = model.soundsIn(word);
      // 干扰项不能也出现在这个词里，否则答案不止一个
      const options = symbolOptions(answer, id => inside.includes(model.byId.get(id).symbol));
      return { type, answer, word, options };
    }
    if (type === 'which') {
      const right = s.words[Math.floor(Math.random() * s.words.length)];
      const wrong = shuffle(model.used.filter(w => !model.soundsIn(w).includes(s.symbol))).slice(0, 3);
      return { type, answer, options: shuffle([{ word: right, yes: true }, ...wrong.map(word => ({ word, yes: false }))]) };
    }
    return { type, answer, options: symbolOptions(answer) };
  }

  // 这一轮从哪些音标里出题
  function pool(only) {
    let ids = allIds;
    let note = '';
    if (only) ids = allIds.filter(id => only.has(id));
    else if (groups[settings.scope]) ids = groups[settings.scope];
    else if (settings.scope === 'wrong') ids = allIds.filter(id => stats.wrong[id]);
    if (settings.onlyNew && ids.some(id => !mastered.has(id))) ids = ids.filter(id => !mastered.has(id));
    if (!ids.length) {
      ids = only && only.size ? [...only] : allIds;
      note = settings.scope === 'wrong' && !only ? '还没有错题，先出全部音标' : '这个范围里没有可出的题，先出全部音标';
    }
    return { ids, note };
  }

  function buildQuestions(ids) {
    const list = shuffle(settings.types.flatMap(t => ids.map(id => [t, id])));
    // 之前答错过的音标排到前面，这一轮就能再遇到
    list.sort((a, b) => (stats.wrong[b[1]] ? 1 : 0) - (stats.wrong[a[1]] ? 1 : 0));
    const out = list.slice(0, settings.count).map(([t, id]) => makeQuestion(t, id));
    for (let i = 1; i < out.length; i++) {       // 同一个音标不要连着出两题
      if (out[i].answer !== out[i - 1].answer) continue;
      const j = out.findIndex((q, k) => k > i && q.answer !== out[i - 1].answer);
      if (j > 0) [out[i], out[j]] = [out[j], out[i]];
    }
    return out;
  }

  // ---------- 播放 ----------
  const sym = id => ({ kind: 'symbol', key: id });
  const word = w => ({ kind: 'word', key: w });
  const playQuestion = (q, gesture) => player.playSequence(q.type === 'word' ? [word(q.word)] : [sym(q.answer)], { gesture });

  // 答完再听一遍：答对就放正确的；答错把自己选的和正确的轮流放，听清区别
  function playAnswer(q, ok, chosen) {
    if (q.type === 'which') {
      const right = q.options.find(o => o.yes).word;
      return player.playSequence(ok ? [word(right)] : [word(q.options[chosen].word), word(right)], { gesture: true });
    }
    const right = [sym(q.answer)];
    const mine = [sym(q.options[chosen])];
    const items = ok ? (q.type === 'word' ? [...right, word(q.word)] : right)
      : q.type === 'word' ? [...mine, ...right, word(q.word)] : [...mine, ...right, ...mine, ...right];
    player.playSequence(items, { gesture: true });
  }

  // ---------- 题卡 ----------
  const current = () => round.queue[round.i];
  const isWords = q => q.type === 'which';
  const progressLabel = () => (round.i < round.total ? `第 <b>${round.i + 1}</b> / ${round.total} 题` : '错题重做');

  function questionHtml(q) {
    const s = model.byId.get(q.answer);
    const t = TYPES.find(x => x.id === q.type);
    const cat = model.catOf.get(q.answer).id;
    const mark = `<span class="ipa qsym" data-cat="${cat}">/${esc(s.symbol)}/</span>`;
    const title = q.type === 'which' ? `${t.title} ${mark}？` : t.title;
    const sub = q.type === 'word' ? `单词 <b>${esc(q.word)}</b> · 空格键再听一次` : t.sub;
    const opts = isWords(q)
      ? q.options.map((o, i) => `<button type="button" class="opt opt-word" data-word="${esc(o.word)}" data-i="${i}"><b>${esc(o.word)}</b><span class="wipa ipa"></span></button>`).join('')
      : q.options.map((id, i) => {
        const o = model.byId.get(id);
        return `<button type="button" class="opt" data-id="${id}" data-cat="${model.catOf.get(id).id}" data-i="${i}">`
          + `<b class="ipa">/${esc(o.symbol)}/</b><span>${o.words.map(esc).join(' · ')}</span></button>`;
      }).join('');
    return `
<div class="qhead">
  <div class="qtype" role="group" aria-label="题型">${TYPES.map(x => `<button type="button" data-type="${x.id}" aria-pressed="${settings.types.includes(x.id)}">${x.name}</button>`).join('')}</div>
  <div class="qmeta"><span>${progressLabel()}</span><span class="streak${round.streak >= 2 ? ' is-on' : ''}">${icon('flame', 16, 1.6)} 连对 ${round.streak}</span></div>
</div>
<div class="qbar"><i style="width:${(round.i / round.queue.length * 100).toFixed(1)}%"></i></div>
<div class="listen">
  <button type="button" class="bigplay" data-act="replay" aria-label="再听一次">${icon('play', 40)}</button>
  <div class="qstem"><div class="qtitle">${title}</div><div class="qsub">${sub}</div></div>
</div>
<div class="opts" role="group" aria-label="选项" data-qtype="${q.type}" data-answer="${q.answer}" data-word="${esc(q.word || '')}">${opts}</div>
<div class="qslot" aria-live="polite"></div>
<div class="qfoot"><span class="ghost kbd">${icon('keyboard', 17, 1.6)} 键盘 1–4 作答</span></div>`;
  }

  function explainHtml(q, ok, chosen) {
    const s = model.byId.get(q.answer);
    const tag = (symbol, cls) => `<b class="ipa ${cls}">/${esc(symbol)}/</b>`;
    let text;
    if (isWords(q)) {
      const right = q.options.find(o => o.yes).word;
      const miss = q.options.filter(o => !o.yes).map(o => `${esc(o.word)} <span class="ipa">/${model.ipa[o.word]}/</span>`).join('、');
      const mine = ok ? '' : `<p>你选的 ${esc(q.options[chosen].word)} 里是 `
        + `${model.soundsIn(q.options[chosen].word).map(t => `<span class="ipa">/${esc(t)}/</span>`).join(' ')}，没有这个音。</p>`;
      text = `<p>正确答案是 ${esc(right)} <span class="ipa">/${model.ipa[right]}/</span>，里面有 ${tag(s.symbol, 'g')}；${miss} 里没有。</p>`
        + mine + `<p>${esc(s.tip)}。</p>`;
    } else {
      text = `<p>正确答案是 ${tag(s.symbol, 'g')}：${esc(s.tip)}。`;
      if (!ok) {
        const o = model.byId.get(q.options[chosen]);
        const p = model.partner.get(q.answer);
        text += p && p.id === o.id
          ? `两者的区别：${tag(s.symbol, 'g')} ${esc(p.self)}；${tag(o.symbol, 'r')} ${esc(p.other)}。`
          : `你选的 ${tag(o.symbol, 'r')}：${esc(o.tip)}。`;
      }
      text += ` 常见错误：${esc(s.mistake)}。</p>`;
    }
    return `<div class="explain">${icon('bulb', 20, 1.6)}<div>${text}`
      + (ok ? '' : '<p class="dim">已记入错题，本轮末尾会再出现一次。</p>')
      + `<button type="button" class="linkbtn" data-act="learn" data-id="${q.answer}">去学习页看口型视频和要点</button></div></div>`;
  }

  // 新题目一出来，焦点就放到大播放键上：之后空格是「再听一次」，1–4 作答，侧栏的按钮不会被空格误触
  function renderQuestion(gesture) {
    const q = current();
    card.innerHTML = questionHtml(q);
    card.querySelector('.bigplay').focus();
    playQuestion(q, gesture);
  }

  function answer(i) {
    if (!round || round.answered) return;
    const q = current();
    const btns = [...card.querySelectorAll('.opt')];
    if (!btns[i]) return;
    const rightIndex = isWords(q) ? q.options.findIndex(o => o.yes) : q.options.indexOf(q.answer);
    const ok = i === rightIndex;
    round.answered = true;
    if (!q.retry) round.done_n += 1;               // 记分只算第一遍；重做是练习
    btns[rightIndex].classList.add('ok');
    btns[rightIndex].insertAdjacentHTML('beforeend', `<span class="st">${icon('check', 15, 2.8)}</span>`);
    if (!ok) {
      btns[i].classList.add('no');
      btns[i].insertAdjacentHTML('beforeend', `<span class="st">${icon('x', 15, 2.8)}</span>`);
    }
    btns.forEach(b => b.setAttribute('aria-disabled', 'true'));
    if (isWords(q)) btns.forEach((b, k) => { b.querySelector('.wipa').textContent = `/${model.ipa[q.options[k].word]}/`; });

    stats.answered += 1;
    if (ok) {
      stats.correct += 1;
      if (!q.retry) round.correct += 1;
      round.streak += 1;
      round.best = Math.max(round.best, round.streak);
      if (q.retry) round.fixed.add(q.answer);
    } else {
      round.streak = 0;
      if (q.retry) round.still.add(q.answer);
      else {
        round.missed.add(q.answer);
        round.queue.push({ ...q, retry: true });        // 本轮末尾再来一次
      }
      stats.wrong[q.answer] = { n: (stats.wrong[q.answer] ? stats.wrong[q.answer].n : 0) + 1, at: Date.now() };
    }
    save();
    card.querySelector('.qslot').innerHTML = explainHtml(q, ok, i);
    card.querySelector('.qfoot').insertAdjacentHTML('beforeend',
      `<button type="button" class="next" data-act="next">${round.i + 1 >= round.queue.length ? '看成绩' : '下一题'} ${icon('arrow', 18, 2)}</button>`);
    const streak = card.querySelector('.streak');
    streak.classList.toggle('is-on', round.streak >= 2);
    streak.innerHTML = `${icon('flame', 16, 1.6)} 连对 ${round.streak}`;
    card.querySelector('.qbar i').style.width = `${((round.i + 1) / round.queue.length * 100).toFixed(1)}%`;
    card.querySelector('.next').focus();               // 空格或回车直接到下一题
    renderSide();
    playAnswer(q, ok, i);
  }

  function next() {
    player.stop();
    round.answered = false;
    round.i += 1;
    if (round.i >= round.queue.length) showResult();
    else renderQuestion(true);
  }

  function resultHtml() {
    const n = round.total;
    const pct = n ? Math.round(round.correct / n * 100) : 0;
    const secs = Math.max(1, Math.round((Date.now() - round.started) / 1000));
    const time = secs >= 60 ? `${Math.floor(secs / 60)} 分 ${secs % 60} 秒` : `${secs} 秒`;
    const msg = pct === 100 ? '全对，漂亮！' : pct >= 80 ? '很不错，继续保持' : pct >= 60 ? '有进步，把错题再听几遍' : '别急，回到学习页把这几个音多听几遍';
    const chips = [...round.missed].sort((a, b) => a - b).map(id => {
      const s = model.byId.get(id);
      return `<button type="button" class="pc" data-act="learn" data-id="${id}"><b class="ipa">/${esc(s.symbol)}/</b>`
        + `<span class="pw">${round.fixed.has(id) ? '重做时答对了' : round.still.has(id) ? '重做时又错了' : '没有做到重做'}</span></button>`;
    }).join('');
    return `
<div class="qresult">
  <div class="rscore"><b>${round.correct}</b><span>/ ${n}</span></div>
  <p class="rline">正确率 ${pct}% · 最多连对 ${round.best} · 用时 ${time}</p>
  <p class="rmsg">${msg}</p>
  ${round.missed.size ? `<div class="lab">第一遍答错的音标 · 点开去学习页</div><div class="wronglist">${chips}</div>` : ''}
  <div class="rbtns">
    <button type="button" class="next" data-act="again">${icon('refresh', 17, 1.8)} 再来一轮</button>
    ${round.missed.size ? '<button type="button" class="ghost" data-act="retry">只练这些错题</button>' : ''}
    <button type="button" class="ghost" data-act="learn">回到学习</button>
  </div>
</div>`;
  }

  function showResult() {
    round.done = true;
    card.innerHTML = resultHtml();
    renderSide();
    card.querySelector('[data-act="again"]').focus({ preventScroll: true });
  }

  function startRound(only) {
    player.stop();
    const { ids, note } = pool(only);
    const list = buildQuestions(ids);
    round = { queue: list, total: list.length, i: 0, correct: 0, done_n: 0, streak: 0, best: 0, answered: false, done: false,
              missed: new Set(), fixed: new Set(), still: new Set(), started: Date.now() };
    if (note) toast(note);
    renderQuestion(true);
    renderSide();
  }

  // ---------- 侧栏：范围、出题方式、进度 ----------
  function renderSide() {
    const wrongN = Object.keys(stats.wrong).length;
    const done = round ? round.done_n : 0;
    const right = round ? round.correct : 0;
    const pct = done ? Math.round(right / done * 100) : 0;
    side.innerHTML = `
<h3>练习范围</h3>
<div class="scope" role="group" aria-label="练习范围">
  <button type="button" data-scope="all" aria-pressed="${settings.scope === 'all'}">全部 ${allIds.length}</button>
  <button type="button" data-scope="vowel" aria-pressed="${settings.scope === 'vowel'}">元音 ${groups.vowel.length}</button>
  <button type="button" data-scope="consonant" aria-pressed="${settings.scope === 'consonant'}">辅音 ${groups.consonant.length}</button>
  <button type="button" data-scope="wrong" aria-pressed="${settings.scope === 'wrong'}">只练错题 <b>${wrongN}</b></button>
</div>
<h3>出题方式</h3>
<div class="row"><span id="lab-only-new">只出未掌握的音标</span><button type="button" class="sw" role="switch" aria-checked="${settings.onlyNew}" aria-labelledby="lab-only-new" data-act="only-new"></button></div>
<div class="row"><span>每轮题数</span><span class="cnt" role="group" aria-label="每轮题数">${COUNTS.map(n => `<button type="button" data-count="${n}" aria-pressed="${settings.count === n}">${n}</button>`).join('')}</span></div>
<h3>本轮</h3>
<div class="stat"><div><b class="g">${right}</b><span>答对</span></div><div><b class="r">${done - right}</b><span>答错</span></div><div><b>${pct}%</b><span>正确率</span></div></div>
<h3>累计</h3>
<div class="row"><span>已掌握</span><b>${mastered.size} / ${allIds.length}</b></div>
<div class="row"><span>今日练习</span><b>${stats.answered} 题</b></div>
<div class="row"><span>错题</span><b>${wrongN ? `${wrongN} 个 <button type="button" class="linkbtn" data-act="clear-wrong">清空</button>` : '0 个'}</b></div>
<p class="dim">进度只保存在本机浏览器，不上传</p>`;
  }

  function toggleType(t) {
    const has = settings.types.includes(t);
    if (has && settings.types.length === 1) return;        // 至少留一种题型
    settings.types = has ? settings.types.filter(x => x !== t) : [...settings.types, t];
    save();
    startRound();
  }

  wrap.addEventListener('click', e => {
    const opt = e.target.closest('.opt');
    if (opt) return answer(Number(opt.dataset.i));
    const type = e.target.closest('[data-type]');
    if (type) return toggleType(type.dataset.type);
    const scope = e.target.closest('[data-scope]');
    if (scope) {
      settings.scope = scope.dataset.scope;
      save();
      return startRound();
    }
    const count = e.target.closest('[data-count]');
    if (count) {
      settings.count = Number(count.dataset.count);
      save();
      return startRound();
    }
    const act = e.target.closest('[data-act]');
    if (!act) return;
    switch (act.dataset.act) {
      case 'replay': if (round && !round.done) playQuestion(current(), true); break;
      case 'next': if (round && round.answered) next(); break;
      case 'again': startRound(); break;
      case 'retry': startRound(new Set(round.missed)); break;
      case 'learn': ctx.onLearn(Number(act.dataset.id) || 0); break;
      case 'only-new':
        settings.onlyNew = !settings.onlyNew;
        save();
        startRound();
        break;
      case 'clear-wrong':
        stats.wrong = {};
        save();
        if (settings.scope === 'wrong') startRound();
        else renderSide();
        toast('错题已清空');
        break;
      default: break;
    }
  });

  // 键盘：1–4 作答；空格再听一次，答完之后空格、回车或右方向键到下一题
  function onKey(e) {
    if (!active || !round || round.done || e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
    if (/^[1-4]$/.test(e.key)) {
      e.preventDefault();
      answer(Number(e.key) - 1);
      return;
    }
    const onButton = e.target.closest('button, [role="switch"]');
    if ((e.key === ' ' || e.key === 'Enter' || e.key === 'ArrowRight') && !onButton) {
      e.preventDefault();
      if (round.answered) next();
      else if (e.key !== 'ArrowRight') playQuestion(current(), true);
    }
  }
  document.addEventListener('keydown', onKey);
  mastered.on(() => { if (active) renderSide(); });

  return {
    // 进入测验：没有进行中的一轮就新开一轮，否则接着上一题
    start() {
      active = true;
      if (!round || round.done) startRound();
      else if (round.answered) next();
      else { renderQuestion(true); renderSide(); }
    },
    stop() {
      active = false;
      player.stop();
    },
    get active() { return active; },
  };
}
