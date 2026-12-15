# Changelog

A concise, user-facing summary of **significant** changes. Follow the spirit of [Keep a Changelog](https://keepachangelog.com/); group related changes rather than recording every commit.

Exact file diffs live in Git history. Use [records/](records/README.md) only when substantial decisions, investigations, experiments, or verification evidence need separate documentation.

**Dates:** collect new entries under `## Unreleased`. When you publish a release or snapshot, rename that section to a dated heading, `## [version] - YYYY-MM-DD` (or `## YYYY-MM-DD` if the project has no version numbers), and start a fresh `## Unreleased` above it. Use ISO dates (YYYY-MM-DD), newest first.

Only a maintainer decides when to make a release; until then, entries stay under `## Unreleased`.

**Links:** end each entry with a link to its PR. The PR number is known only after the PR is opened, so add the link then (a follow-up commit on the branch is fine); never guess a number.

**Authors:** do not name authors or agents in entries; link the PR instead, which records who made and reviewed the change. Thanking outside contributors is welcome. AI involvement belongs in the PR and, for substantial work, in the record's **AI assistance** line.

## Unreleased

### Changed
- 看清元音为全部练习卡和听辨题配齐固定音频，嘴型动画随录音进度和音量变化。
- 看清元音扩充美音和音素示范，支持跟读及错题复习，修正语境与口音变体评分、拼写提示和词族统计。
- 看清元音增加部分真人美音、多音词语境和不计分的自查练习（[#4](https://github.com/ningzhanglab/English-Toolkit/pull/4)）。

### Added
- vowel-lens：查单词看清元音的网页，含字母标注、嘴型与舌位示意动画、合成元音、拼写线索、同拼写词族统计、105 词分级练习和元音字母发音规则手册（[#1](https://github.com/ningzhanglab/English-Toolkit/pull/1)）。
- 网站使用自定义域名 english.ning.im，首页直接进入 vowel-lens（[#2](https://github.com/ningzhanglab/English-Toolkit/pull/2)、[#3](https://github.com/ningzhanglab/English-Toolkit/pull/3)）。

<!-- Example entries (delete this comment when using the template):
## Unreleased

### Added
- New beginner-friendly example for panel-data exploration ([#12](https://github.com/OWNER/REPO/pull/12)). See [design record](records/YYYY-MM-DD-panel-data-design.md) for research decisions.

## [0.1.0] - 2026-11-01

### Fixed
- Corrected the outlier threshold in the cleaning step ([#9](https://github.com/OWNER/REPO/pull/9)).
-->
