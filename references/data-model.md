# 数据结构与代码导读

改数据或改页面前读这一页。`SKILL.md` 只讲流程，细节都在这里。

## 目录

| 路径 | 作用 |
| --- | --- |
| `index.html` | 页面骨架：页头、音标表的容器、页脚。音标卡片由脚本生成 |
| `css/style.css` | 全部样式。颜色、字体只在 `:root` 里定义一次 |
| `js/app.js` | 入口：加载数据、挂载页面、处理「开启声音」的提示 |
| `js/learn.js` | 音标表的行为：悬停循环播放、点按、打开详情 |
| `js/detail.js` | 音标详情：发音、例词、要点、易混对比 |
| `js/audio.js` | 音频引擎：按顺序播放、循环、随时打断、处理浏览器的播放限制 |
| `js/data.js` | 读取并整理 `data/symbols.json` |
| `js/ui.js`、`js/store.js` | 图标、轻提示；本机存储的封装 |
| `data/symbols.json` | **唯一的数据源**：音标、例词、要点、易混对、例词音标 |
| `audio/phonetic-N.mp3`、`.webm` | 第 N 个音标的发音，同一声音的两种格式，浏览器选能播的那种 |
| `audio/word-<单词>.mp3`、`.webm` | 例词发音。文件名就是例词本身，所以例词只能是纯字母 |
| `video/phonetic-N.mp4` | 第 N 个音标的口型视频（正面加侧面），640 像素宽 |
| `fonts/` | 音标字形：Noto Sans 的子集（SIL OFL 1.1），许可见 `fonts/OFL.txt` |
| `docs/` | Logo、favicon、截图、分享卡片 |
| `scripts/`、`tests/` | 本地启动、校验、文档同步、媒体构建、抓取、浏览器冒烟测试 |
| `raw/` | 抓取脚本下载的原始素材，不入库 |

## data/symbols.json

```json
{
  "schema": 1,
  "categories": [
    {"id": "long", "group": "元音", "name": "长元音", "nameEn": "Long vowels", "symbols": [1, 2, 3, 4, 5]}
  ],
  "symbols": [
    {"id": 1, "symbol": "iː", "words": ["bee", "we", "read"], "tip": "嘴角向两侧拉开，舌前部抬高，声音拉长", "mistake": "读成汉语「衣」，太扁太短；和 /ɪ/ 不分"}
  ],
  "pairs": [
    {"a": 6, "b": 1, "aDesc": "短而松，口稍开", "bDesc": "长而紧，嘴角向两侧拉开"}
  ],
  "transcriptions": {"bee": "biː"}
}
```

- **编号 1–48 是一切的钥匙。** 音频文件 `audio/phonetic-N`、口型视频 `video/phonetic-N.mp4`、`symbols[].id` 用的是同一个数。
- `symbol` 不带斜杠，长音用 `ː`（U+02D0），不是冒号。
- `words` 里必须是纯字母单词，例词就是音频文件名。不要写入 `long_vowel_i` 这类内部文件名，v1.0.0 及之前它们混进过数据。
- `pairs` 按优先级排列。一个音标最易混淆的对象，是它在 `pairs` 里第一次出现时配对的那个音标，详情里的「易混对比」就用这一对。
- `transcriptions` 是每个例词的音标，必须能拆成 48 个音标里的字符，并且包含它所属的音标。测验出题也靠它判断一个词里有没有某个音。

## 编号对照表

