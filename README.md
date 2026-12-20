<p align="center">
  <img src="docs/logo.png" alt="英语音标学习 Logo" width="140" />
</p>

<h1 align="center">英语音标学习 · English Phonetic Symbols</h1>

<p align="center">48 个英语音标，悬停即读，例词跟读。纯静态、零依赖，克隆即用，也是一个 Agent Skill。</p>

<p align="center">
  <a href="README-En.md">English</a> · 中文 · <a href="https://boommanpro.github.io/phonetic_symbol_web/">在线使用 →</a>
</p>

<p align="center">
  <a href="https://github.com/boommanpro/phonetic_symbol_web/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/boommanpro/phonetic_symbol_web?style=flat-square&logo=github&color=ffd60a"></a>
  <a href="https://github.com/boommanpro/phonetic_symbol_web/network/members"><img alt="GitHub forks" src="https://img.shields.io/github/forks/boommanpro/phonetic_symbol_web?style=flat-square&logo=github&color=4cc9f0"></a>
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/github/license/boommanpro/phonetic_symbol_web?style=flat-square&color=4361ee"></a>
  <a href="https://github.com/boommanpro/phonetic_symbol_web/releases"><img alt="Release" src="https://img.shields.io/github/v/release/boommanpro/phonetic_symbol_web?style=flat-square&color=ef476f"></a>
  <img alt="Last commit" src="https://img.shields.io/github/last-commit/boommanpro/phonetic_symbol_web?style=flat-square">
  <a href="https://github.com/boommanpro/phonetic_symbol_web/actions/workflows/deploy.yml"><img alt="Deploy status" src="https://img.shields.io/github/actions/workflow/status/boommanpro/phonetic_symbol_web/deploy.yml?branch=main&style=flat-square&label=deploy"></a>
  <a href="https://boommanpro.github.io/phonetic_symbol_web/"><img alt="Demo" src="https://img.shields.io/badge/demo-GitHub%20Pages-4361ee?style=flat-square&logo=githubpages&logoColor=white"></a>
  <a href="SKILL.md"><img alt="Agent Skill" src="https://img.shields.io/badge/agent%20skill-SKILL.md-brightgreen?style=flat-square"></a>
  <img alt="48 symbols" src="https://img.shields.io/badge/symbols-48-ffb703?style=flat-square">
  <a href="https://github.com/boommanpro/phonetic_symbol_web/pulls"><img alt="PRs welcome" src="https://img.shields.io/badge/PRs-welcome-brightgreen?style=flat-square"></a>
</p>

---

## 这是什么

一个用来学英语音标的互动网页。页面上是一张 48 格的音标表，鼠标停在哪个音标上就反复读哪个，顺带把例词也读一遍——不用翻课本，也不用点来点去。

它足够轻：一个 HTML 文件、一份 JSON、一批音视频，没有框架，没有构建，没有依赖。它同时是一个 Agent Skill，装好之后让 Agent 替你把网站跑起来、部署上线、改内容，或者陪你练发音。

<p align="center">
  <img src="docs/screenshot.png" alt="桌面端截图：悬停 /ɑ:/ 时显示例词" width="880" />
</p>

<table>
<tr>
<td align="center" width="300"><img src="docs/screenshot-mobile.png" alt="移动端截图" width="290" /></td>
<td>

<h4>怎么用</h4>

<table>
<tr><td>首次打开</td><td>点「我知道了」启用声音。浏览器要求页面先有一次用户交互才允许出声</td></tr>
<tr><td>悬停音标</td><td>循环播放：音标读 3 遍，再把例词逐个读一遍。鼠标移开就停</td></tr>
<tr><td>点击音标</td><td>只读一遍音标</td></tr>
<tr><td>悬停或点击例词</td><td>读这个单词</td></tr>
<tr><td>双击音标</td><td>打开该音标的详情学习页</td></tr>
</table>

<p>触屏设备上没有悬停：点按音标会读一遍，例词列表不会停留。移动端例词面板在 <a href="#roadmap">Roadmap</a> 里。</p>

</td>
</tr>
</table>

## 功能

