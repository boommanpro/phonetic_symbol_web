<p align="center">
  <img src="docs/logo.png" alt="English Phonetic Symbols logo" width="140" />
</p>

<h1 align="center">English Phonetic Symbols · 英语音标学习</h1>

<p align="center">All 48 English IPA symbols. Hover to listen, with example words; open a symbol for the mouth video, articulation tips and the closest confusable sound. Quiz yourself on what you hear, and use it offline. Works on phones, with dark mode, search and progress tracking. Pure static, zero dependencies, and an Agent Skill.</p>

<p align="center">
  English · <a href="README.md">中文</a> · <a href="https://boommanpro.github.io/phonetic-learning/">Live demo →</a>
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

## What it is

An interactive page for learning English phonetic symbols. The 48 symbols are laid out as a chart of cards, each printed with its symbol and three example words: rest the mouse on one and it repeats the sound, then reads through its example words. Click to pin it in the side panel, where you get the mouth video, how the sound is made, where Chinese speakers usually go wrong, and an alternating playback of the sound it is most easily confused with. On a phone the details slide up from the bottom. Mark a symbol as mastered and the progress ring keeps score, stored only in your own browser. Switch to the quiz to test yourself: listen and pick the symbol, listen to a word and pick its sound, or pick the word that contains a given sound. A wrong answer is explained on the spot and comes back at the end of the round. No textbook, and no need to leave the page.

It is deliberately small: the first screen's page, styles and scripts add up to 83 KB (31 KB gzipped), loads no third-party scripts, and works behind a firewall. Once opened, the page is cached on the device; tap 「缓存全部发音」 (cache all audio) in the footer and it works with no network at all. It can also be installed to the home screen. No framework, no build step, no dependencies. It is also an Agent Skill: install it and let an agent run the site for you, deploy it, change its content, or coach you through pronunciation.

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
<tr><td>GitHub button</td><td>Top right: the GitHub mark with the star count. Click it to open the repository. The count refreshes itself once the page is idle; if GitHub cannot be reached, it keeps the number written in at release time</td></tr>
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
- **Zero dependencies**: styles, scripts, fonts and data all live in the repository, so it works offline. The GitHub button in the top right asks GitHub for the star count once; if it cannot, nothing else is affected
- **Consistent glyphs**: an 11.6 KB font subset makes the symbols look the same on Mac, Windows and Android
- **Keyboard friendly**: everything can be done without a mouse
- **Agent Skill**: installable in tools that support Agent Skills, such as Claude Code, Cursor and ZCode. See [Use it as an Agent Skill](#use-it-as-an-agent-skill)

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

## Use it as an Agent Skill

[SKILL.md](SKILL.md) at the repository root follows the [Agent Skills](https://agentskills.io/) open format. The repository *is* the skill: installing it gives an agent both the site and the instructions for working with it.

### Install

```bash
# Option 1: one command (tools that support Agent Skills)
npx skills add boommanpro/phonetic-learning

# Option 2: clone into your agent's skills directory
#   Claude Code uses ~/.claude/skills/, Cursor uses ~/.cursor/skills/, below is the shared location
git clone https://github.com/boommanpro/phonetic-learning.git ~/.agents/skills/phonetic-learning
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

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=boommanpro/phonetic-learning&type=Date)](https://star-history.com/#boommanpro/phonetic-learning&Date)

## Releases

| Version | What changed |
| --- | --- |
| [v1.5.1](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.5.1) | Repository renamed to phonetic-learning; the site now lives at https://boommanpro.github.io/phonetic-learning/ . The skill is called phonetic-learning too |
| [v1.5.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.5.0) | GitHub button in the top right: the GitHub mark with the star count, which refreshes itself after the page loads; shown on phones too |
| [v1.4.1](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.4.1) | Fix: on a slow network the footer count could show one less than "cache all" had stored |
| [v1.4.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.4.0) | Quiz mode (three question types, instant explanations, review of wrong answers, adjustable scope and length); works offline (opens with the network down, cache all audio and videos, install to the home screen) |
| [v1.3.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.3.0) | New interface: card chart, side details panel (mouth video, slow and alternating playback), bottom sheet on phones, search, group filter, mastered marks, dark mode, keyboard navigation |
| [v1.2.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.2.0) | No CDN dependencies, media down from 17.6 MB to 4.2 MB, aligned loudness, bundled IPA font, details on the page instead of an external site, non-blocking sound notice |
| [v1.1.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.1.0) | New logo and icons, Agent Skill, rewritten bilingual READMEs, fixed scraper tokens showing up as example words |
| [v1.0.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v1.0.0) | GitHub Pages auto-deploy, MIT license, English README |
| [v0.3.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v0.3.0) | Fixed first-click, tooltip overlap and playback issues |
| [v0.2.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v0.2.0) | Example words and word audio for every symbol |
| [v0.1.0](https://github.com/boommanpro/phonetic-learning/releases/tag/v0.1.0) | First release: the 48-symbol chart with hover playback |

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