<!-- data-model:start -->
| # | 音标 | 分类 | 例词 | 例词的音标 | 发音 | 口型视频 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | /iː/ | 长元音 | bee, we, read | /biː/, /wiː/, /riːd/ | `audio/phonetic-1.mp3` `.webm` | `video/phonetic-1.mp4` |
| 2 | /ɜː/ | 长元音 | bird, word, work | /bɜːd/, /wɜːd/, /wɜːk/ | `audio/phonetic-2.mp3` `.webm` | `video/phonetic-2.mp4` |
| 3 | /ɑː/ | 长元音 | mark, shark, father | /mɑːk/, /ʃɑːk/, /fɑːðə/ | `audio/phonetic-3.mp3` `.webm` | `video/phonetic-3.mp4` |
| 4 | /ɔː/ | 长元音 | caught, walk, board | /kɔːt/, /wɔːk/, /bɔːd/ | `audio/phonetic-4.mp3` `.webm` | `video/phonetic-4.mp4` |
| 5 | /uː/ | 长元音 | cool, rude, tooth | /kuːl/, /ruːd/, /tuːθ/ | `audio/phonetic-5.mp3` `.webm` | `video/phonetic-5.mp4` |
| 6 | /ɪ/ | 短元音 | little, sit, fish | /lɪtl/, /sɪt/, /fɪʃ/ | `audio/phonetic-6.mp3` `.webm` | `video/phonetic-6.mp4` |
| 7 | /e/ | 短元音 | bed, red, egg | /bed/, /red/, /eg/ | `audio/phonetic-7.mp3` `.webm` | `video/phonetic-7.mp4` |
| 8 | /æ/ | 短元音 | mass, ant, lamb | /mæs/, /ænt/, /læm/ | `audio/phonetic-8.mp3` `.webm` | `video/phonetic-8.mp4` |
| 9 | /ə/ | 短元音 | center, panda, actor | /sentə/, /pændə/, /æktə/ | `audio/phonetic-9.mp3` `.webm` | `video/phonetic-9.mp4` |
| 10 | /ʌ/ | 短元音 | cup, bus, sun | /kʌp/, /bʌs/, /sʌn/ | `audio/phonetic-10.mp3` `.webm` | `video/phonetic-10.mp4` |
| 11 | /ɒ/ | 短元音 | dog, box, stop | /dɒg/, /bɒks/, /stɒp/ | `audio/phonetic-11.mp3` `.webm` | `video/phonetic-11.mp4` |
| 12 | /ʊ/ | 短元音 | book, good, full | /bʊk/, /gʊd/, /fʊl/ | `audio/phonetic-12.mp3` `.webm` | `video/phonetic-12.mp4` |
| 13 | /eɪ/ | 双元音 | wait, late, hate | /weɪt/, /leɪt/, /heɪt/ | `audio/phonetic-13.mp3` `.webm` | `video/phonetic-13.mp4` |
| 14 | /aɪ/ | 双元音 | my, why, write | /maɪ/, /waɪ/, /raɪt/ | `audio/phonetic-14.mp3` `.webm` | `video/phonetic-14.mp4` |
| 15 | /ɔɪ/ | 双元音 | noise, point, oil | /nɔɪz/, /pɔɪnt/, /ɔɪl/ | `audio/phonetic-15.mp3` `.webm` | `video/phonetic-15.mp4` |
| 16 | /aʊ/ | 双元音 | mouse, town, cloud | /maʊs/, /taʊn/, /klaʊd/ | `audio/phonetic-16.mp3` `.webm` | `video/phonetic-16.mp4` |
| 17 | /əʊ/ | 双元音 | pose, mode, know | /pəʊz/, /məʊd/, /nəʊ/ | `audio/phonetic-17.mp3` `.webm` | `video/phonetic-17.mp4` |
| 18 | /ɪə/ | 双元音 | beer, mere, deer | /bɪə/, /mɪə/, /dɪə/ | `audio/phonetic-18.mp3` `.webm` | `video/phonetic-18.mp4` |
| 19 | /eə/ | 双元音 | bear, wear, fare | /beə/, /weə/, /feə/ | `audio/phonetic-19.mp3` `.webm` | `video/phonetic-19.mp4` |
| 20 | /ʊə/ | 双元音 | poor, tour, pure | /pʊə/, /tʊə/, /pjʊə/ | `audio/phonetic-20.mp3` `.webm` | `video/phonetic-20.mp4` |
| 21 | /p/ | 清辅音 | sip, put, cup | /sɪp/, /pʊt/, /kʌp/ | `audio/phonetic-21.mp3` `.webm` | `video/phonetic-21.mp4` |
| 22 | /t/ | 清辅音 | tomorrow, today, top | /təmɒrəʊ/, /tədeɪ/, /tɒp/ | `audio/phonetic-22.mp3` `.webm` | `video/phonetic-22.mp4` |
| 23 | /k/ | 清辅音 | cat, cup, card | /kæt/, /kʌp/, /kɑːd/ | `audio/phonetic-23.mp3` `.webm` | `video/phonetic-23.mp4` |
| 24 | /f/ | 清辅音 | fish, free, floor | /fɪʃ/, /friː/, /flɔː/ | `audio/phonetic-24.mp3` `.webm` | `video/phonetic-24.mp4` |
| 25 | /s/ | 清辅音 | nice, bus, sit | /naɪs/, /bʌs/, /sɪt/ | `audio/phonetic-25.mp3` `.webm` | `video/phonetic-25.mp4` |
| 26 | /ʃ/ | 清辅音 | ship, fish, shirt | /ʃɪp/, /fɪʃ/, /ʃɜːt/ | `audio/phonetic-26.mp3` `.webm` | `video/phonetic-26.mp4` |
| 27 | /θ/ | 清辅音 | path, think, math | /pɑːθ/, /θɪŋk/, /mæθ/ | `audio/phonetic-27.mp3` `.webm` | `video/phonetic-27.mp4` |
| 28 | /h/ | 清辅音 | hut, hello, home | /hʌt/, /hələʊ/, /həʊm/ | `audio/phonetic-28.mp3` `.webm` | `video/phonetic-28.mp4` |
| 29 | /tʃ/ | 清辅音 | chick, coach, rich | /tʃɪk/, /kəʊtʃ/, /rɪtʃ/ | `audio/phonetic-29.mp3` `.webm` | `video/phonetic-29.mp4` |
| 30 | /ts/ | 清辅音 | eats, cats, gifts | /iːts/, /kæts/, /gɪfts/ | `audio/phonetic-30.mp3` `.webm` | `video/phonetic-30.mp4` |
| 31 | /tr/ | 清辅音 | track, tree, trill | /træk/, /triː/, /trɪl/ | `audio/phonetic-31.mp3` `.webm` | `video/phonetic-31.mp4` |
| 32 | /b/ | 浊辅音 | bread, club, lab | /bred/, /klʌb/, /læb/ | `audio/phonetic-32.mp3` `.webm` | `video/phonetic-32.mp4` |
| 33 | /d/ | 浊辅音 | dog, card, bed | /dɒg/, /kɑːd/, /bed/ | `audio/phonetic-33.mp3` `.webm` | `video/phonetic-33.mp4` |
| 34 | /g/ | 浊辅音 | egg, dig, gate | /eg/, /dɪg/, /geɪt/ | `audio/phonetic-34.mp3` `.webm` | `video/phonetic-34.mp4` |
| 35 | /v/ | 浊辅音 | very, dove, ever | /verɪ/, /dʌv/, /evə/ | `audio/phonetic-35.mp3` `.webm` | `video/phonetic-35.mp4` |
| 36 | /z/ | 浊辅音 | seize, zero, size | /siːz/, /zɪərəʊ/, /saɪz/ | `audio/phonetic-36.mp3` `.webm` | `video/phonetic-36.mp4` |
| 37 | /ʒ/ | 浊辅音 | decision, television, leisure | /dɪsɪʒən/, /telɪvɪʒən/, /leʒə/ | `audio/phonetic-37.mp3` `.webm` | `video/phonetic-37.mp4` |
| 38 | /ð/ | 浊辅音 | they, those, other | /ðeɪ/, /ðəʊz/, /ʌðə/ | `audio/phonetic-38.mp3` `.webm` | `video/phonetic-38.mp4` |
| 39 | /r/ | 浊辅音 | read, grass, write | /riːd/, /grɑːs/, /raɪt/ | `audio/phonetic-39.mp3` `.webm` | `video/phonetic-39.mp4` |
| 40 | /dʒ/ | 浊辅音 | jam, bridge, July | /dʒæm/, /brɪdʒ/, /dʒʊlaɪ/ | `audio/phonetic-40.mp3` `.webm` | `video/phonetic-40.mp4` |
| 41 | /dz/ | 浊辅音 | beds, adds, friends | /bedz/, /ædz/, /frendz/ | `audio/phonetic-41.mp3` `.webm` | `video/phonetic-41.mp4` |
| 42 | /dr/ | 浊辅音 | dress, drink, dream | /dres/, /drɪŋk/, /driːm/ | `audio/phonetic-42.mp3` `.webm` | `video/phonetic-42.mp4` |
| 43 | /m/ | 浊辅音 | smart, move, mud | /smɑːt/, /muːv/, /mʌd/ | `audio/phonetic-43.mp3` `.webm` | `video/phonetic-43.mp4` |
| 44 | /n/ | 浊辅音 | no, hunt, find | /nəʊ/, /hʌnt/, /faɪnd/ | `audio/phonetic-44.mp3` `.webm` | `video/phonetic-44.mp4` |
| 45 | /ŋ/ | 浊辅音 | spring, sing, ink | /sprɪŋ/, /sɪŋ/, /ɪŋk/ | `audio/phonetic-45.mp3` `.webm` | `video/phonetic-45.mp4` |
| 46 | /l/ | 浊辅音 | line, pool, alive | /laɪn/, /puːl/, /əlaɪv/ | `audio/phonetic-46.mp3` `.webm` | `video/phonetic-46.mp4` |
| 47 | /w/ | 浊辅音 | work, wood, what | /wɜːk/, /wʊd/, /wɒt/ | `audio/phonetic-47.mp3` `.webm` | `video/phonetic-47.mp4` |
| 48 | /j/ | 浊辅音 | yell, yak, youth | /jel/, /jæk/, /juːθ/ | `audio/phonetic-48.mp3` `.webm` | `video/phonetic-48.mp4` |
<!-- data-model:end -->

