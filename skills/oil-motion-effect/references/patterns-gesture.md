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
- **手感**：跟手拖拽时 `transition: none` 并乘阻尼系数 `0.45`；松手回弹到刷新位与收起均用 `glide`。
- **做法**：拖拽位移 `dy` 换算成橡胶阻尼 `offset = Math.min(84, dy * 0.45)`；拉过阈值 `52px` 时刷新箭头翻转 `180deg`；松手后列表用 `--spring-glide` 回弹停在 `translate: 0 44px`，刷新完再滑回 `0 0`。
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
  <button class="ptr-sim" type="button">模拟下拉刷新</button>
</div>
```

```css
.ptr-box { width: 280px; }
.ptr-stage { position: relative; height: 118px; margin-bottom: 10px; border: 1px solid #e4e4e7; border-radius: 12px; background: #f4f4f5; overflow: hidden; }
.ptr-indicator { position: absolute; inset-inline: 0; top: 10px; display: flex; justify-content: center; align-items: center; gap: 6px; font-size: 12px; color: #52525b; opacity: 0; scale: 0.92; transition: opacity 180ms var(--ease-out), scale var(--spring-snap-duration) var(--spring-snap); }
.ptr-arr { display: inline-block; transition: rotate var(--spring-snap-duration) var(--spring-snap); }
.ptr-list { position: relative; z-index: 1; height: 100%; padding: 10px; background: #fff; display: grid; gap: 6px; align-content: start; translate: 0 0; transition: translate var(--spring-glide-duration) var(--spring-glide); }
.ptr-item { padding: 8px 10px; border: 1px solid #e4e4e7; border-radius: 8px; font-size: 12px; }
.ptr-box[data-state="pull"] .ptr-list { translate: 0 62px; }
.ptr-box[data-state="pull"] .ptr-indicator { opacity: 1; scale: 1; }
.ptr-box[data-state="pull"] .ptr-arr { rotate: 180deg; }
.ptr-box[data-state="loading"] .ptr-list { translate: 0 38px; }
.ptr-box[data-state="loading"] .ptr-indicator { opacity: 1; scale: 1; }
.ptr-sim { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ptr-sim:active { scale: 0.97; }
@media (prefers-reduced-motion: reduce) { .ptr-list, .ptr-indicator, .ptr-arr { translate: 0 0; scale: 1; transition: none; } }
```

```js
document.querySelectorAll('.ptr-box').forEach((box) => {
  const txt = box.querySelector('.ptr-txt');
  box.querySelector('.ptr-sim').addEventListener('click', () => {
    box.dataset.state = 'pull';
    txt.textContent = '松手即可刷新';
    setTimeout(() => {
      box.dataset.state = 'loading';
      txt.textContent = '正在同步最新样板…';
    }, 260);
    setTimeout(() => {
      box.dataset.state = 'idle';
      txt.textContent = '下拉刷新';
    }, 820);
  });
});
```

- **常见错法**：下拉时没有阻尼，手指拉多少像素列表就掉下来多少像素，像脱轨一样；松手后直接硬跳回顶部，不留刷新停顿位。
- **减少动态效果**：不播列表下移拉伸，直接显示顶部「正在同步…」状态文字并在完成后隐藏。
- **检查**：`--action "click:.ptr-sim"`，并用 `record.mjs` 录时间线图。列表先越过阈值下拉到 `62px`、箭头翻转，随后回弹停在 `38px` 刷新位，最后顺滑收拢归位。

## 列表行左滑露出操作

- **目的**：来路和反馈。行内容随手指向左推开，底下藏着的归档与删除按钮顺势露出来并跟上轻微缩放。
- **手感**：松手吸附到展开位（`-116px`）或收起位（`0px`）用 `snap`。
- **做法**：操作区固定钉在行底右侧，前景行 `.swipe-front` 只做 `translate: var(--x, 0) 0`；当左滑距离超过一半或水平速度 `vx < -0.35px/ms` 时吸附到 `-116px`，后层操作按钮从 `scale: 0.92; opacity: 0.6` 升到 `1`。
- **代码**：

```html
<div class="swipe-row" data-open="false">
  <div class="swipe-actions" aria-hidden="true">
    <button class="sw-act is-arch" type="button">归档</button>
    <button class="sw-act is-del" type="button">删除</button>
  </div>
  <button class="swipe-front" type="button">
    <span>动效评审清单 · v2.4</span>
    <small>点击或左滑露操作 ◂</small>
  </button>
</div>
```

```css
.swipe-row { position: relative; width: 280px; height: 48px; border: 1px solid #e4e4e7; border-radius: 10px; background: #18181b; overflow: hidden; }
.swipe-actions { position: absolute; inset: 0 0 0 auto; width: 116px; display: grid; grid-template-columns: 1fr 1fr; }
.sw-act { border: 0; font: inherit; font-size: 12px; color: #fff; cursor: pointer; scale: 0.92; opacity: 0.6; transition: scale var(--spring-snap-duration) var(--spring-snap), opacity 180ms var(--ease-out); }
.sw-act.is-arch { background: #3f3f46; }
.sw-act.is-del { background: #dc2626; }
.swipe-row[data-open="true"] .sw-act { scale: 1; opacity: 1; }
.swipe-front { position: relative; z-index: 1; display: flex; align-items: center; justify-content: space-between; width: 100%; height: 100%; padding: 0 12px; border: 0; background: #fff; font: inherit; font-size: 13px; cursor: pointer; translate: 0 0; transition: translate var(--spring-snap-duration) var(--spring-snap), scale 100ms var(--ease-out); }
.swipe-front:active { scale: 0.99; }
.swipe-front small { color: #71717a; font-size: 11px; }
.swipe-row[data-open="true"] .swipe-front { translate: -116px 0; }
@media (prefers-reduced-motion: reduce) { .swipe-front, .sw-act { scale: 1; transition: none; } }
```

```js
document.querySelectorAll('.swipe-row').forEach((row) => {
  row.querySelector('.swipe-front').addEventListener('click', () => {
    row.dataset.open = row.dataset.open !== 'true';
  });
});
```

- **常见错法**：同时展开列表里的七八行却不自动收起上一行；用 `margin-left` 推前景层导致每一帧重排。
- **减少动态效果**：前景层直接跳到 `-116px` 露出操作按钮，或直接在行右侧常驻显示操作图标。
- **检查**：`--action "click:.swipe-front"`。逐帧图里白色前景行干脆左移露出后方双色操作块，再次点击顺滑归位。

## 双指缩放图片

- **目的**：反馈和来路。以双指中心（或双击触点）为原点放大看清细节，松手越界时带着弹性回落到合法倍率范围 `[1, 2.5]`。
- **手感**：跟手捏合时直驱 `scale` 与 `translate`；松手越界回弹或双击切换倍率用 `glide`。
- **做法**：根据触点设 `transform-origin`（或把触点偏移折算进 `translate`），支持双击在 `1x` 与 `1.85x` 之间切换；捏合小于 `1x`（如缩到 `0.88x`）松手时，用 `--spring-glide` 弹回 `1x`。
- **代码**：

```html
<div class="pinch-box" data-zoom="false">
  <div class="pinch-viewport">
    <div class="pinch-art" style="transform-origin: 58% 42%">
      <span class="pinch-badge">1.85× 局部肌理</span>
    </div>
  </div>
  <button class="pinch-btn" type="button">双击/捏合放大细节</button>
</div>
```

```css
.pinch-box { width: 280px; }
.pinch-viewport { position: relative; height: 124px; margin-bottom: 10px; border-radius: 12px; overflow: hidden; border: 1px solid #e4e4e7; background: #18181b; }
.pinch-art { width: 100%; height: 100%; background: radial-gradient(circle at 58% 42%, #d6c3a5 0%, #5b7065 48%, #1f2a24 100%); display: grid; place-items: center; scale: 1; translate: 0 0; transition: scale var(--spring-glide-duration) var(--spring-glide), translate var(--spring-glide-duration) var(--spring-glide); }
.pinch-badge { padding: 3px 9px; border-radius: 999px; background: rgba(24,24,27,.68); color: #fff; font-size: 11px; }
.pinch-box[data-zoom="true"] .pinch-art { scale: 1.85; translate: -12px 8px; }
.pinch-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.pinch-btn:active { scale: 0.97; }
@media (prefers-reduced-motion: reduce) { .pinch-art { transition: none; } }
```

```js
document.querySelectorAll('.pinch-box').forEach((box) => {
  const toggle = () => { box.dataset.zoom = box.dataset.zoom !== 'true'; };
  box.querySelector('.pinch-btn').addEventListener('click', toggle);
  box.querySelector('.pinch-viewport').addEventListener('dblclick', toggle);
});
```

- **常见错法**：缩放原点死锁在左上角 `0 0` 或正中心，放大后用户想看的那块区域反而飞出了屏幕外；松手后没有任何边界回弹，图片缩成邮票大小留在角落。
- **减少动态效果**：图片直接切换到目标倍率与偏移位置，不做缩放过渡。
- **检查**：`--action "click:.pinch-btn"`。逐帧图里画布围绕焦点平滑放大到 `1.85` 倍，再次点击顺滑收拢回全图。

## 拖拽吸附的底部面板

- **目的**：来路和反馈。面板跟手上下滑动，松手时同时看**当前位置**和**甩动速度**，干脆吸附到「半屏预览」「全屏展开」或「收起」三档之一。
- **手感**：跟手拖拽 `transition: none`；松手投射吸附用 `glide`。
- **做法**：设三档吸附位（全开 `0px`、半屏 `56px`、低位 `104px`）。松手时计算预测落点 `projectedY = currentY + velocityY * 140`（`velocityY` 单位 `px/ms`），找离 `projectedY` 最近的一档吸附过去——哪怕只往下拉了 `18px`，只要快速一甩（`velocityY > 0.5`）也直接落到下一档。
- **代码**：

```html
<div class="snap-sheet" data-detent="mid">
  <div class="ss-stage">
    <div class="ss-backdrop">地图底图 · 3 处写生点</div>
    <div class="ss-card">
      <div class="ss-handle"></div>
      <div class="ss-title">当前档位：<b class="ss-label">半屏预览 (56px)</b></div>
    </div>
  </div>
  <div class="ss-controls">
    <button class="ss-flick-up" type="button">上甩全开</button>
    <button class="ss-flick-down" type="button">下甩收低</button>
  </div>
</div>
```

```css
.snap-sheet { width: 280px; }
.ss-stage { position: relative; height: 148px; margin-bottom: 10px; border: 1px solid #e4e4e7; border-radius: 12px; background: #e4e4e7; overflow: hidden; }
.ss-backdrop { padding: 12px; font-size: 12px; color: #52525b; }
.ss-card { position: absolute; inset: 14px 0 0; padding: 8px 14px; border-radius: 14px 14px 0 0; background: #fff; box-shadow: 0 -6px 20px rgba(0,0,0,.08); translate: 0 56px; transition: translate var(--spring-glide-duration) var(--spring-glide); }
.ss-handle { width: 32px; height: 4px; margin: 0 auto 8px; border-radius: 99px; background: #d4d4d8; }
.ss-title { font-size: 12px; color: #18181b; }
.snap-sheet[data-detent="full"] .ss-card { translate: 0 0; }
.snap-sheet[data-detent="mid"] .ss-card { translate: 0 56px; }
.snap-sheet[data-detent="low"] .ss-card { translate: 0 98px; }
.ss-controls { display: flex; gap: 8px; }
.ss-controls button { padding: 7px 12px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ss-controls button:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .ss-card { transition: none; } }
```

```js
document.querySelectorAll('.snap-sheet').forEach((sheet) => {
  const label = sheet.querySelector('.ss-label');
  const DETENTS = { full: [0, '全屏展开 (0px)'], mid: [56, '半屏预览 (56px)'], low: [98, '底部折叠 (98px)'] };
  const snapByVelocity = (currentY, velocityY) => {
    const projected = currentY + velocityY * 140;
    const best = Object.entries(DETENTS).reduce((a, b) => Math.abs(b[1][0] - projected) < Math.abs(a[1][0] - projected) ? b : a);
    sheet.dataset.detent = best[0];
    label.textContent = best[1][1];
  };
  sheet.querySelector('.ss-flick-up').addEventListener('click', () => snapByVelocity(48, -0.45));
  sheet.querySelector('.ss-flick-down').addEventListener('click', () => snapByVelocity(62, 0.45));
});
```

- **常见错法**：只按松手那一刻的绝对坐标是否过半来判断，用户快速往下甩一下因为位移没过半又被弹回顶部，手感极其死板。
- **减少动态效果**：面板直接跳到目标档位高度。
- **检查**：`--action "click:.ss-flick-up" --action "click:.ss-flick-down"`。逐帧图里上甩时面板顺滑升至全开位，下甩时干脆落到底部折叠档。

## 长按出现上下文菜单

- **目的**：反馈和来路。长按蓄力阶段目标卡片微微内缩并压暗背景，满 `380ms` 触发一刻卡片轻弹浮起、菜单紧贴卡片边缘展开。
- **手感**：蓄力内缩用 `380ms --ease-out`；触发弹出菜单用 `glide`；取消收起用 `--ease-exit` `130ms`。
- **做法**：按下期间目标卡片从 `scale: 1` 缓缩到 `0.96` 提示正在识别长按；达到阈值那一下卡片弹到 `1.02` 并加上投影，上下文菜单以 `transform-origin: top left` 从 `scale: 0.95; opacity: 0; translate: 0 -4px` 展开。
- **代码**：

```html
<div class="ctx-stage" data-open="false">
  <button class="ctx-card" type="button">
    <strong>长按呼出操作菜单</strong>
    <span>长按或点击预览蓄力弹出</span>
  </button>
  <div class="ctx-menu" role="menu">
    <div class="ctx-item">置顶此画作</div>
    <div class="ctx-item">复制分享链接</div>
  </div>
</div>
```

```css
.ctx-stage { position: relative; width: 280px; }
.ctx-card { display: grid; gap: 2px; width: 100%; padding: 12px 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; font: inherit; text-align: left; cursor: pointer; scale: 1; transition: scale var(--spring-snap-duration) var(--spring-snap), box-shadow 200ms var(--ease-out); }
.ctx-card strong { font-size: 13px; }
.ctx-card span { font-size: 11px; color: #71717a; }
.ctx-card:active { scale: 0.96; transition: scale 260ms var(--ease-out); }
.ctx-stage[data-open="true"] .ctx-card { scale: 1.02; box-shadow: 0 12px 24px rgba(0,0,0,.1); }
.ctx-menu { margin-top: 6px; width: 180px; padding: 4px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; box-shadow: 0 12px 28px rgba(0,0,0,.12); transform-origin: top left; opacity: 0; scale: 0.95; translate: 0 -4px; visibility: hidden; pointer-events: none; transition: opacity 130ms var(--ease-exit), scale 130ms var(--ease-exit), translate 130ms var(--ease-exit), visibility 0s 130ms; }
.ctx-stage[data-open="true"] .ctx-menu { opacity: 1; scale: 1; translate: 0 0; visibility: visible; pointer-events: auto; transition: opacity 180ms var(--ease-out), scale var(--spring-glide-duration) var(--spring-glide), translate var(--spring-glide-duration) var(--spring-glide), visibility 0s; }
.ctx-item { padding: 7px 10px; border-radius: 7px; font-size: 12px; }
@media (prefers-reduced-motion: reduce) { .ctx-card, .ctx-stage[data-open="true"] .ctx-card, .ctx-menu { scale: 1; translate: 0 0; transition: opacity 120ms var(--ease-out); } }
```

```js
document.querySelectorAll('.ctx-stage').forEach((stage) => {
  stage.querySelector('.ctx-card').addEventListener('click', () => {
    stage.dataset.open = stage.dataset.open !== 'true';
  });
});
```

- **常见错法**：长按那 400ms 里界面纹丝不动，用户以为没按住就松手了；菜单从 `scale(0)` 弹出来。
- **减少动态效果**：卡片不做缩放蓄力，菜单直接淡入显示。
- **检查**：`--action "click:.ctx-card"`。逐帧图里卡片先下压内缩，随即微抬浮起并在下沿展开操作菜单。

## 边缘返回手势

- **目的**：来路。从左边缘右滑时，当前详情页随手指往右推开，底下被遮住的上一页从左侧微偏处同步浮现，松手过半即完成返回。
- **手感**：松手完成返回或取消回弹均用 `glide`。
- **做法**：前景页向右位移 `dx` 时，底层列表页从 `translate: -24% 0; scale: 0.97; opacity: 0.75` 同步按比例推向 `0 0; scale: 1; opacity: 1`（视差系数约 `0.25`），前景左缘带一道柔和阴影标明层级关系。
- **代码**：

```html
<div class="edge-back" data-back="false">
  <div class="eb-viewport">
    <div class="eb-under">上一页 · 作品列表</div>
    <div class="eb-front">当前详情页 · 向右滑动返回 →</div>
  </div>
  <button class="eb-btn" type="button">模拟边缘右滑返回</button>
</div>
```

```css
.edge-back { width: 280px; }
.eb-viewport { position: relative; height: 108px; margin-bottom: 10px; border: 1px solid #e4e4e7; border-radius: 12px; overflow: hidden; background: #18181b; }
.eb-under, .eb-front { position: absolute; inset: 0; display: grid; place-items: center; font-size: 13px; }
.eb-under { background: #f4f4f5; color: #52525b; translate: -24% 0; scale: 0.97; opacity: 0.75; transition: translate var(--spring-glide-duration) var(--spring-glide), scale var(--spring-glide-duration) var(--spring-glide), opacity 240ms var(--ease-out); }
.eb-front { background: #fff; color: #18181b; box-shadow: -8px 0 24px rgba(0,0,0,.14); translate: 0 0; transition: translate var(--spring-glide-duration) var(--spring-glide); }
.edge-back[data-back="true"] .eb-under { translate: 0 0; scale: 1; opacity: 1; }
.edge-back[data-back="true"] .eb-front { translate: 104% 0; }
.eb-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.eb-btn:active { scale: 0.97; }
@media (prefers-reduced-motion: reduce) { .eb-under, .eb-front { translate: 0 0; scale: 1; transition: opacity 150ms var(--ease-out); } .edge-back[data-back="true"] .eb-front { opacity: 0; pointer-events: none; } }
```

```js
document.querySelectorAll('.edge-back').forEach((box) => {
  box.querySelector('.eb-btn').addEventListener('click', () => {
    box.dataset.back = box.dataset.back !== 'true';
  });
});
```

- **常见错法**：右滑时底下是一片死黑或空白，松手后才突然渲染上一页；两层按 1:1 同速生硬平移，分不清谁压在谁上面。
- **减少动态效果**：前后两页不做横向推拉，只做 `150ms` 原位淡入淡出切换。
- **检查**：`--action "click:.eb-btn"`。逐帧图里前景白卡向右滑出屏幕，后方灰底列表页同步从微偏微缩处升回全屏。

## 二维画布拖拽与缩放

- **目的**：来路和反馈。在无限白板、灵感画廊或节点关系图里，按住画布可任意二维平移，松手后按脱手速度带阻尼滑行停稳，点击缩放或「重置视图」用 `glide` 顺滑回到中心。
- **何时用 / 何时不该用**：用于自由白板、情绪板画廊（Codrops Infinite Canvas 类）、架构拓扑图；普通文档或电商商品列表绝不做成二维拖拽画布，避免用户迷失方向。必须始终在角落固定一颗「重置视图」按钮。
- **手感与具体数值**：拖拽期间 `1:1` 直连指针；松手惯性在软边界 `[-90px, 90px]` 内收敛，或调用 `play(plane, ..., { feel: "glide" })` 归位；缩放档位 `1 ↔ 1.22` 用 `glide`（`497ms` 无过冲）。
- **做法**：外层视口设 `overflow: hidden; touch-action: none`，内层画布平面 `.pan-plane` 只动 `translate` 与 `scale`；提供「漫游到节点 B」与「归位」按钮，兼顾键盘和无拖拽测试。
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
.pan-viewport { position: relative; height: 124px; border-radius: 9px; background: radial-gradient(#d4d4d8 1px, transparent 1px) 0 0 / 16px 16px #faf8f1; overflow: hidden; cursor: grab; touch-action: none; }
.pan-plane { position: absolute; inset: -40px; display: flex; align-items: center; justify-content: center; gap: 14px; }
.pan-node { padding: 8px 11px; border-radius: 8px; background: #18221e; color: #faf8f1; font-size: 11.5px; white-space: nowrap; box-shadow: 0 4px 12px rgba(0,0,0,.12); }
.pan-node.n-b { background: #3e5a4b; }
```

```js
import { play } from "./motion-kit.js";

document.querySelectorAll('.pan-canvas').forEach((box) => {
  const vp = box.querySelector('.pan-viewport');
  const plane = box.querySelector('.pan-plane');
  const coords = box.querySelector('.pan-coords');
  let x = 0, y = 0, s = 1, start = null;
  const move = (nx, ny, ns = 1) => {
    const ox = x, oy = y, os = s;
    x = nx; y = ny; s = ns;
    coords.textContent = `坐标 (${Math.round(x)}, ${Math.round(y)}) · ${Math.round(s * 100)}%`;
    return play(plane, [
      { translate: `${ox}px ${oy}px`, scale: String(os) },
      { translate: `${x}px ${y}px`, scale: String(s) },
    ], { feel: 'glide' });
  };
  box.querySelector('.pan-focus').addEventListener('click', () => move(-48, -14, 1.14));
  box.querySelector('.pan-reset').addEventListener('click', () => move(0, 0, 1));
  vp.addEventListener('pointerdown', (e) => {
    start = { px: e.clientX - x, py: e.clientY - y };
    vp.setPointerCapture(e.pointerId);
  });
  vp.addEventListener('pointermove', (e) => {
    if (!start) return;
    x = Math.max(-80, Math.min(80, e.clientX - start.px));
    y = Math.max(-45, Math.min(45, e.clientY - start.py));
    plane.style.translate = `${x}px ${y}px`;
    coords.textContent = `坐标 (${Math.round(x)}, ${Math.round(y)}) · ${Math.round(s * 100)}%`;
  });
  vp.addEventListener('pointerup', () => { start = null; });
});
```

- **常见错法**：没有设软边界和「归位」按钮，用户一拖把所有节点甩出屏幕再也找不回来；拖拽期间没关过渡，画布像粘了橡皮糖一样迟滞。
- **减少动态效果**：点击聚焦或归位时，`play()` 自动剥离平移与缩放动画，直接切换视角位置。
- **检查**：`--action "click:.pan-focus" --action "click:.pan-reset"`。逐帧图里画布平面带着网格节点向左上平滑推进并放大到 114%，点归位后无过冲回到 `(0, 0)`。
