<p align="center">
  <img src="docs/logo.png" alt="English Phonetic Symbols logo" width="140" />
</p>

<h1 align="center">English Phonetic Symbols · 英语音标学习</h1>

<p align="center">All 48 English IPA symbols. Hover to listen, with example words; open a symbol for the mouth video, articulation tips and the closest confusable sound. Quiz yourself on what you hear, and use it offline. Works on phones, with dark mode, search and progress tracking. Pure static, zero dependencies, zero external requests, and an Agent Skill.</p>

<p align="center">
  English · <a href="README.md">中文</a> · <a href="https://boommanpro.github.io/phonetic_symbol_web/">Live demo →</a>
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

## What it is

An interactive page for learning English phonetic symbols. The 48 symbols are laid out as a chart of cards, each printed with its symbol and three example words: rest the mouse on one and it repeats the sound, then reads through its example words. Click to pin it in the side panel, where you get the mouth video, how the sound is made, where Chinese speakers usually go wrong, and an alternating playback of the sound it is most easily confused with. On a phone the details slide up from the bottom. Mark a symbol as mastered and the progress ring keeps score, stored only in your own browser. Switch to the quiz to test yourself: listen and pick the symbol, listen to a word and pick its sound, or pick the word that contains a given sound. A wrong answer is explained on the spot and comes back at the end of the round. No textbook, and no need to leave the page.

It is deliberately small: the first screen is 79 KB (29 KB gzipped), loads no third-party scripts, and works behind a firewall. Once opened, the page is cached on the device; tap 「缓存全部发音」 (cache all audio) in the footer and it works with no network at all. It can also be installed to the home screen. No framework, no build step, no dependencies. It is also an Agent Skill: install it and let an agent run the site for you, deploy it, change its content, or coach you through pronunciation.

The interface text is in Chinese, aimed at Chinese speakers learning English. The skill instructions are in Chinese as well.

<p align="center">
  <img src="docs/screenshot.png" alt="Desktop screenshot: /æ/ is selected, the side panel shows the mouth video, example words, articulation tips and the confusable sound" width="880" />
</p>

<table>
<tr>
<td align="center" width="300"><img src="docs/screenshot-mobile.png" alt="Mobile screenshot: tapping a symbol slides its details up from the bottom" width="290" /></td>
<td>

<h4>How to use it</h4>

<table>
<tr><td>First visit</td><td>A small notice at the bottom of the page says 「点按任意位置开启声音」 (tap anywhere to enable sound). Click anywhere or press any key. Browsers require one interaction before a page may play audio</td></tr>
<tr><td>Hover a symbol</td><td>Loops: the symbol 3 times, then each example word. Stops when the pointer leaves</td></tr>
<tr><td>Click a symbol</td><td>Selects it: the side panel stays on its details, and the mouth video plays once with sound, then loops silently so you can watch the lips</td></tr>
<tr><td>Details panel</td><td>「播放发音」 plays it again; 「0.75× 慢速」 slows it down without changing the pitch; click a word to hear it; 「交替播放」 alternates it with the confusable sound; click the other sound in the comparison to jump to it; the video can be enlarged</td></tr>
<tr><td>Progress</td><td>「已掌握」 (mastered) or 「还不熟」 (not yet). Cards get a tick, the section headings and the progress ring follow along, and everything stays on your device; 「清空」 next to the ring resets it</td></tr>
<tr><td>Filter and search</td><td>Click a group label to show only that group; 「只看未掌握」 hides the mastered ones. The search box takes symbols (æ, /i:) and words (think); cards that do not match fade, Enter selects the first hit</td></tr>
<tr><td>Keyboard</td><td>Tab enters the chart, arrow keys move between symbols, Enter selects, Home / End jump to the ends; Ctrl+K (⌘K on a Mac) or / focuses the search, Esc clears it</td></tr>
<tr><td>Dark mode</td><td>Toggle in the top right. Follows the system by default and remembers your choice</td></tr>
<tr><td>Quiz</td><td>Switch to 「测验」 in the top bar. Three question types take turns: listen and pick the symbol, listen to a word and pick its sound, pick the word that contains a given sound. A wrong answer is explained at once. Scope by vowels, consonants or your wrong answers; 10, 20 or 50 questions a round. Keys 1–4 answer, Space replays or moves on</td></tr>
<tr><td>Offline</td><td>「缓存全部发音」 (about 1 MB) and 「缓存口型视频」 (about 1.8 MB) in the footer keep everything on the device, so it opens and plays with no network. The browser menu can install it to the home screen</td></tr>
</table>

<p>Touch screens have no hover: tapping a symbol slides its details up from the bottom, with everything the side panel has. Close it with the button, by dragging the handle down, or by tapping outside it.</p>

