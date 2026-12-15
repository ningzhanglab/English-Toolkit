# English Toolkit

## Purpose

一组帮中文母语者学英语的小工具，每个工具是一个可以直接在浏览器里打开的网页。目前有一个工具，以后会陆续加入发音、词汇等方面的其他工具。

| 工具 | 做什么 |
|---|---|
| [vowel-lens：看清元音](vowel-lens/) | 查一个单词，标出发元音的字母，试听真人音素和单词录音，用固定音频练习和听辨、切换多音词语境、录制跟读与复习错题，演示嘴型和舌位，解释为什么这么读（美式发音） |

## Start here

在线地址：<https://english.ning.im/>（目前直接打开“看清元音”）。网站由 GitHub Pages 从 `main` 分支发布，自定义域名写在根目录的 `CNAME` 文件里。

在本地打开：工具都是静态网页，在仓库根目录运行：

```bash
python3 -m http.server 8000
```

然后在浏览器里打开对应工具的地址，例如 <http://localhost:8000/vowel-lens/>。每个工具的用法见它自己文件夹里的 `README.md`。

## Repository structure

- `index.html`：网站首页。目前只有一个工具，首页直接跳转到 `vowel-lens/`；以后工具多了，再把它换成工具目录页。
- `CNAME`：GitHub Pages 用的自定义域名 `english.ning.im`。
- 每个工具一个文件夹，文件夹里放网页、数据、生成数据用的脚本和说明。
- `vowel-lens/`：`index.html` 和 `handbook/` 是手写的源文件；`words.json` 和 `index.html` 里的手册部分由 `vowel-lens/scripts/` 里的脚本生成。详见 [vowel-lens/README.md](vowel-lens/README.md)。

## Reproducibility and data

各工具在自己的 `README.md` 里写明依赖、数据来源和许可，以及重新生成数据的命令。第三方数据的许可全文放在工具文件夹的 `THIRD_PARTY_NOTICES.md` 里。仓库不包含私人数据或密钥。

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for human contributors and [AGENTS.md](AGENTS.md) for AI-agent maintenance instructions. `CLAUDE.md` and `.github/copilot-instructions.md` are one-line pointers to `AGENTS.md` for tools that look for those filenames; keep rules out of those pointer files.

## Project history

- [CHANGELOG.md](CHANGELOG.md) summarizes significant user-facing changes.
- [records/README.md](records/README.md) explains when to write a detailed decision, experiment, or evaluation record.
- Git commits and pull requests are the authoritative record of file changes.

## Before publishing this project

- [x] Replace the starter title, purpose, and setup instructions.
- [ ] Tailor `AGENTS.md` and `CONTRIBUTING.md` to the project's audience.
- [ ] Add appropriate tests and CI only after selecting the actual language and build tools.
- [ ] Choose an appropriate license and verify data/content sharing permissions.
- [ ] Delete the example comment in `CHANGELOG.md` and replace the "Project-specific checks" section of `CONTRIBUTING.md` with real commands.
- [ ] Delete the "About this template" section below.
- [ ] Remove placeholder guidance that no longer applies.

This template is intentionally language-neutral; it does not assume Python, JavaScript, LaTeX, or a particular research method.

## About this template

`CHANGELOG.md` is left blank for the project you create. Changes to the template itself are tracked in its Git history; notable ones:

- 2026-12-10: Record-keeping rules now live in one place each (`records/README.md`, `CHANGELOG.md`), with `AGENTS.md` pointing to them.
- 2026-10-31: `logs/` renamed to `records/`. Projects created earlier can rename the folder and update links.
