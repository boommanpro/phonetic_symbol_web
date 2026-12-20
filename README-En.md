<p align="center">
  <img src="docs/logo.png" alt="English Phonetic Symbols logo" width="140" />
</p>

<h1 align="center">English Phonetic Symbols · 英语音标学习</h1>

<p align="center">All 48 English IPA symbols. Hover to listen, with example words. Pure static, zero dependencies, and an Agent Skill.</p>

<p align="center">
  English · <a href="README.md">中文</a> · <a href="https://boommanpro.github.io/phonetic_symbol_web/">Live demo →</a>
</p>

<p align="center">
  <a href="https://github.com/boommanpro/phonetic_symbol_web/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/boommanpro/phonetic_symbol_web?style=flat-square&logo=github&color=ffd60a"></a>
  <a href="https://github.com/phonetic_symbol_web/network/members"><img alt="GitHub forks" src="https://img.shields.io/github/forks/boommanpro/phonetic_symbol_web?style=flat-square&logo=github&color=4cc9f0"></a>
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

## What it is

An interactive page for learning English phonetic symbols. The 48 symbols are laid out as a chart; rest the mouse on one and it repeats the sound, then reads through its example words. No textbook, no clicking around.

It is deliberately small: one HTML file, one JSON file and a set of audio and video clips. No framework, no build step, no dependencies. It is also an Agent Skill: install it and let an agent run the site for you, deploy it, change its content, or coach you through pronunciation.

The interface text is in Chinese, aimed at Chinese speakers learning English. The skill instructions are in Chinese as well.

<p align="center">
  <img src="docs/screenshot.png" alt="Desktop screenshot: hovering /ɑ:/ shows its example words" width="880" />
</p>

<table>
<tr>
<td align="center" width="300"><img src="docs/screenshot-mobile.png" alt="Mobile screenshot" width="290" /></td>
<td>

<h4>How to use it</h4>

<table>
<tr><td>First visit</td><td>Click 「我知道了」 to enable sound. Browsers require a user interaction before a page may play audio</td></tr>
<tr><td>Hover a symbol</td><td>Loops: the symbol 3 times, then each example word. Stops when the pointer leaves</td></tr>
<tr><td>Click a symbol</td><td>Plays the symbol once</td></tr>
<tr><td>Hover or click a word</td><td>Reads that word</td></tr>
<tr><td>Double-click a symbol</td><td>Opens the detail page for that symbol</td></tr>
</table>

<p>Touch screens have no hover: tapping a symbol plays it once, and the example-word list does not stay open. A mobile word panel is on the <a href="#roadmap">Roadmap</a>.</p>

</td>
</tr>
</table>

## Features

