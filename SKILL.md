---
name: phonetic-symbol-web
description: |
  英语音标学习网站（48 个 IPA 音标 · 悬停发音 · 例词跟读 · 发音要点与易混对比）的 Agent Skill。一条龙把网站在本地跑起来、部署到 GitHub Pages 或任意静态服务器、按需定制（标题、配色、例词、音频、音标），或用站内数据带用户做发音练习。
  触发场景：用户提到「音标」「英语音标」「48个音标」「国际音标」「IPA」「音标表」「学音标」「练发音」「发音练习」「跟读」「纠音」「自然拼读」，想「打开、运行、部署音标网站」或「给孩子、学生搭一个音标学习页」，以及英文 "phonetic symbols"、"IPA chart"、"English pronunciation"、"learn pronunciation"、"phonetic symbol website"。哪怕用户只是说「我想练练音标」也要使用本 skill。
---

# 英语音标学习 · Agent Skill

**这个仓库本身就是 skill**：`SKILL.md` 旁边就是一个可以直接运行的网站。纯静态、零依赖、不请求任何外部资源，48 个音标的发音、131 个例词的发音和口型视频都已内置。装了 skill，Agent 同时拿到了网站和操作它的方法。

## 先判断用户想要什么

| 用户说… | 走哪里 |
| --- | --- |
| 「我想学音标」「/θ/ 怎么读」「帮我纠纠发音」 | [A. 本地运行 + 带练](#a-本地运行--带练) |
| 「把它打开」「跑起来看看」 | [A](#a-本地运行--带练) 第 1 步 |
| 「部署到 GitHub Pages」「放到我服务器上」 | [B. 部署上线](#b-部署上线) |
| 「改个名字、配色」「加几个例词」「换个发音」 | [C. 定制](#c-定制) |
| 「重新下载音视频」 | [D. 重新抓取媒体](#d-重新抓取媒体可选) |

拿不准用户要哪一种时先问一句，不要猜着改代码。

## 必须知道的三个事实

1. **必须通过 HTTP 访问。** 直接双击 `index.html`（`file://`）时浏览器会拦截数据请求，页面会显示「需要通过 HTTP 打开」的说明。永远用本地服务器，不要告诉用户「直接打开文件」。
2. **数据只有一个来源：`data/symbols.json`。** 音标、例词、发音要点、常见错误、易混对、例词音标都在这一个文件里。编号 1–48 是一切的钥匙：发音文件是 `audio/phonetic-{N}`，口型视频是 `video/phonetic-{N}.mp4`。README 和 `references/` 里的表格由数据生成，不要手改表格。细节见 `references/data-model.md`。
3. **首次需要点一下页面。** 浏览器禁止页面在用户操作前出声。开场是页面底部的一条轻提示「点按任意位置开启声音」，不是弹窗。自动化操作时先在页面上点一下（比如点左上角空白处）或按任意键，之后悬停才有声音。

## A. 本地运行 + 带练

### 1. 起服务

```bash
python3 scripts/serve.py            # 默认 8000 端口，自动打开浏览器
```

服务会占住当前终端，后台运行用 `nohup python3 scripts/serve.py --no-open &` 或平台自带的后台任务功能。端口被占用时脚本会自动顺延并打印实际地址，把打印出来的地址给用户。`--bind 0.0.0.0` 可让局域网里的手机、平板访问。

### 2. 页面上的操作

| 操作 | 效果 |
| --- | --- |
| 悬停音标 | 弹出例词，循环播放：音标 3 遍 → 依次读例词；移开即停 |
| 点击音标 | 读一遍 |
| 双击音标，或聚焦后 Shift+Enter | 打开详情：例词（带音标）、发音要点、常见错误、易混对比 |
| 悬停或点击例词 | 读这个单词 |
| 触屏点按 | 读一遍；点两下打开详情 |

### 3. 带练

1. 从 `data/symbols.json` 取出这个音标的例词，连同发音要点一起给用户。要点也可以查 `references/symbol-guide.md`，不要凭印象现编。
2. 让用户把鼠标悬停到页面上的对应音标，听 3 遍、跟读 3 遍，再逐个点例词跟读。
3. 用户分不清两个音时，按「易混对比」做对比：先讲两个音的差别（详情面板里写着一句话的区别），再让用户分别点听两个音标。
4. 用户读得不像时，对照「常见错误」指出具体问题，而不是笼统地说「再练一遍」。

一个合格的练习单元 = 一个音标 + 3 个例词 + 1 组易混对比。不要一次塞一整张音标表。

## B. 部署上线

### GitHub Pages

仓库自带 `.github/workflows/deploy.yml`，推送到 `main` 就会自动发布。每次推送还会跑 `.github/workflows/ci.yml`：校验数据，再在浏览器里把页面走一遍。有 `gh` CLI 时：

```bash
# 在仓库目录里执行：创建仓库并推送
gh repo create phonetic-symbol-web --public --source=. --remote=origin --push

# 开启 Pages 并指定用 Actions 部署（已经开启过 Pages 的仓库把 POST 换成 PUT）
gh api -X POST repos/{owner}/phonetic-symbol-web/pages -f build_type=workflow

# 等工作流跑完，然后确认
gh run list --limit 3
gh api repos/{owner}/phonetic-symbol-web/pages --jq .html_url
```

发布地址是 `https://<owner>.github.io/<repo>/`。没有 `gh` 时，在网页上操作：仓库 **Settings → Pages → Source** 选 `GitHub Actions`。

部署后用 `curl -I` 确认线上首页和 `data/symbols.json` 都返回 200，再告诉用户「部署好了」。

### 其它静态服务器

仓库目录就是站点根目录，没有构建步骤。`rsync` 到 Nginx、上传到对象存储、拖进 Vercel 或 Netlify 都可以直接用。

## C. 定制

| 想改什么 | 改哪里 |
| --- | --- |
| 站点标题、副标题 | `index.html` 的 `<title>`、`<header>` 里的 `<h1>` 和 `<p>`、`og:title` |
| 主题色、字体 | `css/style.css` 里 `:root` 的变量 |
| 卡片、详情、提示的外观 | `css/style.css` |
| 给某音标加例词 | `data/symbols.json` 对应音标的 `words`；在 `transcriptions` 里给新例词补音标；把 `raw/words/word-<单词>.mp3` 放好；运行 `python3 scripts/build_media.py` |
| 改发音要点、常见错误 | `data/symbols.json` 的 `tip`、`mistake` |
| 设置易混对比 | `data/symbols.json` 的 `pairs`，按优先级排列。一个音标的对比对象，是它在 `pairs` 里第一次出现时配对的那个音标 |
| 换音标发音 | 覆盖 `raw/video/phonetic-<N>.mp4`（或 `raw/audio/phonetic-<N>.mp3`），运行 `python3 scripts/build_media.py` |
| 加一个音标 | `data/symbols.json`：`categories` 里加编号，`symbols` 里加条目（含 `words`、`tip`、`mistake`），`transcriptions` 里加例词的音标，再补音频；编号必须连续 |
| Logo、favicon | `docs/` 下的 `logo.svg`、`favicon.svg`、`favicon.ico`、`apple-touch-icon.png` |
| 分享卡片 | `docs/social-card.png`，同时改 `index.html` 里的 `og:url`、`og:image` |

例词必须是纯字母单词，因为例词就是音频文件名。例词的音标标注必须包含它所属的音标，校验脚本会检查。

改完之后按顺序跑：

```bash
python3 scripts/sync_docs.py       # 数据变了才需要：同步 README 和 references 里的表格
python3 scripts/validate_data.py   # 最后一行是 OK 才算完成
python3 tests/smoke.py             # 页面改了才需要：在浏览器里把页面走一遍
```

## D. 重新抓取媒体（可选）

48 个音标的音频、口型视频和全部例词发音已经带在仓库里，通常不需要重新下载。只有用户明确要求时才做，并且先说明两点：内容来自 BBC Learning English，仅供学习；源站 `www.yyybabc.com` 可能无法访问，抓取不保证成功。

```bash
pip install requests beautifulsoup4 tqdm
python3 scripts/auto_download.py        # 48 个音标 → raw/video/
python3 scripts/extract_words.py        # 例词 → raw/words/，并写回 data/symbols.json
python3 scripts/build_media.py          # raw/ → audio/ 和 video/，需要 ffmpeg
python3 scripts/sync_docs.py
python3 scripts/validate_data.py
```

`raw/` 不入库。`extract_words.py` 会覆盖它抓到的那几个音标的例词，动手前确认用户是否加过自己的例词，有的话先备份。新例词如果校验报「没有音标标注」，要在 `data/symbols.json` 的 `transcriptions` 里补上。脚本内置了每页 1 秒的请求间隔，不要为了提速去改它。

## 完成标准

交付前逐项确认，再向用户汇报：

- `python3 scripts/validate_data.py` 最后一行是 `OK`
- `python3 scripts/sync_docs.py --check` 没有输出「已过期」
- 页面通过 HTTP 打开（不是 `file://`），48 个音标按钮都在
- 在页面上点一下之后，悬停任一音标能循环播放；双击能看到发音要点
- 浏览器控制台没有报错（`python3 tests/smoke.py` 通过即代表）
- 部署场景：线上首页和 `data/symbols.json` 返回 200

汇报时说清楚实际执行了什么、看到了什么。没验证的部分直接说没验证，不要把「应该没问题」说成「已通过」。

## 文件地图

```
SKILL.md                      本文件
index.html                    页面骨架
css/style.css                 全部样式
js/app.js                     入口：加载数据、挂载页面、开启声音的提示
js/learn.js                   音标表的行为
js/detail.js                  音标详情
js/audio.js                   音频引擎
data/symbols.json             唯一的数据源
audio/  video/  fonts/        发音、口型视频、音标字体
scripts/serve.py              本地起服务（仅标准库）
scripts/validate_data.py      数据、媒体、文档一致性校验
scripts/sync_docs.py          把数据里的表格同步到文档
scripts/build_media.py        原始素材 → 站点使用的音频和视频
scripts/auto_download.py      抓取音标音视频到 raw/
scripts/extract_words.py      抓取例词到 raw/ 并写回数据
scripts/screenshots.py        生成 README 截图
tests/smoke.py                浏览器冒烟测试
references/data-model.md      数据结构、页面行为、代码导读
references/symbol-guide.md    48 个音标的发音要点与易混对比（带练时查）
docs/                         Logo、favicon、截图、分享卡片
```
