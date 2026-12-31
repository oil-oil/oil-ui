English · [中文](README.zh-CN.md) · [日本語](README.ja.md) · [한국어](https://ui.oiloil.org/ko/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=lang-bar) · [Deutsch](https://ui.oiloil.org/de/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=lang-bar) · [Español](https://ui.oiloil.org/es/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=lang-bar)

# Oil UI

[![GitHub Stars](https://img.shields.io/github/stars/oil-oil/oil-ui?style=flat-square&color=292e2b)](https://github.com/oil-oil/oil-ui/stargazers) [![Latest Release](https://img.shields.io/github/v/release/oil-oil/oil-ui?style=flat-square&color=4a5d4e&label=version)](https://github.com/oil-oil/oil-ui/releases) [![License: MIT](https://img.shields.io/github/license/oil-oil/oil-ui?style=flat-square&color=60675f)](LICENSE) [![skills.sh](https://img.shields.io/badge/skills.sh-install-4a5d4e?style=flat-square)](https://www.skills.sh/oil-oil/oil-ui/oil-ui) [![Live Gallery](https://img.shields.io/badge/gallery-live_demos-3d5a45?style=flat-square)](https://ui.oiloil.org/en/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=badge-gallery) [![Skill Comparison](https://img.shields.io/badge/skill_comparison-4_skills-5b533b?style=flat-square)](https://ui.oiloil.org/en/guide/ui-design-skills-tested/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=badge-benchmark)

Oil UI is an open-source UI design skill for Claude Code, Codex and Cursor. It turns a brief into a working website, app screen, dashboard or component. Ask for three directions to compare them side by side in HTML, or start with one and review desktop and mobile screenshots.

To [fix UI slop](https://ui.oiloil.org/en/guide/fix-ai-ui-slop/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=hero-antislop), ask your agent to remove nested cards, make the primary action stand out and check the layout on a phone. Oil UI Pro adds workflows for renovating existing projects and maintaining `DESIGN.md`.

**[Browse UI Examples →](https://ui.oiloil.org/en/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=hero-cta-gallery)** · **[Core Workflows](#core-workflows)** · **[Quick Start (90s)](#quick-start)** · **[Walkthrough](https://ui.oiloil.org/en/intro/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=hero-cta-intro)** · **[Skill Comparison](https://ui.oiloil.org/en/guide/ui-design-skills-tested/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=hero-cta-benchmark)**

<p align="center">
  <a href="https://ui.oiloil.org/en/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=hero-banner"><img src="./assets/readme/hero.en.webp" width="100%" alt="Oil UI: one brief for Orvo (an AI website and app builder with human experts) turned into three genuinely distinct English landing pages — 01 Launch Garden, 02 Open Doorway, and 03 Side by Side"></a>
</p>

---

## Core Workflows

Oil UI is not just a comparison generator—by default it recommends one clear visual direction and builds cleanly, switching workflows to match whatever UI task you hand it:

| Workflow | What it does | Edition |
| --- | --- | --- |
| **0→1 interface design** | Recommends one clear visual direction by default and builds responsive websites, apps, dashboards, or components | **Open Source** *(multi-page rollout & workspace depth in Pro)* |
| **On-demand 3-direction comparison** | Generates an offline side-by-side HTML comparison page from one brief so you pick before full build | **Open Source** |
| **Screenshot & prototype recreation** | Rebuilds layouts faithfully from screenshots with mobile adaptation; supports interactive pacing & real-time 3D scenes | **Open Source** *(prototype-to-code mapping audit in Pro)* |
| **Isolated real-browser visual review** | Read-only visual scoring on desktop/mobile screenshots without touching files *(gracefully skips browser steps when unavailable)* | **Open Source** *(multi-round 9/10 visual polish in Pro)* |
| **Existing-project UI & flow makeover** | Diagnoses live screens and renovates UI, flows, or new features from shared tokens/components without breaking business logic | **Pro** *(open source triages intent)* |
| **`DESIGN.md` governance & deep polish** | Consolidates conflicting design docs into one `DESIGN.md`, runs structured revision rounds, and polishes single components | **Pro** *(open source flags conflicts)* |
| **Companion specialized skills** | Free motion craft & frame-by-frame checker (`oil-motion-effect`) and task-flow & UX walkthroughs (`oil-ux`); art-directed brand landing anchors (`oil-art-landing`) | **`oil-motion-effect` · `oil-ux`: Open Source** · **`oil-art-landing`: Pro** |

---

## Quick Start

**Explore online first (no install):** Open any of the [interactive examples](https://ui.oiloil.org/en/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=quickstart-gallery) (each includes the prompt and model used), or step through the [interactive walkthrough](https://ui.oiloil.org/en/intro/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=quickstart-intro).

**Run locally (~90 seconds):**

### 1. Install the skill

```bash
npx skills add oil-oil/oil-ui --skill oil-ui
```

Or paste this into an agent that installs skills:

```text
Install oil-ui for me by running: npx skills add oil-oil/oil-ui --skill oil-ui
```

<details>
<summary>Target specific hosts (Claude Code, Cursor, Codex, DeepSeek Harness) or install manually</summary>

- **Install to a specific host** (add `-g` for user-global instead of project-local):
  ```bash
  npx skills add oil-oil/oil-ui --skill oil-ui -a claude-code
  npx skills add oil-oil/oil-ui --skill oil-ui -a cursor
  npx skills add oil-oil/oil-ui --skill oil-ui -a codex
  ```
- **DeepSeek Harness**: Install the native plugin [dsh-oil-ui](https://github.com/oil-oil/dsh-oil-ui) (`dsh plugin --profile web add github:oil-oil/dsh-oil-ui`), which bundles the open-source edition and detects local Oil UI Pro installations automatically.
- **Manual install**: Clone `oil-oil/oil-ui` and copy `SKILL.md`, `references/`, `assets/`, and `scripts/` into your host's skill directory (for example `~/.claude/skills/oil-ui` or `.cursor/skills/oil-ui`).
- *Already have Oil UI Pro?* Do not install the open-source edition alongside it—both match the same requests.

</details>

### 2. Send a prompt for any UI workflow

- **0→1 single direction (default):**
  ```text
  Use oil-ui to design and build a responsive pricing page for our team collaboration tool. Recommend one clear direction first before coding.
  ```
- **3-direction comparison (reproduces the hero above):**
  ```text
  Use oil-ui to explore 3 distinct design directions for Orvo, an AI website & app builder with human experts on call. Put them on a side-by-side comparison page so I can pick one before building the full responsive page.
  ```
- **Read-only visual & UX review:** `"Use oil-ui to review this homepage on desktop and mobile screenshots and list what to fix and why. Leave files untouched."`
- **Screenshot recreation:** `"Use oil-ui to recreate this page faithfully from the screenshot and add a 390px mobile layout."`
- **Existing-project polish:** `"Use oil-ui to diagnose visual clutter on this existing page and propose improvements that follow our current design system without breaking logic."`

### Say the goal in one word

Not sure how to describe it? Add a goal word and the part you want changed after the Skill name, for example `/oil-ui simplify the settings page`:

| Goal | What it does |
| --- | --- |
| `improve` | Keeps the current style and fixes alignment, spacing, and hierarchy |
| `simplify` | Removes extra borders, decoration, and repeated information without dropping features |
| `craft` | Replaces the template look with stronger type, tighter color, and refined details |
| `explore` | Shows three different directions so you can pick one |
| `unify` | Finds where pages disagree on colors, corners, and components, and proposes one standard |
| `mobile` | Fixes the phone layout and leaves desktop alone |
| `review` | Lists problems without changing any code |

Send only the Skill name to see this menu.

Share any brand assets, screenshots, or existing files you have. Intermediate drafts and screenshots stay in `.oil-ui`; final code and production assets are written directly to your project.

---

## What the Open-Source Edition Does

### 1. Side-by-side 3-direction comparison

By default, Oil UI recommends one clear direction and confirms before building. When you ask to compare, it generates a portable offline HTML comparison page (`scripts/build_explorer.py`) where any two directions may share **at most one trait** across layout, typography, palette, and visual anchor—preventing color-swapped clones.

<p align="center">
  <img src="./assets/readme/proof-compare.en.webp" width="100%" alt="Built-in English style comparison page showing three genuinely distinct directions for Atelier Volders De Drievoet: 01 Grain and Tenon, 02 River Timber, and 03 The Wedged Oak, with Compare/Single and Desktop 1280/Mobile 390 controls">
</p>

Candidates can be HTML files, images, or running `localhost` dev servers (with the current version placed first as a baseline). Toggle `Desktop 1280` and `Mobile 390`, inspect any candidate at actual size, navigate with arrow keys, and click **Select** to copy a ready-to-paste choice back to your agent.

### 2. Real-browser visual inspection

1. **Name the product and pick a concrete north star.** Before writing CSS, Oil UI identifies the product category, studies real peers, and anchors the design in a concrete material, setting, or visual system instead of generic adjectives.
2. **Match screen one to the user's task.** Dashboards, tools, and catalogs open directly on real content and controls; only persuasion and brand pages get a choreographed opening layout.
3. **Inspect real desktop & mobile screens.** After building, it opens desktop and mobile viewports (`scripts/shoot.mjs`), dispatches an isolated reviewer without build-history bias to score hierarchy and readability.
4. **Finish with a subtraction pass.** Strips decorative filler while keeping one or two memorable moments sharp.

> **Host capability & fallback:** Visual screenshot scoring requires an agent with image viewing plus local Chrome/Chromium/Edge (Node.js 22+); interactive walkthroughs require a runnable preview. On hosts without vision or a local browser, Oil UI still delivers the direction, layout, and code cleanly and skips screenshot-dependent checks rather than fabricating results.

### 3. Real outputs across product forms

<p align="center">
  <a href="https://ui.oiloil.org/en/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=showcase-banner"><img src="./assets/readme/showcase.en.webp" width="100%" alt="Nine real English interfaces built with Oil UI: Tide surf app, Fieldwork Type foundry, Lumen Studio dashboard, Vesper API billing console, Luma sleep app, Still audio player widget, Off Hours tea store, Dispatch API docs, and Roam trip planner"></a>
</p>

### 4. Included open-source companion skills: `oil-motion-effect` & `oil-ux`

**`oil-motion-effect` (Motion & Feel)**: Give AI-built interfaces tactile motion instead of sluggish default fades: presses respond immediately, popovers originate from their trigger, exits settle cleanly, and spring presets stay crisp without bouncy overshoot. Includes `motion_check.mjs` to flag boilerplate CSS/JS transitions and capture frame-by-frame contact sheets.

```bash
npx skills add oil-oil/oil-ui --full-depth --skill oil-motion-effect
```

**[Explore interactive motion demos & guide →](https://ui.oiloil.org/en/motion-effect/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=motion-effect)**

**`oil-ux` (Task Flows & Interaction UX)**: Clarify flows before building screens—trim unnecessary decisions, place confirmations ahead of irreversible actions, keep sticky actions in long tables, cover interruption recovery, and walk through real paths to catch usability blockers.

```bash
npx skills add oil-oil/oil-ui --full-depth --skill oil-ux
```

**[Explore oil-ux before/after demos →](https://ui.oiloil.org/en/ux/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=oil-ux)**

*(`--full-depth` is required because `oil-motion-effect` and `oil-ux` live under `skills/` alongside the root `oil-ui` skill.)*

### 5. Comparisons & playbooks

- **[4 UI Design Skills Compared: How to Choose](https://ui.oiloil.org/en/guide/ui-design-skills-tested/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=guide-benchmark)**: Oil UI, `frontend-design`, `UI UX Pro Max` and `Impeccable` compared by capability, with the original pages and screenshots each one generated from the same brief.
- **[Objective comparison: Oil UI vs. frontend-design vs. Impeccable vs. UI UX Pro Max](docs/comparisons/oil-ui-vs-frontend-design-impeccable-ui-ux-pro-max.md)**: One capability table with versions, prices, dependencies and install commands. Competitors lead on zero dependencies, bundled style data and refinement commands, and the document lists where Oil UI is the wrong pick. Written by the Oil UI maintainers; facts checked 2026-12-13.
- **[Refreshing Existing Project UI Without Breaking Logic](https://ui.oiloil.org/en/guide/existing-project-ui-renovation/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=guide-renovation)**: Three-step brownfield workflow (clear noise, fix layout, trim clicks) plus extracting a repo-wide `DESIGN.md`.
- **[Fixing Generic "AI Slop" UI](https://ui.oiloil.org/en/guide/fix-ai-ui-slop/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=guide-antislop)**: Concrete subtraction checklist for removing eyebrow pills, 4px accent bars, nested card wrappers, and invented metrics.
- **Agent & scenario guides**: [Claude Code](https://ui.oiloil.org/en/guide/claude-code-ui-design/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=guide-claude) · [OpenAI Codex](https://ui.oiloil.org/en/guide/codex-ui-design/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=guide-codex) · [SaaS Landing Pages](https://ui.oiloil.org/en/guide/landing-page-design/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=guide-landing) · [Dashboards & Workspaces](https://ui.oiloil.org/en/guide/dashboard-workspace-design/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=guide-dashboard) · [Interactive Walkthrough](https://ui.oiloil.org/en/intro/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=guide-intro)

---

<a id="oil-ui-vs-oil-ui-pro"></a>
<a id="open-source-and-pro"></a>

## Open Source vs. Oil UI Pro

The open-source edition covers designing a new page from a blank start through visual review. Upgrade to **Oil UI Pro** when you are renovating an existing codebase without breaking logic, governing a shared `DESIGN.md` across multi-page products, running optional multi-round polish loops, or building art-directed brand landing pages.

| Capability | Oil UI (Open Source) | Oil UI Pro |
| --- | :---: | :---: |
| Design direction: category framing, tone, distinct directions, offline direction & before/after comparison pages | ✓ | ✓ |
| Multi-step interaction flow comparison page (storyboard overview & per-step review) | | ✓ |
| Visual craft: hierarchy, typography, color, spacing, imagery, scroll storytelling | ✓ | ✓ |
| Screenshot recreation & real-time 3D / pacing for interactive mini-games | ✓ | ✓ |
| Companion open-source motion skill (`oil-motion-effect`) | ✓ (manual install) | ✓ (auto-installed) |
| Companion open-source UX skill (`oil-ux`): task flows, walkthroughs, recovery & outcome checks | ✓ (manual install) | ✓ (auto-installed) |
| Independent visual review | One visual review | Blind review, optional polish up to three rounds and direction comparisons |
| Dialogs, popovers and desktop and mobile layouts | | ✓ |
| Dashboards & workspaces: object-led layouts held consistent across the app | | ✓ |
| Existing projects and new feature integration | Identifies the type of change | ✓ |
| Prototype to production code: component mapping table & side-by-side audit | Avoids raw copy-paste | ✓ |
| Design system governance: write `DESIGN.md` & consolidate conflicting rules | Flags conflicts | ✓ |
| Multi-page sets, structured revision rounds & single-component deep polish | | ✓ |
| 19 coded card prototypes, spatial expansion containers & SVG/shader effects | | ✓ |
| Included free companion `oil-art-landing` (desktop & mobile visual anchors) | | ✓ |

### Included Free with Pro: `oil-art-landing`

Beyond product UI and workspaces, **Oil UI Pro** includes the standalone companion skill **`oil-art-landing`** at no extra cost: a library of desktop and mobile visual anchors (infrared film, polar glacier, X-ray darkroom, sunlit conservatory, fluted glass, cotton letterpress, terracotta dunes, optical ice, indigo shibori, and more) with a derivation grammar to compare 3 directions and hand off clean foreground-occlusion layers into live code. **[Explore 20 interactive live examples →](https://ui.oiloil.org/en/art-landing/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=pro-art-landing)**

<p align="center">
  <a href="https://ui.oiloil.org/en/art-landing/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=pro-art-landing"><img src="./assets/readme/art-landing.webp" width="100%" alt="Oil Art Landing examples included with Oil UI Pro: Kova, Aperture, Helixa, Serre, Bryo, Quicksilver, Succin, and Duna desktop and mobile landing pages"></a>
</p>

**Pricing & install:** Oil UI Pro is a one-time purchase (**$19.99** with lifetime updates, 100 image-generation credits, `oil-art-landing` included free, and `oil-motion-effect` and `oil-ux` auto-installed). See **[current details & checkout at ui.oiloil.org/en/pro](https://ui.oiloil.org/en/pro/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=comparison-table-pro)**, or let your agent guide sign-in, payment, and setup:

```bash
npx github:oil-oil/oil-cli install oil-ui-pro
```

---

## Compatibility, Boundaries & Notes

- **Compatible agents**: Claude Code, Cursor, Codex, Windsurf, Cline, Antigravity, OpenCode, GitHub Copilot, Roo Code, DeepSeek Harness ([dsh-oil-ui](https://github.com/oil-oil/dsh-oil-ui)), Kimi Code, Trae, and any `SKILL.md`-compatible agent.
- **Runtime requirements**: Core workflow is host-neutral Markdown. Optional comparison generator (`scripts/build_explorer.py`) requires Python 3.10+; optional screenshot/media helpers require Node.js 22+ and local Chrome/Chromium/Edge.
- **Scope**: Focused on UI/UX design, layout, and frontend polish. It does not rewrite backend APIs or unrelated business logic, and it leaves files untouched on read-only reviews.
- **Version checks**: Checks `ui.oiloil.org`'s public version list at most once every 10 minutes and uploads nothing from your project. Notifies only—nothing is downloaded or replaced unless you explicitly ask to update. Cached in `~/.local/state/oil/` (`XDG_STATE_HOME` if set; `%LOCALAPPDATA%\oil\` on Windows); set `OIL_NO_UPDATE_CHECK=1` to disable.

### Works well with

- **[oil-tone](https://github.com/oil-oil/oil-tone)**: Rewrites headings, descriptions, and intro copy so they read naturally and clearly in English or Chinese.
- **[Oil Studio](https://studio.oiloil.org/en/?utm_source=github&utm_medium=referral&utm_campaign=readme-en&utm_content=use-with-studio)**: Native Apple Silicon Mac screen recorder for auto-zoom UI product demo videos and transcript-based voice-over editing.

## License

[MIT](LICENSE)
