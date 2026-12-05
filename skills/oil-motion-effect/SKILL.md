---
name: oil-motion-effect
description: 设计、实现和优化网页与 App 的界面动效：按下与开关反馈、状态切换、弹层与页面转场、一镜到底、首屏出场、列表增删、数字变化、滚动与指针编排；以原生 CSS 与定制曲线优先，用 6 条工程避坑配方兜住真实硬伤，再用脚本体检并逐帧截图看手感。用户要求优化网站或 App 的动画与动效体验、加转场、提升手感、排查动效卡顿或穿帮时使用；不用于静态排版（交给 Oil UI）或需 AI 生成视频的动画。
license: MIT
compatibility: Oil UI 的配套动效 Skill，开源版与 Pro 都可用；脚本需 Node.js 22+，动效检查另需本机 Chrome、Chromium 或 Edge；不需要 Key。
metadata:
  version: "0.34.11"
---

# oil-motion-effect

Oil UI（开源版 `oil-ui` 或 `oil-ui-pro`）的配套动效 Skill。视觉结构由 Oil UI 决定；界面动效的物理手感、工程避坑与实机逐帧排查由本 Skill 负责。

```bash
OIL_MOTION_EFFECT="<当前 SKILL.md 所在的绝对目录>"
```

## 核心原则：CSS 优先，零架构税

- **默认原生 CSS + 契合气质的定制 `cubic-bezier`**：优先用原生 CSS `@keyframes`、`transition` 和契合当前页面材质的定制缓动（例如画廊/编辑风推荐指数减速 `cubic-bezier(0.22, 1, 0.36, 1)`，第 1 帧 16ms 即走 21.5%，起步干脆、尾段柔和；退场用加速曲线且比进场短 30–40%）。
- **不要全站强套 `spring.mjs` 零初速弹簧**：零初速 `linear()` 弹簧在 $t=0$ 处斜率为 0，前 3 帧移动极慢、容易发闷，且整站混用多套弹簧会割裂呼吸感；仅在带松手初速度的拖拽惯性或小型弹性微件上按需使用弹簧。
- **零运行时与零文档税**：常规页面**禁止整份拷贝 `motion-kit.js`、不要把普通脚本强改成 ES module、不要写 `motion-plan.json` 或凑数高光剧本表**。把精力集中在页面气质、微交互细节与 1× 肉眼精致度上；`assets/motion-kit.js` 和 `scripts/spring.mjs` 退位为按需摘取的参考片段。
- **边界分工**：同时装了 Oil UI 时，手感与工程校验以本 Skill 为准；角色转身、产品拆解等必须生成画面的动作不在本 Skill 范围内。

## 6 条“一贴即灵”工程避坑配方

审美、曲线与滚动节奏按页面气质自由发挥；以下 6 个真实用户与无障碍会踩到的工程硬伤必须全部兜住：

1. **跨纵横比容器切换（电脑↔手机、横卡↔竖卡）——零白边、零拉伸**
   - 严禁直接过渡大容器或 `iframe` 外框的 `width`/`height`（会实时重排并露出大片白边），也严禁对含文字、图片或 `iframe` 的大容器使用非等比 `scale(sx, sy)`（会压扁或拉宽内容，触发 `✗ non-uniform-scale`）。
   - 正确做法：改用等比微缩 `scale(0.96 → 1)` + 按前后尺寸差计算的 `clip-path: inset(...)`（或 `morphClip()` / 已内置防拉伸护栏的 `flip()`），保证内容纵横比恒为 1:1。
2. **侧栏收放——零文字挤压**
   - 严禁直接过渡 `grid-template-columns` 把含文字的侧栏活生生挤窄裁切。
   - 正确做法：收起前先在 `80–120ms` 内淡出侧栏内容，或让侧栏内部保持定宽并由外层 `overflow: hidden` / `transform` 平移裁切，展开时内容稍晚淡入。
3. **弹层离场——告别裸 `setTimeout`，随时可打断**
   - 严禁依赖固定 `setTimeout(..., 210)` 来 `hidden = true` 或清空 DOM（掉帧、连点或慢放会中途掐灭，触发 `! overlay-timer-desync` 或 `✗ overlay-rapid-stuck`）。
   - 正确做法：用 `transitionend`（监听目标属性并配一次性兜底计时器）或可中断状态机 / CSS `visibility` 延迟隐藏收尾；快速连点开关时立即取消上一次收尾并从当前状态接力。
4. **弹窗无障碍闭环——焦点归还 + 背景滚锁 + `Esc` 关闭**
   - 打开模态弹窗前记录触发元素 `lastTrigger`，锁定背景页面滚动（`overflow: hidden` 或原生 `dialog.showModal()`）；支持按 `Escape` 关闭；关闭完成时恢复滚动并将焦点归还 `lastTrigger.focus()`（绝不掉回 `BODY`）。
