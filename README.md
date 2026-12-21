<p align="center">
  <img src="docs/logo.png" alt="英语音标学习 Logo" width="140" />
</p>

<h1 align="center">英语音标学习 · English Phonetic Symbols</h1>

<p align="center">48 个英语音标，悬停即读，例词跟读，点开就看口型视频、发音要点和易混对比，还有听音辨音的测验，断网也能用。手机、深色模式、搜索、掌握进度都有。纯静态、零依赖、零外部请求，克隆即用，也是一个 Agent Skill。</p>

<p align="center">
  <a href="README-En.md">English</a> · 中文 · <a href="https://boommanpro.github.io/phonetic_symbol_web/">在线使用 →</a>
</p>

<p align="center">
  <a href="https://github.com/boommanpro/phonetic_symbol_web/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/boommanpro/phonetic_symbol_web?style=flat-square&logo=github&color=ffd60a"></a>
  <a href="https://github.com/boommanpro/phonetic_symbol_web/network/members"><img alt="GitHub forks" src="https://img.shields.io/github/forks/boommanpro/phonetic_symbol_web?style=flat-square&logo=github&color=4cc9f0"></a>
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/github/license/boommanpro/phonetic_symbol_web?style=flat-square&color=4361ee"></a>
  <a href="https://github.com/boommanpro/phonetic_symbol_web/releases"><img alt="Release" src="https://img.shields.io/github/v/release/boommanpro/phonetic_symbol_web?style=flat-square&color=ef476f"></a>
  <img alt="Last commit" src="https://img.shields.io/github/last-commit/boommanpro/phonetic_symbol_web?style=flat-square">
  <a href="https://github.com/boommanpro/phonetic_symbol_web/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/boommanpro/phonetic_symbol_web/ci.yml?branch=main&style=flat-square&label=ci"></a>
  <a href="https://github.com/boommanpro/phonetic_symbol_web/actions/workflows/deploy.yml"><img alt="Deploy status" src="https://img.shields.io/github/actions/workflow/status/boommanpro/phonetic_symbol_web/deploy.yml?branch=main&style=flat-square&label=deploy"></a>
  <a href="https://boommanpro.github.io/phonetic_symbol_web/"><img alt="Demo" src="https://img.shields.io/badge/demo-GitHub%20Pages-4361ee?style=flat-square&logo=githubpages&logoColor=white"></a>
  <a href="SKILL.md"><img alt="Agent Skill" src="https://img.shields.io/badge/agent%20skill-SKILL.md-brightgreen?style=flat-square"></a>
  <img alt="48 symbols" src="https://img.shields.io/badge/symbols-48-ffb703?style=flat-square">
  <img alt="No dependencies" src="https://img.shields.io/badge/dependencies-0-2ec4b6?style=flat-square">
  <a href="https://github.com/boommanpro/phonetic_symbol_web/pulls"><img alt="PRs welcome" src="https://img.shields.io/badge/PRs-welcome-brightgreen?style=flat-square"></a>
</p>

---

## 这是什么

一个用来学英语音标的互动网页。页面上是一张 48 格的音标表，每张卡片印着音标和三个例词：鼠标停在哪个音标上就反复读哪个，顺带把例词也读一遍；点一下把它固定在右侧面板，就能看口型视频、这个音怎么发、中文母语者常错在哪，还能把它和最容易混的那个音交替着听。手机上点一下，详情从底部弹出来。练会的音标点「已掌握」，进度环和分类标题会记着，只存在你自己的浏览器里。想检验一下就切到「测验」：听音选音标、听词选音标、哪个词含这个音，答错马上讲解，错题记下来，这一轮末尾再出现。不用翻课本，也不用离开页面。

它足够轻：首屏 79 KB（gzip 后 29 KB），不加载任何第三方脚本，内网也能用。打开过一次之后页面就缓存在了本机，页脚点一下「缓存全部发音」，断网也能正常用，还可以装到主屏幕上。没有框架，没有构建步骤，没有依赖。它同时是一个 Agent Skill，装好之后让 Agent 替你把网站跑起来、部署上线、改内容，或者陪你练发音。

<p align="center">
  <img src="docs/screenshot.png" alt="桌面端截图：选中 /æ/，右侧面板显示口型视频、例词、发音要点和易混对比" width="880" />
</p>

<table>
<tr>
<td align="center" width="300"><img src="docs/screenshot-mobile.png" alt="手机端截图：点按音标后从底部弹出详情" width="290" /></td>
<td>

<h4>怎么用</h4>