- **All 48 symbols**: 20 vowels and 28 consonants, grouped as long vowels, short vowels, diphthongs, voiceless and voiced consonants
- **Hover to listen**: the loop starts when the pointer lands on a symbol and stops when it leaves
- **Example words**: 3 per symbol, 144 in total, every one with audio
- **Zero dependencies**: nothing to install, nothing to build, runs on any static server
- **Agent Skill**: installable in tools that support Agent Skills, such as Claude Code, Cursor and ZCode. See [Use it as an Agent Skill](#use-it-as-an-agent-skill)

## The 48 symbols

| Group | Count | Symbols |
| --- | --- | --- |
| Long vowels | 5 | /i:/ /ɜ:/ /ɑ:/ /ɔ:/ /u:/ |
| Short vowels | 7 | /ɪ/ /e/ /æ/ /ə/ /ʌ/ /ɒ/ /ʊ/ |
| Diphthongs | 8 | /eɪ/ /aɪ/ /ɔɪ/ /aʊ/ /əʊ/ /ɪə/ /eə/ /ʊə/ |
| Voiceless consonants | 11 | /p/ /t/ /k/ /f/ /s/ /ʃ/ /θ/ /h/ /tʃ/ /ts/ /tr/ |
| Voiced consonants | 17 | /b/ /d/ /g/ /v/ /z/ /ʒ/ /ð/ /r/ /dʒ/ /dz/ /dr/ /m/ /n/ /ŋ/ /l/ /w/ /j/ |

Example words, articulation tips and common mistakes for Chinese speakers are in [references/symbol-guide.md](references/symbol-guide.md) (Chinese).

## Quick start

You need Python 3 (standard library only) or any static file server:

```bash
git clone https://github.com/boommanpro/phonetic_symbol_web.git
cd phonetic_symbol_web
python3 scripts/serve.py        # opens http://127.0.0.1:8000, moves to the next free port if taken
```

Any other server works too, for example `npx serve .` or `python3 -m http.server 8000`.

> **Do not open `index.html` by double-clicking it.** The page loads its word data with `fetch`, which browsers block on `file://`, so hovering only shows 「加载单词数据中…」.

## Use it as an Agent Skill

[SKILL.md](SKILL.md) at the repository root follows the [Agent Skills](https://agentskills.io/) open format. The repository *is* the skill: installing it gives an agent both the site and the instructions for working with it.

### Install

```bash
# Option 1: one command (tools that support Agent Skills)
npx skills add boommanpro/phonetic_symbol_web

# Option 2: clone into your agent's skills directory
#   Claude Code uses ~/.claude/skills/, Cursor uses ~/.cursor/skills/, below is the shared location
git clone https://github.com/boommanpro/phonetic_symbol_web.git ~/.agents/skills/phonetic-symbol-web
```

### What you can ask the agent to do

| Say | The agent |
| --- | --- |
| 「帮我练一下 /θ/ 和 /ð/ 的区别」 | Starts the site locally and coaches you through the contrast using the articulation guide |
| 「把这个音标网站部署到我的 GitHub Pages」 | Creates the repository, pushes, enables Pages and confirms the live URL |
| 「给 /æ/ 再加两个例词」 | Edits `phonetic_words.json`, adds the audio and runs the validator |
| 「标题改成『三年级音标课』，主题色换成绿色」 | Edits `index.html` and checks the page |
| 「把音标网站打开给我孩子用」 | Starts the server and opens the browser, on the LAN if you ask |

The skill bundles a local server script, a data validator, articulation notes for all 48 symbols and a code map.

## Project layout

```
├── index.html               # The whole site: markup, styles and behaviour
├── phonetic_words.json      # Symbol number → example words
├── SKILL.md                 # Agent Skill instructions
├── scripts/
│   ├── serve.py             # Local server, picks a free port
│   └── validate_data.py     # Checks data against audio files
├── references/
│   ├── data-model.md        # Number mapping, page behaviour, code map
│   └── symbol-guide.md      # Articulation guide and confusable pairs
├── video/                   # Symbol pronunciation (phonetic-1 to 48.mp4)
├── words-voice/             # Example-word audio (word-<word>.mp3)
├── docs/                    # Logo, favicons, screenshots, social card
├── auto_download.py         # Downloads symbol audio and video
└── extract_words.py         # Downloads example words and their audio
```

## Deployment

### GitHub Pages

1. Click **Fork**
2. In your fork, go to **Settings → Pages** and set **Source** to `GitHub Actions`
3. Push to `main`. The included `.github/workflows/deploy.yml` publishes the site to `https://<your-username>.github.io/phonetic_symbol_web/`

### Any static server

The repository directory is the site root and there is no build step. `rsync` it to Nginx, upload it to object storage, or drop it into Vercel or Netlify:

```bash
python3 -m http.server 8000                                   # Python
docker run -d -p 80:80 -v "$(pwd)":/usr/share/nginx/html nginx  # Nginx
```

## Re-download the media (optional)

All 48 clips and every example-word audio file ship with the repository. You rarely need this step.

```bash
pip install requests beautifulsoup4 tqdm
python3 auto_download.py          # 48 symbols → audio/ and video/
python3 extract_words.py          # Example words → words-voice/, rewrites phonetic_words.json
python3 scripts/validate_data.py  # Check that data and audio agree
```

`extract_words.py` overwrites `phonetic_words.json`, so back up first if you added your own words. The scripts wait one second between requests; please keep it that way. The source site is not always reachable. If a download fails, the bundled media is unaffected.

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=boommanpro/phonetic_symbol_web&type=Date)](https://star-history.com/#boommanpro/phonetic_symbol_web&Date)

## Releases

| Version | What changed |
| --- | --- |
| [v1.1.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v1.1.0) | New logo and icons, Agent Skill, rewritten bilingual READMEs, fixed scraper tokens showing up as example words |
| [v1.0.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v1.0.0) | GitHub Pages auto-deploy, MIT license, English README |
| [v0.3.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v0.3.0) | Fixed first-click, tooltip overlap and playback issues |
| [v0.2.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v0.2.0) | Example words and word audio for every symbol |
| [v0.1.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v0.1.0) | First release: the 48-symbol chart with hover playback |

The tags from v0.1.0 to v1.0.0 were added later from the commit history and point at the code as it was at the time.

## Roadmap

- [ ] Example-word panel for touch screens
- [ ] Quizzes: listen and pick the symbol, minimal-pair drills
- [ ] Single-file offline build with styles and audio inlined
- [ ] Dark mode
- [ ] More example words

## Contributing

Issues and pull requests are welcome. Local development:

```bash
python3 scripts/serve.py                 # start the site
python3 scripts/validate_data.py         # after changing words or symbols; the last line must be OK
```

Before you open a PR, confirm that the page loads over HTTP, hovering works and the console is clean.

## License and attribution

- Code is released under the [MIT License](LICENSE).
- The phonetic audio and video clips belong to [英语音标网](https://www.yyybabc.com/) and are included for learning purposes only.
- `docs/logo.svg` is the vector master; the icons and favicons are exported from it.