## 页面是怎么用这些数据的

| 操作 | 行为 |
| --- | --- |
| 页面加载 | 请求 `data/symbols.json`，生成 48 个音标卡片。用 `file://` 直接打开时请求会被拦截，页面显示「需要通过 HTTP 打开」的说明 |
| 首次打开 | 底部出现轻提示「点按任意位置开启声音」。浏览器不允许页面在用户操作之前出声，所以在页面上点一下或按任意键之后才有声音；不挡内容 |
| 悬停音标 | 弹出例词，并开始循环播放：音标发音 ×3 → 依次读每个例词 → 再来一轮 |
| 鼠标离开 | 隐藏例词并停止播放 |
| 点击音标 | 读一遍 |
| 双击音标，或聚焦后按 Shift+Enter | 打开站内详情：发音、例词（带音标）、发音要点、常见错误、易混对比 |
| 悬停或点击例词 | 读这个单词 |
| 触屏点按 | 读一遍。触屏没有悬停，点开详情看例词和要点 |
| 键盘 | Tab 聚焦，Enter 读一遍，Shift+Enter 打开详情，Esc 关闭详情 |

## 音频是怎么播放的

`js/audio.js` 里维护一个音频元素池。每次播放请求有一个号码，新的请求会让旧请求自行退出，所以快速在多个音标之间移动鼠标时不会叠音，也不会有「play() 被打断」的报错。