<table>
<tr><td>首次打开</td><td>页面底部有一条轻提示「点按任意位置开启声音」。在页面上点一下或按任意键即可，不挡内容。浏览器要求页面先有一次操作才允许出声</td></tr>
<tr><td>悬停音标</td><td>循环播放：音标读 3 遍，再把例词逐个读一遍。鼠标移开就停</td></tr>
<tr><td>点击音标</td><td>选中它：右侧面板固定显示详情，口型视频带声音播一遍，然后无声循环，方便对着看口型</td></tr>
<tr><td>详情面板</td><td>「播放发音」再读一遍；「0.75× 慢速」音高不变；点例词读单词；「交替播放」把它和易混的音轮流读；点对比里的另一个音标直接切换过去；视频可以放大</td></tr>
<tr><td>标记进度</td><td>「已掌握」或「还不熟」。卡片打勾，分类标题和右上角的进度环跟着走，只保存在本机；进度旁边的「清空」可以重来</td></tr>
<tr><td>筛选和搜索</td><td>点分类标签只看这一类，「只看未掌握」藏起练会的；搜索框认音标（æ、/i:）也认例词（think），不匹配的卡片变暗，回车选中第一个结果</td></tr>
<tr><td>键盘</td><td>Tab 进音标表，方向键在音标之间移动，Enter 选中，Home / End 到头尾；Ctrl+K（Mac 上 ⌘K）或 / 直接到搜索框，Esc 清空</td></tr>
<tr><td>深色模式</td><td>右上角切换，默认跟随系统，记住你的选择</td></tr>
<tr><td>测验</td><td>顶栏切到「测验」。听音选音标、听词选音标、哪个词含这个音三种题型轮流出，答错马上讲解；范围可以按元音、辅音、错题来选，每轮 10 / 20 / 50 题。键盘 1–4 作答，空格再听一次或下一题</td></tr>
<tr><td>离线使用</td><td>页脚点「缓存全部发音」（约 1 MB）和「缓存口型视频」（约 1.8 MB），之后没有网络也能打开、能听。浏览器菜单里可以把它装到主屏幕</td></tr>
</table>

<p>触屏设备上没有悬停：点按音标弹出底部面板，里面有同样的详情。点关闭、按住顶部的小横条往下拉、点面板以外的空白处，都能收起。</p>

</td>
</tr>
</table>

<p align="center">
  <img src="docs/screenshot-quiz.png" alt="测验模式截图：听音选音标，选错一项后标出正确答案并讲解" width="880" />
</p>

<details>
<summary>深色模式</summary>

<img src="docs/screenshot-dark.png" alt="深色模式截图" width="880" />

</details>

## 功能

