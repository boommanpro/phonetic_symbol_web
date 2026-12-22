# 数据结构与代码导读

改数据或改页面前读这一页。`SKILL.md` 只讲流程，细节都在这里。

## 目录

| 路径 | 作用 |
| --- | --- |
| `index.html` | 页面骨架：顶栏（搜索框、深色模式开关）、分类标签、音标表的容器、右侧面板、底部面板、页脚。音标卡片和面板内容由脚本生成 |
| `css/style.css` | 全部样式。颜色、字体只在 `:root` 里定义一次；深色模式是 `:root[data-theme="dark"]` 里的另一套同名变量 |
| `js/app.js` | 入口：主题、加载数据、挂载页面、搜索快捷键、处理「开启声音」的提示 |
| `js/learn.js` | 音标表：卡片、分类筛选、只看未掌握、键盘移动，以及右侧面板和底部面板之间的切换 |
| `js/detail.js` | 详情面板：口型视频、播放、慢速、交替播放、例词、要点、易混对比、掌握度 |
| `js/search.js` | 搜索：规范化输入、按相关度排序、回车选中 |
| `js/quiz.js` | 测验模式：出题、作答、讲解、成绩、错题。页面空闲时才加载它，不挡首屏 |
| `js/offline.js` | 离线：注册 `sw.js`、新版本提示、页脚的「缓存全部发音」 |
| `sw.js` | Service Worker：页面外壳预先缓存，发音和视频第一次播放后留下，断网时从缓存里给 |
| `manifest.webmanifest` | 装到主屏幕用的名称、图标、显示方式 |
| `js/theme.js`、`js/mastered.js` | 深色模式；「已掌握」的记录 |
| `js/audio.js` | 音频引擎：按顺序播放、循环、随时打断、慢速、处理浏览器的播放限制 |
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
| 页面加载 | 请求 `data/symbols.json`，生成 5 个分类、48 张卡片（音标加三个例词），右侧面板是欢迎说明。用 `file://` 直接打开时请求会被拦截，页面显示「需要通过 HTTP 打开」的说明 |
| 首次打开 | 底部出现轻提示「点按任意位置开启声音」。浏览器不允许页面在用户操作之前出声，所以在页面上点一下或按任意键之后才有声音；不挡内容 |
| 悬停音标 | 开始循环播放：音标发音 ×3 → 依次读每个例词 → 再来一轮。右侧面板同时预览这个音标，但不加载视频 |
| 鼠标离开 | 停止播放。还没有选中任何音标时面板回到欢迎说明，否则回到选中的那个 |
| 点击音标 | 选中：卡片加亮，右侧面板显示详情，口型视频带声音播一遍，然后转成无声循环。选中的音标如果正被筛选藏起来，会先取消筛选 |
| 面板里的按钮 | 「播放发音」= 音标 ×3 再读例词；「0.75× 慢速」切换速度并记住；「交替播放」= 它和易混的音各读两遍；点对比里的另一个音标 = 切换过去；点视频 = 带声音重播；视频右上角的按钮放大视频 |
| 例词 | 鼠标悬停或点击都读这个单词 |
| 标记 | 「已掌握」「还不熟」写进本机的 `psw.mastered`，卡片打勾，分类标题、分类标签和进度环跟着变。进度旁的「清空」在确认后重置 |
| 分类标签 | 只显示这一类，再点一次取消。搜索时先不看分类筛选，否则别的分类里的结果看不见 |
| 只看未掌握 | 藏起已掌握的音标 |
| 搜索 | 输入时去掉 `/` 和空格，把 `:` 换成 `ː`。排序：音标完全相同 < 音标包含关键词 < 例词包含关键词。不命中的卡片变暗但不藏起来，回车选中第一个结果，Esc 清空并恢复。一个都没命中时显示「没有符合条件的音标」 |
| 快捷键 | Ctrl+K 或 ⌘K，以及 `/`，聚焦搜索框 |
| 键盘 | Tab 进音标表（整张表只有一个停靠点）。方向键按卡片在屏幕上的位置移动，上下移动一整行；Enter 选中；Home、End 到头尾 |
| 窄屏（宽度不到 1024 像素） | 右侧面板隐藏。点按音标从底部弹出面板（一个 `<dialog>`），点关闭按钮、按住顶部小横条往下拉、点面板以外的空白处、按 Esc 都能收起，收起后焦点回到那张卡片。窗口从宽变窄时，已选中的音标自动改用底部面板显示 |
| 深色模式 | 本机记着 `psw.theme` 就用它，否则跟随系统；切换按钮在右上角 |
| 顶栏「学习 / 测验」 | 两页二选一。测验模块在页面空闲时才加载；第一次点「测验」如果还没加载完，会等它加载完再切过去。地址带 `#quiz` 时直接进测验 |
| 页脚「缓存全部发音」「缓存口型视频」 | 由 `js/offline.js` 发起，请求经过 `sw.js` 存进缓存；只缓存浏览器自己会用的那一种音频格式 |

