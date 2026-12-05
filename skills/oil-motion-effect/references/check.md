# 动效检查（纯事故安检仪）

主入口：[SKILL.md](../SKILL.md)。运行 `motion_check.mjs` 排查真实工程硬伤、拍 10× 慢放逐帧图时读。

`motion_check.mjs` 只拦真正伤害用户体验与无障碍的**工程事故**，**不再干涉审美选择**（已彻底移除 `scroll-reveal-everywhere`、`default-ease`、`long-transition`、`slow-feedback`、`slow-entrance`、`plan-too-slow`、`too-many-entrances`、`idle-loops`、`too-many-highlights`、`big-hover` 等审美警察规则）。

## 运行

```bash
# 1. 自动体检弹层、焦点、滚锁、定时器截断、滚动闪灭重播与减弱动态效果
node "$OIL_MOTION_EFFECT/scripts/motion_check.mjs" <页面路径或 URL> --audit --out qa/motion-desktop
node "$OIL_MOTION_EFFECT/scripts/motion_check.mjs" <页面路径或 URL> --audit --viewport 390x844 --out qa/motion-mobile

# 2. 对关键交互、自动播放与滚动叙事拍 10× 慢放逐帧图
node "$OIL_MOTION_EFFECT/scripts/motion_check.mjs" <页面路径或 URL> --action "click:#open" --action "click:.device" --action "key:Escape" --timeline "4000@#carousel" --scroll-film "#hero" --out qa/motion-frames

# 3. 按需可选：固定 CI 回归时交给 --plan 逐条验收（常规页面无需手写 motion-plan.json）
node "$OIL_MOTION_EFFECT/scripts/motion_check.mjs" <页面路径或 URL> --plan motion-plan.json --out qa/motion
```

| 参数 | 作用 |
| --- | --- |
| `--audit` | 自动找出页面上的弹窗、抽屉、菜单、预览触发器、标签页、折叠面板和首屏主按钮，逐个实测打开、关闭、60ms 快速开关、焦点归还与无障碍状态，并录制逐帧图 |
| `--action "click:选择器"` | 点击并检查按下瞬间反馈与大容器拉伸/重排，录 10× 慢放逐帧图；可重复 |
| `--action "hover:选择器"`、`"unhover"` | 悬停、移开 |
| `--action "spam:选择器"` | 5 次快速连点，检查状态动画能否被打断 |
| `--action "key:Escape"`、`"scroll:1200"`、`"wait:500"` | 按键（关弹窗时自动只归因目标弹窗及其子树动画，不把下层卡片悬停误算进退场）、滚动到指定位置、等待 |
| `--timeline 6000[@选择器]` | 按真实时间连续截图指定毫秒（上限 `20000`，可选 `@选择器` 裁切目标元素），检查跑马灯、轮播与定时器驱动画面；可重复 |
| `--scroll-film 选择器` | 按目标元素的滚动行程从 `0%` 到 `100%` 截 12 帧，再倒回 `50%` 截 1 帧（共 13 帧），检查视差与一镜到底能否推进和原路退回；可重复 |
| `--plan motion-plan.json` | 按需可选：按 JSON 清单逐条触发并校验动画存在性、非等比拉伸、按下反馈与减少动态效果 |
| `--viewport 390x844` | 换视口，默认 `1440x900` |
| `--profile app\|showcase` | 兼容保留参数（仅记录在报告中，不施加任何审美限制） |
| `--slow 10` | 逐帧截图时的放慢倍数（`--timeline` 与 `--scroll-film` 按真实时间/滚动位置录制，不放慢） |
| `--no-scroll`、`--no-reduced` | 跳过滚动闪灭重播检查、跳过「减少动态效果」检查 |
| `--json` | 输出机器可读 JSON |

退出码：`0` 没有严重工程事故（`✗ = 0`），`1` 有严重工程事故，`2` 用法或运行错误。可以直接放进 CI。

操作按顺序在同一个页面上执行，前一步的结果会影响后一步；需要分开检查的交互，分两次运行。

## 它做了什么

