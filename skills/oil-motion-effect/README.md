# oil-motion-effect

Oil UI（开源版 `oil-ui` 或 `oil-ui-pro`）的配套动效 Skill，专管网页与 App 的**界面动效**：按下与开关反馈、状态切换、弹层与页面转场、首屏出场、列表增删、数字变化，以及跟着滚动和指针走的界面编排。介绍与演示见 [ui.oiloil.org/motion-effect](https://ui.oiloil.org/motion-effect/?utm_source=github&utm_medium=referral&utm_campaign=motion-effect-readme)。

## 安装与使用

开源免费（MIT），可单独安装：

```sh
npx skills add oil-oil/oil-ui --full-depth --skill oil-motion-effect
```

已购 **Oil UI Pro** 的用户通过 `oil-cli` 安装或更新时也会自动装上：

```sh
npx github:oil-oil/oil-cli install oil-ui-pro
```

安装后，在对话里说「优化一下我们网站的动画设计」、要加动画、做转场、让交互更有手感，或者让 Agent 检查现有动效，就会触发：

- 存量项目先跑 `scripts/motion_check.mjs <URL> --audit` 自动找出弹窗、抽屉、菜单、标签页、折叠面板和主按钮逐个深度体检，生成 `motion-plan.draft.json`，把弹层无进出场、从 0 缩放、快速开关卡死等问题全部修到 ✗ 为 0；
- 先改掉 AI 写动效最常见的默认写法：每个区块滚动淡入、`transition: all`、从 `scale(0)` 长出来、悬停飞起、满屏循环装饰；
- 用 `scripts/spring.mjs` 生成四种手感（`snap`、`glide`、`flow`、`pop`）的 CSS 变量，弹簧曲线直接写成 `linear()`，不手算；
- 按元素查效果库，每张卡给出目的、参数、可运行代码、常见错法和「减少动态效果」时的替代；
- 用 `scripts/motion_check.mjs` 在真实浏览器里检查页面，输出白话报告，并把动画放慢逐帧截图，让 Agent 亲眼看到自己做出来的动作。

## 配置与依赖

- **宿主兼容性**：宿主中立，支持 Agent Skills 的工具都能直接读取。
- **脚本依赖**：两个脚本都需要 **Node.js 22+**；`motion_check.mjs` 另需本机 Chrome、Chromium 或 Edge（可用环境变量 `CHROME_PATH` 指定）。不需要安装依赖，不需要 Key，不联网。

## 适用边界

- 页面视觉、排版和设计方向交给 Oil UI（开源版 `oil-ui` 或 `oil-ui-pro`）。
- 角色转身、产品拆解、镜头穿越这类必须靠 AI 生成视频或序列帧的动画不在本 Skill 范围内。
- `motion_check.mjs` 只统计浏览器管理的动画（CSS 过渡、CSS 动画、Web Animations 及基于它们的动效库）；每帧用脚本改样式的动画、Canvas 和 WebGL 只出现在逐帧图里。
