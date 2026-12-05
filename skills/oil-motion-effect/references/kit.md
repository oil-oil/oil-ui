# 运行时参考片段 `motion-kit.js`（按需可选）

主入口：[SKILL.md](../SKILL.md)。

> **按需使用声明**：常规页面**优先直接用原生 CSS（`@keyframes`、`transition` 与定制 `cubic-bezier`）实现**，不要把整份 `assets/motion-kit.js` 拷贝进项目，也不要为了用它把普通脚本强改成 ES module。仅当页面确实需要「带松手初速度的拖拽惯性（`drag`）」「复杂跨容器共享元素（`flip` / `morphClip`）」或「粘性滚动阻尼推进（`scrub`）」时，再按需摘取单个函数参考。

`motion-kit.js` 基于浏览器原生 Web Animations API，零依赖、框架无关，统一处理三件事：

1. **减少动态效果**：系统开启 `prefers-reduced-motion: reduce` 时，自动剥离位移与缩放，只保留透明度过渡或直接渲染静止关键帧。
2. **随时可打断**：同一元素上发起新动画时，自动读取当前时刻的计算样式作为新起点并取消旧动画，不会跳回起点，也不会叠留已完成的旧动画。
3. **Promise 接力**：动画函数返回的 Promise 在动画正常结束或被中途打断时都会 resolve，可直接 `await`。

```js
import {
  feel, spring, play, press, enter, exit, stagger,
  measure, flip, morphClip, countTo, scrub, drag, rubber, segment, ease, lerp, lerpRect, reduced,
} from "./motion-kit.js";
```

## 目录