1. **静态样式扫描**：检测 `transition: all`、大块容器/iframe 的 `width/height/top/left` 过渡（兼容含 `var()` 的 `transition` 简写；**自动豁免小局部折叠 `max-height` 与容器平滑 `min-height` 过渡**），以及是否有 `prefers-reduced-motion` 规则。
2. **首屏加载录帧**：10× 放慢记录首屏视口内（`top < innerHeight * 1.15`）宿主动画，生成首屏逐帧图；同源 `<iframe>` 内部动画与宿主隔离。
3. **滚动闪灭重播检查**：滚动前记录首屏以下所有已清晰可见（有效透明度 `> 0.8`）的非固定元素；逐步下滚时排除 `position: sticky/fixed` 吸顶栏与伪元素，若原本清晰可见的元素在滚入触发区时突然被拉回 `opacity < 0.25` 重播淡入，精准报 `✗ scroll-flash-replay`。
4. **组件自动体检（`--audit`）**：发现弹层、代表性预览卡片触发器、标签页、折叠面板与首屏按钮，测试打开、关闭、60ms 快速连点、焦点归还与背景滚锁。关闭弹层时在 `30ms` 提前探测动画启动，区分「真正无离场（`✗ overlay-no-exit`）」与「被固定 `setTimeout` 提前截断（`! overlay-timer-desync`）」。
5. **操作与录片（`--action` / `--plan` / `--timeline` / `--scroll-film`）**：定位使用 `behavior: "instant"` 免疫全局 `scroll-behavior: smooth`；串行解析 CDP 动画避免并发丢失 `WebAnimation` 关键帧；`key:Escape` 关弹窗时自动隔离下层元素悬停；同源 `<iframe>` 内部动画记入 `iframeNotes` 而不污染宿主。
6. **无障碍复查**：开启 `prefers-reduced-motion: reduce` 重跑首屏、弹层与计划操作，核对宿主是否仍在做位移或缩放。

## 检查项

### 硬错误（`✗`，退出码 `1`，必须修复）

| 代码 | 意思 | 怎么改 |
| --- | --- | --- |
| `non-uniform-scale` | 大内容容器（`max(w, h) >= 80px`，含可见子内容、文字或 `iframe`）出现纵横比畸变 `>= 1.35×` 的非等比缩放（`scale(sx, sy)` 压扁或拉宽内容） | 跨纵横比切换（电脑↔手机、横卡↔竖卡）严禁非等比缩放；改用等比微缩 `scale(0.96→1)` + `clip-path: inset(...)`（或 `morphClip()` / 带防拉伸护栏的 `flip()`） |
| `scroll-flash-replay` | 原本在滚动前已清晰可见（`opacity > 0.8`）的元素，滚入触发区时被突然拉回 `opacity < 0.25` 重播淡入 | 滚入动画必须在首屏渲染前通过同步 CSS/首帧类名预隐为 `opacity: 0` |
| `scale-from-zero` | 大块非共享元素无来路地从 `< 0.5`（或任何 `< 0.15`）大小缩放弹入（真实带起点位移的共享元素卡片起飞不受误伤） | 从 `0.95–0.97` 起步配合透明度 |
| `overlay-no-enter` | 弹窗、抽屉或菜单打开时没有任何动画，直接闪现 | 用 CSS `opacity + scale(0.96→1) + translate` 过渡打开 |
| `overlay-no-exit` | 弹层关闭时直接消失，没有离场动画（如直接 `display: none` 或立即移除节点） | 改用 `visibility` 延迟隐藏，或 `transitionend`（配兜底）播完再隐藏/卸载 |
| `overlay-scale-zero` | 弹层从 `< 0.5` 的大小缩放出来 | 从 `0.95–0.97` 起步，配合透明度与朝触发点的微位移 |
| `overlay-rapid-stuck` | 打开后 60ms 内快速关闭，弹层卡在打开状态 | 保证进出场状态可随时打断与重置，不用不可取消的定时器锁死状态 |
| `reduced-motion-ignored` | 开了「减少动态效果」后，首屏宿主元素仍在位移或缩放（包括 `0.01ms !important` 敷衍写法） | 在 `prefers-reduced-motion: reduce` 下真正剥离位移与缩放，只保留柔和淡入淡出 |
| `overlay-reduced` | 开了「减少动态效果」后，弹层仍在位移或缩放 | 去掉弹层的位移与缩放，只保留透明度淡入淡出 |
| `plan-missing` | `--plan` 计划里的操作执行后没有产生任何宿主浏览器动画 | 检查选择器是否点中目标、动效是否绑上 |
| `plan-reduced` | 开了「减少动态效果」后，`--plan` 计划里的宿主操作仍在位移或缩放 | 剥离位移与缩放，只保留透明度变化 |

