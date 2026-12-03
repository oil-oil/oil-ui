# 动效检查

主入口：[SKILL.md](../SKILL.md)。运行 `motion_check.mjs`、看懂报告和逐帧图时读。

## 运行

```bash
# 存量项目先跑自动体检，生成 motion-plan.draft.json
node "$OIL_MOTION_EFFECT/scripts/motion_check.mjs" <页面路径或 URL> --audit --out qa/motion

# 按指定操作、时间线或滚动区间检查
node "$OIL_MOTION_EFFECT/scripts/motion_check.mjs" <页面路径或 URL> --action "click:#save" --action "hover:.card" --action "spam:.toggle" --timeline "4000@#carousel" --scroll-film "#story" --out qa/motion

# 按动效计划逐条验收
node "$OIL_MOTION_EFFECT/scripts/motion_check.mjs" <页面路径或 URL> --plan motion-plan.json --out qa/motion
```

| 参数 | 作用 |
| --- | --- |
| `--audit` | 存量项目体检：自动找出页面上的弹窗、抽屉、菜单、下拉、标签页、折叠面板和首屏主按钮，逐个打开、关闭、60ms 快速开关，深度检查进出场与无障碍状态，并在输出目录生成 `motion-plan.draft.json` |
| `--plan motion-plan.json` | 按动效计划 JSON 逐条执行触发器并验收动画存在性、手感时长上限、按下反馈、高光数量和「减少动态效果」表现 |
| `--timeline 6000[@选择器]` | 按真实时间连续截图指定毫秒（上限 `20000`，可选 `@选择器` 只裁切目标元素），用于检查自动播放、轮播、定时器驱动的动画；可重复 |
| `--scroll-film 选择器` | 按目标元素的滚动行程从 `0%` 到 `100%` 截 12 帧，再倒回 `50%` 截 1 帧（共 13 帧），检查滚动驱动动画与一镜到底能否推进和原路退回；可重复 |
| `--action "click:选择器"` | 点击，同时检查按下的瞬间有没有变化；可以写多个，按顺序执行 |
| `--action "hover:选择器"`、`"unhover"` | 悬停、移开 |
| `--action "spam:选择器"` | 5 次快速连点，检查动画能否被打断 |
| `--action "key:Escape"`、`"scroll:1200"`、`"wait:500"` | 按键、滚动到指定位置、等待 |
| `--viewport 390x844` | 换视口，默认 1440x900 |
| `--slow 10` | 逐帧截图时的放慢倍数（`--timeline` 与 `--scroll-film` 按真实时间/滚动位置录制，不放慢） |
| `--no-scroll`、`--no-reduced` | 跳过滚动检查、跳过「减少动态效果」检查 |
| `--json` | 输出机器可读结果 |

退出码：0 没有严重问题，1 有严重问题，2 用法或运行错误。可以直接放进 CI。

操作按顺序在同一个页面上执行，前一步的结果会影响后一步：先打开弹窗再悬停卡片，悬停到的是弹窗。需要分开检查的交互，分两次运行。

## 动效计划 `motion-plan.json`

`--audit` 会在输出目录生成 `motion-plan.draft.json`。删掉不需要动效的次要按钮，补上源码里搜出的条件弹层、列表增删、数字变化和视图切换，存为 `motion-plan.json` 交给 `--plan` 验收：

```json
{
  "items": [
    { "name": "弹窗/抽屉：修改资料", "trigger": "click:#edit-profile", "purpose": "origin", "feel": "glide" },
    { "name": "标签页：账单明细", "trigger": "click:#tab-billing", "purpose": "origin", "feel": "snap" },
    { "name": "主按钮：保存", "trigger": "click:#save-btn", "purpose": "feedback", "feel": "snap" },
    { "name": "购买完成庆祝", "trigger": "click:#pay-btn", "purpose": "brand", "feel": "pop", "highlight": true }
  ],
  "timelines": [{ "ms": 4000, "focus": "#hero-marquee" }],
  "scrollFilms": ["#onetake-section"]
}
```

