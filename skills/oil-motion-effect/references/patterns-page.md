# 页面转场动效

主入口：[patterns.md](patterns.md)。

## 目录

- [同页视图过渡](#同页视图过渡)
- [跨页视图过渡](#跨页视图过渡)
- [遮罩式转场](#遮罩式转场)
- [列表到详情](#列表到详情)
- [返回时恢复位置](#返回时恢复位置)

## 同页视图过渡

- **目的**：来路。在单页里切换标签、筛选或布局模式时，看清前后两个状态是同一个工作区。
- **手感**：共享容器变形用 `flow`（或 `320ms --ease-out`）；旧视图退场 `160ms --ease-exit`。
- **做法**：优先调用 `document.startViewTransition()`，给前后同一对象赋唯一的 `view-transition-name`；不支持 View Transitions 的浏览器直接走类名过渡退路：旧视图朝切换方向偏移 `-10px` 淡出，新视图从 `10px` 滑入（`--spring-flow`）。整套切换不超过 `450ms`。
- **代码**：

```html
<div class="spa-view" data-tab="board">
  <div class="spa-bar"> <button class="spa-btn" type="button" data-to="board">看板</button> <button class="spa-btn" type="button" data-to="table">表格</button> </div> <div class="spa-stage"> <div class="spa-pane pane-board">看板视图：3 列进行中任务</div> <div class="spa-pane pane-table">表格视图：12 行工单明细</div> </div>
</div>
```

```css
.spa-view { width: 300px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; }
.spa-bar { display: flex; gap: 6px; margin-bottom: 10px; }
.spa-btn { padding: 6px 12px; border: 1px solid #e4e4e7; border-radius: 7px; background: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out), background-color 150ms var(--ease-out), color 150ms var(--ease-out); }
.spa-btn:active { scale: 0.96; }
.spa-view[data-tab="board"] .spa-btn[data-to="board"], .spa-view[data-tab="table"] .spa-btn[data-to="table"] { background: #18181b; color: #fff; border-color: #18181b; }
.spa-stage { display: grid; padding: 14px; border-radius: 8px; background: #f4f4f5; overflow: hidden; }
.spa-pane { grid-area: 1 / 1; opacity: 0; translate: 10px 0; pointer-events: none; transition: opacity 150ms var(--ease-exit), translate 150ms var(--ease-exit); }
.spa-view[data-tab="board"] .pane-board { translate: -10px 0; }
.spa-view[data-tab="board"] .pane-board, .spa-view[data-tab="table"] .pane-table { opacity: 1; translate: 0 0; pointer-events: auto; transition: opacity 240ms var(--ease-out), translate var(--spring-flow-duration) var(--spring-flow); }
@media (prefers-reduced-motion: reduce) { .spa-pane { translate: 0 0; transition: opacity 120ms var(--ease-out); } }
```

```js
document.querySelectorAll('.spa-view').forEach((view) => {
  view.querySelectorAll('.spa-btn').forEach((btn) => {
    btn.addEventListener('click', () => { view.dataset.tab = btn.dataset.to; });
  });
});
```

- **常见错法**：切个二级标签也整屏闪白或播 `800ms` 的大型转场；新旧视图移动方向和标签排列方向相反。
- **减少动态效果**：直接替换视图或只留 `120ms` 透明度过渡。
- **检查**：`--action "click:.spa-btn[data-to='table']"`。逐帧图里看板向左退、表格从右顺滑接上，外框稳定。
- **参考**：[Chrome View Transitions 文档](https://developer.chrome.com/docs/web-platform/view-transitions) 对同页状态切换与降级退路的说明。

## 跨页视图过渡

- **目的**：来路。在多页应用（MPA）跳转时保留顶栏与主角元素的空间连续性。
- **手感**：整页推进 `360ms --ease-out`，旧页退出 `220ms --ease-exit`。
- **做法**：在同源两个页面的样式表里声明 `@view-transition { navigation: auto; }`，给持久顶栏和被点击的封面图设相同的 `view-transition-name`。不支持跨页 View Transitions 的浏览器以及外部链接，不拦截点击、不用 JS 伪造慢速白屏渐隐，直接走浏览器原生最快导航。
- **代码**：

```html
<div class="mpa-sim" data-page="list">
  <header class="mpa-nav"><span>文档中心</span><span class="mpa-crumb">/ 概览</span></header> <div class="mpa-body"> <div class="mpa-screen screen-list"> <p>第一页：接口认证指南</p> <button class="mpa-go" type="button">进入下一章 →</button> </div> <div class="mpa-screen screen-next"> <p>第二页：Webhook 签名校验</p> <button class="mpa-back" type="button">← 返回上一章</button> </div> </div>
</div>
```

```css
@view-transition { navigation: auto; }
.mpa-sim { width: 300px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; overflow: hidden; }
.mpa-nav { display: flex; gap: 6px; padding: 10px 14px; border-bottom: 1px solid #e4e4e7; background: #fafafa; font-size: 13px; }
.mpa-body { display: grid; padding: 14px; }
.mpa-screen { grid-area: 1 / 1; opacity: 0; translate: 12px 0; pointer-events: none; transition: opacity 180ms var(--ease-exit), translate 180ms var(--ease-exit); }
.screen-list { translate: -12px 0; }
.mpa-sim[data-page="list"] .screen-list, .mpa-sim[data-page="next"] .screen-next { opacity: 1; translate: 0 0; pointer-events: auto; transition: opacity 280ms var(--ease-out), translate 360ms var(--ease-out); }
.mpa-go, .mpa-back { padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.mpa-go:active, .mpa-back:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { @view-transition { navigation: none; } .mpa-screen { translate: 0 0; transition: none; } }
```

```js
document.querySelectorAll('.mpa-sim').forEach((sim) => {
  sim.querySelector('.mpa-go').addEventListener('click', () => { sim.dataset.page = 'next'; sim.querySelector('.mpa-crumb').textContent = '/ 签名'; });
  sim.querySelector('.mpa-back').addEventListener('click', () => { sim.dataset.page = 'list'; sim.querySelector('.mpa-crumb').textContent = '/ 概览'; });
});
```

- **常见错法**：在 `beforeunload` 里强行把 `body` 淡出成白屏，用户点后退时看到一片空白卡住。
- **减少动态效果**：关闭 `@view-transition`，页面直接切换。
- **检查**：`--action "click:.mpa-go" --action "click:.mpa-back"`。逐帧图里顶栏纹丝不动，只有下方正文按前进与返回方向滑入。

## 遮罩式转场

- **目的**：品牌和来路。当前后两页结构完全不同时，用幕布一扫而过干净切场。
- **手感**：遮罩扫入 `220ms --ease-in-out`；遮罩扫出 `260ms --ease-out`，总长不超过 `480ms`。
- **做法**：用一层 `scaleX(0 → 1)` 的纯色遮罩从左向右合拢（`transform-origin: left`），刚盖满时立刻切换底下内容，紧接着把 `transform-origin` 换到 `right` 并缩回 `scaleX(0)` 揭开新页。普通高频后台切换不用遮罩转场，只留给品牌专题或大模式切换。
- **代码**：

```html
<div class="wipe-stage" data-scene="a">
  <div class="wipe-curtain" aria-hidden="true"></div> <div class="wipe-content"> <strong class="wipe-title">创作模式：画布编辑</strong> <button class="wipe-switch" type="button">切到放映模式</button> </div>
</div>
```

```css
.wipe-stage { position: relative; width: 300px; padding: 16px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; overflow: hidden; }
.wipe-curtain { position: absolute; inset: 0; z-index: 2; background: #18181b; pointer-events: none; transform-origin: left center; scale: 0 1; transition: scale 220ms var(--ease-in-out); }
.wipe-stage[data-wiping="in"] .wipe-curtain { scale: 1 1; transform-origin: left center; }
.wipe-stage[data-wiping="out"] .wipe-curtain { scale: 0 1; transform-origin: right center; transition: scale 240ms var(--ease-out); }
.wipe-content { display: flex; justify-content: space-between; align-items: center; }
.wipe-switch { padding: 7px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.wipe-switch:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .wipe-curtain { display: none; } }
```

```js
document.querySelectorAll('.wipe-stage').forEach((stage) => {
  const title = stage.querySelector('.wipe-title'), curtain = stage.querySelector('.wipe-curtain');
  stage.querySelector('.wipe-switch').addEventListener('click', () => { stage.dataset.wiping = 'in'; curtain.addEventListener('transitionend', () => { const next = stage.dataset.scene !== 'b'; stage.dataset.scene = next ? 'b' : 'a'; title.textContent = next ? '放映模式：全屏演示' : '创作模式：画布编辑'; stage.dataset.wiping = 'out'; }, { once: true }); });
});
```

- **常见错法**：幕布盖住屏幕后停顿半秒钟放 Logo；用三四层彩色条纹轮流扫过耗时 1.5 秒。
- **减少动态效果**：隐藏幕布层，点击后直接替换场景内容。
- **检查**：`--action "click:.wipe-switch"`。逐帧图里幕布从左合拢，中点瞬间换好文字，随即向右顺畅收走。

## 列表到详情

- **目的**：来路。被点的那一项自己放大成详情主角，其余项安静退让。
- **手感**：主角接力用 `glide`；详情正文晚 `50ms` 用 `200ms --ease-out` 淡入；返回收起用 `260ms --ease-exit`。
- **做法**：用户点哪一行，详情面板就从那一行的垂直位置（设好 `transform-origin`）展开到全幅，同一标题和编号保持连续。必须留好退路：连续快速点击或中途按返回时，直接取消未完成的过渡并落位。
- **代码**：

```html
<div class="master-detail" data-active="none">
  <div class="md-list">
    <button class="md-row" type="button" data-item="1"><span>#104 支付回调超时排查</span><span>查看 →</span></button>
    <button class="md-row" type="button" data-item="2"><span>#105 导出报表表头对齐</span><span>查看 →</span></button>
  </div>
  <div class="md-detail" hidden>
    <strong class="md-title">#104 支付回调超时排查</strong>
    <p>已在网关层补充 3 秒幂等重试与告警日志。</p>
    <button class="md-close" type="button">← 返回列表</button>
  </div>
</div>
```

```css
.master-detail { position: relative; width: 300px; padding: 12px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; overflow: hidden; }
.md-list { display: grid; gap: 8px; transition: opacity 150ms var(--ease-exit); }
.md-row { display: flex; justify-content: space-between; padding: 10px 12px; border: 1px solid #e4e4e7; border-radius: 8px; background: #fafafa; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.md-row:active { scale: 0.98; }
.md-detail { position: absolute; inset: 12px; padding: 12px; border-radius: 8px; background: #fff; }
.md-detail[hidden] { display: none; }
.md-close { padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.md-close:active { scale: 0.96; }
.master-detail[data-active="open"] .md-list { opacity: 0; pointer-events: none; }
```

```js
import { exit, flip } from "./motion-kit.js";

document.querySelectorAll('.master-detail').forEach((box) => {
  const title = box.querySelector('.md-title');
  const detail = box.querySelector('.md-detail');
  box.querySelectorAll('.md-row').forEach((row) => {
    row.addEventListener('click', () => {
      title.textContent = row.firstElementChild.textContent;
      box.dataset.active = 'open';
      detail.hidden = false;
      flip(detail, row, { feel: 'glide' });
    });
  });
  box.querySelector('.md-close').addEventListener('click', () => {
    box.dataset.active = 'none';
    exit(detail, { to: 'down', distance: 6, scale: 0.96 });
  });
});
```

- **常见错法**：不管点第一行还是最后一行，详情都从屏幕正中央 `scale(0)` 炸出来；返回时列表重新从第 1 项播一遍入场动画。
- **减少动态效果**：列表与详情在原位做 `120ms` 透明度替换。
- **检查**：`--action "click:.md-row" --action "click:.md-close"`。逐帧图里被点行向上方展开成详情卡，返回时迅速收拢回列表。

## 返回时恢复位置

- **目的**：来路和引导。从详情退回列表时直接回到刚才离开的那一行，并给一次柔和的高亮确认。
- **手感**：详情退场 `180ms --ease-exit`；原行底色确认脉冲 `450ms --ease-out`。
- **做法**：进入详情前记下滚动偏移 `scrollTop` 与被点行 ID；返回时立刻恢复 `scrollTop`（不用慢速平滑滚动让用户看一整屏倒带），再把详情面板缩回该行位置，并让该行边框或浅底亮一下（`450ms` 内淡回常态），帮眼睛重新接上刚才读到的地方。
- **代码**：

```html
<div class="restore-demo" data-mode="detail">
  <div class="restore-list"> <div class="restore-item">第 18 条：常规巡检记录</div> <div class="restore-item is-anchor">第 19 条：刚才查看的锚点项</div> </div> <div class="restore-sheet"> <p>第 19 条详情：核对完毕</p> <button class="restore-back" type="button">返回并定位原行</button> </div>
</div>
```

```css
.restore-demo { position: relative; width: 300px; padding: 12px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; overflow: hidden; }
.restore-list { display: grid; gap: 8px; }
.restore-item { padding: 10px 12px; border: 1px solid #e4e4e7; border-radius: 8px; background: #fafafa; transition: background-color 450ms var(--ease-out), border-color 450ms var(--ease-out); }
.restore-demo[data-mode="list"] .is-anchor { background: #fef9c3; border-color: #facc15; }
.restore-sheet { position: absolute; inset: 12px; padding: 12px; border-radius: 8px; background: #18181b; color: #fff; opacity: 0; scale: 0.96; translate: 8px 0; pointer-events: none; transition: opacity 180ms var(--ease-exit), scale 180ms var(--ease-exit), translate 180ms var(--ease-exit); }
.restore-demo[data-mode="detail"] .restore-sheet { opacity: 1; scale: 1; translate: 0 0; pointer-events: auto; transition: opacity 220ms var(--ease-out), scale var(--spring-glide-duration) var(--spring-glide), translate var(--spring-glide-duration) var(--spring-glide); }
.restore-back { padding: 6px 12px; border: 0; border-radius: 7px; background: #fff; color: #18181b; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.restore-back:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .restore-sheet { scale: 1; translate: 0 0; } }
```

```js
document.querySelectorAll('.restore-demo').forEach((demo) => {
  const anchor = demo.querySelector('.is-anchor');
    demo.querySelector('.restore-back').addEventListener('click', () => { demo.dataset.mode = 'list'; setTimeout(() => { anchor.style.backgroundColor = '#fafafa'; anchor.style.borderColor = '#e4e4e7'; }, 350);
  });
});
```

- **常见错法**：点返回后列表直接跳回顶部第 1 条，用户还得重新往下翻三屏找刚才读到哪；或者用 `scrollTo({ behavior: 'smooth' })` 耗时 1 秒滚回原位让人眼花。
- **减少动态效果**：滚动位置立刻到位，详情直接淡出，原行浅底高亮后淡回。
- **检查**：`--action "click:.restore-back"`。逐帧图里详情层迅速退去，底下列表已经在第 19 条原位就绪并带柔和底色提示。