## 音频是怎么播放的

`js/audio.js` 里维护一个音频元素池。每次播放请求有一个号码，新的请求会让旧请求自行退出，所以快速在多个音标之间移动鼠标时不会叠音，也不会有「play() 被打断」的报错。

- 能播 WebM 的浏览器用 `audio/*.webm`（Opus，体积约为 MP3 的一半），否则用 `.mp3`；WebM 播放出错时自动整体换成 MP3。
- 页面空闲时先把 48 段音标音频取回来，悬停一碰就响。
- 所有音频在构建时把平均音量对齐到约 -22 dB，各条之间不会忽大忽小。
- 慢速：`player.setSlow(true)` 把之后所有音频的速度设为 0.75，并打开 `preservesPitch` 让音高不变；这个选择记在本机。
- 口型视频不走音频引擎，由 `js/detail.js` 直接操作 `<video>`：带声音播完一遍后改成静音循环。换面板内容之前一定先把旧的视频停掉，脱离文档的 `<video>` 会继续出声。

## 本机保存了什么

都用 `localStorage`，键带 `psw.` 前缀，只在这台设备的这个浏览器里：

| 键 | 内容 | 谁在用 |
| --- | --- | --- |
| `psw.mastered` | 已掌握的音标编号，如 `[7, 8]` | `js/mastered.js` |
| `psw.theme` | `"dark"` 或 `"light"`；没有记录就跟随系统 | `js/theme.js`，以及 `index.html` 里防止深色模式闪一下的内联脚本 |
| `psw.slow` | 是否慢速播放 | `js/audio.js` |
| `psw.quiz` | 测验的设置（范围、题量、题型、只出未掌握）和统计（今日练习、错题） | `js/quiz.js` |

学习页的「清空」只清第一项，测验侧栏的「清空」只清错题。没有账号，也没有同步。

## 测验是怎么出题的

`js/quiz.js`。每一轮先按「练习范围」挑出音标，再给每个音标配上选中的题型，打乱顺序后取前「每轮题数」道。

| 题型 | 题面 | 正确答案 | 干扰项怎么选 |
| --- | --- | --- | --- |
| 听音选音标 | 放一段音标发音 | 这个音标 | 最易混的那个音优先，然后是同一分类，不够再从全部音标里补 |
| 听词选音标 | 放一个例词的发音，题面写着单词 | 这个词的发音里含有的那个音 | 不能也出现在这个词的发音里，否则答案不止一个 |
| 哪个词含这个音 | 给出一个音标，先放一遍它的发音 | 发音里含有这个音的单词 | 发音里不含这个音的单词 |

- 「一个词里含有哪些音」按例词的音标判断，用最长匹配拆分（`model.soundsIn`）：/eɪ/ 算一个音，不会被当成 /e/ 加 /ɪ/。例词的音标必须能完整拆成 48 个音标，校验脚本会检查。
- 打乱之后，之前答错过的音标排到前面；同一个音标不连着出两题。
- 「只出未掌握的音标」会把已掌握的音标排除；排除后一个不剩（比如全都掌握了）就照常出全部音标，并用轻提示说明。
- 答错的题在本轮末尾再出现一次；成绩只算第一遍。
- 键盘：数字键 1–4 作答；空格在没作答时是「再听一次」，答完后是「下一题」。新题一出，焦点在大播放键上；答完，焦点在「下一题」上。这样侧栏的按钮不会被空格误触。

## 离线缓存是怎么工作的

`sw.js` 是 Service Worker，`js/offline.js` 负责注册它。所有地址都是相对的，站点放在子目录下也没问题。

| 请求 | 怎么处理 | 存在哪 |
| --- | --- | --- |
| 打开页面 | 先上网拿最新的，拿到了就顺手存一份；上不了网就用上次存的 | `shell-<版本>` |
| 样式、脚本、字体、数据、图标 | 先用缓存的，同时悄悄更新 | `shell-<版本>` |
| 发音、口型视频 | 缓存里有就直接给；没有才上网拿，拿到就存 | `media-<版本>` |