- `name`（必填）：这一处动效的名称。
- `trigger`（必填）：触发操作，格式与 `--action` 相同（`click:选择器`、`hover:选择器`、`unhover`、`spam:选择器`、`key:Escape`、`scroll:像素`、`wait:毫秒`）。
- `purpose`（必填）：`feedback`（或 `反馈`）、`origin`（或 `来路`）、`guide`（或 `引导`）、`brand`（或 `品牌`）之一。`feedback` 类操作会同时检查按下瞬间是否有视觉反馈。
- `feel`（可选，默认 `"glide"`）：`snap`（上限 350ms）、`glide`（上限 650ms）、`flow`（上限 750ms）、`pop`（上限 500ms）、`out`（上限 300ms）、`exit`（上限 300ms）或 `none`。
- `highlight`（可选，默认 `false`）：是否为高光时刻；设为 `true` 时时长上限放宽到 `1200ms`，但整页最多允许 2 处。
- `timelines` / `scrollFilms`（可选）：随计划一起运行的真实时间线录制与滚动进度录制。

## 它做了什么

1. **读样式表**：找出 `transition: all`、默认 `ease`、从很小尺寸缩放出来的关键帧、幅度过大的悬停、超过 600ms 的过渡、一直循环的动画，以及有没有「减少动态效果」的规则。
2. **把动画放慢后加载页面**，记录首屏所有动画的时长、延迟、曲线和动了哪些属性，并截下逐帧图。
3. **一屏一屏往下滚**，统计滚动时触发了多少淡入类动画。
4. **带 `--audit` 时自动体检组件**：找出页面上的弹层触发器（最多 12 个）、标签页（最多 4 组）、折叠面板（最多 4 个）和首屏主按钮（最多 6 个），逐个实测打开、关闭、60ms 快速开关，录制开关逐帧图并导出 `motion-plan.draft.json`。文字是「退出、登出、注销」的按钮不点（点了会离开当前状态）；某个组件因为前面的操作而找不到时，记成 `audit-skipped` 继续测后面的。点击前先不操作等一小会儿，这段时间里自己冒出来的层（自动播放的演示、轮播、提示条）和离视口超过一屏的层，不当成这次点击打开的弹层。**体检只认浮在页面上的弹层**：行内展开的确认区、表单、提示条、列表增删和数字变化它看不到，必须按「存量项目：一句话优化」的源码搜索补进动效计划。
5. **按 `--action` 或 `--plan` 逐个操作**，记录触发的动画、结束时长与按下反馈，截逐帧图；按 `--timeline` 和 `--scroll-film` 录制连续画面。
6. **打开「减少动态效果」重新加载**，复查首屏、`--audit` 发现的弹层和 `--plan` 里的每条操作是否仍有位移或缩放。

## 检查项

