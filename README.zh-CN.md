[English](README.md) · 中文 · [日本語](README.ja.md) · [한국어](https://ui.oiloil.org/ko/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=lang-bar) · [Deutsch](https://ui.oiloil.org/de/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=lang-bar) · [Español](https://ui.oiloil.org/es/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=lang-bar)

# Oil UI

[![GitHub Stars](https://img.shields.io/github/stars/oil-oil/oil-ui?style=flat-square&color=292e2b)](https://github.com/oil-oil/oil-ui/stargazers) [![Latest Release](https://img.shields.io/github/v/release/oil-oil/oil-ui?style=flat-square&color=4a5d4e&label=version)](https://github.com/oil-oil/oil-ui/releases) [![License: MIT](https://img.shields.io/github/license/oil-oil/oil-ui?style=flat-square&color=60675f)](LICENSE) [![skills.sh](https://img.shields.io/badge/skills.sh-install-4a5d4e?style=flat-square)](https://www.skills.sh/oil-oil/oil-ui/oil-ui) [![在线画廊](https://img.shields.io/badge/在线画廊-交互案例-3d5a45?style=flat-square)](https://ui.oiloil.org/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=badge-gallery) [![Skill Comparison](https://img.shields.io/badge/skill_comparison-4_skills-5b533b?style=flat-square)](https://ui.oiloil.org/guide/ui-design-skills-tested/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=badge-benchmark)

Oil UI 是给 Claude Code、Codex 和 Cursor 用的开源 UI 设计 Skill。写下需求，就能做出可运行的网页、App 界面、后台或组件。默认先定一个方向，也可以要求把三套方案放在同一个 HTML 页面里对比。

想[去掉界面的 AI 味](https://ui.oiloil.org/guide/fix-ai-ui-slop/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=hero-antislop)，可以直接说「去掉嵌套卡片，突出主操作，再用桌面和手机截图检查布局」。改造已有项目或维护 `DESIGN.md` 设计规范时，可以用 Oil UI Pro。

**[浏览交互案例 →](https://ui.oiloil.org/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=hero-cta-gallery)** · **[核心工作流](#核心工作流全景)** · **[90 秒快速上手](#快速上手)** · **[交互式原理展厅](https://ui.oiloil.org/intro/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=hero-cta-intro)** · **[4 款 Skill 怎么选](https://ui.oiloil.org/guide/ui-design-skills-tested/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=hero-cta-benchmark)**

<p align="center">
  <a href="https://ui.oiloil.org/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=hero-banner"><img src="./assets/readme/hero.webp" width="100%" alt="Oil UI 实机效果：同一句 AI 建站与开发平台 Orvo 需求，生成 3 套构图、配色与视觉主角完全不同的官网首页：01 Launch Garden、02 Open Doorway、03 Side by Side"></a>
</p>

---

## 核心工作流全景

Oil UI 不只用于多方向对比——默认先推荐一个明确方向直接推进，并按实际 UI 任务自动切换对应工作流：

| 核心工作流 | 做什么 | 版本归属 |
| --- | --- | --- |
| **从 0 到 1 界面设计** | 默认先推荐 1 个清晰视觉方向再编码落地，覆盖官网、移动 App、桌面工作台与独立组件 | **开源版** *（多页铺开与工作台深度规则在 Pro）* |
| **按需 3 方向同屏对比** | 同一 brief 生成离线 HTML 对比页，选定方向后再做完整页面 | **开源版** |
| **截图 / 原型还原与互动表现** | 按截图精准还原并补齐手机端布局；支持强手感交互节奏与实时 3D 小游戏场景 | **开源版** *（原型到工程代码映射核对在 Pro）* |
| **独立真实浏览器视觉盲审** | 桌面 + 手机真实截图独立打分，只读评审不改代码 *（无看图或浏览器环境自动降级跳过）* | **开源版** *（多轮视觉精修在 Pro）* |
| **存量老项目 UI 与流程翻新** | 盘点现状、先诊断后从共享样式与组件源头改造，区分优化 UI / 改流程 / 加新功能，不破坏业务逻辑 | **Pro** *（开源版负责意图分流）* |
| **`DESIGN.md` 规范治理与深度打磨** | 提炼或合并冲突规范为单一 `DESIGN.md`、结构化多轮回改、单组件极致打磨 | **Pro** *（开源版负责排查规范冲突）* |
| **配套专项 Skill** | 开源动效与逐帧手感检查（`oil-motion-effect`）、开源业务流程与任务走查（`oil-ux`）；随 Pro 免费附赠的艺术感品牌官网（`oil-art-landing`） | **`oil-motion-effect` · `oil-ux`：开源版** · **`oil-art-landing`：Pro** |

---

## 快速上手

**先在线看效果（免安装）：** 直接打开 [可交互的在线作品](https://ui.oiloil.org/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=quickstart-gallery)（每件附原始提示词与制作模型），或先逛一遍 [交互式原理与方法展厅](https://ui.oiloil.org/intro/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=quickstart-intro)。

**本地跑起来（约 90 秒）：**

### 1. 安装主 Skill

```bash
npx skills add oil-oil/oil-ui --skill oil-ui
```

或者把这句话直接发给支持安装 Skill 的 Agent：

```text
请帮我安装 oil-ui：运行 npx skills add oil-oil/oil-ui --skill oil-ui
```

<details>
<summary>指定宿主安装（Claude Code / Cursor / Codex / DeepSeek Harness）或手动安装</summary>

- **安装到指定宿主**（加 `-g` 为用户全局安装，默认项目级）：
  ```bash
  npx skills add oil-oil/oil-ui --skill oil-ui -a claude-code
  npx skills add oil-oil/oil-ui --skill oil-ui -a cursor
  npx skills add oil-oil/oil-ui --skill oil-ui -a codex
  ```
- **DeepSeek Harness**：安装原生插件 [dsh-oil-ui](https://github.com/oil-oil/dsh-oil-ui)（`dsh plugin --profile web add github:oil-oil/dsh-oil-ui`，内置开源版，并自动检测本机已装的 Oil UI Pro）。
- **手动安装**：克隆 `oil-oil/oil-ui`，将 `SKILL.md` 连同 `references/`、`assets/`、`scripts/` 放进对应宿主的 Skill 目录（例如 `~/.claude/skills/oil-ui` 或 `.cursor/skills/oil-ui`）。
- *已经装了 Oil UI Pro？* 不必再装开源版，两个同时装会抢着接同一类请求。

</details>

### 2. 按手头任务发一条提示词

- **从 0 到 1 单方向直出（默认）：**
  ```text
  用 oil-ui 给这个团队协作产品设计并实现一个响应式定价页，先推荐一个明确的设计方向确认后再写代码。
  ```
- **按需 3 方向同屏对比（复现首屏效果）：**
  ```text
  用 oil-ui 为 AI 建站与开发平台 Orvo（突出“AI 生成 + 专家协同”）探索 3 套构图、字体和配色都不同的官网首页方向，放进同屏对比页让我选完再做完整响应式页面。
  ```
- **只读视觉与 UX 评审：** `“用 oil-ui 对这个首页做桌面与手机截图评审，列出要改的地方和原因，不要改动代码文件。”`
- **截图精准还原：** `“用 oil-ui 按这张截图精准还原页面，并补齐 390px 手机端布局。”`
- **已有项目润色改造：** `“用 oil-ui 诊断这个老页面的视觉噪音和布局问题，按项目现有设计规范给出不破坏业务逻辑的改动方案。”`

### 一个词说清目标

不知道怎么描述时，在 Skill 名后面加一个目标词和要改的地方，例如 `/oil-ui 简化 设置页`：

| 目标词 | 它会做什么 |
| --- | --- |
| `优化` | 保留现有风格，修对齐、间距、层级这些毛病 |
| `简化` | 去掉多余的框线、装饰和重复信息，功能一个不少 |
| `设计感` | 去掉模板味，把标题、配色和细节做精致 |
| `换风格` | 一次看三个不同方向，挑一个继续 |
| `统一` | 找出各页面颜色、圆角和组件不一致的地方，给出一套建议标准 |
| `手机端` | 只修手机上的排版，电脑端不动 |
| `评审` | 只挑问题，不改代码 |

英文 `improve`、`simplify`、`craft`、`explore`、`unify`、`mobile`、`review` 效果相同。只发 Skill 名会列出这份菜单。

有品牌资料、截图或现成项目可以一并交给 Agent。候选稿、截图与缓存默认留在 `.oil-ui`，正式代码和生产素材直接写回项目。

---

## 开源版能做什么

### 1. 自带离线 3 方向风格对比页

默认推荐一个明确方向确认后推进；当你要求比较时，它会通过 `scripts/build_explorer.py` 生成可离线打开的对比页，并强制约束任意两个方向在**版式、字体、配色与主视觉**四项里最多只允许一项相同，避免换皮凑数。

<p align="center">
  <img src="./assets/readme/proof-mona-lisa.webp" width="100%" alt="风格对比页：同一个《蒙娜丽莎》特展页面的三种设计方向，分别是三十厘米、号外 1911 和晕涂">
</p>

候选支持 HTML 文件、图片或本地运行中的开发服务器（当前版本可排第一位作对照）。支持切换 `桌面 1280` / `手机 390`、单张实际尺寸查看、方向键翻看，选中后点**选择**即可复制一句话粘贴回 Agent 继续推进。

### 2. 真实浏览器截图盲审

1. **先认清产品，定下具体北极星。** 动手写样式前先定品类、看标杆，从具体材质、场景或视觉语言出发，不靠“高级”“简约”这类空泛形容词。
2. **首屏服从用户真实任务。** 后台、工具和浏览页首屏直接给内容与核心操作；只有品牌发布与说服型页面才安排叙事开场。
3. **以桌面和手机真实截图为准。** 页面完成后在真实浏览器打开双端视口（`scripts/shoot.mjs`），派没有制作上下文的独立评审打分。
4. **交付前做一轮减法。** 清掉冗余装饰，把注意力留给一两处让人记住的关键交互。

> **宿主能力与降级说明：** 真实截图视觉验收需要宿主具备看图能力且本机装有 Chrome/Chromium/Edge（Node.js 22+）；交互走查需要可运行预览。若当前宿主无看图能力或无本地浏览器，Oil UI 仍会完整交付方向、版式与代码，并诚实跳过依赖浏览器的截图检查，不会伪造验收结果。

### 3. 覆盖多形态的真实作品

<p align="center">
  <a href="https://ui.oiloil.org/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=showcase-banner"><img src="./assets/readme/showcase.webp" width="100%" alt="画廊真实作品精选：学英语 App、音乐年度报告、硬件官网、组件库官网、项目管理工具、打车 App、语音助手、结账流程和胶片相机"></a>
</p>

### 4. 同仓开源配套 Skill：`oil-motion-effect` 与 `oil-ux`

**`oil-motion-effect`（界面动效）**：告别生硬的默认淡入淡出：点击即时反馈、弹层从触发点展开、收起干脆利落，并内置无过冲弹簧预设与体检脚本（`motion_check.mjs`），自动排查模板化 CSS/JS 动效并输出逐帧接触表检查手感。

```bash
npx skills add oil-oil/oil-ui --full-depth --skill oil-motion-effect
```

**[查看动效交互演示与说明 →](https://ui.oiloil.org/motion-effect/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=motion-effect)**

**`oil-ux`（业务流程与交互体验）**：做界面之前先定清流程——减少不必要的选择、把确认放在不可逆后果之前、长列表操作栏吸顶、补齐中断恢复，并支持按真实路径走查交互问题。

```bash
npx skills add oil-oil/oil-ui --full-depth --skill oil-ux
```

**[查看 oil-ux 交互对照演示 →](https://ui.oiloil.org/ux/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=oil-ux)**

*（`oil-motion-effect` 与 `oil-ux` 位于仓库 `skills/` 子目录下，因此需带 `--full-depth` 参数。）*

### 5. 对比与实战指南

- **[4 款 UI 设计 Skill 怎么选](https://ui.oiloil.org/guide/ui-design-skills-tested/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=guide-benchmark)**：按能力对比 Oil UI、`frontend-design`、`UI UX Pro Max` 与 `Impeccable`，附四款按同一份需求生成的原始页面和截图。
- **[客观对比文档：Oil UI vs. frontend-design vs. Impeccable vs. UI UX Pro Max](docs/comparisons/oil-ui-vs-frontend-design-impeccable-ui-ux-pro-max.md)**：一张能力表列出版本、价格、依赖与安装命令。竞品在零依赖、内置风格资料和精修命令上更强，文档也写明了 Oil UI 不适合的情况。由 Oil UI 维护团队撰写，资料于 2026-12-13 核对。
- **[已有项目 UI 改造与体验翻新指南](https://ui.oiloil.org/guide/existing-project-ui-renovation/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=guide-renovation)**：在不改坏原有接口和校验逻辑的前提下，按「清噪音、调布局、省步骤」分三步翻新老项目，并提炼全站共用的 `DESIGN.md`。
- **[如何去掉 AI 界面的“塑料感”](https://ui.oiloil.org/guide/fix-ai-ui-slop/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=guide-antislop)**：逐项拆解胶囊眉标、左侧粗彩条、三层套娃卡片与生造假指标，附可直接放进提示词的减法清单。
- **Agent 与场景实战**：[Claude Code 指南](https://ui.oiloil.org/guide/claude-code-ui-design/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=guide-claude) · [OpenAI Codex 指南](https://ui.oiloil.org/guide/codex-ui-design/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=guide-codex) · [官网与落地页实战](https://ui.oiloil.org/guide/landing-page-design/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=guide-landing) · [后台与桌面工作台实战](https://ui.oiloil.org/guide/dashboard-workspace-design/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=guide-dashboard) · [交互式方法展厅](https://ui.oiloil.org/intro/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=guide-intro)

---

<a id="开源版和-pro"></a>
<a id="oil-ui-vs-oil-ui-pro"></a>

## 开源版和 Oil UI Pro

开源版已完整覆盖把一个新页面从头做到好看，并完成一轮视觉评审。当你需要稳妥翻新存量老项目、在多页产品里沉淀并治理统一 `DESIGN.md`、按需开启冲 9 分多轮深度打磨，或制作艺术感品牌官网时，可以升级 **Oil UI Pro**。

| 能力 | Oil UI（开源版） | Oil UI Pro |
| --- | :---: | :---: |
| 设计方向与对照：认品类、定调性、离线多方向对比页与改前/改后对照页（含定位标点） | ✓ | ✓ |
| 交互流程逐屏对比页（整条流程分镜总览与逐屏审阅） | | ✓ |
| 视觉表现：层级、字体、配色、留白、配图与滚动叙事 | ✓ | ✓ |
| 截图精准还原与小游戏交互节奏 / 实时 3D 场景 | ✓ | ✓ |
| 开源动效配套 Skill（`oil-motion-effect`） | ✓（手动安装） | ✓（自动安装） |
| 开源 UX 配套 Skill（`oil-ux`）：业务流程设计、任务走查、中断恢复与结果核对 | ✓（手动安装） | ✓（自动安装） |
| 独立视觉评审 | 1 轮视觉打分 | 默认盲审 + 可选最多 3 轮冲 9 分深度打磨和方向查重 |
| 弹窗与浮层、桌面与手机布局专项 | | ✓ |
| 后台与工作台：按产品对象定工作区骨架，风格贯穿整页 | | ✓ |
| 存量项目的视觉改造与新功能落地 | 分清任务类型 | ✓ |
| 原型落地工程代码：组件映射表、复用现有库、并排核对 | 不整段搬运原型代码 | ✓ |
| 设计规范治理：新项目沉淀 `DESIGN.md`，合并冲突规范 | 指出冲突位置 | ✓ |
| 多页铺开、结构化多轮回改与单组件极致打磨 | | ✓ |
| 19 套带源码卡片原型、空间折展容器与流光 / 点阵特效 | | ✓ |
| 免费附赠 `oil-art-landing`：桌面与移动 App 艺术官网锚点与派生 | | ✓ |

### Oil UI Pro 免费附赠：`oil-art-landing`

除了日常产品界面与后台工作台，**Oil UI Pro** 还免费附赠独立配套 Skill **`oil-art-landing`**：内置涵盖桌面与移动 App 的丰富视觉锚点（红外胶片、极地冰川、X 光暗房、温室龟背竹、长虹玻璃、棉纸压凹、陶土沙丘、光学冰块、靛蓝扎染等）与按业务派生语法，先并排挑方向再适配出图，并还原成带前景遮挡层次与滚动动效的真实网页。**[查看 20 套可交互实测案例 →](https://ui.oiloil.org/art-landing/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=pro-art-landing)**

<p align="center">
  <a href="https://ui.oiloil.org/art-landing/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=pro-art-landing"><img src="./assets/readme/art-landing.webp" width="100%" alt="Oil Art Landing 实测作品精选：Kova、Aperture、Helixa、Serre、Bryo、Quicksilver、Succin 与 Duna 等桌面官网与移动 App 视觉世界"></a>
</p>

**价格与安装：** Oil UI Pro 为一次买断（**99 元**，永久更新，送 100 生图积分并免费附赠 `oil-art-landing`，同时自动安装 `oil-motion-effect` 与 `oil-ux`）。前往 **[ui.oiloil.org/pro 查看最新详情与购买](https://ui.oiloil.org/pro/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=comparison-table-pro)**，或运行以下命令由 Agent 引导登录、付款与安装：

```bash
npx github:oil-oil/oil-cli install oil-ui-pro
```

---

## 兼容宿主、边界与说明

- **兼容宿主**：Claude Code、Cursor、Codex、Windsurf、Cline、Antigravity、OpenCode、GitHub Copilot、Roo Code、DeepSeek Harness（[dsh-oil-ui](https://github.com/oil-oil/dsh-oil-ui)）、Kimi Code、Trae 及任意支持 `SKILL.md` 的 Agent。
- **运行依赖**：核心为宿主中立的 Markdown 流程。可选风格对比页生成器（`scripts/build_explorer.py`）需 Python 3.10+；可选截图与素材辅助脚本需 Node.js 22+ 及本机 Chrome/Chromium/Edge。
- **职责边界**：专注 UI/UX 设计、版式与前端打磨，不改写后端接口或无关业务逻辑；只读评审模式下不修改任何文件。
- **版本检查**：每次使用时最多每 10 分钟读取一次 `ui.oiloil.org` 公开版本列表，不上传任何项目内容；默认只提示，未经你明确同意不会下载或替换文件。结果缓存在 `~/.local/state/oil/`（设置 `XDG_STATE_HOME` 时遵循该目录，Windows 为 `%LOCALAPPDATA%\oil\`）；设置 `OIL_NO_UPDATE_CHECK=1` 可关闭。

### 搭配使用

- **[oil-tone](https://github.com/oil-oil/oil-tone)**：把页面上的标题、说明和介绍改得自然、清楚、好读，中英文都能用。
- **[Oil Studio](https://studio.oiloil.org/?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=use-with-studio)**：Apple Silicon Mac 原生自动缩放录屏工具，做完界面后直接录制高质感产品演示视频，并支持离线 Whisper 按字剪画面。
- **[Oil Book 相关文章](https://book.oiloil.org/articles/ai-ui-design?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=use-with-book)**：参考《如何使用 AI 做出有高级感的设计》与[《如何从 0 到 1 Vibe Coding 一个个人网站》](https://book.oiloil.org/articles/vibe-coding-website-from-scratch?utm_source=github&utm_medium=referral&utm_campaign=readme-zh&utm_content=use-with-book-vibe)。

## 许可

[MIT](LICENSE)