- 页面外壳的文件清单写在 `sw.js` 的 `SHELL_FILES` 里，安装时就全部缓存好，所以打开过一次之后断网也能打开。新增页面文件要加进去，`scripts/validate_data.py` 会检查有没有漏。
- **发布新版本必须改 `sw.js` 顶部的 `VERSION`。** 缓存的名字带着版本号，版本变了旧缓存整个换掉；不改的话用户手里的旧文件不会更新。
- Safari 播放视频时一上来只请求开头的一小段（带 `Range` 头的请求）。缓存里存的是整个文件，`sw.js` 收到这种请求时从缓存里切出要的那一段返回；遇到分段请求还会另外把整个文件取回来存好。
- 页脚的「缓存全部」发出的请求带 `cache: 'reload'`。`sw.js` 对这种请求等文件写进缓存才回复，`js/offline.js` 按缓存里实际有的文件计数，所以提示里的数字和页脚是一致的；播放器的请求拿到响应头就开始播，缓存在后台写。改这两处时要一起看。
- 页面开着的时候装好了新版本：底部出现「网站有新版本 · 刷新后生效」，点「刷新」才换，不替用户打断正在做的事。
- 只缓存浏览器自己会用的那一种音频格式（能播 WebM 就只缓存 WebM）。全部发音 179 个文件，WebM 约 0.9 MB；口型视频 48 个，约 1.8 MB。
- 需要 HTTPS，或者 `localhost`、`127.0.0.1`。用局域网 IP 通过 HTTP 访问时不会注册，页脚会说明当前地址不能离线缓存，其余功能照常。

## 星标数是怎么来的

右上角的 GitHub 按钮显示仓库的星标数，有两个来源，缺了哪个都不影响使用：

- **发布时写进页面的数字。** `scripts/bake_stars.py` 向 GitHub 查一次，把结果写进 `index.html` 的三处（`data-stars`、显示出来的数字、`aria-label`），部署流程每次都先运行它。页面一打开显示的就是这个数，断网、内网、GitHub 连不上时也一直是它。本地手动更新：`python3 scripts/bake_stars.py`，被限流时带上令牌：`GITHUB_TOKEN=$(gh auth token) python3 scripts/bake_stars.py`。
- **页面空闲时查的最新数字。** `js/stars.js` 等页面空闲后向 `https://api.github.com/repos/<用户>/<仓库>` 查一次，这是全站唯一的站外请求；6 秒没回就放弃，查不到就保持原样。匿名查询每个 IP 每小时只有 60 次，共用出口 IP 的访客（公司、校园、代理）常常会撞上 403，所以页面不能指望这个请求成功。
- 仓库地址只写在 `index.html` 里 `.gh` 链接的 `href` 上，脚本和页面都从那里读，换仓库只改这一处。

## 改代码时看哪里

| 想改 | 位置 |
| --- | --- |
| 站点标题、副标题、分享信息 | `index.html` 的 `<title>`、`<header>` 里的 `.t1` 和 `.t2`、`og:*` |
| 欢迎说明的文字 | `js/detail.js` 的 `welcomeHtml()` |
| 主题色、字体 | `css/style.css` 的 `:root` |
| 深色模式的颜色 | `css/style.css` 的 `:root[data-theme="dark"]` |
| 五个分类的标识色 | `css/style.css` 的 `--c-*`（标识色）和 `--cs-*`（浅色底） |
| 卡片、面板、底部面板、提示的外观 | `css/style.css` |
| 悬停循环播几遍、读完音标后读不读例词 | `js/audio.js` 的 `sequence()` |
| 面板里按钮的文字 | `js/detail.js` 的 `detailHtml()` |
| 搜索的规范化与排序 | `js/search.js` |
| 测验的题型、提示文字、题数选项 | `js/quiz.js` 顶部的 `TYPES`、`COUNTS` |
| 离线缓存要预先存哪些文件 | `sw.js` 的 `SHELL_FILES` |
| 装到主屏幕的名称、颜色 | `manifest.webmanifest`，以及 `index.html` 里的 `theme-color` 和 `apple-mobile-web-app-*` |
| 快捷键 | `js/app.js`（搜索），`js/learn.js`（方向键、Home、End） |
| 右上角 GitHub 按钮的仓库地址 | `index.html` 里 `.gh` 链接的 `href`；星标数的来龙去脉见上面「星标数是怎么来的」 |
| 手机和桌面的分界 | `css/style.css` 的 `@media (max-width: 1023px)`，以及 `js/learn.js` 里 `min-width: 1024px` 的判断，两处要一致 |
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
- **首次需要一次点击或按键**，这是浏览器的自动播放策略，无法绕过。冒烟测试用的是模拟的策略，真实的 iOS Safari 没有自动化测试覆盖。
- 触屏设备没有悬停，循环播放用不上；改为点按弹出底部面板，在面板里点「播放发音」。
- 进度、主题、慢速、测验记录都只保存在本机浏览器里，换设备或清掉网站数据就没了，没有账号和同步。
- 离线缓存需要 HTTPS（或 localhost）。用局域网 IP 通过 HTTP 访问时，其余功能照常，但不能离线。
- 冒烟测试测离线的办法：测本地站点时把本地服务真的停掉再刷新；测线上站点时用浏览器模拟断网，而 Playwright 的 WebKit 模拟不了，会跳过这一步。真实的 iPhone、Android 上「装到主屏幕」之后的表现，以及「有新版本，点击刷新」的提示，都没有自动化测试覆盖。
- 音频与口型视频素材来自 BBC Learning English，版权归原权利人，仅供学习交流。