- [`feel`](#feel)
- [`spring`](#spring)
- [`reduced`](#reduced)
- [`play`](#play)
- [`press`](#press)
- [`enter`](#enter)
- [`exit`](#exit)
- [`stagger`](#stagger)
- [`measure`](#measure)
- [`flip`](#flip)
- [`morphClip`](#morphclip)
- [`countTo`](#countto)
- [`scrub`](#scrub)
- [`drag`](#drag)
- [`rubber`](#rubber)
- [`segment`](#segment)
- [`ease`](#ease)
- [`lerp`](#lerp)
- [`lerpRect`](#lerprect)

## `feel`

- **用途**：内置的手感预设表，数值与 `scripts/spring.mjs --tokens` 完全一致，包含四种弹簧手感与两条常用贝塞尔曲线。
- **参数（键值）**：
  - `feel.snap`：`spring(0.28, 0.12)`，用于开关、滑块、勾选、小控件换位（约 `229ms`）。
  - `feel.glide`：`spring(0.42, 0)`，用于面板、抽屉、展开收起（约 `497ms`，无过冲）。
  - `feel.flow`：`spring(0.5, 0)`，用于视图切换、大面积位移、首屏主角（约 `592ms`，无过冲）。
  - `feel.pop`：`spring(0.32, 0.32)`，只给徽章、点赞、成功标记这类小物件（约 `351ms`，过冲约 5%）。
  - `feel.out`：`{ easing: "cubic-bezier(0.23, 1, 0.32, 1)", duration: 200 }`，用于按下与短促减速。
  - `feel.exit`：`{ easing: "cubic-bezier(0.55, 0, 1, 0.45)", duration: 140 }`，用于加速离场。
- **最小例子**：
  ```js
  import { feel } from "./motion-kit.js";
  el.animate([{ opacity: 0 }, { opacity: 1 }], feel.out);
  ```
- **减少动态效果**：`feel` 本身是纯参数对象；传给 `play`、`enter`、`exit`、`flip` 时由各函数自动去掉位移与缩放。

## `spring`

- **用途**：由无阻尼周期 `response`（秒）和回弹系数 `bounce`（`0–0.9`）现算 CSS `linear()` 采样曲线与收敛时长（毫秒），算法与 `scripts/spring.mjs` 相同。
- **参数**：
  - `response`（`number`，必填）：响应周期（秒），越小越干脆。
  - `bounce`（`number`，默认 `0`）：回弹系数，`0` 为临界阻尼无过冲。
  - `velocity`（`number`，默认 `0`）：起步时的相对速度，单位是「每秒走完几个全程」，朝目标为正。手势松手后接弹簧时传入，动画就从手指的速度起步；[`drag`](#drag) 已经替你算好。
  - 返回 `{ easing: "linear(...)", duration: 毫秒数 }`。
- **最小例子**：
  ```js
  import { spring, play } from "./motion-kit.js";
  const softPop = spring(0.36, 0.2);
  await play(badge, [{ scale: "0.88" }, { scale: "1" }], { feel: softPop });
  ```
- **减少动态效果**：配合 `play()` 使用时，自动只保留关键帧中的 `opacity`。

## `reduced`

- **用途**：实时读取当前环境是否开启了系统的「减少动态效果」（`prefers-reduced-motion: reduce`）。
- **参数**：无。返回 `boolean`。
- **最小例子**：
  ```js
  import { reduced } from "./motion-kit.js";
  if (reduced()) { counter.textContent = targetValue; return; }
  ```
- **减少动态效果**：开启时返回 `true`，关闭或无 `matchMedia` 环境返回 `false`。

## `play`

- **用途**：在元素上播放一段 Web Animations 关键帧。若同一元素上有正在运行的 `motion-kit` 动画，自动取当前画面的计算样式作为新起点平滑接力，并清理已结束的旧动画。
- **参数**：
  - `el`（`Element`）：目标 DOM 元素。
  - `frames`（`Keyframe[]`）：Web Animations 关键帧数组。
  - `options.feel`（`string | { easing, duration }`，默认 `"glide"`）：手感名（`"snap" | "glide" | "flow" | "pop" | "out" | "exit"`）或 `spring()` 返回对象。
  - `options.duration`（`number`，可选）：覆盖手感预设时长（毫秒）。
  - `options.delay`（`number`，默认 `0`）：延迟毫秒数。
  - `options.fill`（`FillMode`，默认 `"both"`）：填充模式。
  - 返回 `Promise<Animation>`。
- **最小例子**：
  ```js
  import { play } from "./motion-kit.js";
  await play(input, [
    { translate: "0 0" },
    { translate: "-6px 0", offset: 0.25 },
    { translate: "5px 0", offset: 0.55 },
    { translate: "0 0" },
  ], { feel: "out", duration: 260 });
  ```
- **减少动态效果**：自动把 `frames` 过滤为只含 `opacity` 与 `offset` 的关键帧，不做任何位移、缩放或形变。

## `press`

- **用途**：给按钮或可交互卡片绑定按下反馈：指针按下（或焦点上按空格、回车）立刻在 `90ms` 内缩到 `scale`，松开或移出时用 `snap` 弹回 `1`。动的是独立的 `scale` 属性，元素自己用 `transform` 写的悬停位移照常生效；弹回播完即撤掉动画，没按下时移出指针不会播弹回。
- **参数**：
  - `el`（`Element`）：可点击元素。
  - `options.scale`（`number`，默认 `0.97`）：按下时的缩放比例（小图标按钮可取 `0.95`，大卡片可取 `0.985`）。
  - 返回 `() => void` 解除绑定函数。
- **最小例子**：
  ```js
  import { press } from "./motion-kit.js";
  const dispose = press(document.querySelector(".save-btn"), { scale: 0.97 });
  ```
- **减少动态效果**：由底层 `play()` 剥离 `scale`，按下时不产生缩放位移。

## `enter`

- **用途**：让元素从指定方向偏移 `distance` 像素、起始缩放 `scale` 和透明状态进场到位，调用时自动将 `el.hidden` 设为 `false`。
- **参数**：
  - `el`（`Element`）：进场元素。
  - `options.from`（`"up" | "down" | "left" | "right" | "none"`，默认 `"up"`）：进场运动方向（`"up"` 表示从下方 `+distance` 向上升入原位）。
  - `options.distance`（`number`，默认 `10`）：起始偏移像素（建议 `6–14`）。
  - `options.scale`（`number`，默认 `1`）：起始缩放比例（弹层建议 `0.96`）。
  - `options.feel`（`string | object`，默认 `"glide"`）：手感预设。
  - `options.delay`（`number`，默认 `0`）：延迟毫秒数。
  - `options.origin`（`string`，可选）：设置 `el.style.transformOrigin`，指向触发它的位置（如 `"top left"`）。
  - 返回 `Promise<Animation>`。
- **最小例子**：
  ```js
  import { enter } from "./motion-kit.js";
  await enter(popover, { from: "down", distance: 6, scale: 0.96, origin: "top left" });
  ```
- **减少动态效果**：不做 `translate` 与 `scale`，只做 `opacity: 0 → 1` 的原位淡入。

## `exit`

- **用途**：让元素加速离场。时长自动取对应进场手感的 `65%`（上限 `260ms`），曲线固定用 `feel.exit`；正常播完后自动设 `el.hidden = true`（或直接从 DOM 移除）。
- **参数**：
  - `el`（`Element`）：离场元素。
  - `options.to`（`"down" | "up" | "left" | "right"`，默认 `"down"`）：离场退出的方向。
  - `options.distance`（`number`，默认 `6`）：离场位移像素。
  - `options.scale`（`number`，默认 `1`）：终点缩放比例（弹窗或列表行可取 `0.96`）。
  - `options.feel`（`string | object`，默认 `"glide"`）：用于参照计算 65% 离场时长的进场手感。
  - `options.remove`（`boolean`，默认 `false`）：为 `true` 时在动画正常结束后调用 `el.remove()`。
  - 返回 `Promise<Animation>`。
- **最小例子**：
  ```js
  import { exit } from "./motion-kit.js";
  await exit(toast, { to: "down", distance: 8, scale: 0.96, remove: true });
  ```
- **减少动态效果**：不做位移与缩放，只做 `opacity: 1 → 0` 淡出，结束后照常隐藏或移除节点。

## `stagger`

- **用途**：让一组元素依次调用 `enter()` 错峰出场；当元素较多导致总时长会超过 `maxTotal`（默认 `800ms`）时，自动按比例压缩相邻间隔。
- **参数**：
  - `els`（`Iterable<Element>`）：NodeList 或元素数组。
  - `options.gap`（`number`，默认 `60`）：理想相邻间隔（毫秒）。
  - `options.maxTotal`（`number`，默认 `800`）：整组动画从第一个起跑到最后一个落定的总时长上限（毫秒）。
  - 其余参数同 `enter()`（`from`、`distance`、`scale`、`feel`、`delay`、`origin`）。
  - 返回 `Promise<Animation[]>`。
- **最小例子**：
  ```js
  import { stagger } from "./motion-kit.js";
  await stagger(document.querySelectorAll(".hero-step"), { gap: 60, distance: 10, feel: "flow" });
  ```
- **减少动态效果**：每个元素只做透明度淡入，不做错峰位移与缩放。

## `measure`

- **用途**：在进行 DOM 重排、换容器或改尺寸之前，量出元素当前的视口矩形 `{ x, y, w, h }` 与圆角 `radius`，交由 `flip()` 做共享元素变形。
- **参数**：
  - `el`（`Element`）：待测量的元素。
  - 返回 `{ x: number, y: number, w: number, h: number, radius: string }`。
- **最小例子**：
  ```js
  import { measure, flip } from "./motion-kit.js";
  const first = measure(card);
  card.classList.add("is-expanded");
  await flip(card, first);
  ```
- **减少动态效果**：纯读取函数，不受影响。

## `flip`

- **用途**：共享元素与组件内一镜到底的最小单位（First-Last-Invert-Play）。让 `el` 从 `first` 的位置、大小和圆角，平滑变形到它当前在文档流中的新位置和大小。内置跨纵横比防拉伸护栏：当大容器（非小图标或纯装饰细条）前后纵横比畸变系数 `max(sx/sy, sy/sx) > 1.25` 且未传 `allowDistort: true` 时，自动改用中心位移 + 等比微缩 `scale(0.96→1)` + 按尺寸差计算的 `clip-path: inset(...)`，确保内部文字、图片与 `<iframe>` 纵横比恒为 1:1 不被压扁拉宽。
- **参数**：
  - `el`（`Element`）：处于新布局位置的目标元素。
  - `first`（`Element | { x, y, w, h, radius }`）：变化前由 `measure()` 记录的快照，或另一个源元素（如列表里的缩略图）。
  - `options.feel`（`string | object`，默认 `"glide"`）：变形手感（同列表补位用 `"glide"`，跨区大图飞行可用 `"flow"`）。
  - `options.radius`（`boolean`，默认 `true`）：是否同步插值 `borderRadius`（防拉伸模式下同步写入 `clip-path` 的 `round` 圆角）。
  - `options.scale`（`boolean`，默认 `true`）：是否缩放尺寸；设为 `false` 时只做位置平移。
  - `options.allowDistort`（`boolean`，默认 `false`）：仅在纯装饰色块确实需要非等比拉伸时显式开启；含文字、图片或 `<iframe>` 的容器切勿开启。
  - 返回 `Promise<Animation | void>`。播完即撤掉动画，元素回到自己的样式，之后再设 `transform`、`transform-origin` 不会被盖住。
- **最小例子**：
  ```js
  import { flip } from "./motion-kit.js";
  detailHero.hidden = false;
  await flip(detailHero, clickedThumb, { feel: "flow" });
  ```
- **减少动态效果**：不做跨位置平移与缩放变形，自动降级为目标元素的短促淡入（`opacity: 0 → 1`，`feel.out`）。

## `morphClip`

- **用途**：连续形变——用 `clip-path: inset(... round ...)` 让 `el` 的可见区域从 `from`（一个 DOM 元素或 `{ x, y, w, h }` 的屏幕坐标矩形）的位置和圆角，长成 `el` 自身（`reverse: true` 时反过来收拢回 `from`）。用裁切而不是 `scale` 缩放，展开与收回过程中圆角和内部文字不会被拉变形，适合「按钮长成面板」「进度条收成右端的圆」「整页从按钮长出来」。
- **参数**：
  - `el`（`Element`）：处于完整展开尺寸的目标 DOM 元素。
  - `from`（`Element | { x: number, y: number, w: number, h: number }`）：起点元素（如触发按钮）或屏幕矩形。
  - `options.feel`（`string | object`，默认 `"glide"`）：展开时的手感预设；收回（`reverse: true`）时固定用 `feel.exit` 加速曲线，时长自动取该手感的 `50%`。
  - `options.radius`（`number`，默认 `12`）：`el` 完整展开态的圆角像素值。
  - `options.fromRadius`（`number`，默认 `999`）：小形态（起点或收拢终点）的圆角像素值（默认 `999` 即圆形/胶囊）。
  - `options.reverse`（`boolean`，默认 `false`）：为 `true` 时从完整面板收拢回 `from`。
  - 返回 `Promise<Animation>`。
- **最小例子**：
  ```js
  import { morphClip } from "./motion-kit.js";
  panel.hidden = false;
  await morphClip(panel, triggerBtn, { feel: "glide", radius: 14, fromRadius: 999 });
  // 关闭时原路收回触发按钮，速度更快
  await morphClip(panel, triggerBtn, { feel: "glide", radius: 14, fromRadius: 999, reverse: true });
  panel.hidden = true;
  ```
- **减少动态效果**：不做 `clip-path` 裁切动画，自动降级为 `feel.out`（`200ms`）的原位透明度淡入（`0 → 1`）或淡出（`1 → 0`）。

## `countTo`

- **用途**：让数字从 `from` 按三次减速曲线（`1 - (1 - k)^3`，前段快、末位稳步落定）滚动到 `to`，每帧通过 `requestAnimationFrame` 更新 `el.textContent`。
- **参数**：
  - `el`（`Element`）：显示数字的 DOM 元素。
  - `from`（`number`）：起始数值（更新已有指标时传入旧值，不归零重滚）。
  - `to`（`number`）：目标数值。
  - `options.duration`（`number`，默认 `480`）：计数总时长（毫秒）。
  - `options.format`（`(v: number) => string`，默认 `(v) => Math.round(v).toLocaleString()`）：数值格式化函数（可定制小数位、货币符号或单位）。
  - 返回 `Promise<void>`，滚到终值时 resolve。
- **最小例子**：
  ```js
  import { countTo } from "./motion-kit.js";
  await countTo(balanceEl, 1280, 1640, { duration: 480, format: (v) => `¥${Math.round(v).toLocaleString()}` });
  ```
- **减少动态效果**：不逐帧跳字，立即将 `el.textContent` 设为 `format(to)` 并 resolve。

## `scrub`

- **用途**：驱动粘性滚动区（外层高 `section`、内层一屏 `sticky`）的一镜到底叙事。将滚动进度 `p`（`0–1`）通过指数阻尼惯性平滑后，每帧调用 `render(p)`。
- **参数**：
  - `section`（`Element`）：提供滚动行程的外层容器（高度须大于 `100vh`）。
  - `render`（`(p: number) => void`）：纯渲染函数，根据 `0–1` 的进度更新舞台样式。
  - `options.follow`（`number`，默认 `0.16`）：每帧追赶目标进度的阻尼系数。
  - `options.still`（`number`，默认 `0.45`）：减少动态效果时定格的静止进度点。
  - 返回 `() => void` 解除滚动与窗口监听的函数。
- **最小例子**：
  ```js
  import { scrub, segment, ease, lerp } from "./motion-kit.js";
  const stop = scrub(document.querySelector("#onetake"), (p) => {
    const t = ease(segment(p, 0.2, 0.6));
    card.style.translate = `0 ${lerp(40, 0, t)}px`;
  });
  ```
- **减少动态效果**：不绑定滚动跟随，初始化时只调用一次 `render(still)` 停在信息最完整的关键帧。

## `drag`

- **用途**：让元素沿一个方向跟手拖动，用于底部面板、列表行左滑、下拉刷新、边缘返回、轮播。它把跟手最容易做错的四件事做完：
  1. **按下即跟**：指针被捕获，手指滑出元素也不丢；元素正在回弹时按住，从当前位置接手，不跳。
  2. **越界有阻力**：超出 `[min, max]` 走橡皮筋（见 [`rubber`](#rubber)），越拉越重。
  3. **按速度投射落点**：松手时用最近 `100ms` 的轨迹算速度（`px/ms`），落点往前投射 `project` 毫秒，再吸附到最近一档。只拖了一小段但快速一甩，也能到下一档。
  4. **速度交接**：吸附动画的弹簧从松手那一刻的速度起步，不从静止起步。
- **参数**：
  - `el`（`Element`）：被拖动的元素，位移写在它的 `translate` 上（不占用 `transform`）。
  - `options.axis`（`"x" | "y"`，默认 `"y"`）：拖动方向。另一个方向仍交给页面滚动（自动给把手设 `touch-action`，已有设置时不覆盖）。
  - `options.min` / `options.max`（`number`，默认 `0`）：允许的位移范围（像素）。两者相等时任何拖动都算越界，适合下拉刷新。
  - `options.snaps`（`number[]`，可选）：松手后可停靠的位置。不传则停在投射落点（夹在范围内），适合带惯性的自由拖动。
  - `options.feel`（`"snap" | "glide" | "flow" | "pop"`，默认 `"glide"`）：吸附用的手感。
  - `options.handle`（`Element`，默认 `el`）：只在把手上起拖，例如面板顶部的横条、页面左边缘的起拖区。
  - `options.project`（`number`，默认 `140`）：投射时长（毫秒）。越大越容易被甩到远处的档位。
  - `options.onMove`（`(pos: number) => void`）：位置每次变化时调用，回弹期间逐帧调用。跟着它走的遮罩、指示器、底下那一页在这里更新。
  - `options.onRelease`（`({ pos, velocity, projected, target }) => number | void`）：松手时调用；返回一个数字可以改写落点（例如下拉过阈值时停在刷新位）。
  - `options.onSettle`（`(pos: number) => void`）：停稳后调用。真正的业务切换（路由返回、标记展开）放这里。
  - 返回 `{ get(), set(value, animate = true), destroy() }`：读当前位置；不用手势直接去某一档（给按钮、键盘和无障碍用）；解除监听。
- **最小例子**：
  ```js
  import { drag } from "./motion-kit.js";
  const sheet = drag(document.querySelector(".sheet"), {
    axis: "y", min: 0, max: 320, snaps: [0, 160, 320],
    handle: document.querySelector(".sheet-handle"),
    onMove: (y) => backdrop.style.opacity = String(1 - y / 320),
    onSettle: (y) => { if (y === 320) closeSheet(); },
  });
  closeButton.addEventListener("click", () => sheet.set(320)); // 手势之外必须有等价的操作入口
  ```
- **减少动态效果**：跟手拖动保留（那是用户自己在动）；松手或调用 `set()` 后直接到位，不播回弹。
- **检查**：`motion_check.mjs` 不会替你拖。给每一档留一个按钮或键盘入口，用 `--action "click:<按钮>"` 检查吸附动画；跟手、越界阻力、轻甩换档和回弹途中接手，用手或真机拖一次确认。

## `rubber`

- **用途**：越界后的橡皮筋换算：越过边界 `over` 像素时，画面上只多走 `rubber(over)` 像素，拉得越远增量越小，最多多走约 `limit` 像素。`drag()` 内部已用；自己写双指缩放、二维画布这类 `drag()` 不覆盖的手势时单独调用。
- **参数**：`over`（`number`，越过边界的像素）、`limit`（`number`，默认 `120`）。
- **最小例子**：
  ```js
  import { rubber } from "./motion-kit.js";
  const shown = raw > max ? max + rubber(raw - max) : raw;
  ```

## `segment`

- **用途**：把全局滚动或时间进度 `p`（`0–1`）截取并归一化到子区间 `[a, b]` 的 `0–1` 局部进度。
- **参数**：`p`（当前总进度）、`a`（起点，如 `0.18`）、`b`（终点，如 `0.40`）。返回夹在 `[0, 1]` 之间的 `number`。
- **最小例子**：
  ```js
  import { segment } from "./motion-kit.js";
  const act2 = segment(p, 0.18, 0.40);
  ```
- **减少动态效果**：纯数学函数，随 `scrub()` 传入的静止进度 `still` 计算定格值。

## `ease`

- **用途**：三次缓入缓出插值函数（`easeInOutCubic`），把 `segment()` 切出的线性局部进度 `t`（`0–1`）转成两端柔和起停的曲线进度。
- **参数**：`t`（`0–1` 的数值）。返回 `0–1` 的 `number`。
- **最小例子**：
  ```js
  import { segment, ease } from "./motion-kit.js";
  const t = ease(segment(p, 0.1, 0.5));
  ```
- **减少动态效果**：纯数学函数，无副作用。

## `lerp`

- **用途**：在数值 `a` 与 `b` 之间按进度 `t`（`0–1`）做线性插值。
- **参数**：`a`（起点值）、`b`（终点值）、`t`（进度）。返回 `a + (b - a) * t`。
- **最小例子**：
  ```js
  import { lerp } from "./motion-kit.js";
  el.style.borderRadius = `${lerp(8, 24, t)}px`;
  ```
- **减少动态效果**：纯数学函数，无副作用。

## `lerpRect`

- **用途**：在两个矩形 `{ x, y, w, h }` 之间按进度 `t`（`0–1`）同步线性插值坐标与宽高，用于滚动一镜到底中浮层主体的连续形变。
- **参数**：`a`（起点矩形）、`b`（终点矩形）、`t`（进度 `0–1`）。返回 `{ x, y, w, h }`。
- **最小例子**：
  ```js
  import { lerpRect } from "./motion-kit.js";
  const r = lerpRect(slotThumb, slotDetail, t);
  Object.assign(floatEl.style, { left: `${r.x}px`, top: `${r.y}px`, width: `${r.w}px`, height: `${r.h}px` });
  ```
- **减少动态效果**：纯数学函数，配合 `scrub()` 时直接算出 `still` 关键帧对应的矩形。
