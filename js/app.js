// 入口：加载数据、挂载学习页、处理「开启声音」的提示。

import { loadData } from './data.js';
import { player } from './audio.js';
import { toast, hideToast } from './ui.js';
import { mount as mountLearn } from './learn.js';

const chart = document.getElementById('chart');

const unlock = () => toast('点按任意位置开启声音', { hint: '浏览器要求先有一次点击，只需一次', sticky: true });
player.on(type => (type === 'activate' ? hideToast() : unlock()));
if (!player.activated) unlock();

async function main() {
  let model;
  try {
    model = await loadData();
  } catch (err) {
    const why = err.message === 'file'
      ? '这个页面需要通过 HTTP 打开。请在仓库目录运行 <code>python3 scripts/serve.py</code>，不要直接双击 index.html。'
      : '音标数据加载失败，请检查网络后刷新页面。';
    chart.innerHTML = `<div class="load-error"><b>页面没有加载完整</b><p>${why}</p></div>`;
    return;
  }
  mountLearn(chart, model);
  // 空闲时先把 48 段音标音频取回来，之后一悬停就有声音
  player.prefetch(model.symbols.map(s => ({ kind: 'symbol', key: s.id })));
}

main();