- **48 个音标全覆盖**：20 个元音 + 28 个辅音，按长元音、短元音、双元音、清辅音、浊辅音分组
- **悬停即读**：鼠标停在音标上就开始循环，移开即停，双手不用离开鼠标
- **例词跟读**：每个音标 3 个例词，共 144 条，全部带发音，卡片上和详情里都印着音标
- **详情面板**：口型视频（可放大）、发音要点、中文母语者常见错误、易混对比，点开就在眼前，不跳转外站
- **交替播放、慢速播放**：把易混的两个音轮流读，或者用 0.75 倍速（音高不变）听清楚
- **搜索、筛选、进度**：按音标或例词搜索，按分类筛选，只看未掌握，掌握进度只保存在本机
- **测验模式**：三种题型，答错立即讲解，错题自动复习，范围和题量可调
- **离线可用**：打开过一次就能断网用，发音和口型视频可以一键备齐，能装到主屏幕
- **手机可用**：卡片式音标表，详情从底部弹出，没有悬停也能听、能看
- **深色模式**：跟随系统，也可以手动切换
- **零依赖、零外部请求**：样式、脚本、字体、数据都在仓库里，离线也能用
- **音标字形统一**：内置 11.6 KB 的音标字体子集，Mac、Windows、Android 上显示一致
- **键盘可用**：全部操作都能用键盘完成
- **Agent Skill**：Claude Code、Cursor、ZCode 等支持 Agent Skills 的工具都可以安装使用，见[作为 Agent Skill 使用](#作为-agent-skill-使用)

## 体积与性能

v1.2.0 把网站从头到尾瘦身了一遍，v1.3.0 在不破坏这些数字的前提下重做了界面，v1.4.0 加上了测验和离线缓存：

| | v1.1.0 | v1.2.0 | v1.3.0 | v1.4.0 |
| --- | --- | --- | --- | --- |
| 悬停一次要下载 | 573 KB（一段 1080p 视频，只用了它的声音） | 约 6 KB（WebM）或 12 KB（MP3） | 约 6 KB（WebM）或 12 KB（MP3） | 约 6 KB（WebM）或 12 KB（MP3），听过就留在本机 |
| 点开一个音标要下载 | 跳转到外站 | 跳转到外站 | 约 40 KB（640 像素宽的口型视频） | 约 40 KB（口型视频），看过就留在本机 |
| 页面本体 | 29 KB，外加 Tailwind 407 KB、Font Awesome 102 KB，都从 CDN 加载 | 56 KB，gzip 后约 18 KB | 60 KB，gzip 后约 23 KB | 首屏 79 KB，gzip 后约 29 KB；测验模块 19 KB 等页面空闲时再加载 |
| 外部请求 | 3 个 CDN 脚本，其中一个阻塞渲染 | 0 个 | 0 个 | 0 个 |
| 音频和视频总计 | 17.6 MB | 4.2 MB | 4.2 MB | 4.2 MB |
| 各条音频的音量 | 平均音量相差 26 dB | 统一到约 −22 dB | 统一到约 −22 dB | 统一到约 −22 dB |
| 手机布局、深色模式 | 没有 | 没有 | 有 | 有 |
| 网站断网后还能打开 | 不能 | 不能 | 不能 | 能 |

做法：
做法：

- **音频和视频分开。** 悬停播放用纯音频，每个文件同时提供 WebM（Opus，更小）和 MP3（兼容最好）两种格式，浏览器自己选能播的那种。
- **样式手写。** 不再靠 CDN 上的 Tailwind 运行时编译。到 v1.4.0 首屏需要的样式 29 KB、脚本 43 KB，手写，没有框架和构建步骤；口型视频只在点开某个音标时才下载，测验模块等到页面空闲时再加载。
- **离线缓存分成三类。** 页面外壳（HTML、样式、脚本、字体、数据）打开时就预先缓存；发音和视频第一次听过、看过就留在本机，也可以在页脚一键备齐；浏览器只要视频的某几个字节时（Safari 就是这样），由 Service Worker 从缓存里切出来。
- **字体只留用到的字符。** Noto Sans（SIL OFL）裁到只含 48 个音标用到的 38 个字形。
- **音频统一响度。** 构建时把每条音频的平均音量对齐，悬停切换时不会忽大忽小。

## 48 个音标一览

<!-- symbols:start -->
| 分类 | 数量 | 音标 |
| --- | --- | --- |
| 长元音 | 5 | /iː/ /ɜː/ /ɑː/ /ɔː/ /uː/ |
| 短元音 | 7 | /ɪ/ /e/ /æ/ /ə/ /ʌ/ /ɒ/ /ʊ/ |
| 双元音 | 8 | /eɪ/ /aɪ/ /ɔɪ/ /aʊ/ /əʊ/ /ɪə/ /eə/ /ʊə/ |
| 清辅音 | 11 | /p/ /t/ /k/ /f/ /s/ /ʃ/ /θ/ /h/ /tʃ/ /ts/ /tr/ |
| 浊辅音 | 17 | /b/ /d/ /g/ /v/ /z/ /ʒ/ /ð/ /r/ /dʒ/ /dz/ /dr/ /m/ /n/ /ŋ/ /l/ /w/ /j/ |
<!-- symbols:end -->

每个音标的发音要点、常见错误和易混对比，见 [references/symbol-guide.md](references/symbol-guide.md)，页面上点开音标也能看到。

## 快速开始

需要 Python 3（只用标准库）或任意静态文件服务器：

```bash
git clone https://github.com/boommanpro/phonetic_symbol_web.git
cd phonetic_symbol_web
python3 scripts/serve.py        # 打开 http://127.0.0.1:8000，端口被占用会自动顺延
```

换别的服务器也可以，比如 `npx serve .` 或 `python3 -m http.server 8000`。

> **不要直接双击 `index.html`。** 页面用 `fetch` 读取数据，`file://` 下会被浏览器拦截，页面上会显示通过 HTTP 打开的说明。

离线缓存和「装到主屏幕」需要 HTTPS，或者 `localhost`、`127.0.0.1`：`python3 scripts/serve.py` 起的地址就可以，部署在 GitHub Pages 上也可以。

## 作为 Agent Skill 使用

仓库根目录的 [SKILL.md](SKILL.md) 遵循 [Agent Skills](https://agentskills.io/) 规范，仓库本身就是 skill：装上它，Agent 同时拿到了网站和操作网站的方法。

### 安装

```bash
# 方式一：一键安装（适用于支持 Agent Skills 的工具）
npx skills add boommanpro/phonetic_symbol_web

# 方式二：手动克隆到 Agent 的 skills 目录
#   Claude Code 用 ~/.claude/skills/，Cursor 用 ~/.cursor/skills/，下面是通用位置
git clone https://github.com/boommanpro/phonetic_symbol_web.git ~/.agents/skills/phonetic-symbol-web
```

### 可以让 Agent 做什么

| 对 Agent 说 | Agent 会做什么 |
| --- | --- |
| 「帮我练一下 /θ/ 和 /ð/ 的区别」 | 起本地服务，让你点开这两个音标，按发音要点和「交替播放」带你练 |
| 「考考我元音，出 10 道题」 | 起服务并直接打开测验页，告诉你怎么用键盘作答，做完按错题带你回学习页看口型 |
| 「把这个音标网站部署到我的 GitHub Pages」 | 建仓库、推送、开启 Pages、确认线上可访问 |
| 「给 /æ/ 再加两个例词」 | 改 `data/symbols.json`、补音频和音标标注、跑校验 |
| 「标题改成『三年级音标课』，主题色换成绿色」 | 改 `index.html` 和 `css/style.css` 并验证页面 |
| 「把音标网站打开给我孩子用」 | 起服务并打开浏览器，需要的话开局域网访问 |

skill 自带本地启动脚本、数据校验脚本、48 个音标的发音要点，以及编号对照表和代码导读。

## 项目结构

```
├── index.html               # 页面骨架
├── css/style.css            # 全部样式，颜色和字体只在 :root 里定义，深色模式是另一套同名变量
├── js/                      # 入口、音标表、详情面板、搜索、主题、掌握度、音频引擎、测验、离线缓存
├── data/symbols.json        # 唯一的数据源：音标、例词、要点、易混对、例词音标
├── fonts/                   # 音标字体子集（Noto Sans，SIL OFL）
├── audio/                   # 发音：phonetic-N 和 word-<单词>，各有 MP3 和 WebM 两种格式
├── video/                   # 48 个音标的口型视频（phonetic-N.mp4）
├── sw.js                    # 离线缓存：页面外壳预先缓存，发音和视频听过就留下
├── manifest.webmanifest     # 装到主屏幕用的信息
├── scripts/
│   ├── serve.py             # 本地启动，自动选端口
│   ├── validate_data.py     # 数据、媒体、文档一致性校验
│   ├── sync_docs.py         # 把数据里的表格同步到 README 和 references
│   ├── build_media.py       # 原始素材 → audio/ 和 video/
│   ├── screenshots.py      # 生成 README 截图
│   ├── make_icons.py       # 从 Logo 生成主屏幕图标
│   └── auto_download.py、extract_words.py   # 重新抓取素材（可选）
├── tests/smoke.py           # 在真实浏览器里把页面走一遍
├── references/              # 编号对照表、代码导读、发音要点
├── docs/                    # Logo、favicon、截图、分享卡片
└── SKILL.md                 # Agent Skill 说明
```

## 部署

### GitHub Pages

1. 点右上角 **Fork**
2. 进入你 fork 的仓库 **Settings → Pages**，**Source** 选 `GitHub Actions`
3. 推送到 `main`，仓库自带的 `.github/workflows/deploy.yml` 会自动发布到 `https://<你的用户名>.github.io/phonetic_symbol_web/`

GitHub Pages 自带 HTTPS，离线缓存和「添加到主屏幕」可以直接用。

每次推送还会跑一遍 [CI](.github/workflows/ci.yml)：校验数据，再在浏览器里把页面走一遍。

### 其它静态服务器

仓库目录就是站点根目录，没有构建步骤。`rsync` 到 Nginx、上传到对象存储、拖进 Vercel 或 Netlify 都可以直接用：

```bash
python3 -m http.server 8000                                   # Python
docker run -d -p 80:80 -v "$(pwd)":/usr/share/nginx/html nginx  # Nginx
```

## 数据和资源

所有内容都在 `data/symbols.json` 这一个文件里。README 和 `references/` 里的表格由它生成，页面也读它：

```bash
python3 scripts/sync_docs.py       # 改完数据后，同步文档里的表格
python3 scripts/validate_data.py   # 校验数据、音频、文档是否一致，最后一行是 OK 才算通过
```

改例词的步骤：改 `data/symbols.json` 里对应音标的 `words`，在 `transcriptions` 里给新例词补上音标，把 `raw/words/word-<单词>.mp3` 放好，然后运行 `python3 scripts/build_media.py` 和上面两条命令。

改了页面文件要记得两件事：新增的脚本、样式、字体要加进 `sw.js` 的 `SHELL_FILES`（校验脚本会检查漏没漏）；发布新版本时把 `sw.js` 顶部的 `VERSION` 改掉，否则用户手里的旧缓存不会更新。

### 重新抓取素材（可选）

48 个音标的音频、口型视频和全部例词发音都带在仓库里，一般用不到这一步。

```bash
pip install requests beautifulsoup4 tqdm
python3 scripts/auto_download.py        # 48 个音标 → raw/video/
python3 scripts/extract_words.py        # 例词 → raw/words/，并写回 data/symbols.json
python3 scripts/build_media.py          # raw/ → audio/ 和 video/（需要 ffmpeg）
python3 scripts/sync_docs.py
python3 scripts/validate_data.py
```

`extract_words.py` 会覆盖它抓到的那几个音标的例词，自己加过例词的先备份。脚本每次请求之间间隔 1 秒，请保持。源站点不一定能访问，抓取失败时仓库内置的资源不受影响。

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=boommanpro/phonetic_symbol_web&type=Date)](https://star-history.com/#boommanpro/phonetic_symbol_web&Date)

## 版本

| 版本 | 内容 |
| --- | --- |
| [v1.4.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v1.4.0) | 测验模式（三种题型、答错讲解、错题复习、范围和题量可调），离线可用（断网打开、缓存全部发音和口型视频、装到主屏幕） |
| [v1.3.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v1.3.0) | 新界面：卡片式音标表，右侧详情面板（口型视频、慢速、交替播放），手机底部面板，搜索，分类筛选，掌握进度，深色模式，键盘导航 |
| [v1.2.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v1.2.0) | 去掉全部 CDN 依赖，媒体从 17.6 MB 降到 4.2 MB，统一音量，内置音标字体，站内详情替代外站，开场改成轻提示 |
| [v1.1.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v1.1.0) | 新 Logo 和图标，Agent Skill，双语 README 重写，修复例词数据显示问题 |
| [v1.0.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v1.0.0) | GitHub Pages 自动部署，MIT 开源，英文 README |
| [v0.3.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v0.3.0) | 修复首次点击、悬浮遮挡和移动播放问题 |
| [v0.2.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v0.2.0) | 每个音标加入例词与单词发音 |
| [v0.1.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v0.1.0) | 首个版本：48 音标表与悬停播放 |

v0.x 到 v1.0.0 的标签是后来按提交记录补打的，对应的代码就是当时的版本。

## Roadmap

- [x] 音频与视频分离，去掉 CDN，内置音标字体，站内详情（v1.2.0）
- [x] 新界面：卡片式音标表、右侧详情面板、手机底部面板（v1.3.0）
- [x] 口型视频放进详情，交替播放，慢速播放（v1.3.0）
- [x] 搜索、深色模式、掌握度标记、分类筛选（v1.3.0）
- [x] 音标测验：听音选音标、听词选音标、哪个词含这个音，错题复习（v1.4.0）
- [x] 离线可用（PWA）（v1.4.0）
- [ ] 更多例词
- [ ] 更换音频和口型视频的来源（自录或合成语音），去掉第三方素材的版权顾虑

## 贡献

欢迎提 Issue 和 PR。本地开发：

```bash
python3 scripts/serve.py                 # 起服务
python3 scripts/validate_data.py         # 改完数据后校验，最后一行是 OK 才算通过
python3 tests/smoke.py                   # 在浏览器里把页面走一遍（需要 playwright）
python3 scripts/screenshots.py          # 改了外观时，重新生成 README 里的截图
python3 scripts/make_icons.py           # 改了 Logo 时，重新生成主屏幕图标
```

提交前确认 CI 通过：数据校验、文档同步和浏览器冒烟测试都是绿的。

## 许可证与版权

- 代码以 [MIT License](LICENSE) 开源。
- 音频和口型视频素材来自 [BBC Learning English](https://www.bbc.co.uk/learningenglish/)，版权归原权利人所有，本项目仅供学习交流。
- 音标字体是 [Noto Sans](https://fonts.google.com/noto/specimens/Noto+Sans) 的子集，以 [SIL Open Font License 1.1](fonts/OFL.txt) 授权。
- Logo 的矢量母版是 `docs/logo.svg`，图标和 favicon 都由它导出。
