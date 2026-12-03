# 数字与图表动效

主入口：[patterns.md](patterns.md)。

## 目录

- [数字滚动](#数字滚动)
- [图表首次绘制](#图表首次绘制)
- [数据更新插值](#数据更新插值)
- [进度环](#进度环)
- [实时数据新增一行](#实时数据新增一行)

## 数字滚动

- **目的**：反馈和来路。让金额、票数或配额的增减看得出是往上涨还是往下落。
- **手感**：单槽翻滚用 `snap`（或 `glide`）；大幅跳数用 `countTo`，总长 `480ms`。
- **做法**：必须加 `font-variant-numeric: tabular-nums` 锁住等宽字身，防止数字变化时左右抖动。小幅加一减一用上下滚轮槽（上涨时旧值往上 `-100%`、新值从下 `100%` 升起；下跌反之）。几千几万的大跨度变化只对最后两三位或整体做 `480ms` 减速插值，绝不从 `0` 慢吞吞滚 `2000ms`。
- **代码**：

```html
<div class="ticker-box">
  <span class="ticker-label">当前席位</span> <span class="ticker-viewport" data-step="0"> <span class="ticker-strip"><b>128</b><b>129</b></span> </span> <button class="ticker-add" type="button">+1 席位</button>
</div>
```

```css
.ticker-box { display: inline-flex; align-items: center; gap: 12px; padding: 10px 14px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; font-variant-numeric: tabular-nums; }
.ticker-viewport { display: inline-block; height: 24px; overflow: hidden; line-height: 24px; font-weight: 700; font-size: 18px; }
.ticker-strip { display: grid; translate: 0 0; transition: translate var(--spring-snap-duration) var(--spring-snap); }
.ticker-viewport[data-step="1"] .ticker-strip { translate: 0 -24px; }
.ticker-add { padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ticker-add:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .ticker-strip { transition: none; } }
```

```js
document.querySelectorAll('.ticker-box').forEach((box) => {
  const vp = box.querySelector('.ticker-viewport');
  box.querySelector('.ticker-add').addEventListener('click', () => {
    vp.dataset.step = vp.dataset.step === '1' ? '0' : '1';
  });
});
```

- **常见错法**：没开 `tabular-nums`，数字一滚整行文字左右乱颤；大后台 12 个指标卡进页面时同时从 `0` 滚了 2 秒钟。
- **减少动态效果**：直接更新为新数字，不做滚轮位移。
- **检查**：`--action "click:.ticker-add"`。逐帧图里 `128` 向上滑出、`129` 同步从底部顶上，外框宽度纹丝不动。

## 图表首次绘制

- **目的**：引导。把主趋势线或柱子按时间轴顺序亮出来，带视线读懂走向。
- **手感**：折线描边用 `500ms --ease-out`；柱状图生长用 `glide`。
- **做法**：折线图用 `pathLength="100"` 配 `stroke-dasharray: 100`、`stroke-dashoffset: 100 → 0` 从左到右一笔画出；柱状图设 `transform-origin: bottom`，从 `scaleY(0.15)` 加上 `opacity: 0` 长到 `1`（不从 `scale(0)` 全零挤压），总时长 `500ms` 以内。已经画过一次的图表在切换筛选时走「数据更新插值」，不重头清零再画。
- **代码**：

```html
<div class="chart-first" data-drawn="true">
  <svg class="chart-svg" viewBox="0 0 220 70" aria-label="周活跃趋势"> <path class="chart-line" pathLength="100" d="M10 56 L62 42 L114 48 L166 22 L210 12"/> </svg> <button class="chart-replay" type="button">重绘趋势线</button>
</div>
```

```css
.chart-first { display: grid; gap: 8px; width: 260px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; }
.chart-svg { width: 100%; height: 70px; overflow: visible; }
.chart-line { fill: none; stroke: #18181b; stroke-width: 2.5; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 100; stroke-dashoffset: 100; opacity: 0; transition: stroke-dashoffset 480ms var(--ease-out), opacity 150ms var(--ease-out); }
.chart-first[data-drawn="true"] .chart-line { stroke-dashoffset: 0; opacity: 1; }
.chart-replay { justify-self: start; padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.chart-replay:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .chart-line { transition: none; } }
```

```js
document.querySelectorAll('.chart-first').forEach((box) => {
  box.querySelector('.chart-replay').addEventListener('click', () => {
    box.dataset.drawn = 'false';
    requestAnimationFrame(() => requestAnimationFrame(() => { box.dataset.drawn = 'true'; }));
  });
});
```

- **常见错法**：20 根柱子按每根 `100ms` 排队画了 2 秒多；已通过 SVG `transform="translate(...)"` 定位的 `<g>` 节点又直接挂 CSS `transform` 导致坐标归零错位。
- **减少动态效果**：图表直接静态渲染完成态。
- **检查**：`--action "click:.chart-replay"`。逐帧图里折线从左端起点顺滑延伸至右上终点，无闪烁断层。

## 数据更新插值

- **目的**：来路。切换周期（日/周/月）时，让每根柱子或节点从当前值直接过渡到新值，一眼看出涨跌。
- **手感**：`glide`（或 `280ms --ease-out`）。
- **做法**：不销毁重建图表 DOM。保留同一组柱子，只改每根柱子的 `scaleY(var(--v))`（`transform-origin: bottom`），让高的降下去、低的升上来。坐标轴刻度与顶部数值用 `tabular-nums` 同步切换。
- **代码**：

```html
<div class="bars-interp" data-period="week">
  <div class="bars-plot"> <span class="bar-col" style="--v:0.55"></span> <span class="bar-col" style="--v:0.85"></span> <span class="bar-col" style="--v:0.65"></span> </div> <button class="bars-switch" type="button">切换周 / 月数据</button>
</div>
```

```css
.bars-interp { display: grid; gap: 10px; width: 260px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; }
.bars-plot { display: flex; align-items: stretch; gap: 14px; height: 72px; padding: 6px 10px 0; border-bottom: 1px solid #e4e4e7; }
.bar-col { flex: 1; border-radius: 6px 6px 0 0; background: #18181b; transform-origin: bottom center; scale: 1 var(--v, 0.5); transition: scale var(--spring-glide-duration) var(--spring-glide), background-color 180ms var(--ease-out); }
.bars-interp[data-period="month"] .bar-col:nth-child(1) { --v: 0.9; background: #3f3f46; }
.bars-interp[data-period="month"] .bar-col:nth-child(2) { --v: 0.5; background: #3f3f46; }
.bars-interp[data-period="month"] .bar-col:nth-child(3) { --v: 0.95; background: #3f3f46; }
.bars-switch { justify-self: start; padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.bars-switch:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .bar-col { transition: none; } }
```

```js
document.querySelectorAll('.bars-interp').forEach((box) => {
  box.querySelector('.bars-switch').addEventListener('click', () => {
    box.dataset.period = box.dataset.period === 'month' ? 'week' : 'month';
  });
});
```

- **常见错法**：每次切筛选都把柱子先归零再重新长出来，看不出哪列涨了哪列跌了；用 `height` 属性逐帧重排。
- **减少动态效果**：各列直接跳到新高度。
- **检查**：`--action "click:.bars-switch" --action "spam:.bars-switch"`。逐帧图里三根柱子底边齐平，直接从旧高度伸缩到新高度，连点时从半途顺滑折返。

## 进度环

- **目的**：反馈和引导。直观反映配额占用或任务完成度，并在满格时给一次干净确认。
- **手感**：弧线推进用 `glide`；达标满格时中心勾号或数字用 `snap`。
- **做法**：SVG `<circle pathLength="100">` 配合 `stroke-dasharray: 100` 和 `stroke-dashoffset: calc(100 - var(--pct, 65))`，整体逆时针转 `-90deg` 从正上方 12 点钟方向起画。只在真实百分比变化时过渡弧长，绝不把明确百分比的进度环做成一直旋转的加载圈。
- **代码**：

```html
<div class="ring-card" data-full="false">
  <svg class="ring-svg" viewBox="0 0 44 44" aria-label="存储配额"> <circle class="ring-track" cx="22" cy="22" r="17"/> <circle class="ring-meter" cx="22" cy="22" r="17" pathLength="100"/> </svg> <strong class="ring-num">65%</strong> <button class="ring-boost" type="button">推进至 100%</button>
</div>
```

```css
.ring-card { display: inline-flex; align-items: center; gap: 12px; padding: 12px 14px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; font-variant-numeric: tabular-nums; }
.ring-svg { width: 42px; height: 42px; rotate: -90deg; }
.ring-track { fill: none; stroke: #e4e4e7; stroke-width: 4; }
.ring-meter { fill: none; stroke: #18181b; stroke-width: 4; stroke-linecap: round; stroke-dasharray: 100; stroke-dashoffset: 35; transition: stroke-dashoffset var(--spring-glide-duration) var(--spring-glide), stroke 180ms var(--ease-out); }
.ring-num { transition: scale var(--spring-snap-duration) var(--spring-snap), color 180ms var(--ease-out); }
.ring-card[data-full="true"] .ring-meter { stroke-dashoffset: 0; stroke: #15803d; }
.ring-card[data-full="true"] .ring-num { color: #15803d; scale: 1.06; }
.ring-boost { padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ring-boost:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .ring-meter, .ring-num { scale: 1; transition: none; } }
```

```js
document.querySelectorAll('.ring-card').forEach((card) => {
  const num = card.querySelector('.ring-num');
    card.querySelector('.ring-boost').addEventListener('click', () => { const full = card.dataset.full !== 'true'; card.dataset.full = full; num.textContent = full ? '100%' : '65%';
  });
});
```

- **常见错法**：每次组件重渲染都从 `0%` 重新跑一圈到 `65%`；没加 `stroke-linecap: round` 或在 `0%` 时还留着一个小圆点尾巴。
- **减少动态效果**：圆弧与百分比直接跳到新状态。
- **检查**：`--action "click:.ring-boost"`。逐帧图里圆弧顺时针闭合到底并变绿，数字同步切成 `100%`。

## 实时数据新增一行

- **目的**：来路和引导。在监控流或订单表里标出哪一行是刚进来的，同时不把用户正在读的列表顶乱。
- **手感**：旧行下移与新行浮现用 `glide`；底色高亮消退用 `500ms --ease-out`。
- **做法**：用户在顶部（`scrollTop === 0`）时，已有行用 FLIP 往下顺移一格，新行从 `opacity: 0; translate: 0 -8px` 滑入并带一层浅高亮底色，随后淡回白底。若用户正往下滚着看旧记录，新数据只在顶部浮现「有 N 条新记录」胶囊，绝不强行推走当前视口里的行。
- **代码**：

```html
<div class="stream-box">
  <button class="stream-push" type="button">推入新事件</button> <ul class="stream-list"> <li class="stream-row"><span>14:02 节点东京-02 响应正常</span></li> <li class="stream-row"><span>14:01 证书自动续期完成</span></li> </ul>
</div>
```

```css
.stream-box { width: 280px; }
.stream-push { padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.stream-push:active { scale: 0.96; }
.stream-list { list-style: none; margin: 10px 0 0; padding: 0; display: grid; gap: 6px; font-variant-numeric: tabular-nums; }
.stream-row { padding: 9px 12px; border: 1px solid #e4e4e7; border-radius: 8px; background: #fff; font-size: 13px; transition: background-color 480ms var(--ease-out); }
.stream-row[data-fresh="true"] { background: #fef9c3; }
```

```js
import { enter, measure, flip } from "./motion-kit.js";

document.querySelectorAll('.stream-box').forEach((box) => {
  const list = box.querySelector('.stream-list');
  let seq = 3;
  box.querySelector('.stream-push').addEventListener('click', () => {
    const oldRows = [...list.children];
    const firsts = new Map(oldRows.map((el) => [el, measure(el)]));
    const li = document.createElement('li');
    li.className = 'stream-row';
    li.dataset.fresh = 'true';
    li.innerHTML = `<span>14:0${seq++} 新增实时Webhook推送</span>`;
    list.prepend(li);
    if (list.children.length > 4) list.lastElementChild.remove();
    enter(li, { from: 'down', distance: 8, feel: 'glide' });
    oldRows.forEach((el) => el.isConnected && flip(el, firsts.get(el), { feel: 'glide' }));
    requestAnimationFrame(() => { delete li.dataset.fresh; });
  });
});
```

- **常见错法**：每秒来一条数据就整表闪烁重绘；用户正在下面选中复制日志，顶上一插新行导致选区错位。
- **减少动态效果**：新行直接在顶部出现并保留浅色高亮提示，旧行直接就位不滑行。
- **检查**：`--action "click:.stream-push"`。逐帧图里旧记录平稳下移让出首行，新记录带浅黄底色滑入后渐变为白底。
