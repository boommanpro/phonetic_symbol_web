// 右上角的 GitHub 按钮。
// 星标数先显示发布时写进 index.html 的数字（scripts/bake_stars.py，部署时自动运行），页面空闲时再向 GitHub 查一次最新的。
// 这是全站唯一的站外请求：查不到就留着原来的数字，不影响任何功能。

// 和 GitHub 自己的写法一样：999 以内写全，1000 以上写成 1.2k
export const formatStars = n => (n < 1000 ? String(n) : `${(n / 1000).toFixed(1).replace(/\.0$/, '')}k`);

export function initStars(link) {
  if (!link) return;
  const num = link.querySelector('[data-star-count]');
  const repo = new URL(link.href).pathname.replace(/^\/+|\/+$/g, '');      // 链接是 github.com/<用户>/<仓库>
  let stars = Math.max(0, Number(link.dataset.stars) || 0);
  const paint = () => {
    num.textContent = formatStars(stars);
    link.setAttribute('aria-label', `在 GitHub 上查看或加星标（目前 ${stars} 个星）`);
  };
  paint();

  const idle = window.requestIdleCallback || (fn => setTimeout(fn, 1500));
  idle(async () => {
    if (!navigator.onLine) return;                     // 断网时不去问，免得白等一场
    const stop = new AbortController();
    const timer = setTimeout(() => stop.abort(), 6000);
    try {
      const res = await fetch(`https://api.github.com/repos/${repo}`, { signal: stop.signal });
      if (!res.ok) return;                             // 查得太勤被拒（403）或别的错误：留着原来的数字
      const n = (await res.json()).stargazers_count;
      if (Number.isFinite(n) && n !== stars) { stars = n; paint(); }
    } catch (err) {
      /* 没网或超时：留着原来的数字 */
    } finally {
      clearTimeout(timer);
    }
  }, { timeout: 4000 });
}