- 能播 WebM 的浏览器用 `audio/*.webm`（Opus，体积约为 MP3 的一半），否则用 `.mp3`；WebM 播放出错时自动整体换成 MP3。
- 页面空闲时先把 48 段音标音频取回来，悬停一碰就响。
- 所有音频在构建时把平均音量对齐到约 -22 dB，各条之间不会忽大忽小。

## 改代码时看哪里

| 想改 | 位置 |
| --- | --- |
| 站点标题、副标题、分享信息 | `index.html` 的 `<title>`、`<header>`、`og:*` |
| 主题色、字体 | `css/style.css` 的 `:root` |
| 卡片、详情、提示的外观 | `css/style.css` |
| 悬停循环播几遍、读完音标后读不读例词 | `js/audio.js` 的 `sequence()` |
| 哪些操作会出声 | `js/learn.js`、`js/detail.js` |
| 加一个音标或例词 | `data/symbols.json`，再补音频文件并运行 `scripts/validate_data.py` |

## 媒体是怎么来的

抓取脚本把原始素材下载到 `raw/`，`scripts/build_media.py` 再转成站点使用的文件：

| 原始文件 | 生成 |
| --- | --- |
| `raw/video/phonetic-N.mp4` | `audio/phonetic-N.mp3`、`audio/phonetic-N.webm`、`video/phonetic-N.mp4` |
| `raw/words/word-<单词>.mp3` | `audio/word-<单词>.mp3`、`audio/word-<单词>.webm` |

`raw/` 不入库。需要原始素材时从 v1.1.0 及更早的标签里取回，或者重新抓取（源站不一定能访问）。

## 已知约束

- **必须通过 HTTP 访问**，`file://` 下数据请求会被浏览器拦截。
- **首次需要一次点击或按键**，这是浏览器的自动播放策略，无法绕过。
- 触屏设备没有悬停，循环播放和例词悬浮框用不上。
- 音频与口型视频素材来自 BBC Learning English，版权归原权利人，仅供学习交流。
