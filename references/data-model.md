# 数据结构与代码导读

改数据或改页面前读这一页。`SKILL.md` 只讲流程，细节都在这里。

## 目录

| 路径 | 作用 |
| --- | --- |
| `index.html` | 网站本体：结构、样式、交互都在这一个文件里 |
| `phonetic_words.json` | 音标编号 → 例词数组 |
| `video/phonetic-N.mp4` | 第 N 个音标的发音。页面用 `<audio>` 播放视频文件的音轨 |
| `audio/phonetic-N.mp3` | 可选的纯音频回退：`video/` 里的文件加载失败时才会用到 |
| `words-voice/word-<单词>.mp3` | 例词发音。文件名就是例词本身，所以例词只能是纯字母 |
| `words-voice/word-<类别>_<n>.mp3` | 音标自身发音的原始文件（抓取时一并保存），站点不引用，见下方对照表 |
| `docs/` | logo、favicon、截图、分享卡片 |
| `auto_download.py` / `extract_words.py` | 从源站抓取音视频与例词 |

## 编号对照表

编号是所有资源的钥匙：按钮链接 `…/dN.html`、发音文件 `phonetic-N`、JSON 的键 `"N"` 用的是同一个数。

| # | 音标 | 分类 | 例词 | 音标原音文件 |
| --- | --- | --- | --- | --- |
| 1 | /i:/ | 长元音 | bee, we, read | `word-long_vowel_i.mp3` |
| 2 | /ɜ:/ | 长元音 | bird, word, work | `word-long_vowel_3.mp3` |
| 3 | /ɑ:/ | 长元音 | mark, shark, father | `word-long_vowel_2.mp3` |
| 4 | /ɔ:/ | 长元音 | caught, walk, board | `word-long_vowel_4.mp3` |
| 5 | /u:/ | 长元音 | cool, rude, tooth | `word-long_vowel_u.mp3` |
| 6 | /ɪ/ | 短元音 | little, sit, fish | `word-short_vowel_I.mp3` |
| 7 | /e/ | 短元音 | bed, red, egg | `word-short_vowel_e.mp3` |
| 8 | /æ/ | 短元音 | mass, ant, lamb | `word-short_vowel_5.mp3` |
| 9 | /ə/ | 短元音 | center, panda, actor | `word-short_vowel_6.mp3` |
| 10 | /ʌ/ | 短元音 | cup, bus, sun | `word-short_vowel_7.mp3` |
| 11 | /ɒ/ | 短元音 | dog, box, stop | `word-short_vowel_8.mp3` |
| 12 | /ʊ/ | 短元音 | book, good, full | `word-short_vowel_9.mp3` |
| 13 | /eɪ/ | 双元音 | wait, late, hate | `word-two_vowel_ei.mp3` |
| 14 | /aɪ/ | 双元音 | my, why, write | `word-two_vowel_1.mp3` |
| 15 | /ɔɪ/ | 双元音 | noise, point, oil | `word-two_vowel_4.mp3` |
| 16 | /aʊ/ | 双元音 | mouse, town, cloud | `word-two_vowel_2.mp3` |
| 17 | /əʊ/ | 双元音 | pose, mode, know | `word-two_vowel_5.mp3` |
| 18 | /ɪə/ | 双元音 | beer, mere, deer | `word-two_vowel_6.mp3` |
| 19 | /eə/ | 双元音 | bear, wear, fare | `word-two_vowel_3.mp3` |
| 20 | /ʊə/ | 双元音 | poor, tour, pure | `word-two_vowel_7.mp3` |
| 21 | /p/ | 清辅音 | sip, put, cup | `word-consonant_p.mp3` |
| 22 | /t/ | 清辅音 | tomorrow, today, top | `word-consonant_t.mp3` |
| 23 | /k/ | 清辅音 | cat, cup, card | `word-consonant_k.mp3` |
| 24 | /f/ | 清辅音 | fish, free, floor | `word-consonant_f.mp3` |
| 25 | /s/ | 清辅音 | nice, bus, sit | `word-consonant_s.mp3` |
| 26 | /ʃ/ | 清辅音 | ship, fish, shirt | `word-consonant_1.mp3` |
| 27 | /θ/ | 清辅音 | path, think, math | `word-consonant_2.mp3` |
| 28 | /h/ | 清辅音 | hut, hello, home | `word-consonant_h.mp3` |
| 29 | /tʃ/ | 清辅音 | chick, coach, rich | `word-consonant_6.mp3` |
| 30 | /ts/ | 清辅音 | eats, cats, gifts | `word-consonant_ts.mp3` |
| 31 | /tr/ | 清辅音 | track, tree, trill | `word-consonant_tr.mp3` |
| 32 | /b/ | 浊辅音 | bread, club, lab | `word-consonant_b.mp3` |
| 33 | /d/ | 浊辅音 | dog, card, bed | `word-consonant_d.mp3` |
| 34 | /g/ | 浊辅音 | egg, dig, gate | `word-consonant_g.mp3` |
| 35 | /v/ | 浊辅音 | very, dove, ever | `word-consonant_v.mp3` |
| 36 | /z/ | 浊辅音 | seize, zero, size | `word-consonant_z.mp3` |
| 37 | /ʒ/ | 浊辅音 | decision, television, leisure | `word-consonant_3.mp3` |
| 38 | /ð/ | 浊辅音 | they, those, other | `word-consonant_5.mp3` |
| 39 | /r/ | 浊辅音 | read, grass, write | `word-consonant_r.mp3` |
| 40 | /dʒ/ | 浊辅音 | jam, bridge, July | `word-consonant_7.mp3` |
| 41 | /dz/ | 浊辅音 | beds, adds, friends | `word-consonant_dz.mp3` |
| 42 | /dr/ | 浊辅音 | dress, drink, dream | `word-consonant_dr.mp3` |
| 43 | /m/ | 浊辅音 | smart, move, mud | `word-consonant_m.mp3` |
| 44 | /n/ | 浊辅音 | no, hunt, find | `word-consonant_n.mp3` |
| 45 | /ŋ/ | 浊辅音 | spring, sing, ink | `word-consonant_4.mp3` |
| 46 | /l/ | 浊辅音 | line, pool, alive | `word-consonant_l.mp3` |
| 47 | /w/ | 浊辅音 | work, wood, what | `word-consonant_w.mp3` |
| 48 | /j/ | 浊辅音 | yell, yak, youth | `word-consonant_j.mp3` |

