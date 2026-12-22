<p align="center">
  <img src="docs/logo.png" alt="英语音标学习 Logo" width="140" />
</p>

<h1 align="center">英语音标学习 · English Phonetic Symbols</h1>

<p align="center">48 个英语音标，悬停即读，例词跟读，点开就看口型视频、发音要点和易混对比，还有听音辨音的测验，断网也能用。手机、深色模式、搜索、掌握进度都有。纯静态、零依赖，克隆即用，也是一个 Agent Skill。</p>

<p align="center">
  <a href="README-En.md">English</a> · 中文 · <a href="https://boommanpro.github.io/phonetic-learning/">在线使用 →</a>
</p>

<p align="center">
  <a href="https://github.com/boommanpro/phonetic-learning/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/boommanpro/phonetic-learning?style=flat-square&logo=github&color=ffd60a"></a>
  <a href="https://github.com/boommanpro/phonetic-learning/network/members"><img alt="GitHub forks" src="https://img.shields.io/github/forks/boommanpro/phonetic-learning?style=flat-square&logo=github&color=4cc9f0"></a>
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/github/license/boommanpro/phonetic-learning?style=flat-square&color=4361ee"></a>
  <a href="https://github.com/boommanpro/phonetic-learning/releases"><img alt="Release" src="https://img.shields.io/github/v/release/boommanpro/phonetic-learning?style=flat-square&color=ef476f"></a>
  <img alt="Last commit" src="https://img.shields.io/github/last-commit/boommanpro/phonetic-learning?style=flat-square">
  <a href="https://github.com/boommanpro/phonetic-learning/actions/workflows/ci.yml"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/boommanpro/phonetic-learning/ci.yml?branch=main&style=flat-square&label=ci"></a>
  <a href="https://github.com/boommanpro/phonetic-learning/actions/workflows/deploy.yml"><img alt="Deploy status" src="https://img.shields.io/github/actions/workflow/status/boommanpro/phonetic-learning/deploy.yml?branch=main&style=flat-square&label=deploy"></a>
  <a href="https://boommanpro.github.io/phonetic-learning/"><img alt="Demo" src="https://img.shields.io/badge/demo-GitHub%20Pages-4361ee?style=flat-square&logo=githubpages&logoColor=white"></a>
  <a href="SKILL.md"><img alt="Agent Skill" src="https://img.shields.io/badge/agent%20skill-SKILL.md-brightgreen?style=flat-square"></a>
  <img alt="48 symbols" src="https://img.shields.io/badge/symbols-48-ffb703?style=flat-square">
  <img alt="No dependencies" src="https://img.shields.io/badge/dependencies-0-2ec4b6?style=flat-square">
  <a href="https://github.com/boommanpro/phonetic-learning/pulls"><img alt="PRs welcome" src="https://img.shields.io/badge/PRs-welcome-brightgreen?style=flat-square"></a>
</p>

---

## 这是什么

一个用来学英语音标的互动网页。页面上是一张 48 格的音标表，每张卡片印着音标和三个例词：鼠标停在哪个音标上就反复读哪个，顺带把例词也读一遍；点一下把它固定在右侧面板，就能看口型视频、这个音怎么发、中文母语者常错在哪，还能把它和最容易混的那个音交替着听。手机上点一下，详情从底部弹出来。练会的音标点「已掌握」，进度环和分类标题会记着，只存在你自己的浏览器里。想检验一下就切到「测验」：听音选音标、听词选音标、哪个词含这个音，答错马上讲解，错题记下来，这一轮末尾再出现。不用翻课本，也不用离开页面。

它足够轻：首屏的页面、样式和脚本一共 83 KB（gzip 后 31 KB），不加载任何第三方脚本，内网也能用。打开过一次之后页面就缓存在了本机，页脚点一下「缓存全部发音」，断网也能正常用，还可以装到主屏幕上。没有框架，没有构建步骤，没有依赖。它同时是一个 Agent Skill，装好之后让 Agent 替你把网站跑起来、部署上线、改内容，或者陪你练发音。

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
<tr><td>GitHub 按钮</td><td>右上角是 GitHub 标志和星标数，点一下打开仓库。数字在页面空闲时自动更新；GitHub 连不上时，显示的是发布时写入的数</td></tr>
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
- **零依赖**：样式、脚本、字体、数据都在仓库里，离线也能用。右上角的 GitHub 按钮会向 GitHub 查一次星标数，查不到也不影响使用
- **音标字形统一**：内置 11.6 KB 的音标字体子集，Mac、Windows、Android 上显示一致
- **键盘可用**：全部操作都能用键盘完成
- **Agent Skill**：Claude Code、Cursor、ZCode 等支持 Agent Skills 的工具都可以安装使用，见[作为 Agent Skill 使用](#作为-agent-skill-使用)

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

## 作为 Agent Skill 使用

仓库根目录的 [SKILL.md](SKILL.md) 遵循 [Agent Skills](https://agentskills.io/) 规范，仓库本身就是 skill：装上它，Agent 同时拿到了网站和操作网站的方法。

### 安装

```bash
# 方式一：一键安装（适用于支持 Agent Skills 的工具）
npx skills add boommanpro/phonetic-learning

# 方式二：手动克隆到 Agent 的 skills 目录
#   Claude Code 用 ~/.claude/skills/，Cursor 用 ~/.cursor/skills/，下面是通用位置
git clone https://github.com/boommanpro/phonetic-learning.git ~/.agents/skills/phonetic-learning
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

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=boommanpro/phonetic-learning&type=Date)](https://star-history.com/#boommanpro/phonetic-learning&Date)

## 版本

| 版本 | 内容 |
| --- | --- |
| [v1.5.1](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.5.1) | 仓库改名为 phonetic-learning，线上地址改为 https://boommanpro.github.io/phonetic-learning/ ；Skill 也改叫 phonetic-learning |
| [v1.5.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.5.0) | 右上角的 GitHub 按钮：GitHub 标志加星标数，星标数打开页面后自动更新；手机上也显示 |
| [v1.4.1](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.4.1) | 修复：网络慢时点「缓存全部」之后，页脚的计数可能比实际少一个 |
| [v1.4.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.4.0) | 测验模式（三种题型、答错讲解、错题复习、范围和题量可调），离线可用（断网打开、缓存全部发音和口型视频、装到主屏幕） |
| [v1.3.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.3.0) | 新界面：卡片式音标表，右侧详情面板（口型视频、慢速、交替播放），手机底部面板，搜索，分类筛选，掌握进度，深色模式，键盘导航 |
| [v1.2.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.2.0) | 去掉全部 CDN 依赖，媒体从 17.6 MB 降到 4.2 MB，统一音量，内置音标字体，站内详情替代外站，开场改成轻提示 |
| [v1.1.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.1.0) | 新 Logo 和图标，Agent Skill，双语 README 重写，修复例词数据显示问题 |
| [v1.0.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.0.0) | GitHub Pages 自动部署，MIT 开源，英文 README |
| [v0.3.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v0.3.0) | 修复首次点击、悬浮遮挡和移动播放问题 |
| [v0.2.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v0.2.0) | 每个音标加入例词与单词发音 |
| [v0.1.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v0.1.0) | 首个版本：48 音标表与悬停播放 |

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
