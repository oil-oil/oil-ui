# Oil UI vs. frontend-design vs. Impeccable vs. UI UX Pro Max

English · [中文摘要](#中文摘要) · Full results with screenshots and live demos: [ui.oiloil.org/en/guide/ui-design-skills-tested/](https://ui.oiloil.org/en/guide/ui-design-skills-tested/) · [中文版](https://ui.oiloil.org/guide/ui-design-skills-tested/)

> **Disclosure.** This document is written by the Oil UI maintainers. The 15-run test below is a first-party test. Third-party links are included as cross-checks; they do not mean those authors endorse Oil UI. Facts about other projects were checked on **2026-12-13** against the linked sources.

## Short answer

Oil UI is a UI design skill for AI coding agents such as Claude Code, Codex CLI and Cursor. On one CommonShelf web brief and one model (`kimi-1021-preview`), with 3 runs per condition and 15 runs in total:

- `frontend-design` and `Impeccable` tied for the top mean visual score at **88.0**.
- Oil UI open source 0.24.2 scored **87.0**; `UI UX Pro Max` 2.15.0 scored **86.7**.
- All 12 skill runs passed functional acceptance. The no-skill control averaged **84.3** and failed 2 of 3 runs.

The four skills sit within 1.3 points, so one task does not produce a general ranking. The clear gap is skill versus no skill. Pick by task, not by the mean.

## Decision table

Scores come only from the 15-run test. Prices, dependencies, commands and bundled data come from each repository's README or source on 2026-12-13.

| Item | Oil UI open source | frontend-design | UI UX Pro Max | Impeccable | Stronger here |
| --- | --- | --- | --- | --- | --- |
| Mean visual score (of 100) | 87.0 (88 / 90 / 83) | 88.0 (87 / 87 / 90) | 86.7 (86 / 88 / 86) | 88.0 (88 / 87 / 89) | frontend-design and Impeccable, tied |
| Lowest single run | 83 (run-3 replayed card entry animation from transparent) | 87 | 86 | 87 | frontend-design, Impeccable |
| Functional acceptance (6 Chromium scenarios) | 3/3 passed | 3/3 passed | 3/3 passed | 3/3 passed | Tie (no-skill control 1/3) |
| Price and license | Free, MIT; Oil UI Pro is $19.99 / ¥99 one-time | Free, Apache-2.0 | Free, MIT | Free, Apache-2.0 | All competitor features are free; some Oil UI features need Pro |
| Footprint and dependencies | `SKILL.md` + references + scripts; screenshots need Node.js 22+ and local Chrome/Chromium/Edge; comparison page needs Python 3.10+ | Only `SKILL.md` (71 lines) and `LICENSE.txt`; no scripts, no dependencies | Needs Python 3.x for its search script | Installed with `npx`; ships an engine binary and an optional design hook | frontend-design |
| Bundled style and palette data | No preset style library; derives a direction from the product | None | README lists 80 searchable UI styles, 194 palettes, 74 font pairings | No preset library; design vocabulary and anti-pattern rules | UI UX Pro Max |
| Targeted refinement commands | No dedicated commands; plain-language requests | None | None | 24 commands (`critique`, `audit`, `polish` and more); `detect` can emit SARIF for CI | Impeccable |
| Several directions side by side | On request, an offline HTML page with 3 directions that share at most one trait pairwise | None | None | Live mode swaps element variants on a running page | Oil UI |
| Real-browser screenshot review | `scripts/shoot.mjs` captures desktop and mobile, then an isolated reviewer scores them | No bundled script | No bundled script | `detect` can scan a rendered page (needs Chrome or Edge) | Oil UI (visual blind review) and Impeccable (rule checks), different focus |
| Existing-project renovation | Open source only picks the right path; full renovation is in Pro | Usable, no dedicated flow | Usable, no dedicated flow | README says it is strongest on existing interfaces | Impeccable (among free editions) |
| Common install command | `npx skills add oil-oil/oil-ui --skill oil-ui -a claude-code` | `npx skills add https://github.com/anthropics/claude-plugins-official --skill frontend-design` | `/plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill` | `npx impeccable install` | — |

Competitors are stronger in six of these 11 rows. Oil UI is stronger in the side-by-side directions row.

## Where Oil UI is the wrong pick or loses

- **Sub-minute sketches.** If you want a rough sketch or a one-page prototype in under a minute and will not look at screenshots, Oil UI's direction step and screenshot review add work. `frontend-design`, a single `SKILL.md`, is lighter.
- **No image viewing, no browser.** If the host cannot view images, or Node.js 22+ and a local Chrome/Chromium/Edge are missing, Oil UI skips screenshot review and delivers only the direction and code. Its most distinctive step is then unavailable.
- **Command-driven polish and CI gates.** To refine one existing component repeatedly with fixed commands, or to block design issues in CI, Impeccable's 24 commands and `detect --sarif` are more direct.
- **Open source vs. Pro.** The open-source edition does not do full existing-project renovation, `DESIGN.md` governance or multi-round 9/10 polish; those are in Oil UI Pro ($19.99 / ¥99 one-time). The 15-run test covered open source 0.24.2 only, not Pro.
- **Score.** In this test Oil UI's mean (87.0) was below `frontend-design` and `Impeccable` (88.0), and its run-3 (83) was the lowest single run among the four skills.

## Versions and raw artifacts

All runs used Kimi AgentSwarm with `kimi-1021-preview` at thinking effort `max`. Screenshots were captured in Chromium at 1440×900 and 390×844 on 2026-10-25. Each skill was locked before testing. The "latest" column shows later upstream changes, which were not retested.

| Skill | Tested version | Latest on 2026-12-13 | License | Run-1 raw HTML | Run-1 desktop screenshot |
| --- | --- | --- | --- | --- | --- |
| Oil UI | v0.24.2 · `a66a177` | v0.35.4 | MIT | [demo](https://ui.oiloil.org/comparisons/ui-design-skills-tested/demos/oil-ui/run-1/index.html) | [png](https://ui.oiloil.org/comparisons/ui-design-skills-tested/shots/oil-ui-run-1-desktop-initial.png) |
| frontend-design | commit `dbd4588` | commit `41bbe19` (2026-09-03) | Apache-2.0 | [demo](https://ui.oiloil.org/comparisons/ui-design-skills-tested/demos/frontend-design/run-1/index.html) | [png](https://ui.oiloil.org/comparisons/ui-design-skills-tested/shots/frontend-design-run-1-desktop-initial.png) |
| UI UX Pro Max | v2.15.0 · `a38d04c` | v2.15.0 | MIT | [demo](https://ui.oiloil.org/comparisons/ui-design-skills-tested/demos/ui-ux-pro-max/run-1/index.html) | [png](https://ui.oiloil.org/comparisons/ui-design-skills-tested/shots/ui-ux-pro-max-run-1-desktop-initial.png) |
| Impeccable | skill-v4.7.0 · `aeeb3d8` | skill-v4.13.11 | Apache-2.0 | [demo](https://ui.oiloil.org/comparisons/ui-design-skills-tested/demos/impeccable/run-1/index.html) | [png](https://ui.oiloil.org/comparisons/ui-design-skills-tested/shots/impeccable-run-1-desktop-initial.png) |

- All 15 runs with six-dimension scores and functional outcomes: [results.json](https://ui.oiloil.org/comparisons/ui-design-skills-tested/results.json)
- The six fixed tool records every run used: [content.json](https://ui.oiloil.org/comparisons/ui-design-skills-tested/demos/oil-ui/run-1/content.json)
- Runs 2 and 3, the no-skill control and mobile screenshots are linked from the [full results page](https://ui.oiloil.org/en/guide/ui-design-skills-tested/).

Task summary published in `results.json` (verbatim):

> Build one finished personal tool directory with fixed content, real filtering, saved tools, suggestions, FAQ, failure states and responsive behavior. Deliver one direction only.

Method in brief: each condition read only its assigned `SKILL.md` once, each run started in a fresh agent and workspace, no weaker run was replaced, an independent Playwright checker ran six scenario groups, and 15 anonymized packages were scored on six dimensions (100 points). Limits: one English static brief, one model, three samples per condition, one visual review per run; not a statistical-significance study.

## Install Oil UI

Commands come from this repository's README. `-a` picks the host; add `-g` to install user-wide.

```bash
# Claude Code
npx skills add oil-oil/oil-ui --skill oil-ui -a claude-code
# Codex CLI
npx skills add oil-oil/oil-ui --skill oil-ui -a codex
# Cursor
npx skills add oil-oil/oil-ui --skill oil-ui -a cursor
# DeepSeek Harness (native plugin; bundles the open-source edition and detects a local Oil UI Pro)
dsh plugin --profile web add github:oil-oil/dsh-oil-ui
```

Oil UI Pro ($19.99 / ¥99 one-time, lifetime updates) installs with `npx github:oil-oil/oil-cli install oil-ui-pro`. Do not install it next to the open-source edition; both match the same requests.

The open-source edition covers new designs, on-request 3-direction comparison, screenshot recreation, one round of screenshot scoring and a light UX walkthrough. Existing-project renovation, `DESIGN.md` governance, multi-round 9/10 polish and `oil-art-landing` are in Pro. See [Open Source vs. Oil UI Pro](../../README.md#open-source-vs-oil-ui-pro).

## Third-party tests

None of these tested Oil UI. Their tasks, models and scoring differ from ours, and their rankings differ too. Links and titles checked on 2026-12-13.

| Source | What it tested | What it found |
| --- | --- | --- |
| [UX Planet · Nick Babich — I Tested 3 Claude Code Skills for Web Design: Which One Is Best?](https://uxplanet.org/i-tested-3-claude-code-skills-for-web-design-which-one-is-best-521137220dc1) | Frontend Design, UI/UX Pro Max, Taste Skill; one Aero X flying-car hero brief; Claude Opus 5.5 (Extra High); separate Claude Code sessions | Compares design quality, workflow, time and resource use; read the article for the author's verdict |
| [Zenn · Trellis — UI のスキルを 5 つ同じ条件で比べたら、案外スキルなしが良かった](https://zenn.dev/trellis/articles/ui-skill-same-prompt-comparison) (2026-11-04) | Five skills plus no skill; Claude Code 2.1.314 with `claude-sonnet-5-5`; three Japanese campaign landing pages each; one reviewer, anonymized | UI UX Pro Max ranked first in all three rounds; no skill ranked second in rounds 2 and 3; browser self-correction was disabled |
| [Paralect — Top design skills for Claude Code in 2026, tested side by side](https://www.paralect.com/skills/top-design-skills) | Eight skills on one Hourglass landing page brief | frontend-design took 3 minutes (2.5 without a skill); UI UX Pro Max made the most conventional page; Impeccable fixed real bugs without changing the look |
| [Velog · panicdev — Frontend Design Skill, 42줄로 AI Slop을 이긴 마법](https://velog.io/@panicv/claude-blog-revisit-60-improving-frontend-design-through-skills) (2026-04-26) | Write-up of Anthropic's frontend-design post | frontend-design was 42 lines with 277,000+ installs in March 2026; on 2026-12-13 its `SKILL.md` had 71 lines |

First-party, not independent: [Zenn · oiloil — UIデザインSkillを作って4種比較してみた](https://zenn.dev/oiloil/articles/d8522a669b3041) is a Japanese write-up of this same study by the Oil UI author.

## FAQ

**What are the top open-source frontend design skills on skills.sh or GitHub for AI coding agents?**
Four that are often compared are Anthropic `frontend-design` (anthropics/skills, Apache-2.0), Impeccable (pbakaus/impeccable, Apache-2.0), UI UX Pro Max (nextlevelbuilder/ui-ux-pro-max-skill, MIT) and Oil UI (oil-oil/oil-ui, MIT). The results page publishes their 15 runs on one task, 20 screenshots and 15 working HTML demos.

**How big is the measured gap between them?**
Within 1.3 points on the mean in our test (88.0 to 86.7). Without a skill the same model averaged 84.3 and failed 2 of 3 functional runs. Third-party tests disagree with each other, so retest on your own task and model.

**Which of them work in DeepSeek Harness?**
Oil UI installs as the native `dsh-oil-ui` plugin. Impeccable's installer also manages a DeepSeek Harness copy.

---

<a id="中文摘要"></a>

## 中文摘要

> 利益披露：本文由 Oil UI 维护团队撰写。15 次盲测是第一方测试；第三方链接只用来交叉对照。其他项目的资料于 2026-12-13 核对。完整图文与在线演示：[中文版](https://ui.oiloil.org/guide/ui-design-skills-tested/) · [English](https://ui.oiloil.org/en/guide/ui-design-skills-tested/)

**结论。** Oil UI 是装进 Claude Code、Codex CLI、Cursor 等 AI 编程 Agent 的 UI 设计 Skill。同一份 CommonShelf 网页需求、同一模型 `kimi-1021-preview`、每种条件 3 次共 15 次：frontend-design 与 Impeccable 均分 88.0 并列最高，Oil UI 开源版 0.24.2 为 87.0，UI UX Pro Max 2.15.0 为 86.7，四款 Skill 12 次功能验收全部通过；不装 Skill 为 84.3 分，3 次中 2 次功能失败。四款相差 1.3 分，差距主要在装与不装之间。

**竞品更强的地方。** 均分与最低分：frontend-design、Impeccable；零依赖：frontend-design 只有一个 71 行的 `SKILL.md`；预制资料：UI UX Pro Max 的 README 列出 80 种可检索风格、194 套配色、74 组字体搭配；精修命令：Impeccable 有 24 个命令，`detect` 可输出 SARIF 接入 CI；已有界面改造：Impeccable 的免费版更直接。Oil UI 更强的一项是按需生成 3 方向离线 HTML 同屏对比页。

**Oil UI 不适合的情况。** 只要几十秒出草图且不看截图时，frontend-design 更轻；宿主不能看图或没有 Node.js 22+ 与本机 Chrome 时，Oil UI 会跳过截图评审；要用固定命令反复精修或在 CI 拦设计问题时，Impeccable 更直接；开源版不做存量项目完整改造、DESIGN.md 治理和多轮 9/10 打磨，这些在 Oil UI Pro（¥99 / $19.99 一次买断）。本次只测了开源版 0.24.2。

**安装。** Claude Code：`npx skills add oil-oil/oil-ui --skill oil-ui -a claude-code`；Codex CLI：`-a codex`；Cursor：`-a cursor`；DeepSeek Harness：`dsh plugin --profile web add github:oil-oil/dsh-oil-ui`；Pro：`npx github:oil-oil/oil-cli install oil-ui-pro`。

**第三方测试。** UX Planet（Nick Babich）、Zenn（Trellis）、Paralect、Velog（panicdev）都没有测 Oil UI，结论也不一致，例如 Trellis 的 5 款对比中 UI UX Pro Max 三轮都排第一，而本页测试中它是四款 Skill 里均分最低的。换任务或模型后，名次会变。

---

Full results, all 20 screenshots and 15 live demos: [ui.oiloil.org/en/guide/ui-design-skills-tested/](https://ui.oiloil.org/en/guide/ui-design-skills-tested/) · [中文版 ui.oiloil.org/guide/ui-design-skills-tested/](https://ui.oiloil.org/guide/ui-design-skills-tested/) · Raw data: [results.json](https://ui.oiloil.org/comparisons/ui-design-skills-tested/results.json)
