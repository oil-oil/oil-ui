# Oil UI vs. frontend-design vs. Impeccable vs. UI UX Pro Max

English · [中文摘要](#中文摘要) · Guide with the original pages and screenshots: [ui.oiloil.org/en/guide/ui-design-skills-tested/](https://ui.oiloil.org/en/guide/ui-design-skills-tested/) · [中文版](https://ui.oiloil.org/guide/ui-design-skills-tested/)

> **Disclosure.** The Oil UI maintainers wrote this document. Facts about other projects come from their own READMEs and source and were checked on **2026-12-13**. Third-party links are cross-checks only; they do not mean those authors endorse Oil UI.

## Short answer

Oil UI is a UI design skill for coding agents such as Claude Code, Codex CLI, Cursor and DeepSeek Harness. The four skills do different jobs:

- **frontend-design** sets a visual direction from one dependency-free `SKILL.md`.
- **Impeccable** refines existing interfaces with 24 commands and has a `detect` CLI for CI.
- **UI UX Pro Max** searches built-in style data: 80 UI styles, 194 palettes and 74 font pairings.
- **Oil UI** puts 3 directions side by side on one offline HTML page when you ask, and reviews real desktop and phone screenshots.

## Capability table

Oil UI is split into the open-source edition and Oil UI Pro. **Stronger here** names the side that leads in that row.

| Item | Oil UI open source | Oil UI Pro | frontend-design | UI UX Pro Max | Impeccable | Stronger here |
| --- | --- | --- | --- | --- | --- | --- |
| Price and license | Free, MIT | $19.99 / ¥99 one-time, lifetime updates | Free, Apache-2.0 | Free, MIT | Free, Apache-2.0 | — |
| Dependencies | Node.js 22+ and local Chrome/Chromium/Edge for screenshot review; Python 3.10+ for the comparison page | Same as open source | Only `SKILL.md` (71 lines) and `LICENSE.txt` | Python 3.x for its search script | Installed with `npx`; ships an engine binary and an optional design hook | frontend-design |
| Bundled styles and palettes | None; derives a direction from the product | Includes `oil-art-landing` with desktop and mobile visual anchors | None | 80 searchable UI styles, 194 palettes, 74 font pairings | Design vocabulary and anti-pattern rules | UI UX Pro Max |
| Refinement commands | None; plain-language requests | None; plain-language requests | None | None | 24 commands (`critique`, `audit`, `polish` and more); `detect` emits SARIF | Impeccable |
| Directions side by side | 3 directions on one offline HTML page, on request | Same | None | None | Live mode swaps element variants on a running page | Oil UI |
| Screenshot review | One round of desktop and phone screenshot scoring plus a light UX walkthrough | Blind review plus optional multi-round 9/10 polish | No bundled script | No bundled script | `detect` scans a rendered page (needs Chrome or Edge) | Different focus |
| Existing-project work | Identifies which path fits | Separate paths for UI refresh, flow fix and new features | No dedicated flow | No dedicated flow | README says it is strongest on existing interfaces | Impeccable (free), Oil UI Pro |
| Install command | `npx skills add oil-oil/oil-ui --skill oil-ui -a claude-code` | `npx github:oil-oil/oil-cli install oil-ui-pro` | `npx skills add https://github.com/anthropics/claude-plugins-official --skill frontend-design` | `/plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill` | `npx impeccable install` | — |

Competitors lead in three rows: dependencies, bundled style data and refinement commands. For existing projects, both Impeccable's free edition and Oil UI Pro do the job.

## Where Oil UI is the wrong pick

- **Sub-minute sketches.** If you want a rough sketch in under a minute and will not look at screenshots, Oil UI's direction step and screenshot review add work. `frontend-design`, a single `SKILL.md`, is lighter.
- **No image viewing, no browser.** If the host cannot view images, or Node.js 22+ and a local Chrome/Chromium/Edge are missing, Oil UI skips screenshot review and delivers only the direction and code.
- **Command-driven polish and CI gates.** To refine one component again and again with fixed commands, or to block design issues in CI, Impeccable's 24 commands and `detect --sarif` are more direct.
- **Single new pages.** The open-source edition is enough; you do not need Pro.

## What Oil UI Pro adds

From the [Open Source vs. Oil UI Pro](../../README.md#open-source-vs-oil-ui-pro) table in this repository's README:

- **Existing codebases**: separate paths for a UI refresh, a flow fix and new features, without breaking business logic.
- **Design system governance**: writes `DESIGN.md` and consolidates conflicting design rules.
- **Independent review**: blind review plus optional multi-round 9/10 polish, overlap checks and UX risk probes.
- **Usability depth**: forms, states, dialogs and popovers, with full desktop and mobile rules.
- **Dashboards and workspaces**: object-led layouts kept consistent across the app.
- **Prototype to production code**: a component mapping table and a side-by-side audit.
- **Multi-page sets**: structured revision rounds and single-component deep polish.
- **Included skills**: `oil-art-landing` for art-directed brand landing pages; `oil-motion-effect` is installed automatically.

Price: $19.99 / ¥99 one-time with lifetime updates. Details: [ui.oiloil.org/en/pro](https://ui.oiloil.org/en/pro/). Do not install Pro next to the open-source edition; both answer the same requests.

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
# Oil UI Pro
npx github:oil-oil/oil-cli install oil-ui-pro
```

## Versions and original pages

The guide shows pages that each skill generated from the same CommonShelf brief, a personal tool directory in plain HTML, CSS and JavaScript. Screenshots were taken in Chromium at 1440×900 and 390×844 on 2026-10-25. "Latest" is the upstream version on 2026-12-13; it was not regenerated.

| Skill | Tested version | Latest on 2026-12-13 | License | Run-1 page | Run-1 screenshot |
| --- | --- | --- | --- | --- | --- |
| Oil UI | v0.24.2 · `a66a177` | v0.35.4 | MIT | [HTML](https://ui.oiloil.org/comparisons/ui-design-skills-tested/demos/oil-ui/run-1/index.html) | [png](https://ui.oiloil.org/comparisons/ui-design-skills-tested/shots/oil-ui-run-1-desktop-initial.png) |
| frontend-design | commit `dbd4588` | commit `41bbe19` (2026-09-03) | Apache-2.0 | [HTML](https://ui.oiloil.org/comparisons/ui-design-skills-tested/demos/frontend-design/run-1/index.html) | [png](https://ui.oiloil.org/comparisons/ui-design-skills-tested/shots/frontend-design-run-1-desktop-initial.png) |
| UI UX Pro Max | v2.15.0 · `a38d04c` | v2.15.0 | MIT | [HTML](https://ui.oiloil.org/comparisons/ui-design-skills-tested/demos/ui-ux-pro-max/run-1/index.html) | [png](https://ui.oiloil.org/comparisons/ui-design-skills-tested/shots/ui-ux-pro-max-run-1-desktop-initial.png) |
| Impeccable | skill-v4.7.0 · `aeeb3d8` | skill-v4.13.11 | Apache-2.0 | [HTML](https://ui.oiloil.org/comparisons/ui-design-skills-tested/demos/impeccable/run-1/index.html) | [png](https://ui.oiloil.org/comparisons/ui-design-skills-tested/shots/impeccable-run-1-desktop-initial.png) |

Runs 2 and 3, the no-skill page and the phone screenshots are linked from the [guide](https://ui.oiloil.org/en/guide/ui-design-skills-tested/).

## Third-party tests

None of these authors tested Oil UI. Their tasks and priorities differ, and so do their conclusions.

| Source | What it looked at | One-line finding |
| --- | --- | --- |
| [UX Planet · Nick Babich — I Tested 3 Claude Code Skills for Web Design](https://uxplanet.org/i-tested-3-claude-code-skills-for-web-design-which-one-is-best-521137220dc1) | Frontend Design, UI/UX Pro Max and Taste Skill on one prompt | Compares design quality, workflow and resource use |
| [Zenn · Trellis — UI のスキルを 5 つ同じ条件で比べたら](https://zenn.dev/trellis/articles/ui-skill-same-prompt-comparison) (2026-11-04) | Five skills, three Japanese campaign pages each | The author preferred UI UX Pro Max |
| [Paralect — Top design skills for Claude Code in 2026](https://www.paralect.com/skills/top-design-skills) | Eight skills on one landing page brief | Impeccable fixed real bugs; UI UX Pro Max made the most conventional page |
| [Velog · panicdev — Frontend Design Skill, 42줄로 AI Slop을 이긴 마법](https://velog.io/@panicv/claude-blog-revisit-60-improving-frontend-design-through-skills) (2026-04-26) | A write-up of frontend-design | It was 42 lines then; it is 71 lines now |

First party, not independent: [Zenn · oiloil — UIデザインSkillを作って4種比較してみた](https://zenn.dev/oiloil/articles/d8522a669b3041) was written by the Oil UI author.

---

<a id="中文摘要"></a>

## 中文摘要

> 利益披露：本文由 Oil UI 维护团队撰写，其他项目的资料来自各自的 README 和源码，于 2026-12-13 核对。完整页面与截图：[中文版](https://ui.oiloil.org/guide/ui-design-skills-tested/) · [English](https://ui.oiloil.org/en/guide/ui-design-skills-tested/)

**怎么选。** Oil UI 是给 Claude Code、Codex CLI、Cursor 和 DeepSeek Harness 用的 UI 设计 Skill。想把 3 个方向放在一页对比、再看真实截图评审，选 Oil UI；要零依赖的单文件，选 frontend-design；要 24 个精修命令，选 Impeccable；要内置风格和配色资料（80 种风格、194 套配色），选 UI UX Pro Max。

**竞品更强的地方。** 依赖：frontend-design 只有一个 71 行的 `SKILL.md`。内置资料：UI UX Pro Max。精修命令：Impeccable 有 24 个命令，`detect` 可输出 SARIF 接入 CI。改造已有项目：Impeccable 的免费版和 Oil UI Pro 都能做。

**Oil UI 不适合的情况。** 只想几十秒出草图且不看截图时，frontend-design 更轻；宿主看不了图或没有 Node.js 22+ 和本机 Chrome 时，Oil UI 会跳过截图评审；要用固定命令反复精修或在 CI 里拦设计问题时，Impeccable 更直接；只做单页新设计时，开源版就够。

**Oil UI Pro 多做什么。** 按本仓库 README 的对照表：已有项目分 UI 翻新、流程修复和新功能三条路径；写 `DESIGN.md` 并收拢冲突规范；盲审加可选的多轮 9/10 打磨；表单、状态、弹窗和电脑与手机布局的完整规则；后台与工作区布局；原型到生产代码的组件映射；多页成套与单组件深度打磨；附赠 `oil-art-landing`，并自动安装 `oil-motion-effect`。¥99 / $19.99 一次买断，永久更新，详见 [ui.oiloil.org/pro](https://ui.oiloil.org/pro/)。

**安装。** Claude Code：`npx skills add oil-oil/oil-ui --skill oil-ui -a claude-code`；Codex CLI：`-a codex`；Cursor：`-a cursor`；DeepSeek Harness：`dsh plugin --profile web add github:oil-oil/dsh-oil-ui`；Pro：`npx github:oil-oil/oil-cli install oil-ui-pro`。

**第三方测试。** UX Planet（Nick Babich）、Zenn（Trellis）、Paralect、Velog（panicdev）都没有测 Oil UI，测的任务和看重的地方各不相同，结论也不一样。

---

Guide with the original pages and screenshots: [ui.oiloil.org/en/guide/ui-design-skills-tested/](https://ui.oiloil.org/en/guide/ui-design-skills-tested/) · [中文版 ui.oiloil.org/guide/ui-design-skills-tested/](https://ui.oiloil.org/guide/ui-design-skills-tested/)
