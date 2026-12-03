# 手势与触控动效

主入口：[patterns.md](patterns.md)。

## 目录

- [下拉刷新](#下拉刷新)
- [列表行左滑露出操作](#列表行左滑露出操作)
- [双指缩放图片](#双指缩放图片)
- [拖拽吸附的底部面板](#拖拽吸附的底部面板)
- [长按出现上下文菜单](#长按出现上下文菜单)
- [边缘返回手势](#边缘返回手势)
- [二维画布拖拽与缩放](#二维画布拖拽与缩放)

## 下拉刷新

- **目的**：反馈和来路。手指越往下拉阻力越大，越过阈值时指示器咔嗒锁定，松手后回弹停在刷新槽位，完成后收拢归零。
- **手感**：跟手时直接写位移，不加过渡；松手回弹到刷新位与收起均用 `glide`，并带上松手那一刻的速度。
- **做法**：列表的合法位置只有 `0`，往下拉全算越界，由 `drag()` 的橡皮筋给阻力（拉得越远越重）。拉过阈值 `40px` 时箭头翻转、文案换成「松手即可刷新」；松手时过了阈值就停在 `34px` 的刷新位，否则弹回 `0`。指示器的透明度和大小直接跟着下拉距离走（`--pull`），不另做过渡。真实页面里只在列表滚到顶（`scrollTop === 0`）时接手，否则交还给滚动。
- **代码**：

```html
<div class="ptr-box" data-state="idle">
  <div class="ptr-stage">
    <div class="ptr-indicator"><span class="ptr-arr">↓</span><span class="ptr-txt">下拉刷新</span></div>
    <div class="ptr-list">
      <div class="ptr-item">今日画廊更新 · 12 件</div>
      <div class="ptr-item">待审动效样板 · 3 件</div>
    </div>
  </div>
  <button class="ptr-sim" type="button">不用手势，直接刷新</button>
</div>
```

```css
.ptr-box { width: 280px; }
.ptr-stage { position: relative; height: 118px; margin-bottom: 10px; border: 1px solid #e4e4e7; border-radius: 12px; background: #f4f4f5; overflow: hidden; }
.ptr-indicator { position: absolute; inset-inline: 0; top: 10px; display: flex; justify-content: center; align-items: center; gap: 6px; font-size: 12px; color: #52525b; opacity: var(--pull, 0); scale: calc(0.92 + 0.08 * var(--pull, 0)); }
.ptr-arr { display: inline-block; transition: rotate var(--spring-snap-duration) var(--spring-snap); }
.ptr-list { position: relative; z-index: 1; height: 100%; padding: 10px; background: #fff; display: grid; gap: 6px; align-content: start; cursor: grab; user-select: none; }
.ptr-item { padding: 8px 10px; border: 1px solid #e4e4e7; border-radius: 8px; font-size: 12px; }
.ptr-box[data-state="armed"] .ptr-arr, .ptr-box[data-state="loading"] .ptr-arr { rotate: 180deg; }
.ptr-sim { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ptr-sim:active { scale: 0.97; }
@media (prefers-reduced-motion: reduce) { .ptr-arr { transition: none; } }
```

```js
import { drag } from "./motion-kit.js";

document.querySelectorAll('.ptr-box').forEach((box) => {
  const txt = box.querySelector('.ptr-txt');
  const THRESHOLD = 40, REST = 34;
  let busy = false;
  const show = (state, text) => { box.dataset.state = state; txt.textContent = text; };
  const done = () => { busy = false; show('idle', '下拉刷新'); ctl.set(0); };
  const start = () => { busy = true; show('loading', '正在同步最新样板…'); setTimeout(done, 900); }; // 换成真实请求结束时调用 done
  const ctl = drag(box.querySelector('.ptr-list'), {
    axis: 'y', min: 0, max: 0, snaps: [0], // 合法位置只有 0，往下拉自带橡皮筋阻力
    onMove: (y) => {
      box.style.setProperty('--pull', Math.min(1, Math.max(0, y / THRESHOLD)).toFixed(3));
      if (!busy) show(y >= THRESHOLD ? 'armed' : 'idle', y >= THRESHOLD ? '松手即可刷新' : '下拉刷新');
    },
    onRelease: ({ pos }) => {
      if (busy) return REST;
      if (pos < THRESHOLD) return 0;
      start();
      return REST;
    },
  });
  box.querySelector('.ptr-sim').addEventListener('click', () => { if (!busy) { start(); ctl.set(REST); } });
});
```

- **常见错法**：下拉时没有阻尼，手指拉多少像素列表就掉下来多少像素，像脱轨一样；松手后直接硬跳回顶部，不留刷新停顿位；用按钮或定时器「模拟」下拉，真用手拉时没有任何跟手。
- **减少动态效果**：跟手下拉保留（那是用户自己在动）；松手后直接到刷新位，完成后直接归零，不播回弹。
- **检查**：`--action "click:.ptr-sim"`。逐帧图里列表下移、指示器露出，再收拢归零；录逐帧图时动画被放慢而定时器不会，停在刷新位的那一段会被压短，要看停顿加 `--timeline 2500@.ptr-box` 按真实时间录。跟手和橡皮筋用手或真机拖一次确认：越拉越重，过阈值箭头翻转，没过阈值松手弹回。

## 列表行左滑露出操作

- **目的**：来路和反馈。行内容随手指向左推开，底下藏着的归档与删除按钮顺势露出来并跟上轻微缩放。
- **手感**：跟手时直接写位移；松手吸附到展开位（`-116px`）或收起位（`0px`）用 `snap`，带上松手速度。
- **做法**：操作区固定钉在行底右侧，前景行由 `drag()` 沿横向拖动，范围 `[-116, 0]`，两头越界带橡皮筋。松手时不看「过没过半」，看按速度投射出去的落点离哪一档近：轻轻一甩就能开合。后层按钮的大小和透明度直接跟着露出比例走（`--reveal`）。同一时间只展开一行，按下另一行时先收起已展开的。点击和键盘回车同样能开合。
- **代码**：

```html
<div class="swipe-row" data-open="false">
  <div class="swipe-actions" aria-hidden="true">
    <button class="sw-act is-arch" type="button">归档</button>
    <button class="sw-act is-del" type="button">删除</button>
  </div>
  <button class="swipe-front" type="button">
    <span>动效评审清单 · v2.4</span>
    <small>左滑或点击露出操作 ◂</small>
  </button>
</div>
```

```css
.swipe-row { position: relative; width: 280px; height: 48px; border: 1px solid #e4e4e7; border-radius: 10px; background: #18181b; overflow: hidden; }
.swipe-actions { position: absolute; inset: 0 0 0 auto; width: 116px; display: grid; grid-template-columns: 1fr 1fr; }
.sw-act { border: 0; font: inherit; font-size: 12px; color: #fff; cursor: pointer; scale: calc(0.92 + 0.08 * var(--reveal, 0)); opacity: calc(0.6 + 0.4 * var(--reveal, 0)); }
.sw-act.is-arch { background: #3f3f46; }
.sw-act.is-del { background: #dc2626; }
.swipe-front { position: relative; z-index: 1; display: flex; align-items: center; justify-content: space-between; width: 100%; height: 100%; padding: 0 12px; border: 0; background: #fff; font: inherit; font-size: 13px; cursor: grab; user-select: none; }
.swipe-front small { color: #71717a; font-size: 11px; }
```

```js
import { drag } from "./motion-kit.js";

const OPEN = -116;
const rows = [];
document.querySelectorAll('.swipe-row').forEach((row) => {
  const front = row.querySelector('.swipe-front');
  const ctl = drag(front, {
    axis: 'x', min: OPEN, max: 0, snaps: [OPEN, 0], feel: 'snap',
    onMove: (x) => row.style.setProperty('--reveal', Math.min(1, Math.max(0, x / OPEN)).toFixed(3)),
    onSettle: (x) => { row.dataset.open = x === OPEN; },
  });
  rows.push(ctl);
  front.addEventListener('pointerdown', () => rows.forEach((other) => { if (other !== ctl && other.get() !== 0) other.set(0); }));
  front.addEventListener('click', () => ctl.set(ctl.get() === OPEN ? 0 : OPEN)); // 拖动过的那次点击已被 drag() 吃掉，不会误触
});
```

- **常见错法**：只按松手时的位置是否过半来判断，快速一甩却被弹回去；同时展开列表里的七八行却不自动收起上一行；用 `margin-left` 推前景层导致每一帧重排；只能点击切换，手指拖不动。
- **减少动态效果**：跟手拖动保留；松手后前景层直接到 `-116px` 或 `0`，不播回弹。也可以直接在行右侧常驻显示操作图标。
- **检查**：`--action "click:.swipe-front"`。逐帧图里白色前景行干脆左移露出后方双色操作块，再次点击顺滑归位；跟手、越界阻力和轻甩开合用手或真机拖一次确认。

## 双指缩放图片

- **目的**：反馈和来路。以双指中心（或双击触点）为原点放大看清细节，松手越界时带着弹性回落到合法倍率范围 `[1, 2.5]`。
- **手感**：跟手捏合时直驱 `scale` 与 `translate`，不加过渡；松手越界回弹或双击切换倍率用 `glide`。
- **做法**：`transform-origin` 固定在左上角，焦点全部折算进位移：以视口内一点为焦点从旧倍率缩放到新倍率时，`位移 = 焦点 - (焦点 - 旧位移) × 新倍率 / 旧倍率`，焦点下的内容就钉在手指下不动。两根手指的距离比决定倍率，中点决定焦点；超出 `[1, 2.5]` 时用橡皮筋给阻力，松手弹回边界。放大后单指可以平移，松手时把位移夹回去，不露出图片外面的底色。双击在 `1×` 与 `1.85×` 之间切换，触控板捏合（带 `ctrlKey` 的滚轮事件）同样生效。
- **代码**：

```html
<div class="pinch-box" data-zoom="false">
  <div class="pinch-viewport">
    <div class="pinch-art"><span class="pinch-badge">双指捏合 · 双击放大</span></div>
  </div>
  <button class="pinch-btn" type="button">放大 / 还原</button>
</div>
```

```css
.pinch-box { width: 280px; }
.pinch-viewport { position: relative; height: 124px; margin-bottom: 10px; border-radius: 12px; overflow: hidden; border: 1px solid #e4e4e7; background: #18181b; touch-action: none; cursor: zoom-in; }
.pinch-box[data-zoom="true"] .pinch-viewport { cursor: grab; }
.pinch-art { width: 100%; height: 100%; background: radial-gradient(circle at 58% 42%, #d6c3a5 0%, #5b7065 48%, #1f2a24 100%); display: grid; place-items: center; transform-origin: 0 0; user-select: none; transition: scale var(--spring-glide-duration) var(--spring-glide), translate var(--spring-glide-duration) var(--spring-glide); }
.pinch-art.is-live { transition: none; }
.pinch-badge { padding: 3px 9px; border-radius: 999px; background: rgba(24,24,27,.68); color: #fff; font-size: 11px; }
.pinch-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.pinch-btn:active { scale: 0.97; }
@media (prefers-reduced-motion: reduce) { .pinch-art { transition: none; } }
```

```js
import { rubber } from "./motion-kit.js";

document.querySelectorAll('.pinch-box').forEach((box) => {
  const view = box.querySelector('.pinch-viewport'), art = box.querySelector('.pinch-art');
  const MIN = 1, MAX = 2.5, DOUBLE = 1.85;
  let scale = 1, x = 0, y = 0, base = null;
  const pts = new Map();
  const local = (e) => { const r = view.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };
  const dist = () => { const [a, b] = [...pts.values()]; return Math.hypot(a.x - b.x, a.y - b.y) || 1; };
  // live 为真：手指还在屏幕上，直接写样式；为假：松手或点按钮，用 glide 过渡到位
  const apply = (live) => { art.classList.toggle('is-live', live); art.style.scale = String(scale); art.style.translate = `${x}px ${y}px`; box.dataset.zoom = scale > 1.01; };
  // 以 (px, py) 为焦点缩放到 next：焦点下的内容不动
  const zoomAt = (px, py, next) => { const k = next / scale; x = px - (px - x) * k; y = py - (py - y) * k; scale = next; };
  const settle = () => {
    const w = view.clientWidth, h = view.clientHeight;
    if (scale < MIN) zoomAt(w / 2, h / 2, MIN);
    if (scale > MAX) zoomAt(w / 2, h / 2, MAX);
    x = Math.min(0, Math.max(w - w * scale, x));
    y = Math.min(0, Math.max(h - h * scale, y));
    apply(false);
  };
  view.addEventListener('pointerdown', (e) => {
    try { view.setPointerCapture(e.pointerId); } catch { /* 指针已抬起 */ }
    pts.set(e.pointerId, local(e));
    // 第二根手指落下的那一刻记下指距和倍率作基准；等到第一次移动再记，会漏掉先动的那根手指走过的距离
    base = pts.size === 2 ? { dist: dist(), scale } : null;
  });
  view.addEventListener('pointermove', (e) => {
    if (!pts.has(e.pointerId)) return;
    const prev = pts.get(e.pointerId), now = local(e);
    pts.set(e.pointerId, now);
    if (pts.size === 1 && scale > 1) { x += now.x - prev.x; y += now.y - prev.y; apply(true); } // 放大后单指平移
    if (pts.size === 2 && base) {
      const [a, b] = [...pts.values()];
      let next = (base.scale * dist()) / base.dist;
      if (next < MIN) next = MIN - rubber((MIN - next) * 100, 40) / 100;      // 捏过头有阻力
      else if (next > MAX) next = MAX + rubber((next - MAX) * 100, 60) / 100;
      zoomAt((a.x + b.x) / 2, (a.y + b.y) / 2, next);
      apply(true);
    }
  });
  ['pointerup', 'pointercancel'].forEach((type) => view.addEventListener(type, (e) => {
    if (!pts.delete(e.pointerId)) return;
    base = null;
    if (!pts.size) settle();
  }));
  const toggle = (px, py) => { if (scale > 1.01) { scale = 1; x = 0; y = 0; } else zoomAt(px, py, DOUBLE); settle(); };
  view.addEventListener('dblclick', (e) => { const p = local(e); toggle(p.x, p.y); });
  view.addEventListener('wheel', (e) => {       // 触控板捏合
    if (!e.ctrlKey) return;
    e.preventDefault();
    const p = local(e);
    zoomAt(p.x, p.y, Math.min(MAX, Math.max(MIN, scale * Math.exp(-e.deltaY * 0.01))));
    settle();
  }, { passive: false });
  box.querySelector('.pinch-btn').addEventListener('click', () => toggle(view.clientWidth * 0.58, view.clientHeight * 0.42));
});
```

- **常见错法**：缩放原点死锁在左上角 `0 0` 或正中心，放大后用户想看的那块区域反而飞出了屏幕外；松手后没有任何边界回弹，图片缩成邮票大小留在角落；放大后拖到露出图片外面的底色；只做了双击切换，两根手指捏不动。
- **减少动态效果**：跟手捏合保留；松手、双击和点按钮都直接到目标倍率与位移，不做过渡。
- **检查**：`--action "click:.pinch-btn"`。逐帧图里画布围绕焦点平滑放大到 `1.85` 倍，再次点击顺滑收拢回全图。捏合要在触屏或触控板上确认：焦点钉在两指中间；捏到比 `1×` 还小或比 `2.5×` 还大时越来越重，松手弹回。

## 拖拽吸附的底部面板

- **目的**：来路和反馈。面板跟手上下滑动，松手时同时看**当前位置**和**甩动速度**，干脆吸附到「半屏预览」「全屏展开」或「收起」三档之一。
- **手感**：跟手时直接写位移；松手吸附用 `glide`，弹簧从松手那一刻的速度起步，不从静止起步。
- **做法**：只点按钮开合、不需要拖的面板用 [底部面板与抽屉](patterns-transition.md#底部面板与抽屉)，两种写法不混用在同一个面板上。设三档吸附位（全开 `0px`、半屏 `56px`、低位 `98px`），交给 `drag()`：
  - **跟手**：按下即跟，指针被捕获，手指滑出面板也不丢；面板正在回弹时按住，从当前位置接手，不跳。
  - **越界**：拉过最高或最低一档带橡皮筋阻力，越拉越重。
  - **投射**：松手时用最近 `100ms` 的轨迹算速度（`px/ms`），预测落点 `projected = 当前位置 + 速度 × 140`，吸附到离预测落点最近的一档。哪怕只往下拉了 `18px`，快速一甩也直接落到下一档。
  - **速度交接**：吸附动画的弹簧带着松手速度起步，甩得快就走得快，手和动画之间没有顿一下。
- **代码**：

```html
<div class="snap-sheet">
  <div class="ss-stage">
    <div class="ss-backdrop">地图底图 · 3 处写生点</div>
    <div class="ss-card">
      <div class="ss-handle"></div>
      <div class="ss-title">当前档位：<b class="ss-label">半屏预览</b></div>
    </div>
  </div>
  <div class="ss-controls">
    <button class="ss-flick-up" type="button">展开到全屏</button>
    <button class="ss-flick-down" type="button">收到底部</button>
  </div>
</div>
```

```css
.snap-sheet { width: 280px; }
.ss-stage { position: relative; height: 148px; margin-bottom: 10px; border: 1px solid #e4e4e7; border-radius: 12px; background: #e4e4e7; overflow: hidden; }
.ss-backdrop { padding: 12px; font-size: 12px; color: #52525b; }
.ss-card { position: absolute; inset: 14px 0 -120px; padding: 8px 14px; border-radius: 14px 14px 0 0; background: #fff; box-shadow: 0 -6px 20px rgba(0,0,0,.08); cursor: grab; user-select: none; touch-action: none; }
.ss-handle { width: 32px; height: 4px; margin: 0 auto 8px; border-radius: 99px; background: #d4d4d8; }
.ss-title { font-size: 12px; color: #18181b; }
.ss-controls { display: flex; gap: 8px; }
.ss-controls button { padding: 7px 12px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ss-controls button:active { scale: 0.96; }
```

```js
import { drag } from "./motion-kit.js";

document.querySelectorAll('.snap-sheet').forEach((sheet) => {
  const label = sheet.querySelector('.ss-label');
  const DETENTS = [[0, '全屏展开'], [56, '半屏预览'], [98, '底部折叠']];
  const ctl = drag(sheet.querySelector('.ss-card'), {
    axis: 'y', min: 0, max: 98, snaps: DETENTS.map(([y]) => y),
    onSettle: (y) => { label.textContent = DETENTS.find(([at]) => at === y)?.[1] ?? ''; },
  });
  ctl.set(56, false); // 初始停在半屏，不播动画
  sheet.querySelector('.ss-flick-up').addEventListener('click', () => ctl.set(0));   // 不用手势也能到每一档
  sheet.querySelector('.ss-flick-down').addEventListener('click', () => ctl.set(98));
});
```

- **常见错法**：只按松手那一刻的绝对坐标是否过半来判断，用户快速往下甩一下因为位移没过半又被弹回顶部，手感极其死板；松手后动画从静止起步，手和面板之间顿一下；用按钮「模拟」上甩下甩，真用手拖时面板不动；面板底下没有多出来的一截，越界上拉时露出背后的底图（示例里 `inset` 底边留了 `-120px`）。
- **减少动态效果**：跟手拖动保留；松手后面板直接到目标档位，不播回弹。
- **检查**：`--action "click:.ss-flick-up" --action "click:.ss-flick-down"`。逐帧图里面板顺滑升至全开位，再干脆落到底部折叠档。跟手部分用手或真机确认四件事：按下即跟；拉过头越来越重；只拉一小段但快速一甩能到下一档；回弹途中按住不跳。

## 长按出现上下文菜单

- **目的**：反馈和来路。长按蓄力阶段目标卡片微微内缩，满 `380ms` 触发一刻卡片轻弹浮起、菜单紧贴卡片边缘展开。
- **手感**：蓄力内缩用 `380ms --ease-out`；触发弹出菜单用 `--ease-out` `200ms`；取消收起用 `--ease-exit` `130ms`。
- **做法**：按下开始计时，卡片从 `scale: 1` 缓缩到 `0.96` 提示正在识别长按；按满 `380ms` 那一下卡片弹到 `1.02` 并加上投影，菜单以 `transform-origin: top left` 从 `scale: 0.95; opacity: 0; translate: 0 -4px` 展开。计时期间松手、手指移开超过 `8px`（用户其实是想滚动）或指针被系统收走，立即取消并弹回。长按不是唯一入口：右键和键盘菜单键走 `contextmenu`，键盘回车、空格直接开合，按 `Escape` 或点菜单外面关闭。
- **代码**：

```html
<div class="ctx-stage" data-open="false">
  <button class="ctx-card" type="button" aria-haspopup="menu">
    <strong>长按呼出操作菜单</strong>
    <span>按住不放，或用右键、回车</span>
  </button>
  <div class="ctx-menu" role="menu">
    <div class="ctx-item" role="menuitem">置顶此画作</div>
    <div class="ctx-item" role="menuitem">复制分享链接</div>
  </div>
</div>
```

```css
.ctx-stage { position: relative; width: 280px; }
.ctx-card { display: grid; gap: 2px; width: 100%; padding: 12px 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; font: inherit; text-align: left; cursor: pointer; scale: 1; user-select: none; -webkit-touch-callout: none; transition: scale var(--spring-snap-duration) var(--spring-snap), box-shadow 200ms var(--ease-out); }
.ctx-card strong { font-size: 13px; }
.ctx-card span { font-size: 11px; color: #71717a; }
.ctx-stage[data-state="charging"] .ctx-card { scale: 0.96; transition: scale 380ms var(--ease-out); }
.ctx-stage[data-open="true"] .ctx-card { scale: 1.02; box-shadow: 0 12px 24px rgba(0,0,0,.1); }
.ctx-menu { margin-top: 6px; width: 180px; padding: 4px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; box-shadow: 0 12px 28px rgba(0,0,0,.12); transform-origin: top left; opacity: 0; scale: 0.95; translate: 0 -4px; visibility: hidden; pointer-events: none; transition: opacity 130ms var(--ease-exit), scale 130ms var(--ease-exit), translate 130ms var(--ease-exit), visibility 0s 130ms; }
.ctx-stage[data-open="true"] .ctx-menu { opacity: 1; scale: 1; translate: 0 0; visibility: visible; pointer-events: auto; transition: opacity 180ms var(--ease-out), scale 200ms var(--ease-out), translate 200ms var(--ease-out), visibility 0s; }
.ctx-item { padding: 7px 10px; border-radius: 7px; font-size: 12px; }
@media (prefers-reduced-motion: reduce) { .ctx-card, .ctx-stage[data-state="charging"] .ctx-card, .ctx-stage[data-open="true"] .ctx-card, .ctx-menu { scale: 1; translate: 0 0; transition: opacity 120ms var(--ease-out); } }
```

```js
document.querySelectorAll('.ctx-stage').forEach((stage) => {
  const card = stage.querySelector('.ctx-card');
  const HOLD = 380, SLOP = 8;
  let timer = 0, start = null, fired = false;
  const open = (value) => { stage.dataset.open = value; stage.dataset.state = 'idle'; };
  const cancel = () => { clearTimeout(timer); start = null; if (stage.dataset.state === 'charging') stage.dataset.state = 'idle'; };
  card.addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    fired = false;
    if (stage.dataset.open === 'true') return;
    start = { x: e.clientX, y: e.clientY };
    stage.dataset.state = 'charging';
    timer = setTimeout(() => { fired = true; open(true); navigator.vibrate?.(10); }, HOLD);
  });
  card.addEventListener('pointermove', (e) => { if (start && Math.hypot(e.clientX - start.x, e.clientY - start.y) > SLOP) cancel(); });
  ['pointerup', 'pointerleave', 'pointercancel'].forEach((type) => card.addEventListener(type, cancel));
  card.addEventListener('contextmenu', (e) => { e.preventDefault(); cancel(); open(true); }); // 右键、键盘菜单键
  card.addEventListener('click', (e) => {
    if (fired) { fired = false; return; }                        // 长按触发后松手的那一下不算点击
    if (e.detail === 0) open(stage.dataset.open !== 'true');     // 键盘回车、空格：直接开合
    else if (stage.dataset.open === 'true') open(false);
  });
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && stage.dataset.open === 'true') { open(false); card.focus(); } });
  addEventListener('pointerdown', (e) => { if (!stage.contains(e.target)) open(false); });
});
```

- **常见错法**：长按那 400ms 里界面纹丝不动，用户以为没按住就松手了；菜单从 `scale(0)` 弹出来；手指稍微一动想滚动页面，菜单却弹了出来；只有长按一个入口，键盘和鼠标用户打不开；用点击切换来「模拟」长按。
- **减少动态效果**：卡片不做缩放蓄力，菜单直接淡入显示。
- **检查**：`--action "click:.ctx-card"`（检查器的点击会按住一小会儿，够触发长按）。逐帧图里卡片先下压内缩，随即微抬浮起并在下沿展开操作菜单。用手再确认两件事：没按满就松手会弹回、不出菜单；按住后移开手指会取消。

## 边缘返回手势

- **目的**：来路。从左边缘右滑时，当前详情页随手指往右推开，底下被遮住的上一页从左侧微偏处同步浮现，松手过半或向右一甩即完成返回。
- **手感**：跟手时直接写位移；松手完成返回或取消回弹均用 `glide`，带上松手速度。
- **做法**：左边缘留一条 `24px` 宽的起拖区，只有从这里按下才接手，不抢页面里的横向滑动。前景页由 `drag()` 沿横向拖动，范围 `[0, 页宽]`；底层列表页的位移、大小和透明度直接跟着返回进度走（`--back`，视差系数约 `0.25`），前景左缘带一道柔和阴影标明层级关系。松手时按速度投射落点决定返回还是取消：往回一甩就取消，哪怕已经拖过半。
- **代码**：

```html
<div class="edge-back" data-back="false">
  <div class="eb-viewport">
    <div class="eb-under">上一页 · 作品列表</div>
    <div class="eb-front">当前详情页 · 从左边缘向右滑 →</div>
    <div class="eb-edge" aria-hidden="true"></div>
  </div>
  <button class="eb-btn" type="button">返回 / 再进入</button>
</div>
```

```css
.edge-back { width: 280px; }
.eb-viewport { position: relative; height: 108px; margin-bottom: 10px; border: 1px solid #e4e4e7; border-radius: 12px; overflow: hidden; background: #18181b; }
.eb-under, .eb-front { position: absolute; inset: 0; display: grid; place-items: center; font-size: 13px; }
.eb-under { background: #f4f4f5; color: #52525b; translate: calc(-24% * (1 - var(--back, 0))) 0; scale: calc(0.97 + 0.03 * var(--back, 0)); opacity: calc(0.75 + 0.25 * var(--back, 0)); }
.eb-front { background: #fff; color: #18181b; box-shadow: -8px 0 24px rgba(0,0,0,.14); user-select: none; }
.eb-edge { position: absolute; inset: 0 auto 0 0; width: 24px; z-index: 2; cursor: grab; touch-action: none; }
.eb-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.eb-btn:active { scale: 0.97; }
```

```js
import { drag } from "./motion-kit.js";

document.querySelectorAll('.edge-back').forEach((box) => {
  const width = box.querySelector('.eb-viewport').clientWidth; // 页宽变化时（旋转、缩放窗口）重新创建
  const ctl = drag(box.querySelector('.eb-front'), {
    axis: 'x', min: 0, max: width, snaps: [0, width], handle: box.querySelector('.eb-edge'),
    onMove: (x) => box.style.setProperty('--back', Math.min(1, Math.max(0, x / width)).toFixed(3)),
    onSettle: (x) => { box.dataset.back = x > 0; }, // 到这里再真正切换路由，不等也不抢
  });
  box.querySelector('.eb-btn').addEventListener('click', () => ctl.set(ctl.get() > 0 ? 0 : width));
});
```

- **常见错法**：右滑时底下是一片死黑或空白，松手后才突然渲染上一页；两层按 1:1 同速生硬平移，分不清谁压在谁上面；整页都能起拖，和页面里的横向轮播、左滑操作打架；只做了点按钮返回的过渡，手指滑不动。
- **减少动态效果**：跟手拖动保留；松手或点按钮后直接完成或取消，不播推拉回弹。
- **检查**：`--action "click:.eb-btn"`。逐帧图里前景白卡向右滑出屏幕，后方灰底列表页同步从微偏微缩处升回全屏。跟手部分用手或真机从左边缘拖一次：底下那页全程跟着走；拖过半再往回一甩能取消。

## 二维画布拖拽与缩放

- **目的**：来路和反馈。在无限白板、灵感画廊或节点关系图里，按住画布可任意二维平移，松手后顺着脱手速度滑一段再停稳，点击聚焦或「归位」用 `glide` 顺滑到位。
- **何时用 / 何时不该用**：用于自由白板、情绪板画廊（Codrops Infinite Canvas 类）、架构拓扑图；普通文档或电商商品列表绝不做成二维拖拽画布，避免用户迷失方向。必须始终在角落固定一颗「归位」按钮。
- **手感与具体数值**：拖拽期间 `1:1` 直连指针；软边界横向 `±80px`、纵向 `±45px`，拖过边界带橡皮筋阻力；松手时把落点按脱手速度往前投射 `140ms`、夹回边界内，用 `glide`（`497ms` 无过冲）滑过去；聚焦时放大到 `1.14`，归位回到 `1`。
- **做法**：外层视口设 `overflow: hidden; touch-action: none`，内层画布平面 `.pan-plane` 只动 `translate` 与 `scale`。终点状态始终写在内联样式上，过渡动画只负责从当前画面走到那里，播完不留痕；所以滑行途中再按住能从当前位置接手，开了「减少动态效果」也照样到位。提供「移至节点 B」与「归位」按钮，兼顾键盘和无拖拽测试。
- **代码**：

```html
<div class="pan-canvas">
  <div class="pan-toolbar">
    <span class="pan-coords">坐标 (0, 0) · 100%</span>
    <div class="pan-actions">
      <button class="pan-focus" type="button">移至节点 B</button>
      <button class="pan-reset" type="button">归位</button>
    </div>
  </div>
  <div class="pan-viewport">
    <div class="pan-plane">
      <div class="pan-node n-a">节点 A · 入口体检</div>
      <div class="pan-node n-b">节点 B · 逐帧慢放</div>
      <div class="pan-node n-c">节点 C · 计划验收</div>
    </div>
  </div>
</div>
```

```css
.pan-canvas { width: 290px; padding: 12px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; }
.pan-toolbar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; font-size: 12px; }
.pan-coords { font-variant-numeric: tabular-nums; color: #71717a; }
.pan-actions { display: flex; gap: 4px; }
.pan-focus, .pan-reset { padding: 4px 9px; border: 1px solid #d4d4d8; border-radius: 6px; background: #faf8f1; color: #18181b; font: inherit; font-size: 11.5px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.pan-focus:active, .pan-reset:active { scale: 0.95; }
.pan-viewport { position: relative; height: 124px; border-radius: 9px; background: radial-gradient(#d4d4d8 1px, transparent 1px) 0 0 / 16px 16px #faf8f1; overflow: hidden; cursor: grab; touch-action: none; user-select: none; }
.pan-plane { position: absolute; inset: -40px; display: flex; align-items: center; justify-content: center; gap: 14px; }
.pan-node { padding: 8px 11px; border-radius: 8px; background: #18221e; color: #faf8f1; font-size: 11.5px; white-space: nowrap; box-shadow: 0 4px 12px rgba(0,0,0,.12); }
.pan-node.n-b { background: #3e5a4b; }
```

```js
import { feel, reduced, rubber } from "./motion-kit.js";

document.querySelectorAll('.pan-canvas').forEach((box) => {
  const vp = box.querySelector('.pan-viewport');
  const plane = box.querySelector('.pan-plane');
  const coords = box.querySelector('.pan-coords');
  const LIMIT = { x: 80, y: 45 }, PROJECT = 140;
  let x = 0, y = 0, s = 1, grab = null, samples = [];
  const write = () => {
    plane.style.translate = `${x}px ${y}px`;
    plane.style.scale = String(s);
    coords.textContent = `坐标 (${Math.round(x)}, ${Math.round(y)}) · ${Math.round(s * 100)}%`;
  };
  // 画面上此刻的位置和倍率（滑行途中也读得到）
  const shown = () => {
    const cs = getComputedStyle(plane);
    const [tx = '0', ty = '0'] = cs.translate === 'none' ? [] : cs.translate.split(' ');
    return { x: parseFloat(tx) || 0, y: parseFloat(ty) || 0, s: cs.scale === 'none' ? 1 : parseFloat(cs.scale) };
  };
  const stop = () => plane.getAnimations().forEach((a) => a.cancel());
  // 终点先写进内联样式，再从当前画面过渡过去；动画不留在元素上
  const go = (nx, ny, ns = s) => {
    const from = shown();
    stop();
    x = nx; y = ny; s = ns;
    write();
    if (reduced()) return;
    plane.animate([{ translate: `${from.x}px ${from.y}px`, scale: String(from.s) }, { translate: `${x}px ${y}px`, scale: String(s) }], { duration: feel.glide.duration, easing: feel.glide.easing });
  };
  const soft = (v, limit) => (v < -limit ? -limit - rubber(-limit - v, 60) : v > limit ? limit + rubber(v - limit, 60) : v);
  const clamp = (v, limit) => Math.max(-limit, Math.min(limit, v));
  box.querySelector('.pan-focus').addEventListener('click', () => go(-48, -14, 1.14));
  box.querySelector('.pan-reset').addEventListener('click', () => go(0, 0, 1));
  vp.addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    const now = shown();
    stop();
    x = now.x; y = now.y; s = now.s;
    write();
    grab = { id: e.pointerId, px: e.clientX - x, py: e.clientY - y };
    samples = [{ t: e.timeStamp, x: e.clientX, y: e.clientY }];
    try { vp.setPointerCapture(e.pointerId); } catch { /* 指针已抬起 */ }
  });
  vp.addEventListener('pointermove', (e) => {
    if (!grab || e.pointerId !== grab.id) return;
    x = soft(e.clientX - grab.px, LIMIT.x);
    y = soft(e.clientY - grab.py, LIMIT.y);
    write();
    samples.push({ t: e.timeStamp, x: e.clientX, y: e.clientY });
    while (samples.length > 2 && e.timeStamp - samples[0].t > 100) samples.shift();
  });
  ['pointerup', 'pointercancel'].forEach((type) => vp.addEventListener(type, (e) => {
    if (!grab || e.pointerId !== grab.id) return;
    grab = null;
    const first = samples[0], last = samples[samples.length - 1], dt = last.t - first.t;
    const moving = dt > 0 && e.timeStamp - last.t < 80; // 停住再松手就没有速度
    const vx = moving ? (last.x - first.x) / dt : 0, vy = moving ? (last.y - first.y) / dt : 0;
    go(clamp(x + vx * PROJECT, LIMIT.x), clamp(y + vy * PROJECT, LIMIT.y));
  }));
});
```

- **常见错法**：没有设软边界和「归位」按钮，用户一拖把所有节点甩出屏幕再也找不回来；拖拽期间没关过渡，画布像粘了橡皮糖一样迟滞；松手就原地死停，没有顺着手势滑出去的那一段；聚焦动画停在最后一帧留在元素上，之后怎么拖都不动。
- **减少动态效果**：跟手拖动保留；松手、聚焦和归位都直接切换到目标位置与倍率，不播滑行和缩放。
- **检查**：`--action "click:.pan-focus" --action "click:.pan-reset"`。逐帧图里画布平面带着网格节点向左上平滑推进并放大到 114%，点归位后无过冲回到 `(0, 0)`。用手再确认：聚焦之后还能拖；拖过边界越来越重；快速一甩会多滑一段再停。