### 工程告警（`!`，退出码 `0`，逐条核实）

| 代码 | 意思 | 怎么改 |
| --- | --- | --- |
| `overlay-timer-desync` | 弹层确有离场过渡，但被固定 `setTimeout` 提前截断隐藏（掉帧或慢放会突然消失） | 改用 `transitionend`（配兜底）、CSS `visibility` 延迟或状态机收尾 |
| `overlay-focus` | 模态弹窗打开后未把焦点移入弹窗，或关闭后焦点没有回到触发按钮（掉回 `BODY`） | 打开前记录触发元素并将焦点移入弹窗，关闭后调用 `trigger.focus()` |
| `overlay-scroll-lock` | 模态弹窗打开时可滚动的背景页面还能滚动 | 打开期间锁定背景滚动（`overflow: hidden` 或 `dialog.showModal()`），关闭后恢复 |
| `overlay-esc` | 弹层按 `Escape` 关不掉 | 监听 `keydown` 的 `Escape`（或用原生 `<dialog>` / `popover`）关闭当前弹层 |
| `overlay-not-anchored` | 非模态菜单或气泡离触发按钮超过 `48px` | 锚定在触发按钮旁（间距 `4–8px`），`transform-origin` 指向触发按钮 |
| `overlay-exit-slower` | 弹层离场比进场还慢 | 离场缩短至进场的 `60–70%`，换用加速曲线 |
| `overlay-script-driven` | 弹层进出场由脚本逐帧驱动（手写 `rAF` / GSAP），不进浏览器动画接口 | 打开进出场逐帧图肉眼确认手感与减少动态效果 |
| `layout-props` | 大块容器或 `iframe` 直接过渡 `width`/`height`/`top`/`left`（已自动豁免小局部 `max-height` 折叠与容器平滑 `min-height` 过渡） | 改用 `transform`、`opacity` 或 `clip-path` |
| `transition-all` | 用了 `transition: all` | 只列出会变的属性 |
| `no-press-feedback` | 点击按下的瞬间没有任何视觉变化 | 加 `:active` 微缩（如 `scale(0.97)`）或按压反馈 |
| `not-interruptible` | 快速连点时关键帧动画每次从头重播 | 状态切换改用可中断 `transition` |
| `reduced-motion-missing` | 跳过减少动态效果检查时，样式里也没有对应媒体查询规则 | 补 `@media (prefers-reduced-motion: reduce)` 规则 |
| `tabs-no-motion` | 标签页切换没有任何过渡 | 给选中指示或面板加短促过渡 |
| `accordion-no-motion` | 折叠面板展开时高度直接跳变 | 用 `grid-template-rows: 0fr → 1fr` 或平滑过渡展开 |
| `audit-skipped` | 体检时某组件因前序操作改变页面而未能操作 | 单独用 `--action click:<选择器>` 检查 |
| `film-static` | `--timeline` 或 `--scroll-film` 录制期间画面无变化（不同帧 `< 2`） | 确认动画已启动、目标在视口内或滚动已绑定 |
| `console-errors` | 控制台有报错 | 先修报错 |

## 看逐帧图

每张图是一次操作的最多 12 帧（`--timeline` 最多 16 帧），时间标的是正常速度下的毫秒数。逐项看：

- **起点与来路**：是否从触发点或源卡片自然展开？有没有凭空闪现或突然重播？
- **中间帧**：有无切视口白边、文字拉伸或挤压、翻页空白断层、筛选重影裁切或跑马灯回跳？
- **结尾**：最后几帧是否顺滑落定、无多余晃动？

## 局限

- 只记录浏览器管理的动画（CSS 过渡、CSS 动画、Web Animations）；纯脚本每帧改样式（`rAF` / Canvas / WebGL）直接看逐帧图确认，弹层通过画面签名连续变化识别为 `overlay-script-driven`。
- 同源 `<iframe>` 子文档内的动画会与宿主隔离并记入 `iframeNotes`，不污染宿主报错；如需检查子页面本身，直接对子页面 URL 运行 `motion_check.mjs`。
- 跨域样式表读不到，静态扫描会漏掉其中规则；真机帧率以真机实测为准。