- **48 个音标全覆盖**：20 个元音 + 28 个辅音，按长元音、短元音、双元音、清辅音、浊辅音分组
- **悬停即读**：鼠标停在音标上就开始循环，移开即停，双手不用离开鼠标
- **例词跟读**：每个音标 3 个例词，共 144 条，全部带发音
- **零依赖**：不用安装、不用构建，任何静态服务器都能跑
- **Agent Skill**：Claude Code、Cursor、ZCode 等支持 Agent Skills 的工具都可以安装使用，见 [作为 Agent Skill 使用](#作为-agent-skill-使用)

## 48 个音标一览

| 分类 | 数量 | 音标 |
| --- | --- | --- |
| 长元音 | 5 | /i:/ /ɜ:/ /ɑ:/ /ɔ:/ /u:/ |
| 短元音 | 7 | /ɪ/ /e/ /æ/ /ə/ /ʌ/ /ɒ/ /ʊ/ |
| 双元音 | 8 | /eɪ/ /aɪ/ /ɔɪ/ /aʊ/ /əʊ/ /ɪə/ /eə/ /ʊə/ |
| 清辅音 | 11 | /p/ /t/ /k/ /f/ /s/ /ʃ/ /θ/ /h/ /tʃ/ /ts/ /tr/ |
| 浊辅音 | 17 | /b/ /d/ /g/ /v/ /z/ /ʒ/ /ð/ /r/ /dʒ/ /dz/ /dr/ /m/ /n/ /ŋ/ /l/ /w/ /j/ |

每个音标的例词、发音要点和中文母语者常犯的错，见 [references/symbol-guide.md](references/symbol-guide.md)。

## 快速开始

需要 Python 3（只用标准库）或任意静态文件服务器：

```bash
git clone https://github.com/boommanpro/phonetic_symbol_web.git
cd phonetic_symbol_web
python3 scripts/serve.py        # 打开 http://127.0.0.1:8000，端口被占用会自动顺延
```

换别的服务器也可以，比如 `npx serve .` 或 `python3 -m http.server 8000`。

> **不要直接双击 `index.html`。** 页面用 `fetch` 读取例词数据，`file://` 下会被浏览器拦截，悬停时只会看到「加载单词数据中…」。

## 作为 Agent Skill 使用

仓库根目录的 [SKILL.md](SKILL.md) 遵循 [Agent Skills](https://agentskills.io/) 规范，仓库本身就是 skill——装上它，Agent 同时拿到了网站和操作网站的方法。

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
| 「帮我练一下 /θ/ 和 /ð/ 的区别」 | 起本地服务，按发音要点和易混对比带你练，让你在页面上反复听 |
| 「把这个音标网站部署到我的 GitHub Pages」 | 建仓库、推送、开启 Pages、确认线上可访问 |
| 「给 /æ/ 再加两个例词」 | 改 `phonetic_words.json`、放进音频、跑校验 |
| 「标题改成『三年级音标课』，主题色换成绿色」 | 改 `index.html` 并验证页面 |
| 「把音标网站打开给我孩子用」 | 起服务并打开浏览器，需要的话开局域网访问 |

skill 自带本地启动脚本、数据校验脚本、48 个音标的发音要点，以及编号对照表和代码导读。

## 项目结构

```
├── index.html               # 网站本体：结构、样式、交互都在这一个文件
├── phonetic_words.json      # 音标编号 → 例词
├── SKILL.md                 # Agent Skill 说明
├── scripts/
│   ├── serve.py             # 本地启动，自动选端口
│   └── validate_data.py     # 数据与媒体一致性校验
├── references/
│   ├── data-model.md        # 编号对照表、页面行为、代码导读
│   └── symbol-guide.md      # 48 个音标的发音要点与易混对比
├── video/                   # 48 个音标的发音（phonetic-1 ~ 48.mp4）
├── words-voice/             # 例词发音（word-<单词>.mp3）
├── docs/                    # Logo、favicon、截图、分享卡片
├── auto_download.py         # 抓取音标音视频
└── extract_words.py         # 抓取例词与发音
```

## 部署

### GitHub Pages

1. 点右上角 **Fork**
2. 进入你 fork 的仓库 **Settings → Pages**，**Source** 选 `GitHub Actions`
3. 推送到 `main`，仓库自带的 `.github/workflows/deploy.yml` 会自动发布到 `https://<你的用户名>.github.io/phonetic_symbol_web/`

### 其它静态服务器

仓库目录就是站点根目录，没有构建步骤。`rsync` 到 Nginx、上传到对象存储、拖进 Vercel 或 Netlify 都可以直接用：

```bash
python3 -m http.server 8000                                   # Python
docker run -d -p 80:80 -v "$(pwd)":/usr/share/nginx/html nginx  # Nginx
```

## 重新抓取资源（可选）

48 个音标视频和全部例词音频都在仓库里，一般用不到这一步。

```bash
pip install requests beautifulsoup4 tqdm
python3 auto_download.py          # 48 个音标 → audio/、video/
python3 extract_words.py          # 例词 → words-voice/，并重写 phonetic_words.json
python3 scripts/validate_data.py  # 校验数据与音频是否一致
```

`extract_words.py` 会覆盖 `phonetic_words.json`，自己加过例词的先备份。脚本每次请求之间间隔 1 秒，请保持。源站点不一定能访问，抓取失败时仓库内置的资源不受影响。

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=boommanpro/phonetic_symbol_web&type=Date)](https://star-history.com/#boommanpro/phonetic_symbol_web&Date)

## 版本

| 版本 | 内容 |
| --- | --- |
| [v1.1.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v1.1.0) | 全新 Logo 与图标、Agent Skill、双语 README 重写、修复例词数据显示问题 |
| [v1.0.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v1.0.0) | GitHub Pages 自动部署、MIT 开源、双语 README |
| [v0.3.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v0.3.0) | 修复首次点击、悬浮遮挡和移动播放问题 |
| [v0.2.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v0.2.0) | 每个音标加入例词与单词发音 |
| [v0.1.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v0.1.0) | 首个版本：48 音标表与悬停播放 |

v0.x 到 v1.0.0 的标签是后来按提交记录补打的，对应的代码就是当时的版本。

## Roadmap

- [ ] 移动端例词面板，触屏也能看例词
- [ ] 音标测验：听音选音标、最小对立词辨析
- [ ] 离线单文件版，内联样式与音频
- [ ] 深色模式
- [ ] 更多例词

## 贡献

欢迎提 Issue 和 PR。本地开发：

```bash
python3 scripts/serve.py                 # 起服务
python3 scripts/validate_data.py         # 改完例词或音标后校验，最后一行是 OK 才算通过
```

提交前确认页面通过 HTTP 打开、悬停正常、控制台没有报错。

## 许可证与版权

- 代码以 [MIT License](LICENSE) 开源。
- 音标音视频内容版权归 [英语音标网](https://www.yyybabc.com/) 所有，本项目仅供学习交流。
- Logo 的矢量母版是 `docs/logo.svg`，图标和 favicon 都由它导出。
