---
name: phonetic-symbol-web
description: |
  英语音标学习网站（48 个 IPA 音标 · 悬停发音 · 例词跟读）的 Agent Skill。一条龙把网站在本地跑起来、部署到 GitHub Pages 或任意静态服务器、按需定制（标题、配色、例词、音频、音标），或用站内数据带用户做发音练习。
  触发场景：用户提到「音标」「英语音标」「48个音标」「国际音标」「IPA」「音标表」「学音标」「练发音」「发音练习」「跟读」「纠音」「自然拼读」，想「打开、运行、部署音标网站」或「给孩子、学生搭一个音标学习页」，以及英文 "phonetic symbols"、"IPA chart"、"English pronunciation"、"learn pronunciation"、"phonetic symbol website"。哪怕用户只是说「我想练练音标」也要使用本 skill。
---

# 英语音标学习 · Agent Skill

**这个仓库本身就是 skill**：`SKILL.md` 旁边就是一个可以直接运行的网站——纯静态、零依赖、48 个音标的发音和例词音频都已内置。装了 skill，Agent 同时拿到了网站和操作它的方法。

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

1. **必须通过 HTTP 访问。** 直接双击 `index.html`（`file://`）时浏览器会拦截 `fetch('phonetic_words.json')`，例词悬浮框只会显示「加载单词数据中…」。永远用本地服务器，不要告诉用户「直接打开文件」。
2. **编号 1–48 是一切的钥匙。** `index.html` 里每个按钮的链接是 `…/d{N}.html`，发音文件是 `video/phonetic-{N}.mp4`，例词在 `phonetic_words.json` 的键 `"{N}"`。完整对照表在 `references/data-model.md`。
3. **首次需要点一下页面。** 浏览器禁止页面在用户交互前出声，所以开场有一个「我知道了」弹窗。自动化操作时先点 `#closePopup`。

## A. 本地运行 + 带练

### 1. 起服务

```bash
python3 scripts/serve.py            # 默认 8000 端口，自动打开浏览器
```

服务会占住当前终端，后台运行用 `nohup python3 scripts/serve.py --no-open &` 或平台自带的后台任务功能。端口被占用时脚本会自动顺延并打印实际地址，把打印出来的地址给用户。`--bind 0.0.0.0` 可让局域网里的手机、平板访问。

### 2. 带练

1. 从 `phonetic_words.json` 取出这个音标的例词，连同发音要点一起给用户。要点查 `references/symbol-guide.md`，不要凭印象现编。
2. 让用户把鼠标悬停到页面上的对应音标，听 3 遍、跟读 3 遍，再逐个点例词跟读。
3. 用户分不清两个音时，按 `references/symbol-guide.md` 里「最容易混的几对」做对比：先讲口型差别，再让用户轮流悬停听。

一个合格的练习单元 = 一个音标 + 3 个例词 + 1 组易混对比。不要一次塞一整张音标表。

## B. 部署上线

### GitHub Pages

仓库自带 `.github/workflows/deploy.yml`，推送到 `main` 就会自动发布。有 `gh` CLI 时：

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

部署后用 `curl -I` 确认线上首页和 `phonetic_words.json` 都返回 200，再告诉用户「部署好了」。

### 其它静态服务器

仓库目录就是站点根目录，没有构建步骤。`rsync` 到 Nginx、上传到对象存储、拖进 Vercel 或 Netlify 都可以直接用。

## C. 定制

| 想改什么 | 改哪里 |
| --- | --- |
| 站点标题、副标题 | `index.html` 的 `<title>`、`<header>` 里的 `<h1>` 和 `<p>`、`og:title` |
| 主题色 | `index.html` 里 `tailwind.config` 的 `primary` / `secondary` / `accent` |
| 给某音标加例词 | `phonetic_words.json` 对应键的数组里加单词，并往 `words-voice/` 放 `word-<单词>.mp3` |
| 换音标发音 | 覆盖 `video/phonetic-<N>.mp4`，保持文件名不变 |
| 加一个音标 | `index.html` 对应分类的 `<div class="grid …">` 里加一行 `<a href="…d<N>.html" class="btn-phonetic">/符号/</a>`，再补 JSON 键和发音文件 |
| Logo、favicon | `docs/` 下的 `logo.svg`、`favicon.svg`、`favicon.ico`、`apple-touch-icon.png` |
| 分享卡片 | `docs/social-card.png`，同时改 `index.html` 里的 `og:url`、`og:image` |

例词必须是纯字母单词，因为例词就是音频文件名。改完例词或音标后跑校验，它会检查每个例词都有音频、每个按钮都有数据和发音：

```bash
python3 scripts/validate_data.py
```

最后一行是 `OK` 才算完成。

## D. 重新抓取媒体（可选）

48 个音标视频和全部例词音频已经带在仓库里，通常不需要重新下载。只有用户明确要求时才做，并且先说明两点：内容来自第三方站点、仅供学习；源站 `www.yyybabc.com` 可能无法访问，抓取不保证成功。

```bash
pip install requests beautifulsoup4 tqdm
python3 auto_download.py             # 48 个音标 → audio/、video/
python3 extract_words.py             # 例词 → words-voice/，并重写 phonetic_words.json
python3 scripts/validate_data.py
```

`extract_words.py` 会覆盖 `phonetic_words.json`。动手前确认用户是否加过自己的例词，有的话先备份。脚本内置了每页 1 秒的请求间隔，不要为了提速去改它。

## 完成标准

交付前逐项确认，再向用户汇报：

- `python3 scripts/validate_data.py` 最后一行是 `OK`
- 页面通过 HTTP 打开（不是 `file://`），48 个音标按钮都在
- 悬停任一音标，悬浮框显示的是真实单词，不是 `long_vowel_i` 这种内部文件名
- 浏览器控制台没有报错
- 部署场景：线上首页和 `phonetic_words.json` 返回 200

汇报时说清楚实际执行了什么、看到了什么。没验证的部分直接说没验证，不要把「应该没问题」说成「已通过」。

## 文件地图

```
SKILL.md                      本文件
scripts/serve.py              本地起服务（仅标准库）
scripts/validate_data.py      数据与媒体一致性校验
references/data-model.md      编号对照表、数据结构、页面行为、代码导读
references/symbol-guide.md    48 个音标的发音要点与易混对比（带练时查）
index.html                    网站本体（单文件）
phonetic_words.json           音标编号 → 例词
video/  words-voice/          发音资源
auto_download.py  extract_words.py   媒体抓取脚本
```
