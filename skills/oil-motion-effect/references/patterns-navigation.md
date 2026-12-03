# 导航与工作区控件动效

主入口：[patterns.md](patterns.md)。

## 目录

- [底部标签栏切换](#底部标签栏切换)
- [侧栏收起展开](#侧栏收起展开)
- [⌘K 命令面板](#k-命令面板)
- [下拉选择](#下拉选择)
- [提示气泡](#提示气泡)
- [步骤条推进](#步骤条推进)
- [分页切换](#分页切换)
- [状态胶囊展开](#状态胶囊展开)
- [磁性图标坞](#磁性图标坞)

## 底部标签栏切换

- **目的**：来路和反馈。底部指示块滑向新标签标明横向方位，新选中的图标轻轻弹一下确认落位。
- **手感**：指示块横移用 `snap`；选中图标轻弹用 `pop`（幅度控制在 `1.12` 倍以内）。
- **做法**：指示块 `.tabbar-pill` 是独立的一层，切换时用 `translate: calc(var(--idx) * 100%) 0` 滑过去；被点中的图标从 `scale: 0.92` 弹到 `1.08` 再落回 `1`，旧标签图标只降透明度不反向弹跳。
- **代码**：

```html
<nav class="tabbar" style="--idx:0" aria-label="主导航">
  <span class="tabbar-pill" aria-hidden="true"></span>
  <button class="tabbar-item" type="button" aria-selected="true"><i class="tb-ico">⌂</i><span>首页</span></button>
  <button class="tabbar-item" type="button" aria-selected="false"><i class="tb-ico">◈</i><span>探索</span></button>
  <button class="tabbar-item" type="button" aria-selected="false"><i class="tb-ico">◉</i><span>我的</span></button>
</nav>
```

```css
.tabbar { position: relative; display: grid; grid-template-columns: repeat(3, 1fr); width: 280px; padding: 4px; border: 1px solid #e4e4e7; border-radius: 14px; background: #fff; }
.tabbar-pill { position: absolute; top: 4px; bottom: 4px; left: 4px; width: calc((100% - 8px) / 3); border-radius: 10px; background: #f4f4f5; translate: calc(var(--idx, 0) * 100%) 0; transition: translate var(--spring-snap-duration) var(--spring-snap); }
.tabbar-item { position: relative; z-index: 1; display: grid; justify-items: center; gap: 2px; padding: 6px 0; border: 0; background: none; font: inherit; font-size: 11px; color: #71717a; cursor: pointer; transition: color 150ms var(--ease-out), scale 100ms var(--ease-out); }
.tabbar-item:active { scale: 0.95; }
.tabbar-item[aria-selected="true"] { color: #18181b; font-weight: 600; }
.tb-ico { font-style: normal; font-size: 15px; display: inline-block; transition: scale var(--spring-pop-duration) var(--spring-pop), translate var(--spring-pop-duration) var(--spring-pop); }
.tabbar-item[aria-selected="true"] .tb-ico { scale: 1.08; translate: 0 -1px; }
@media (prefers-reduced-motion: reduce) { .tabbar-pill, .tb-ico { translate: 0 0; scale: 1; transition: none; } .tabbar-pill { translate: calc(var(--idx, 0) * 100%) 0; } }
```

```js
document.querySelectorAll('.tabbar').forEach((bar) => {
  const items = [...bar.querySelectorAll('.tabbar-item')];
  items.forEach((btn, idx) => {
    btn.addEventListener('click', () => {
      bar.style.setProperty('--idx', idx);
      items.forEach((el, i) => el.setAttribute('aria-selected', i === idx));
    });
  });
});
```

- **常见错法**：指示块用 `left` 过渡导致掉帧；每次切换时所有标签的图标都跟着乱跳；放大超过 `1.3` 倍把文字顶出栏外。
- **减少动态效果**：指示块直接跳到目标槽位，图标不做放大与上移。
- **检查**：`--action "click:.tabbar-item:nth-child(3)" --action "spam:.tabbar-item:nth-child(4)"`。逐帧图里底块连续滑向新标签，选中图标微弹一次即停。

## 侧栏收起展开

- **目的**：来路。侧栏收成窄轨时，主内容区同步顺滑接管空间，菜单文字先淡出再收窄，不挤成竖排乱码。
- **手感**：展开用 `glide`；收起用 `--ease-out` `220ms`；折叠箭头用 `snap`。
- **做法**：外层容器用 `grid-template-columns: 156px 1fr` 与 `48px 1fr` 切换（或移动端抽屉用 `translate`），菜单文字设 `white-space: nowrap`。收起时文字在 `100ms` 内先淡出，展开时晚 `50ms` 淡入，图标始终钉在左侧同一轴线上不晃动。
- **代码**：

```html
<div class="side-shell" data-collapsed="false">
  <aside class="side-nav">
    <button class="side-toggle" type="button" aria-label="收起或展开侧栏"><span class="side-arr">⇤</span></button>
    <div class="side-item"><i>▤</i><span class="side-txt">项目看板</span></div>
    <div class="side-item"><i>◷</i><span class="side-txt">发布记录</span></div>
  </aside>
  <section class="side-main">主工作区画布</section>
</div>
```

```css
.side-shell { display: grid; grid-template-columns: 156px 1fr; width: 300px; height: 116px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; overflow: hidden; transition: grid-template-columns var(--spring-glide-duration) var(--spring-glide); }
.side-shell[data-collapsed="true"] { grid-template-columns: 48px 1fr; transition: grid-template-columns 220ms var(--ease-out); }
.side-nav { padding: 8px; border-right: 1px solid #e4e4e7; background: #fafafa; display: grid; align-content: start; gap: 4px; overflow: hidden; }
.side-toggle { width: 32px; height: 28px; border: 1px solid #e4e4e7; border-radius: 7px; background: #fff; cursor: pointer; display: grid; place-items: center; transition: scale 100ms var(--ease-out); }
.side-toggle:active { scale: 0.94; }
.side-arr { display: inline-block; font-size: 12px; transition: rotate var(--spring-snap-duration) var(--spring-snap); }
.side-shell[data-collapsed="true"] .side-arr { rotate: 180deg; }
.side-item { display: flex; align-items: center; gap: 8px; height: 30px; padding: 0 7px; border-radius: 7px; font-size: 12px; white-space: nowrap; }
.side-item i { font-style: normal; flex: none; width: 16px; text-align: center; }
.side-txt { opacity: 1; translate: 0 0; transition: opacity 180ms 50ms var(--ease-out), translate 180ms 50ms var(--ease-out); }
.side-shell[data-collapsed="true"] .side-txt { opacity: 0; translate: -4px 0; pointer-events: none; transition: opacity 100ms var(--ease-exit), translate 100ms var(--ease-exit); }
.side-main { display: grid; place-items: center; font-size: 12px; color: #71717a; }
@media (prefers-reduced-motion: reduce) { .side-shell, .side-shell[data-collapsed="true"], .side-arr, .side-txt { translate: 0 0; transition: none; } }
```

```js
document.querySelectorAll('.side-shell').forEach((shell) => {
  shell.querySelector('.side-toggle').addEventListener('click', () => {
    shell.dataset.collapsed = shell.dataset.collapsed !== 'true';
  });
});
```

- **常见错法**：不锁 `white-space: nowrap`，收窄过程中文字逐字折行把侧栏高度撑得乱跳；图标在展开态居中、收起态居左，切换时横向乱闪。
- **减少动态效果**：侧栏列宽与文字显隐直接到位。
- **检查**：`--action "click:.side-toggle"`。逐帧图里图标列稳在左轴，文字先隐后收，展开时栏宽到位同时文字顺滑显影。

## ⌘K 命令面板

- **目的**：引导和反馈。按下快捷键或搜索栏时，面板从视口中上方的锚点迅速浮出并聚焦输入框，选中高亮条随上下键紧贴移动。
- **手感**：打开用 `glide`（或 `--ease-out` `200ms`），关闭用 `--ease-exit` `130ms`；高亮条换位用 `snap`。
- **做法**：面板定在偏上方（距离顶沿约 `18%`），打开时从 `scale: 0.96; translate: 0 -6px; opacity: 0` 到 `1`，不从 `scale(0)` 放大；列表选中背景做成一块独立 `.cmd-active-bg`，随选中项索引 `translate: 0 calc(var(--row) * 32px)` 滑动。
- **代码**：

```html
<div class="cmd-demo" data-open="false" style="--row:0">
  <button class="cmd-trigger" type="button">⌘K 呼出命令面板</button>
  <div class="cmd-dialog" role="dialog" aria-label="命令面板">
    <div class="cmd-input">搜索命令或跳转页面…</div>
    <div class="cmd-list">
      <span class="cmd-active-bg" aria-hidden="true"></span>
      <button class="cmd-row" type="button" data-idx="0">导出弹簧手感变量</button>
      <button class="cmd-row" type="button" data-idx="1">运行逐帧动效检查</button>
    </div>
  </div>
</div>
```

```css
.cmd-demo { position: relative; width: 300px; }
.cmd-trigger { padding: 7px 12px; border: 1px solid #d4d4d8; border-radius: 8px; background: #fff; font: inherit; font-size: 13px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.cmd-trigger:active { scale: 0.97; }
.cmd-dialog { margin-top: 8px; padding: 8px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; box-shadow: 0 14px 30px rgba(0,0,0,.1); transform-origin: top center; opacity: 0; scale: 0.96; translate: 0 -6px; visibility: hidden; pointer-events: none; transition: opacity 130ms var(--ease-exit), scale 130ms var(--ease-exit), translate 130ms var(--ease-exit), visibility 0s 130ms; }
.cmd-demo[data-open="true"] .cmd-dialog { opacity: 1; scale: 1; translate: 0 0; visibility: visible; pointer-events: auto; transition: opacity 180ms var(--ease-out), scale var(--spring-glide-duration) var(--spring-glide), translate var(--spring-glide-duration) var(--spring-glide), visibility 0s; }
.cmd-input { padding: 6px 8px 8px; border-bottom: 1px solid #f4f4f5; font-size: 12px; color: #71717a; }
.cmd-list { position: relative; margin-top: 6px; display: grid; }
.cmd-active-bg { position: absolute; top: 0; left: 0; right: 0; height: 32px; border-radius: 7px; background: #f4f4f5; translate: 0 calc(var(--row, 0) * 32px); transition: translate var(--spring-snap-duration) var(--spring-snap); }
.cmd-row { position: relative; z-index: 1; height: 32px; padding: 0 10px; border: 0; background: none; font: inherit; font-size: 12px; text-align: left; cursor: pointer; transition: scale 100ms var(--ease-out); }
.cmd-row:active { scale: 0.985; }
@media (prefers-reduced-motion: reduce) { .cmd-dialog, .cmd-active-bg { scale: 1; translate: 0 0; transition: none; } .cmd-active-bg { translate: 0 calc(var(--row, 0) * 32px); } }
```

```js
document.querySelectorAll('.cmd-demo').forEach((demo) => {
  demo.querySelector('.cmd-trigger').addEventListener('click', () => {
    demo.dataset.open = demo.dataset.open !== 'true';
  });
  demo.querySelectorAll('.cmd-row').forEach((row) => {
    row.addEventListener('click', () => {
      demo.style.setProperty('--row', row.dataset.idx);
    });
  });
});
```

- **常见错法**：命令面板作为高频效率工具却做 500ms 慢吞吞的缩放加逐行飞入，用户按键时面板还没出完。
- **减少动态效果**：面板只做透明度显隐，高亮条直接跳到选中行。
- **检查**：`--action "click:.cmd-trigger" --action "click:.cmd-row:last-child"`。逐帧图里命令面板从上沿迅速落位，点击第二行时灰底滑块干脆下移。

## 下拉选择

- **目的**：来路和反馈。浮层从触发器下沿展开，箭头同步翻转，选定后浮层快速收起并更新当前值。
- **手感**：打开用 `--ease-out` `180ms`；关闭用 `--ease-exit` `120ms`；箭头旋转用 `snap`。
- **做法**：下拉列表 `transform-origin: top center`，从 `scale: 0.96; translate: 0 -4px; opacity: 0` 展开；菜单项整体同时出现，选中项左侧勾号用 `snap` 显出，选完后 `120ms` 内收起浮层。
- **代码**：

```html
<div class="sel-box" data-open="false">
  <button class="sel-btn" type="button" aria-expanded="false">
    <span class="sel-val">手感：snap（229ms）</span>
    <span class="sel-arr" aria-hidden="true">▾</span>
  </button>
  <div class="sel-pop" role="listbox">
    <button class="sel-opt" type="button" aria-selected="true">✓ 手感：snap（229ms）</button>
    <button class="sel-opt" type="button" aria-selected="false">手感：glide（497ms）</button>
  </div>
</div>
```

```css
.sel-box { position: relative; width: 260px; }
.sel-btn { display: flex; align-items: center; justify-content: space-between; width: 100%; padding: 8px 12px; border: 1px solid #d4d4d8; border-radius: 9px; background: #fff; font: inherit; font-size: 13px; cursor: pointer; transition: scale 100ms var(--ease-out), border-color 150ms var(--ease-out); }
.sel-btn:active { scale: 0.98; }
.sel-arr { transition: rotate var(--spring-snap-duration) var(--spring-snap); }
.sel-box[data-open="true"] .sel-arr { rotate: 180deg; }
.sel-pop { margin-top: 6px; padding: 4px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; box-shadow: 0 10px 24px rgba(0,0,0,.08); transform-origin: top center; opacity: 0; scale: 0.96; translate: 0 -4px; visibility: hidden; pointer-events: none; transition: opacity 120ms var(--ease-exit), scale 120ms var(--ease-exit), translate 120ms var(--ease-exit), visibility 0s 120ms; }
.sel-box[data-open="true"] .sel-pop { opacity: 1; scale: 1; translate: 0 0; visibility: visible; pointer-events: auto; transition: opacity 180ms var(--ease-out), scale 180ms var(--ease-out), translate 180ms var(--ease-out), visibility 0s; }
.sel-opt { display: block; width: 100%; padding: 7px 10px; border: 0; border-radius: 7px; background: none; font: inherit; font-size: 12px; text-align: left; cursor: pointer; transition: background-color 120ms var(--ease-out), scale 100ms var(--ease-out); }
.sel-opt:hover { background: #f4f4f5; }
.sel-opt:active { scale: 0.985; }
@media (prefers-reduced-motion: reduce) { .sel-arr, .sel-pop { scale: 1; translate: 0 0; transition: none; } }
```

```js
document.querySelectorAll('.sel-box').forEach((box) => {
  const btn = box.querySelector('.sel-btn');
  const val = box.querySelector('.sel-val');
  btn.addEventListener('click', () => {
    const open = box.dataset.open !== 'true';
    box.dataset.open = open;
    btn.setAttribute('aria-expanded', open);
  });
  box.querySelectorAll('.sel-opt').forEach((opt) => {
    opt.addEventListener('click', () => {
      val.textContent = opt.textContent.replace(/^✓\s*/, '');
      box.dataset.open = 'false';
      btn.setAttribute('aria-expanded', 'false');
    });
  });
});
```

- **常见错法**：用缓慢的展开手风琴把下方的表单项全部往下顶；关闭和打开一样慢。
- **减少动态效果**：下拉浮层直接显隐，箭头不旋转。
- **检查**：`--action "click:.sel-btn" --action "click:.sel-opt:last-child"`。逐帧图里下拉框紧贴按钮下沿弹出，点选后迅速收起。

## 提示气泡

- **目的**：引导。首次悬停延迟出现，避免鼠标掠过一排图标时沿路闪出一串气泡；一旦已经进入提示态，移到相邻按钮时立即切过去并滑移位置，不重复等延迟。
- **手感**：首次出现用 `--ease-out` `150ms`；相邻按钮之间横移用 `snap`；离开时立即用 `--ease-exit` `110ms` 收起，`350ms` 内回来不再等延迟。
- **做法**：同一组工具栏共用一个 `.tip-floating` 和一个冷却状态 `warm`。首次移入等 `260ms`（演示按钮点击时立即触发并切换到相邻项）才打开；`warm` 期间切到隔壁按钮时延时为 `0ms`，气泡直接用 `translate: var(--tx) 0` 滑到新按钮上方。
- **代码**：

```html
<div class="tip-bar" data-show="false" style="--tx:0px">
  <div class="tip-floating" role="tooltip">对齐网格 (G)</div>
  <button class="tip-tool" type="button" data-tip="对齐网格 (G)" data-x="0">⊞ 网格</button>
  <button class="tip-tool" type="button" data-tip="标尺参考线 (R)" data-x="88">⊢ 标尺</button>
  <button class="tip-tool" type="button" data-tip="像素预览 (P)" data-x="176">▣ 像素</button>
</div>
```

```css
.tip-bar { position: relative; display: inline-flex; gap: 8px; padding-top: 36px; }
.tip-floating { position: absolute; top: 0; left: 0; padding: 4px 9px; border-radius: 6px; background: #18181b; color: #fff; font-size: 11px; white-space: nowrap; pointer-events: none; transform-origin: bottom center; opacity: 0; scale: 0.96; translate: var(--tx, 0px) 4px; transition: opacity 110ms var(--ease-exit), scale 110ms var(--ease-exit), translate var(--spring-snap-duration) var(--spring-snap); }
.tip-bar[data-show="true"] .tip-floating { opacity: 1; scale: 1; translate: var(--tx, 0px) 0; transition: opacity 150ms var(--ease-out), scale 150ms var(--ease-out), translate var(--spring-snap-duration) var(--spring-snap); }
.tip-tool { width: 80px; padding: 7px 0; border: 1px solid #d4d4d8; border-radius: 8px; background: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out), background-color 140ms var(--ease-out); }
.tip-tool:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .tip-floating, .tip-bar[data-show="true"] .tip-floating { scale: 1; transition: opacity 100ms var(--ease-out); } }
```

```js
document.querySelectorAll('.tip-bar').forEach((bar) => {
  const tip = bar.querySelector('.tip-floating');
  let warm = false, timer = null, coolTimer = null;
  const showFor = (btn, immediate = false) => {
    clearTimeout(timer); clearTimeout(coolTimer);
    const delay = (warm || immediate) ? 0 : 260;
    timer = setTimeout(() => {
      warm = true;
      tip.textContent = btn.dataset.tip;
      bar.style.setProperty('--tx', `${btn.dataset.x}px`);
      bar.dataset.show = 'true';
    }, delay);
  };
  bar.querySelectorAll('.tip-tool').forEach((btn) => {
    btn.addEventListener('mouseenter', () => showFor(btn, false));
    btn.addEventListener('click', () => showFor(btn, true));
  });
  bar.addEventListener('mouseleave', () => {
    clearTimeout(timer);
    bar.dataset.show = 'false';
    coolTimer = setTimeout(() => { warm = false; }, 350);
  });
});
```

- **常见错法**：0ms 延迟一碰就弹，鼠标划过工具栏像放鞭炮；或者已经看了一个提示，移到旁边按钮还要再傻等半秒。
- **减少动态效果**：气泡在目标按钮上方直接淡入淡出，不做横向滑移。
- **检查**：`--action "click:.tip-tool:first-of-type" --action "click:.tip-tool:nth-of-type(2)"`。逐帧图里第一次气泡在首枚按钮上方浮出，紧接着点隔壁按钮时气泡直接横滑过去，没有关闭再重等。

## 步骤条推进

- **目的**：来路和反馈。连接线从当前步顺着流向下一步填满，已完成节点打上勾号，下一步圆环轻弹点亮。
- **手感**：连接线推进用 `glide`（`transform-origin: left center` 缩放）；节点点亮与勾号用 `snap`。
- **做法**：两步之间的轨道里放一层 `.step-fill`，推进时用 `scale: 0 1 → 1 1`（不用 `width` 过渡）；线走到的同时目标步圆点从 `scale: 0.94` 升到 `1` 并切换深色边框。
- **代码**：

```html
<div class="stepper" data-step="1">
  <div class="step-track">
    <span class="step-node is-done">✓</span>
    <span class="step-rail"><i class="step-fill f1"></i></span>
    <span class="step-node n2">2</span>
    <span class="step-rail"><i class="step-fill f2"></i></span>
    <span class="step-node n3">3</span>
  </div>
  <button class="step-next" type="button">推进到下一步</button>
</div>
```

```css
.stepper { width: 280px; }
.step-track { display: flex; align-items: center; gap: 6px; margin-bottom: 12px; }
.step-node { width: 26px; height: 26px; border: 1.5px solid #d4d4d8; border-radius: 50%; background: #fff; color: #71717a; font-size: 12px; font-weight: 600; display: grid; place-items: center; transition: scale var(--spring-snap-duration) var(--spring-snap), background-color 180ms var(--ease-out), border-color 180ms var(--ease-out), color 180ms var(--ease-out); }
.step-node.is-done, .stepper[data-step="2"] .n2, .stepper[data-step="3"] .n2, .stepper[data-step="3"] .n3 { background: #18181b; border-color: #18181b; color: #fff; }
.step-rail { flex: 1; height: 3px; border-radius: 99px; background: #e4e4e7; overflow: hidden; }
.step-fill { display: block; width: 100%; height: 100%; background: #18181b; transform-origin: left center; scale: 0 1; transition: scale var(--spring-glide-duration) var(--spring-glide); }
.stepper[data-step="2"] .f1, .stepper[data-step="3"] .f1, .stepper[data-step="3"] .f2 { scale: 1 1; }
.step-next { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.step-next:active { scale: 0.97; }
@media (prefers-reduced-motion: reduce) { .step-node, .step-fill { transition: none; } }
```

```js
document.querySelectorAll('.stepper').forEach((box) => {
  box.querySelector('.step-next').addEventListener('click', () => {
    const cur = Number(box.dataset.step) || 1;
    box.dataset.step = cur >= 3 ? 1 : cur + 1;
  });
});
```

- **常见错法**：连接线还没流过去，第 3 步的圆圈已经在第 0 毫秒突然变黑；用 `width` 过渡进度条引发重排。
- **减少动态效果**：进度条与节点颜色直接切换。
- **检查**：`--action "click:.step-next"`。逐帧图里黑色进度条从左向右顺滑流满轨道，目标节点紧跟着点亮。

## 分页切换

- **目的**：来路。往后翻页时新内容从右侧滑入、旧内容朝左侧退去；往前翻页时方向反转，让用户清楚自己在列表的第几段。
- **手感**：页码滑块与内容横移均用 `snap`（小卡片）或 `glide`（整块列表）。
- **做法**：记录上一次页码 `prev` 与新页码 `next`，根据 `dir = next > prev ? 1 : -1` 决定新内容从 `translate: calc(dir * 14px) 0; opacity: 0` 滑入 `0 0`，同时底部分页器的选中滑块滑向对应页码。
- **代码**：

```html
<div class="pager-box" style="--p:0">
  <div class="pager-stage">
    <div class="pager-pane">第 1 页 · 弹簧预设与物理参数表</div>
  </div>
  <div class="pager-bar">
    <span class="pager-pill" aria-hidden="true"></span>
    <button class="pager-btn" type="button" data-page="0" aria-current="page">1</button>
    <button class="pager-btn" type="button" data-page="1">2</button>
    <button class="pager-btn" type="button" data-page="2">3</button>
  </div>
</div>
```

```css
.pager-box { width: 280px; }
.pager-stage { overflow: hidden; margin-bottom: 10px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fafafa; }
.pager-pane { padding: 14px; font-size: 13px; color: #18181b; transition: translate var(--spring-snap-duration) var(--spring-snap), opacity 180ms var(--ease-out); }
.pager-bar { position: relative; display: inline-grid; grid-template-columns: repeat(3, 32px); padding: 3px; border-radius: 9px; background: #e4e4e7; }
.pager-pill { position: absolute; top: 3px; bottom: 3px; left: 3px; width: 32px; border-radius: 6px; background: #fff; translate: calc(var(--p, 0) * 32px) 0; transition: translate var(--spring-snap-duration) var(--spring-snap); }
.pager-btn { position: relative; z-index: 1; height: 26px; border: 0; background: none; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.pager-btn:active { scale: 0.94; }
@media (prefers-reduced-motion: reduce) { .pager-pane, .pager-pill { transition: none; } }
```

```js
import { enter } from "./motion-kit.js";

document.querySelectorAll('.pager-box').forEach((box) => {
  const pane = box.querySelector('.pager-pane');
  const texts = [
    '第 1 页 · 弹簧预设与物理参数表',
    '第 2 页 · 进场与离场的非对称时长',
    '第 3 页 · 逐帧截图与减少动态效果',
  ];
  let cur = 0;
  box.querySelectorAll('.pager-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      const next = Number(btn.dataset.page);
      if (next === cur) return;
      const dir = next > cur ? 1 : -1;
      cur = next;
      box.style.setProperty('--p', next);
      pane.textContent = texts[next];
      enter(pane, { from: dir > 0 ? 'left' : 'right', distance: 14, feel: 'out' });
    });
  });
});
```

- **常见错法**：不管点上一页还是下一页，内容永远从同一个方向飞进来；位移幅度拉到 `100%` 整屏大飞大跳，连续翻页时眼晕。
- **减少动态效果**：页码滑块直接到位，内容原地切换。
- **检查**：`--action "click:.pager-btn[data-page='2']" --action "click:.pager-btn[data-page='0']"`。逐帧图里往后翻页内容从右向左轻滑入位，往前翻页反方向滑入。

## 状态胶囊展开

- **目的**：来路和反馈。顶部紧凑的后台任务/通话/播放状态胶囊（Dynamic Pill）被点击或状态变更时，由同一个胶囊表面直接用 `morphClip()`（或宽高与圆角插值）展开成带操作按钮的即时卡片；收起时更快缩回胶囊。
- **何时用 / 何时不该用**：用于顶栏常驻的录音中、导出进度、计时器或实时连接状态；普通一次性通知直接用 Toast，不需要常驻顶栏占地方。
- **手感与具体数值**：展开用 `glide`（约 `497ms` 无过冲），胶囊圆角从 `999px` 过渡到面板圆角 `16px`，内部操作区晚 `50ms` 淡入；收起用 `morphClip(..., { reverse: true })`（`feel.exit`，时长减半约 `248ms`）。
- **做法**：胶囊按钮与展开面板对齐同一顶部锚点；打开时显示面板并调 `morphClip(panel, pillBtn, { feel: "glide", radius: 16, fromRadius: 999 })`，关闭时反向裁切回胶囊尺寸再设 `hidden`。
- **代码**：

```html
<div class="island-wrap">
  <button class="island-pill" type="button" aria-expanded="false">
    <span class="island-dot"></span>
    <span>正在导出画布 · 68%</span>
  </button>
  <div class="island-card" role="dialog" aria-label="导出详情" hidden>
    <div class="island-row"><strong>导出 4K 序列帧</strong><span>剩余 4 秒</span></div>
    <div class="island-actions">
      <button class="island-fold" type="button">收起胶囊</button>
    </div>
  </div>
</div>
```

```css
.island-wrap { position: relative; width: 280px; min-height: 96px; display: flex; justify-content: center; align-items: flex-start; padding-top: 6px; }
.island-pill { display: inline-flex; align-items: center; gap: 8px; padding: 7px 14px; border: 0; border-radius: 999px; background: #18181b; color: #faf8f1; font: inherit; font-size: 12.5px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.island-pill:active { scale: 0.96; }
.island-dot { width: 8px; height: 8px; border-radius: 50%; background: #4ade80; }
.island-card { position: absolute; top: 6px; left: 10px; right: 10px; padding: 14px; border-radius: 16px; background: #18181b; color: #faf8f1; box-shadow: 0 12px 28px rgba(0,0,0,.22); }
.island-card[hidden] { display: none; }
.island-row { display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 12px; }
.island-row span { color: #a1a1aa; font-size: 12px; }
.island-fold { padding: 5px 12px; border: 0; border-radius: 8px; background: #3f3f46; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.island-fold:active { scale: 0.96; }
```

```js
import { morphClip, press } from "./motion-kit.js";

document.querySelectorAll('.island-wrap').forEach((wrap) => {
  const pill = wrap.querySelector('.island-pill');
  const card = wrap.querySelector('.island-card');
  const fold = wrap.querySelector('.island-fold');
  press(pill, { scale: 0.96 });
  press(fold, { scale: 0.96 });
  const open = async () => {
    if (!card.hidden) return;
    pill.setAttribute('aria-expanded', 'true');
    card.hidden = false;
    await morphClip(card, pill, { feel: 'glide', radius: 16, fromRadius: 999 });
  };
  const close = async () => {
    if (card.hidden) return;
    pill.setAttribute('aria-expanded', 'false');
    await morphClip(card, pill, { feel: 'glide', radius: 16, fromRadius: 999, reverse: true });
    card.hidden = true;
    pill.focus();
  };
  pill.addEventListener('click', open);
  fold.addEventListener('click', close);
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && !card.hidden) close(); });
});
```

- **常见错法**：用 `transform: scale(0.3, 0.2)` 把大卡片硬压成扁椭圆，圆角和里面的文字被挤得严重变形；关闭时直接 `display: none` 瞬移消失。
- **减少动态效果**：`morphClip()` 自动降级为 `200ms` 原位透明度淡入与淡出。
- **检查**：`--action "click:.island-pill" --action "click:.island-fold"`。逐帧图里黑色胶囊边缘向左右下方平滑扩成圆角卡片，文字始终保持 1:1 不变形，收起时加速缩回胶囊中心。

## 磁性图标坞

- **目的**：反馈和引导。指针掠过底部工具栏（Dock）时，当前指向的图标与左右相邻图标按高斯距离平滑放大托起，离开后干脆归位。
- **何时用 / 何时不该用**：用于画布工具、桌面工作台底部快捷坞（5–8 个图标）；普通顶部文字导航栏或移动端底部 Tab 栏不该用磁性放大（触屏没有悬停游走，放大反而导致误触）。
- **手感与具体数值**：距离中心 `d` 像素的图标缩放 `scale = 1 + 0.24 * Math.exp(-(d * d) / 2600)`（最大放大不超过 `1.24` 倍，上浮不超过 `-5px`）；移入与移出用 `snap`（`229ms`），点击按下缩到 `0.94`。
- **做法**：用 `translate` 与 `scale` 做视觉放大，不改图标容器的实际 `width`（避免整排工具栏在鼠标移动时左右剧烈抖动挤压）。
- **代码**：

```html
<div class="dock-bar" role="toolbar" aria-label="画布工具坞">
  <button class="dock-item" type="button" aria-label="选择">↖</button>
  <button class="dock-item" type="button" aria-label="画笔">✎</button>
  <button class="dock-item" type="button" aria-label="裁切">⌖</button>
  <button class="dock-item" type="button" aria-label="图层">❖</button>
</div>
```

```css
.dock-bar { display: inline-flex; align-items: center; gap: 8px; padding: 8px 12px; border: 1px solid #e4e4e7; border-radius: 16px; background: #faf8f1; }
.dock-item { width: 38px; height: 38px; border: 1px solid #d4d4d8; border-radius: 10px; background: #fff; color: #18181b; font-size: 16px; display: grid; place-items: center; cursor: pointer; transform-origin: center bottom; translate: 0 var(--dy, 0px); scale: var(--sc, 1); transition: translate var(--spring-snap-duration) var(--spring-snap), scale var(--spring-snap-duration) var(--spring-snap), background-color 150ms var(--ease-out); }
.dock-item:hover { background: #18181b; color: #fff; --sc: 1.22; --dy: -4px; }
.dock-item:active { scale: 0.94; translate: 0 0; transition: scale 90ms var(--ease-out); }
@media (hover: none), (prefers-reduced-motion: reduce) { .dock-item, .dock-item:hover { translate: 0 0 !important; scale: 1 !important; transition: none; } }
```

```js
document.querySelectorAll('.dock-bar').forEach((bar) => {
  const items = [...bar.querySelectorAll('.dock-item')];
  bar.addEventListener('pointermove', (e) => {
    if (e.pointerType === 'touch' || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    items.forEach((el) => {
      const r = el.getBoundingClientRect();
      const d = e.clientX - (r.left + r.width / 2);
      const w = Math.exp(-(d * d) / 2600);
      el.style.setProperty('--sc', (1 + 0.24 * w).toFixed(3));
      el.style.setProperty('--dy', `${(-5 * w).toFixed(1)}px`);
    });
  });
  bar.addEventListener('pointerleave', () => {
    items.forEach((el) => {
      el.style.removeProperty('--sc');
      el.style.removeProperty('--dy');
    });
  });
});
```

- **常见错法**：在 `pointermove` 里直接改 `width/height` 导致旁边图标被推得乱跳，用户根本点不准想点的按钮；放大倍数设到 `1.8` 倍以上遮挡上方画布。
- **减少动态效果**：锁定 `scale: 1; translate: 0 0`，悬停只改变背景与图标颜色对比。
- **检查**：`--action "hover:.dock-item:nth-child(2)" --action "unhover" --action "click:.dock-item:nth-child(2)"`。逐帧图里第 2 个图标随悬停平滑升起放大、邻项微幅联动，移开后干脆回落。
