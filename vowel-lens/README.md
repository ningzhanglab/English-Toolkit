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
- **声音**：有来源记录的单词和音素优先播放录音。其余使用设备朗读或合成示范，设备可能误读多音词。
- **嘴型和舌位图**：都是示意图，不是真实比例。
- **未收录的词**：词库外的词只能整词朗读，并按拼写给出可能的读法，不能拆音标。


### 发音、跟读与复习

查 read 切换时态，查 record 切换词性。多音节词可按顺序练习各音节的元音。通用 IPA 录音可能带辅助元音，动画只示意发音过程。点击“录制跟读”才申请麦克风权限，需 HTTPS 或 localhost。录音仅在当前页面播放，错题保存在当前浏览器，答对后移除。

分级练习根据语境和教学词典判分。听辨题只有两个选项都有固定音频且正常播放结束才计分。来源在页尾逐条列出。105 张练习卡和 60 组听辨词对均有随站点提供的固定音频。184 条 Commons 录音和 105 条 AI 美音按需加载，首次访问仍需连接站点。听辨两侧优先使用同一录音者，否则统一用 AI。嘴型跟随播放进度和每 10 毫秒的音量数据变化，音素边界与舌位是估算值。听辨时隐藏嘴型提示。

### 维护与验证

- `teaching.json` 是手工教学补充，覆盖同名词条，不直接改生成的词库。修改时同时检查 contexts 的例句顺序。
- 在本目录运行 `python3 scripts/check_learning.py`，需要 Node.js 或 macOS JavaScript for Automation。它用模拟界面和音频验证规则、练习与播放分支，不验证音质。
- `python3 scripts/build_audio.py` 仅统计，`--all` 扩到完整词典。`--download` 将已列明来源的 Commons 原件镜像到 audio/。保留署名和许可。
- 可选的 `--generate` 需要单独安装 kokoro 和 soundfile 并下载模型，按美音音素生成候选 WAV。试听并核对模型、声音使用条件后，把认可的文件名（不含扩展名）每行一个写进 .audio-review/reviewed.txt，再用 `--publish-reviewed` 更新本地清单。扩大范围时两个步骤均加 `--all`。检查文件大小再发布。更新音量和清单需要安装 soundfile。
- 本批 AI 录音用 NumPy 1.26.4 和 ONNX Runtime 1.19.2 生成。执行 `python3 scripts/build_audio.py --plan /tmp/plan.json`，再执行 `python3 scripts/render_onnx.py /tmp/plan.json MODEL_DIR`。将下方来源说明所列模型的 model_quantized.onnx、tokenizer.json、af_heart.bin 放在 MODEL_DIR 同一层。先试听再按上一步发布，脚本会裁剪静音并对三个已核对的文件做淡出。模型来源见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
- 用实际设备核对 read 两种读音、断网、慢速、麦克风授权与拒绝、听辨重播及错题复习。