合计 5 + 7 + 8 + 11 + 17 = 48 个音标，20 个元音 + 28 个辅音。

「音标原音文件」是抓取脚本从每个音标详情页保存下来的音标自身发音。站点播放的是 `video/` 里的音轨，不引用这些文件；想做一个不带视频的轻量版时，把它们复制成 `audio/phonetic-N.mp3` 即可（页面在视频加载失败时会自动回退到这个路径）。

## phonetic_words.json

```json
{
  "1": ["bee", "we", "read"],
  "2": ["bird", "word", "work"]
}
```

- 键是 `"1"` 到 `"48"` 的字符串，按数字升序排列。
- 值是例词数组，每个音标 3 个，**必须是纯字母**（例词就是文件名）。
- 不要写入 `long_vowel_i`、`short_vowel_5` 这类内部文件名——v1.0.0 及之前它们混进了数据，页面上被当成例词显示出来。

## 页面是怎么用这些数据的

| 操作 | 行为 |
| --- | --- |
| 页面加载 | 请求 `phonetic_words.json`。失败时回退到 `index.html` 里写死的 2 条兜底数据，所以用 `file://` 打开时绝大多数音标没有例词 |
| 悬停音标 | 在 `<body>` 末尾创建或显示 `#tooltip-N` 列出例词，并开始循环播放：音标发音 ×3 → 依次播放每个例词 → 再来一轮 |
| 鼠标离开 | 离开音标且不在悬浮框内时，隐藏悬浮框并停止播放 |
| 点击音标 | 隐藏悬浮框，音标发音播放一次 |
| 双击音标 | 新标签页打开源站详情页 `https://www.yyybabc.com/p/dN.html` |
| 悬停或点击例词 | 播放该单词；被浏览器的自动播放策略拦截时，右下角出现「播放 <单词>」按钮 |
| 触屏点按 | 只触发一次播放，例词框随即被隐藏——移动端看不到例词 |

浏览器不允许页面在用户交互前出声，所以首次打开有一个「我知道了」弹窗。自动化操作时先点 `#closePopup`。

## 改代码时看哪里

| 想改 | 位置（都在 `index.html`） |
| --- | --- |
| 主题色、字体 | `<head>` 里的 `tailwind.config` |
| 按钮和悬浮框样式 | `<style type="text/tailwindcss">` 中的 `.btn-phonetic`、`.word-tooltip`、`.word-item` |
| 开场弹窗 | `#audioPopup`，以及 `DOMContentLoaded` 里的关闭逻辑 |
| 分类与音标 | `<main>` 里 5 个 `<section>`；每个音标是一个 `<a class="btn-phonetic" href="…/dN.html">` |
| 播放逻辑 | `playPhoneticSequence`、`playWordPronunciation`、`stopAllAudio` |
| 悬浮框逻辑 | `document.querySelectorAll('.btn-phonetic').forEach(...)` 里的 `mouseenter` / `mouseleave` / `click` / `dblclick` |
| 分享卡片、图标 | `<head>` 里的 `og:*`、`twitter:card` 和 `<link rel="icon">` |

## 已知约束

- **Tailwind 走 CDN**（`cdn.tailwindcss.com`）：离线或内网环境会丢失全部样式。需要离线使用时，把编译好的 Tailwind CSS 内联进页面。
- **Font Awesome 引入了但没有用到**，`<head>` 里那一行 `<link>` 可以删。
- 悬浮框用 body 级绝对定位，z-index 从 10000 起逐次递增，保证最新出现的在最上层。
- 悬停触发依赖鼠标。触屏设备上只有点按播放，例词列表不会停留。
- 源站 `www.yyybabc.com` 可能无法访问（2026-12 实测连接失败），重新抓取不保证成功。仓库内置的 48 个视频和 181 个音频是完整可用的。