5. **真 `prefers-reduced-motion: reduce`——剥离位移缩放，保留柔和淡入淡出**
   - 严禁用 `animation-duration: 0.01ms !important` 一刀切粗暴抹平（既会让底层仍瞬间执行位移缩放触发 `✗ reduced-motion-ignored`，又把温柔的透明度淡入淡出也干掉）。
   - 正确做法：在 `@media (prefers-reduced-motion: reduce)` 中把位移、缩放与循环动画归零或关闭，保留 `120–180ms` 的原位 `opacity` 淡入淡出；禁用按钮 `:active` 缩放时写 `scale: none; transform: none;`（或仅过渡 `opacity`/`color`），**不要写 `scale: 1`**（Chromium 中 `none` → `1` 仍会被算作有效 `scale` 动画触发 90ms 过渡，导致 `plan-reduced` 报错）。
6. **细节零接缝（跑马灯 / 滚入预隐 / 翻页 / 筛选 / `iframe`）**
   - **跑马灯**：首尾无缝位移必须写精确半间隙 `calc(-50% - gap / 2)`；暂停只用纯 CSS `animation-play-state: paused` 或纯 `rAF` 驱动，**严禁混用 WAAPI `playbackRate` 与 CSS `paused`**（会产生大幅相位回跳）；悬停/聚焦减速（`:hover` / `:focus-within`）须绑在轨道容器上，**不要把「暂停/继续」按钮包进 `:focus-within` 作用域**（否则点击「继续」后按钮保持焦点会死锁暂停）。
   - **滚入动画同步预隐**：凡滚动触发淡入的元素，必须在首屏渲染前通过同步 CSS/首帧类名预隐为 `opacity: 0`；**严禁让滚动前已清晰可见的元素在进入视口后突然闪灭重播**（触发 `✗ scroll-flash-replay`）。
   - **翻页不断流**：画廊/轮播翻页优先双槽同向交叉滑出/滑入，绝不先等旧图淡到 `0` 造成全场空白断层。
   - **筛选离场防塌陷**：若用克隆节点做离场淡出，必须在 JS 中内联写死 `clone.style.position = 'absolute'`、`margin = '0'`、`pointerEvents = 'none'` 且父容器加 `overflow: clip`（不可依赖同名 CSS 类顺序，防止被 `.card { position: relative }` 覆盖）；留存项仅对真正位移的卡片做过渡，避免未动卡片乱飞；网格 FLIP 筛选同时过渡容器 `min-height` 时，网格须加 `align-content: start`，且**必须先切换显隐并量取 `lastRects`，最后再锁旧 `min-height` 做高度过渡**（先锁高再量 `lastRects` 会拉偏网格行高导致下排卡跨排乱飞）；小局部折叠 `max-height` 亦可放心使用。
   - **`iframe` 立即加载**：打开预览弹窗时立即赋值 `iframe.src`，绝不为了躲指标延迟到开场动画播完再加载。

## 实机排查与逐帧肉眼核查

实现完成后，用 `motion_check.mjs`（纯事故安检仪）实机排查真实工程硬伤，并拍 10× 慢放逐帧接触表亲眼看手感：

```bash
# 1. 自动体检弹层进出场、定时器截断、焦点归还、滚动闪灭重播与减弱动态效果（桌面 + 手机）
node "$OIL_MOTION_EFFECT/scripts/motion_check.mjs" <URL> --audit --out qa/motion-desktop
node "$OIL_MOTION_EFFECT/scripts/motion_check.mjs" <URL> --audit --viewport 390x844 --out qa/motion-mobile

# 2. 对关键交互与滚动叙事拍 10× 慢放逐帧图，肉眼核对衔接、白边、拉伸与重影
node "$OIL_MOTION_EFFECT/scripts/motion_check.mjs" <URL> --action "click:#open" --action "click:.device" --action "key:Escape" --scroll-film "#hero" --out qa/motion-frames
```

- **排查纪律**：`motion_check.mjs` 只拦真实工程事故（`✗` 必须清零，`!` 逐条确认），不再对曲线、时长、悬停幅度或滚动节奏指手画脚。**只修真实缺陷，绝不为迎合任何数字而砍掉精致动画。**
- **亲眼看逐帧图**：用看图工具打开 `qa/motion-*/` 下的逐帧 PNG，检查有无白边、文字挤压、非等比拉伸、闪灭重播、空白断层或暂停回跳。

## 按需查阅（不必通读）

- [references/check.md](references/check.md)：`motion_check.mjs` 命令参数、全部工程检查项与局限。
- [references/feel.md](references/feel.md)：指数减速 `cubic-bezier` 与弹簧的真实曲线特性对比。
- [references/patterns.md](references/patterns.md)：120+ 交互场景按需参考卡（外部站映射见 [references/coverage.md](references/coverage.md)）。
- [references/kit.md](references/kit.md)：可选片段库 `assets/motion-kit.js`（仅在复杂拖拽惯性或跨容器共享元素时按需摘取单个函数）。
- [references/stacks.md](references/stacks.md)：React / Vue / SwiftUI / Compose / Flutter 等栈写法；[references/principles.md](references/principles.md)：一镜到底与手势映射进阶说明。

## 交付

交付说明保持简明：列出关键动效与定制曲线、`motion_check.mjs` 实机排查结果（`✗ = 0`）、逐帧图路径，以及已验证或未覆盖的交互与设备。