| 代码 | 级别 | 意思 | 怎么改 |
| --- | --- | --- | --- |
| `scroll-reveal-everywhere` | ✗ | 4 个以上区块在 3 个以上位置滚动淡入 | 只留给真正需要引导的一两处 |
| `reduced-motion-ignored` | ✗ | 开了减少动态效果仍有位移或缩放 | 在 `prefers-reduced-motion: reduce` 下直接到位，只留淡入淡出 |
| `slow-entrance` | ✗ / ! | 首屏出场超过 1500ms / 900ms | 减少出场元素，缩短间隔，总长 800ms 以内 |
| `scale-from-zero` | ✗ / ! | 大块元素从 0.5 倍以下缩放出来 / 有关键帧从很小缩放 | 从 0.95–0.97 起步，配合透明度 |
| `overlay-no-enter` | ✗ | 体检发现弹窗、抽屉或菜单打开时没有任何动画，直接闪现 | 用 `enter()` 或 CSS `opacity + scale(0.96→1) + translate` 过渡打开 |
| `overlay-no-exit` | ✗ | 体检发现弹层关闭时直接消失，没有离场动画（常见于 `display: none` 或直接移除节点） | 改用 `visibility` 延迟隐藏，或 `await exit(el)` 播完离场动画再设 `hidden` / `remove()` |
| `overlay-scale-zero` | ✗ | 体检发现弹层从几乎 0（`< 0.5`）的大小缩放出来 | 从 `0.95–0.97` 起步，配合透明度与朝触发点的微位移 |
| `overlay-rapid-stuck` | ✗ | 体检发现打开后 60ms 内快速关闭，弹层卡在打开状态 | 保证进出场可随时打断（如 `motion-kit.js` 的 `enter`/`exit` 或 CSS `transition`），不用不可取消的定时器锁死状态 |
| `overlay-reduced` | ✗ | 开了「减少动态效果」后，体检发现弹层仍在做位移或缩放 | 在 `prefers-reduced-motion: reduce` 下去掉弹层的位移与缩放，只保留透明度淡入淡出 |
| `overlay-script-driven` | ! | 体检发现弹层的进出场由脚本逐帧驱动（手写 `requestAnimationFrame`、GSAP 等），画面确实在连续变化，但不进浏览器动画接口，缩放起点、时长上限和「减少动态效果」没法自动核对 | 打开进出场的逐帧图逐项确认；不需要为了过检查改写成 CSS 过渡 |
| `overlay-exit-slower` | ! | 体检发现弹层离场比进场还慢 | 离场时长取进场的 60–70%，换用 `--ease-exit` 加速曲线 |
| `overlay-slow` | ! | 体检发现弹层进场太慢（弹窗/抽屉超过 500ms，菜单/气泡超过 300ms） | 弹窗、抽屉控制在 250–400ms（`glide`），菜单、气泡控制在 180–250ms（`out`） |
| `overlay-not-anchored` | ! | 体检发现非模态菜单或气泡离触发按钮超过 48px，看不出是谁打开的 | 把菜单锚定在触发按钮旁（间距 4–8px），`transform-origin` 指向触发按钮 |
| `overlay-esc` | ! | 体检发现弹层按 `Escape` 关不掉 | 监听 `keydown` 的 `Escape`（或用原生 `<dialog>` / `popover`）关闭当前弹层 |
| `overlay-focus` | ! | 体检发现模态弹窗关闭后焦点没有回到打开它的按钮 | 打开前记录触发按钮，关闭后调用 `trigger.focus()` |
| `overlay-scroll-lock` | ! | 体检发现模态弹窗打开时可滚动的背景页面还能滚动 | 打开期间设 `document.body.style.overflow = "hidden"`（或用 `dialog.showModal()`），关闭后恢复 |
| `tabs-no-motion` | ! | 体检发现标签页切换时没有任何过渡，选中指示直接跳过去 | 用独立滑块过渡 `translate` 与 `width`（`snap`），或给面板加短促过渡 |
| `accordion-no-motion` | ! | 体检发现折叠面板展开时高度直接跳变 | 用 `grid-template-rows: 0fr → 1fr` 或 Web Animations 过渡高度与透明度（`glide`） |
| `plan-missing` | ✗ | `--plan` 计划里的操作执行后没有产生任何浏览器动画 | 检查选择器是否点中目标、动效是否绑上，或用 `motion-kit.js` / CSS 过渡实现 |
| `plan-reduced` | ✗ | 开了「减少动态效果」后，`--plan` 计划里的操作仍在做位移或缩放 | 在减少动态效果下剥离位移与缩放，只留透明度变化 |
| `plan-too-slow` | ! | `--plan` 计划里的动效超出了所选手感的时长上限 | 按手感收紧时长或减少错峰延迟 |
| `too-many-highlights` | ! | `--plan` 计划里标了超过 2 处 `highlight: true` | 一页高光时刻最多保留 1–2 处，其余改回常规手感 |
| `film-static` | ! | `--timeline` 或 `--scroll-film` 录制期间画面没有任何变化（不同画面少于 2 帧） | 确认自动播放已启动、目标元素在视口内，或滚动进度已绑定到该容器 |
| `too-many-entrances` | ! | 首屏超过 12 个元素各自出场 | 只让主角和第一层内容出场 |
| `idle-loops` | ! | 首屏有 2 个以上一直循环的动画 | 最多一个，且表达状态 |
| `transition-all` | ! | 用了 `transition: all` | 只列出会变的属性 |
| `default-ease` | ! | 位移、缩放用了默认 `ease` 或 `linear` | 用手感变量 |
| `big-hover` | ! | 悬停位移超过 6px 或放大超过 1.05 | 上浮 2–4px，放大不超过 1.03 |
| `long-transition` | ! | 样式里有超过 600ms 的过渡 | 按 [feel.md](feel.md) 的时长表取值 |
| `slow-feedback` | ! | 某个操作触发的动画超过 600ms | 同上 |
| `no-press-feedback` | ! | 点击时按下的瞬间没有任何变化 | 加 `:active` 缩放或用 `press(el)` 绑定按下反馈 |
| `audit-skipped` | ! | 体检时某些组件没能操作，多半是前面的操作改变了页面（跳转、重绘、删掉了元素） | 对这些组件单独跑 `--action click:<选择器>`，或在它们所在的状态下重新体检 |
| `not-interruptible` | ! | 快速连点时关键帧动画每次从头重播 | 状态切换改用过渡或 `motion-kit.js` |
| `layout-props` | ! | 大块元素在动宽高或位置属性 | 改用 transform、opacity |
| `long-frames` | ! | 出现超过 50ms 的长帧 | 减少同时运行的动画、避免读写布局交替 |
| `reduced-motion-missing` | ! | 跳过减少动态效果检查时，样式里也没有相应规则 | 补规则 |
| `console-errors` | ! | 控制台报错 | 先修报错 |

