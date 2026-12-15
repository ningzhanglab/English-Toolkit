# vowel-lens：看清元音

一个帮中文母语者读准英语元音的网页，全部按通用美式发音（General American）。

输入一个英文单词，它会：

- 在单词里标出发元音的字母（比如 h**ea**d、t**i**ger），并把读音拆成一个个音标，标出重读和弱读；
- 用正面嘴唇、侧面舌位和舌位图三张示意动画演示每个元音怎么发，可以听网页合成的元音本身和例词；
- 说明"为什么这么读"：列出拼写线索（开闭音节、VCe、元音组合、r 音节、常见例外等），并统计同样拼写的常用词各读成什么；
- 给出易混元音的最小对立词对比和听辨练习。

另外还有 105 个词的分级练习（先猜重读元音，再看答案）和完整的《英语元音字母发音判断手册》网页版。

## 怎么打开

网页是纯静态文件，但需要通过网址打开（浏览器不允许直接从本地文件读取 `words.json`）。在仓库根目录运行：

```bash
python3 -m http.server 8000
```

然后在浏览器里打开 <http://localhost:8000/vowel-lens/>。

在线地址：<https://english.ning.im/vowel-lens/>（随仓库的 GitHub Pages 发布）。

## 文件说明

| 文件 | 说明 | 怎么来的 |
|---|---|---|
| `index.html` | 网页本体：页面结构、样式和全部脚本 | 手写；其中手册部分由脚本生成（见下） |
| `words.json` | 词库，约 4.4 万词 | 由 `scripts/build_words.py` 生成 |
| `handbook/vowel-handbook-v3.tex` | 手册原稿（XeLaTeX，可编译成 PDF） | 手写，是手册内容的唯一来源 |
| `scripts/build_words.py` | 从 CMU 发音词典和 ECDICT 生成 `words.json` | — |
| `scripts/build_handbook.py` | 把手册转成网页版，写进 `index.html` 里 `<!-- handbook:start -->` 和 `<!-- handbook:end -->` 之间 | — |
| `THIRD_PARTY_NOTICES.md` | 第三方数据的许可全文 | — |

两个脚本都只用 Python 标准库。

### 改手册

手册内容只改 `handbook/vowel-handbook-v3.tex`，然后在 `vowel-lens/` 目录下运行：

```bash
python3 scripts/build_handbook.py
```

不要直接改 `index.html` 里两个 handbook 标记之间的内容，下次生成会被覆盖。网页版相对 PDF 版的删改（去掉封面和目录、去掉面向 v2 读者的说明、第 17–18 章改成指向练习页）写在脚本里。

### 重新生成词库

数据源固定在具体版本，命令见 `scripts/build_words.py` 开头的说明。用这两个版本重新生成，结果和仓库里的 `words.json` 逐字节一致。

## 数据来源与许可

- **美音拆音和重音**：[CMU Pronouncing Dictionary](https://github.com/cmusphinx/cmudict)，Carnegie Mellon University，BSD 风格许可。
- **中文释义、英音参考音标、词频**：[ECDICT](https://github.com/skywind3000/ECDICT)，MIT 许可。
- **合成元音用的共振峰数值**：Peterson, G. E., & Barney, H. L. (1952). Control methods used in a study of the vowels. *Journal of the Acoustical Society of America*, 24(2), 175–184. 网页里用的是这项研究中美式英语成年男性的平均值。
- **字体**：Charis SIL、Noto Sans SC、Noto Serif SC，运行时从 Google Fonts 加载，仓库里不包含字体文件。

两个词典的许可全文见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。再发布 `words.json` 时需要保留这些声明。

## 已知局限

- **字母和音的对应是按规则推算的**：大多数常用词能对上，少数拼写特别不规则的词（比如 business、create）对不上，这时单词不上色，其他功能照常。
- **拼写线索是自动匹配的**：按手册里的规则和例外词表匹配，没有逐词人工核对；冷僻词可能漏掉线索或给出不太贴切的一条。
- **声音**：单词读音用的是浏览器自带的朗读，音色因设备而异；单个元音是网页按共振峰合成的，听起来像机器。
- **嘴型和舌位图**：都是示意图，不是真实比例。
- **未收录的词**：词库外的词只能整词朗读，并按拼写给出可能的读法，不能拆音标。

### 真人录音与多音词

查 banana、ship、sheep 或 read，点击“真人美音”按需从 Wikimedia 加载录音。read 可切换现在时和过去时。live、wind、tear、record 可按语境切换音标，例句由设备朗读，仅供参考。多解题改为自查，听辨只有两项都有录音且开始真人播放才计分。录音来源与许可见页尾。外部录音需要网络，read 加载失败时请从页尾核对，其他词可尝试设备朗读。

维护时核对 index.html 的 contexts 顺序与 words.json 的读音顺序，新增 recordings 时同时更新页尾署名、来源及许可。手机上分别检查两种 read、正常与慢速播放、断网提示及 ship/sheep 听辨。