</td>
</tr>
</table>

<p align="center">
  <img src="docs/screenshot-quiz.png" alt="Quiz screenshot: listen and pick the symbol; one wrong pick is marked and explained" width="880" />
</p>

<details>
<summary>Dark mode</summary>

<img src="docs/screenshot-dark.png" alt="Dark mode screenshot" width="880" />

</details>

## Features

- **All 48 symbols**: 20 vowels and 28 consonants, grouped as long vowels, short vowels, diphthongs, voiceless and voiced consonants
- **Hover to listen**: the loop starts when the pointer lands on a symbol and stops when it leaves
- **Example words**: 3 per symbol, 144 in total, every one with audio and an IPA transcription, printed on the cards and in the details
- **Details panel**: mouth video (enlargeable), articulation tips, the mistakes Chinese speakers make and the closest confusable sound, without leaving the site
- **Alternating and slow playback**: hear a confusable pair take turns, or at 0.75× speed with the pitch unchanged
- **Search, filter, progress**: search by symbol or word, filter by group, show only what is not mastered yet; progress stays on your device
- **Quiz mode**: three question types, instant explanations, automatic review of wrong answers, adjustable scope and length
- **Works offline**: one visit is enough, audio and videos can be cached in one tap, and it installs to the home screen
- **Works on phones**: a card chart and details that slide up from the bottom, so there is something to tap even without hover
- **Dark mode**: follows the system, or set it yourself
- **Zero dependencies, zero external requests**: styles, scripts, fonts and data all live in the repository, so it works offline
- **Consistent glyphs**: an 11.6 KB font subset makes the symbols look the same on Mac, Windows and Android
- **Keyboard friendly**: everything can be done without a mouse
- **Agent Skill**: installable in tools that support Agent Skills, such as Claude Code, Cursor and ZCode. See [Use it as an Agent Skill](#use-it-as-an-agent-skill)

## Size and speed

v1.2.0 slimmed the whole site down, v1.3.0 rebuilt the interface without giving any of it back, and v1.4.0 added the quiz and offline use:

| | v1.1.0 | v1.2.0 | v1.3.0 | v1.4.0 |
| --- | --- | --- | --- | --- |
| Downloaded by one hover | 573 KB (a 1080p video, used only for its sound) | about 6 KB (WebM) or 12 KB (MP3) | about 6 KB (WebM) or 12 KB (MP3) | about 6 KB (WebM) or 12 KB (MP3), kept on the device |
| Downloaded by opening a symbol | left the site for an external page | left the site for an external page | about 40 KB (a 640 px wide mouth video) | about 40 KB (the mouth video), kept on the device |
| Page itself | 29 KB plus Tailwind 407 KB and Font Awesome 102 KB from a CDN | 56 KB, about 18 KB gzipped | 60 KB, about 23 KB gzipped | 79 KB for the first screen, about 29 KB gzipped; the quiz module (19 KB) loads when the page is idle |
| External requests | 3 CDN scripts, one of them render-blocking | 0 | 0 | 0 |
| Audio and video in total | 17.6 MB | 4.2 MB | 4.2 MB | 4.2 MB |
| Loudness of the clips | average volume differs by 26 dB | aligned to about −22 dB | aligned to about −22 dB | aligned to about −22 dB |
| Phone layout, dark mode | no | no | yes | yes |
| Opens with the network down | no | no | no | yes |

How:

- **Audio and video are separate files.** Hovering plays a small audio-only file, shipped as WebM (Opus, smaller) and MP3 (most compatible); the browser picks the one it can play.
- **The CSS is written by hand.** No Tailwind compiled at runtime from a CDN. As of v1.4.0 the first screen needs 29 KB of styles and 43 KB of scripts, written by hand, with no framework or build step. A mouth video is only downloaded when a symbol is opened, and the quiz module waits until the page is idle.
- **Offline caching comes in three kinds.** The shell (HTML, styles, scripts, fonts, data) is cached as soon as the page is opened. Audio and video stay on the device once played, and the footer can cache all of them in one go. When the browser asks for a few bytes of a video, as Safari does, the service worker slices them out of the cached file.
- **The font keeps only the characters in use.** Noto Sans (SIL OFL), cut down to the 38 glyphs the 48 symbols need.
- **Every clip is normalised.** Average volume is aligned when the media is built, so moving between symbols never jumps in loudness.

## The 48 symbols

<!-- symbols-en:start -->
| Group | Count | Symbols |
| --- | --- | --- |
| Long vowels | 5 | /iː/ /ɜː/ /ɑː/ /ɔː/ /uː/ |
| Short vowels | 7 | /ɪ/ /e/ /æ/ /ə/ /ʌ/ /ɒ/ /ʊ/ |
| Diphthongs | 8 | /eɪ/ /aɪ/ /ɔɪ/ /aʊ/ /əʊ/ /ɪə/ /eə/ /ʊə/ |
| Voiceless consonants | 11 | /p/ /t/ /k/ /f/ /s/ /ʃ/ /θ/ /h/ /tʃ/ /ts/ /tr/ |
| Voiced consonants | 17 | /b/ /d/ /g/ /v/ /z/ /ʒ/ /ð/ /r/ /dʒ/ /dz/ /dr/ /m/ /n/ /ŋ/ /l/ /w/ /j/ |
<!-- symbols-en:end -->

Example words, articulation tips and common mistakes for Chinese speakers are in [references/symbol-guide.md](references/symbol-guide.md) (Chinese); the page shows the same text when you open a symbol.

## Quick start

You need Python 3 (standard library only) or any static file server:

```bash
git clone https://github.com/boommanpro/phonetic_symbol_web.git
cd phonetic_symbol_web
python3 scripts/serve.py        # opens http://127.0.0.1:8000, moves to the next free port if taken
```

Any other server works too, for example `npx serve .` or `python3 -m http.server 8000`.

> **Do not open `index.html` by double-clicking it.** The page loads its data with `fetch`, which browsers block on `file://`; the page then shows how to serve it over HTTP instead.

Offline caching and "add to home screen" need HTTPS, or `localhost` / `127.0.0.1`. The address printed by `python3 scripts/serve.py` qualifies, and so does GitHub Pages.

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
| 「帮我练一下 /θ/ 和 /ð/ 的区别」 | Starts the site locally, has you open both symbols and coaches you through the contrast with the alternating playback |
| 「考考我元音，出 10 道题」 | Starts the site straight on the quiz page, explains the keys, then takes your wrong answers back to the learning page |
| 「把这个音标网站部署到我的 GitHub Pages」 | Creates the repository, pushes, enables Pages and confirms the live URL |
| 「给 /æ/ 再加两个例词」 | Edits `data/symbols.json`, adds the audio and transcription, and runs the validator |
| 「标题改成『三年级音标课』，主题色换成绿色」 | Edits `index.html` and `css/style.css`, then checks the page |
| 「把音标网站打开给我孩子用」 | Starts the server and opens the browser, on the LAN if you ask |

The skill bundles a local server script, a data validator, articulation notes for all 48 symbols and a code map.

## Project layout

```
├── index.html               # Page skeleton
├── css/style.css            # All styles; colours and fonts are defined once in :root, dark mode is a second set of the same variables
├── js/                      # Entry point, chart, details panel, search, theme, mastered marks, audio engine, quiz, offline caching
├── data/symbols.json        # The single source of truth: symbols, words, tips, confusable pairs, transcriptions
├── fonts/                   # Font subset for the symbols (Noto Sans, SIL OFL)
├── audio/                   # Pronunciation: phonetic-N and word-<word>, as MP3 and WebM
├── video/                   # Mouth videos for the 48 symbols (phonetic-N.mp4)
├── sw.js                    # Offline caching: the shell is precached, audio and video stay once played
├── manifest.webmanifest     # What the browser needs to install the site to a home screen
├── scripts/
│   ├── serve.py             # Local server, picks a free port
│   ├── validate_data.py     # Checks data, media and docs agree
│   ├── sync_docs.py         # Writes the data tables into the READMEs and references
│   ├── build_media.py       # Raw downloads → audio/ and video/
│   ├── screenshots.py      # Generates the README screenshots
│   ├── make_icons.py       # Generates the home-screen icons from the logo
│   └── auto_download.py, extract_words.py   # Re-download the media (optional)
├── tests/smoke.py           # Walks through the page in a real browser
├── references/              # Number mapping, code map, articulation guide
├── docs/                    # Logo, favicons, screenshots, social card
└── SKILL.md                 # Agent Skill instructions
```

## Deployment

### GitHub Pages

1. Click **Fork**
2. In your fork, go to **Settings → Pages** and set **Source** to `GitHub Actions`
3. Push to `main`. The included `.github/workflows/deploy.yml` publishes the site to `https://<your-username>.github.io/phonetic_symbol_web/`

GitHub Pages serves over HTTPS, so offline caching and "add to home screen" work as they are.

Every push also runs [CI](.github/workflows/ci.yml): it validates the data and then walks through the page in a browser.

### Any static server

The repository directory is the site root and there is no build step. `rsync` it to Nginx, upload it to object storage, or drop it into Vercel or Netlify:

```bash
python3 -m http.server 8000                                   # Python
docker run -d -p 80:80 -v "$(pwd)":/usr/share/nginx/html nginx  # Nginx
```

## Data and media

Everything lives in one file, `data/symbols.json`. The tables in this README and in `references/` are generated from it, and the page reads it too:

```bash
python3 scripts/sync_docs.py       # after editing the data: refresh the generated tables
python3 scripts/validate_data.py   # data, audio and docs agree; the last line must be OK
```

To add an example word: add it to the symbol's `words` in `data/symbols.json`, add its transcription under `transcriptions`, put `raw/words/word-<word>.mp3` in place, then run `python3 scripts/build_media.py` and the two commands above.

When you change the page's files, two things to remember: new scripts, styles or fonts must be added to `SHELL_FILES` in `sw.js` (the validator checks for omissions), and every release must change `VERSION` at the top of `sw.js`, or users keep the old cached files.

### Re-download the media (optional)

All 48 clips and every example-word audio file ship with the repository. You rarely need this step.

```bash
pip install requests beautifulsoup4 tqdm
python3 scripts/auto_download.py        # 48 symbols → raw/video/
python3 scripts/extract_words.py        # Example words → raw/words/, written back to data/symbols.json
python3 scripts/build_media.py          # raw/ → audio/ and video/ (needs ffmpeg)
python3 scripts/sync_docs.py
python3 scripts/validate_data.py
```

`extract_words.py` overwrites the words of every symbol it managed to scrape, so back up first if you added your own. The scripts wait one second between requests; please keep it that way. The source site is not always reachable. If a download fails, the bundled media is unaffected.

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=boommanpro/phonetic_symbol_web&type=Date)](https://star-history.com/#boommanpro/phonetic_symbol_web&Date)

## Releases

| Version | What changed |
| --- | --- |
| [v1.4.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v1.4.0) | Quiz mode (three question types, instant explanations, review of wrong answers, adjustable scope and length); works offline (opens with the network down, cache all audio and videos, install to the home screen) |
| [v1.3.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v1.3.0) | New interface: card chart, side details panel (mouth video, slow and alternating playback), bottom sheet on phones, search, group filter, mastered marks, dark mode, keyboard navigation |
| [v1.2.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v1.2.0) | No CDN dependencies, media down from 17.6 MB to 4.2 MB, aligned loudness, bundled IPA font, details on the page instead of an external site, non-blocking sound notice |
| [v1.1.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v1.1.0) | New logo and icons, Agent Skill, rewritten bilingual READMEs, fixed scraper tokens showing up as example words |
| [v1.0.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v1.0.0) | GitHub Pages auto-deploy, MIT license, English README |
| [v0.3.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v0.3.0) | Fixed first-click, tooltip overlap and playback issues |
| [v0.2.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v0.2.0) | Example words and word audio for every symbol |
| [v0.1.0](https://github.com/boommanpro/phonetic_symbol_web/releases/tag/v0.1.0) | First release: the 48-symbol chart with hover playback |

The tags from v0.1.0 to v1.0.0 were added later from the commit history and point at the code as it was at the time.

## Roadmap

- [x] Separate audio from video, no CDN, bundled IPA font, details on the page (v1.2.0)
- [x] New interface: card chart, side details panel, bottom sheet on phones (v1.3.0)
- [x] Mouth videos in the details, alternating playback, slow playback (v1.3.0)
- [x] Search, dark mode, mastered marks, group filter (v1.3.0)
- [x] Quizzes: listen and pick the symbol, listen to a word and pick its sound, pick the word with a given sound; review of wrong answers (v1.4.0)
- [x] Offline use (PWA) (v1.4.0)
- [ ] More example words
- [ ] Replace the audio and mouth videos (own recordings or synthetic voices) to drop the third-party material

## Contributing

Issues and pull requests are welcome. Local development:

```bash
python3 scripts/serve.py                 # start the site
python3 scripts/validate_data.py         # after changing the data; the last line must be OK
python3 tests/smoke.py                   # walk through the page in a browser (needs playwright)
python3 scripts/screenshots.py          # after changing the look: regenerate the README screenshots
python3 scripts/make_icons.py           # after changing the logo: regenerate the home-screen icons
```

Before you open a PR, make sure CI is green: the data check, the docs check and the browser smoke test.

## License and attribution

- Code is released under the [MIT License](LICENSE).
- The audio and mouth-video clips come from [BBC Learning English](https://www.bbc.co.uk/learningenglish/). Copyright belongs to the rights holders; they are included for learning purposes only.
- The font for the symbols is a subset of [Noto Sans](https://fonts.google.com/noto/specimens/Noto+Sans), licensed under the [SIL Open Font License 1.1](fonts/OFL.txt).
- `docs/logo.svg` is the vector master; the icons and favicons are exported from it.