## 看逐帧图

每张图是一次操作的最多 12 帧（`--timeline` 最多 16 帧），时间标的是正常速度下的毫秒数。逐项看：

- **起点**：东西是从触发它的地方出来的吗？有没有从屏幕中心、角落或 0 大小冒出来？
- **顺序**：主角是不是先动？被带动的是不是晚一点、幅度更小？
- **方向**：同一次切换里，所有东西朝同一个方向吗？
- **中间帧**：有没有新旧两张画面叠在一起的重影、文字被挤歪、布局跳一下？
- **结尾**：最后几帧是不是已经静止、干净落定？还在晃说明过冲太大或时长太长。
- **节奏**：大部分变化应该在前一半时间里完成；前几帧几乎不动，说明曲线太慢热。

## 局限

- 只记录浏览器管理的动画：CSS 过渡、CSS 动画、Web Animations，以及基于它们的动效库。每帧用脚本改样式的动画（手写 `requestAnimationFrame`、部分 GSAP 用法）、Canvas 和 WebGL 只出现在逐帧图里，不进统计。例外是体检里的弹层：没有浏览器动画时，脚本会逐帧比对弹层的透明度、位置、大小和裁切，连续变化 3 次以上就记为 `overlay-script-driven`，不报 `overlay-no-enter` / `overlay-no-exit`。`--plan` 的 `plan-missing` 仍只看浏览器动画：某条计划确实由脚本逐帧驱动、又没有任何 CSS 过渡时会被报成缺失，对着逐帧图确认后在交付说明里写明。
- 每帧用脚本改样式的动画不会被放慢，按真实速度播放；逐帧图上标的毫秒数是按放慢倍数折算的，对这类动画偏小，看画面顺序，不看时间标注。
- 逐帧截图时页面动画被放慢，但 `setTimeout` 不会跟着放慢；用定时器串起来的多段动画在逐帧图里会提前切换。多段动画改用 `transitionend` 或 `animationend` 接力，节奏在真实使用中也更可靠。
- 跨域加载的样式表读不到，静态扫描会漏掉其中的规则。
- 悬停检查在桌面视口下做；触屏设备没有悬停，悬停才出现的入口要另外给出办法。
- 帧率只在无头浏览器里测得，真机性能以真机为准；没有实测就不要宣称"流畅 60 帧"。
