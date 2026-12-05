# 滚动与指针动效

主入口：[patterns.md](patterns.md)。

## 目录

- [滚动进度](#滚动进度)
- [滚动驱动章节](#滚动驱动章节)
- [吸附章节](#吸附章节)
- [克制的视差](#克制的视差)
- [吸顶栏收缩](#吸顶栏收缩)
- [磁吸按钮](#磁吸按钮)
- [光标高光](#光标高光)
- [3D 倾斜卡片](#3d-倾斜卡片)
- [拖拽惯性](#拖拽惯性)
- [横向卡片](#横向卡片)
- [分步滚轮切换](#分步滚轮切换)
- [悬停链接浮动预览](#悬停链接浮动预览)

## 滚动进度

- **目的**：引导。在长文或长流程里标明当前读到哪、还剩多少。
- **手感**：进度跟手直连，不额外叠加慢缓动。
- **做法**：用 `2–3px` 高的顶栏细线，通过 `scaleX(var(--p, 0))`（`transform-origin: left`）推进。支持 CSS Scroll-Driven Animations 的浏览器直接用 `animation-timeline: scroll(root)`；不支持时在 `scroll` 事件里用 `requestAnimationFrame` 更新 `--p`。短页面（不足两屏）和后台工作台不加。
- **代码**：

```html
<div class="prog-demo">
  <div class="prog-track"><div class="prog-bar"></div></div>
  <button class="prog-step" type="button">推进阅读进度</button>
</div>
```

```css
.prog-demo { width: 280px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; }
.prog-track { height: 4px; margin-bottom: 12px; border-radius: 99px; background: #e4e4e7; overflow: hidden; }
.prog-bar { height: 100%; background: #18181b; transform-origin: left center; scale: var(--p, 0.25) 1; transition: scale 160ms var(--ease-out); }
@supports (animation-timeline: scroll()) { .prog-bar[data-scroll-bound="true"] { animation: scroll-grow linear both; animation-timeline: scroll(nearest); } }
@keyframes scroll-grow { from { scale: 0 1; } to { scale: 1 1; } }
.prog-step { padding: 7px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.prog-step:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .prog-bar { transition: none; } }
```

```js
document.querySelectorAll('.prog-demo').forEach((box) => {
  const bar = box.querySelector('.prog-bar');
    let p = 0.25; box.querySelector('.prog-step').addEventListener('click', () => { p = p >= 1 ? 0.25 : Number((p + 0.25).toFixed(2)); bar.style.setProperty('--p', p);
  });
});
```

- **常见错法**：用 `width: 0% → 100%` 加上 `transition: width .5s ease`，快速滚动时进度条滞后半拍且每帧重排。
- **减少动态效果**：保留进度条直接指示位置（因为它是信息指示，不是装饰位移），去掉过渡延迟。
- **检查**：`--action "click:.prog-step"`。逐帧图里黑条从左向右按比例延展，左端锚定不动。
- **参考**：[Chrome Scroll-driven Animations](https://developer.chrome.com/docs/css-ui/scroll-driven-animations) 的 `scroll()` 时间线用法。

## 滚动驱动章节

- **目的**：引导。在长叙事落地页的关键转折处，让一两处核心图表随滚动推进展开。
- **手感**：进度直接绑定滚动位置，或进入视口时用 `flow`。
- **做法**：整页最多只给 1–2 个真正需要引导的核心章节做滚动展开，普通正文块、文档页、后台列表一律直接显示。现代浏览器用 `animation-timeline: view()` 并设 `animation-range: entry 15% cover 35%`；不支持时退回 `IntersectionObserver` 触发一次 `translate: 0 12px → 0 0`。往回滚时状态不卡死。
- **代码**：

```html
<div class="chapter-card" data-in="true">
  <div class="chapter-meter"><span class="chapter-fill"></span></div> <p class="chapter-caption">关键章节：随视口推进展开</p> <button class="chapter-btn" type="button">模拟滚入</button>
</div>
```

```css
.chapter-card { width: 280px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; }
.chapter-meter { height: 8px; border-radius: 99px; background: #f4f4f5; overflow: hidden; }
.chapter-fill { display: block; height: 100%; background: #18181b; transform-origin: left center; scale: 0.2 1; transition: scale var(--spring-flow-duration) var(--spring-flow); }
.chapter-caption { margin: 8px 0 10px; opacity: 0.5; translate: 0 8px; transition: opacity 280ms var(--ease-out), translate 280ms var(--ease-out); }
.chapter-card[data-in="true"] .chapter-fill { scale: 0.88 1; }
.chapter-card[data-in="true"] .chapter-caption { opacity: 1; translate: 0 0; }
.chapter-btn { padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.chapter-btn:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .chapter-fill, .chapter-caption { translate: 0 0; transition: none; } }
```

```js
document.querySelectorAll('.chapter-card').forEach((card) => {
  card.querySelector('.chapter-btn').addEventListener('click', () => {
    card.dataset.in = 'false';
    requestAnimationFrame(() => requestAnimationFrame(() => { card.dataset.in = 'true'; }));
  });
});
```

- **常见错法**：滚入淡入元素未在首屏渲染前同步预隐，导致滚到视口时已清晰可见的内容突然闪黑重播（触发 `scroll-flash-replay`）；或必须滚到精准像素才能看清字。
- **减少动态效果**：章节内容与图表直接以最终完整态显示，不随滚动移位。
- **检查**：`--action "click:.chapter-btn"`。逐帧图里图表进度与说明文字同向顺滑到位，无大幅飞入。

## 吸附章节

- **目的**：引导和来路。在固定左文右图或全屏分步演示里，切换当前激活的步骤指示。
- **手感**：步骤指示与配图切换用 `glide`。
- **做法**：用原生 `scroll-snap-type: y proximity`（慎用强制锁死用户的 `mandatory`），只在实际切换章节时更新左侧指示条与右侧画面：旧画面往上微移 `-8px` 淡出，新画面从下 `8px` 升起淡入。长文阅读页和表单页不该用滚动吸附。
- **代码**：

```html
<div class="snap-stage" data-step="1">
  <div class="snap-tabs"> <button class="snap-tab" type="button" data-to="1">01 采集</button> <button class="snap-tab" type="button" data-to="2">02 校验</button> </div> <div class="snap-view"> <div class="snap-pane pane-1">自动抓取首屏与交互帧</div> <div class="snap-pane pane-2">比对位移幅度与时长上限</div> </div>
</div>
```

```css
.snap-stage { width: 280px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; }
.snap-tabs { display: flex; gap: 6px; margin-bottom: 10px; }
.snap-tab { padding: 6px 10px; border: 1px solid #e4e4e7; border-radius: 7px; background: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out), background-color 150ms var(--ease-out), color 150ms var(--ease-out); }
.snap-tab:active { scale: 0.96; }
.snap-stage[data-step="1"] .snap-tab[data-to="1"], .snap-stage[data-step="2"] .snap-tab[data-to="2"] { background: #18181b; color: #fff; border-color: #18181b; }
.snap-view { display: grid; padding: 12px; border-radius: 8px; background: #f4f4f5; overflow: hidden; }
.snap-pane { grid-area: 1 / 1; opacity: 0; translate: 0 8px; transition: opacity 150ms var(--ease-exit), translate 150ms var(--ease-exit); }
.snap-stage[data-step="1"] .pane-1, .snap-stage[data-step="2"] .pane-2 { opacity: 1; translate: 0 0; transition: opacity 220ms var(--ease-out), translate var(--spring-glide-duration) var(--spring-glide); }
@media (prefers-reduced-motion: reduce) { .snap-pane { translate: 0 0; transition: opacity 120ms var(--ease-out); } }
```

```js
document.querySelectorAll('.snap-stage').forEach((stage) => {
  stage.querySelectorAll('.snap-tab').forEach((btn) => {
    btn.addEventListener('click', () => { stage.dataset.step = btn.dataset.to; });
  });
});
```

- **常见错法**：在普通营销页劫持滚轮一次只准滚一屏；切换章节时配图和文字往相反方向飞。
- **减少动态效果**：章节画面只做原位淡入淡出，取消吸附位移。
- **检查**：`--action "click:.snap-tab[data-to='2']"`。逐帧图里旧步骤淡去，新步骤从下方短距离补位。

## 克制的视差

- **目的**：品牌与空间纵深。用清晰的速度差拉开远、中、近景层次，又不干扰阅读与点击。
- **手感**：随滚动 1:1 `rAF` 直连（尽量避免过重的 `lerp` 拖尾橡胶感）；按页面气质分两档控制幅度：
  - **常规工具 / 内容卡片微视差**：给首屏单张配图或背景层加 `0.05–0.1` 的速度差，相对位移 `8–16px`。
  - **品牌 / 艺术展示首屏多平面景深**：按远→中→近安排 3–4 档速度差（参考底图 `+28–40px`、中景文案 `+12–20px` 配柔和淡退、案例墙/前景遮挡 `-10` 到 `-28px`，前后景相对分离 `45–68px`；中后段全幅视觉底图可加 `16–24px` 慢视差），底图预留出血防露白，可点击按钮放在稳定区；初始化视差进度必须按当前真实滚动位置计算（避免硬写 `0.5` 导致首次滚入倒退跳动）。
- **什么时候不该用**：文字段落、表单、数据表格、密集业务卡片区绝不用视差，否则阅读时行距忽大忽小。触屏设备若帧率不稳直接关掉视差，保持静态对齐。
- **滚入预隐提醒**：凡滚动进入视口触发淡入的章节与卡片，必须在首屏渲染前通过同步 CSS/首帧类名预隐为 `opacity: 0`，严禁在滚入视口时把原本已清晰可见的文字拉回透明重播（触发 `scroll-flash-replay`）。
- **代码**：

```html
<div class="parallax-box" data-shifted="false">
  <div class="parallax-bg">背景层（位移 6px）</div> <div class="parallax-fg">前景卡片（位移 12px）</div> <button class="parallax-btn" type="button">模拟滚动视差</button>
</div>
```

```css
.parallax-box { position: relative; width: 280px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; overflow: hidden; }
.parallax-bg { padding: 10px; border-radius: 8px; background: #f4f4f5; color: #71717a; font-size: 13px; translate: 0 0; transition: translate var(--spring-flow-duration) var(--spring-flow); }
.parallax-fg { margin: -6px 0 10px 16px; padding: 10px 12px; border: 1px solid #d4d4d8; border-radius: 8px; background: #fff; box-shadow: 0 6px 16px rgba(0,0,0,.08); translate: 0 0; transition: translate var(--spring-flow-duration) var(--spring-flow); }
.parallax-box[data-shifted="true"] .parallax-bg { translate: 0 -6px; }
.parallax-box[data-shifted="true"] .parallax-fg { translate: 0 -12px; }
.parallax-btn { padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.parallax-btn:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .parallax-bg, .parallax-fg, .parallax-box[data-shifted="true"] .parallax-bg, .parallax-box[data-shifted="true"] .parallax-fg { translate: 0 0; transition: none; } }
```

```js
document.querySelectorAll('.parallax-box').forEach((box) => {
  box.querySelector('.parallax-btn').addEventListener('click', () => {
    box.dataset.shifted = box.dataset.shifted !== 'true';
  });
});
```

- **常见错法**：在普通内容页或文字密集区做夸张视差导致行距晃动；展示页底图未留出血露出白边，或把可点击按钮放在剧烈位移的视差层上导致点不准；视差进度初始化写死 `0.5` 导致首次滚入倒退一跳；滚入淡入未同步预隐导致闪灭重播。
- **减少动态效果**：前后景全部锁定 `translate: 0 0`，随页面正常刚性滚动。
- **检查**：`--action "click:.parallax-btn"`；全屏视差另用 `--scroll-film <首屏选择器>` 确认 0→100% 与倒回 50% 无露白、无卡顿。

## 吸顶栏收缩

- **目的**：引导。向下滚动进入阅读态时收紧顶栏，把屏幕空间让给正文。
- **手感**：`glide`（或 `220ms --ease-out`）。
- **做法**：不用 `height` 和 `padding` 逐帧重排。给顶栏固定高度，向下滚过阈值（如 `32px`）时只切一次 `data-compact="true"`：顶栏背景浮现边框与阴影，内部行或副标题用 `scale` / `translate` 收紧；必须留出至少 `12px` 的回滞区间（hysteresis），防止在临界点上下抖动。
- **代码**：

```html
<div class="sticky-demo" data-compact="false">
  <header class="sticky-bar"> <strong class="sticky-brand">Oil Studio</strong> <span class="sticky-sub">v2.4 工作台</span> <button class="sticky-toggle" type="button">切换紧凑态</button> </header>
</div>
```

```css
.sticky-demo { width: 300px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fafafa; overflow: hidden; }
.sticky-bar { display: flex; align-items: center; justify-content: space-between; padding: 12px 14px; background: #fff; border-bottom: 1px solid transparent; transform-origin: top center; transition: translate 220ms var(--ease-out), border-color 220ms var(--ease-out), box-shadow 220ms var(--ease-out); }
.sticky-brand { display: inline-block; transform-origin: left center; transition: scale 220ms var(--ease-out); }
.sticky-sub { font-size: 12px; color: #71717a; transition: opacity 150ms var(--ease-exit), translate 150ms var(--ease-exit); }
.sticky-toggle { padding: 5px 10px; border: 0; border-radius: 6px; background: #18181b; color: #fff; font: inherit; font-size: 13px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.sticky-toggle:active { scale: 0.96; }
.sticky-demo[data-compact="true"] .sticky-bar { border-color: #e4e4e7; box-shadow: 0 4px 12px rgba(0,0,0,.05); }
.sticky-demo[data-compact="true"] .sticky-brand { scale: 0.92; }
.sticky-demo[data-compact="true"] .sticky-sub { opacity: 0; translate: 0 -4px; }
@media (prefers-reduced-motion: reduce) { .sticky-bar, .sticky-brand, .sticky-sub { scale: 1; translate: 0 0; transition: none; } }
```

```js
document.querySelectorAll('.sticky-demo').forEach((demo) => {
  demo.querySelector('.sticky-toggle').addEventListener('click', () => {
    demo.dataset.compact = demo.dataset.compact !== 'true';
  });
});
```

- **常见错法**：在临界点没有回滞，顶栏缩小后页面变短又触发放大，陷入无限抽搐；收缩时改变文档流高度把正文往上拽。
- **减少动态效果**：直接切换顶栏底边线与紧凑样式，不做缩放过渡。
- **检查**：`--action "click:.sticky-toggle"`。逐帧图里副标淡出、主标题微收、底边阴影浮现，外框不跳动。

## 磁吸按钮

- **目的**：品牌和反馈。在指针靠近主行动点时轻轻迎上去，增强触感。
- **手感**：靠近时用 `180ms --ease-out`；离开复位用 `snap`。
- **做法**：按钮最大偏移严格限制在 `3–4px` 以内（文字可同向多走 `1px`）。**什么时候不该用**：并排的工具栏图标、密集表格操作、弹窗里的「取消/删除」绝不用磁吸，否则容易误点旁边的按钮；一页最多给 1 个独立的主 CTA 使用。触屏设备（`@media (hover: none)`）没有悬停指针，直接不启用，只保留 `:active` 按压缩放。
- **代码**：

```html
<button class="mag-btn" type="button">
  <span class="mag-label">预约演示</span>
</button>
```

```css
.mag-btn { padding: 10px 18px; border: 0; border-radius: 999px; background: #18181b; color: #fff; font: inherit; cursor: pointer; translate: var(--mx, 0px) var(--my, 0px); scale: 1; transition: translate var(--spring-snap-duration) var(--spring-snap), scale 160ms var(--ease-out); }
.mag-btn:hover { translate: var(--mx, 3px) var(--my, -2px); scale: 1.02; transition: translate 180ms var(--ease-out), scale 160ms var(--ease-out); }
.mag-btn:active { scale: 0.96; transition: scale 90ms var(--ease-out); }
.mag-label { display: inline-block; pointer-events: none; }
@media (hover: none), (prefers-reduced-motion: reduce) { .mag-btn, .mag-btn:hover, .mag-btn:active { translate: 0 0; scale: 1; transition: none; } }
```

```js
document.querySelectorAll('.mag-btn').forEach((btn) => {
  btn.addEventListener('pointermove', (e) => {
    if (e.pointerType === 'touch') return; const r = btn.getBoundingClientRect(); const dx = Math.max(-4, Math.min(4, ((e.clientX - (r.left + r.width / 2)) / r.width) * 8)); const dy = Math.max(-3, Math.min(3, ((e.clientY - (r.top + r.height / 2)) / r.height) * 6)); btn.style.setProperty('--mx', `${dx.toFixed(1)}px`); btn.style.setProperty('--my', `${dy.toFixed(1)}px`); }); btn.addEventListener('pointerleave', () => { btn.style.setProperty('--mx', '0px'); btn.style.setProperty('--my', '0px');
  });
});
```

- **常见错法**：磁吸半径设得太大、偏移达到 `15–20px`，鼠标想移开却被按钮追着跑；松开时用慢绵羊弹簧晃好几下。
- **减少动态效果**：锁定 `translate: 0 0`，只保留点击时的明度变化。
- **检查**：`--action "hover:.mag-btn" --action "unhover" --action "click:.mag-btn"`。逐帧图里悬停时按钮向指针微偏 3px，移开后干脆回中。

## 光标高光

- **目的**：品牌和引导。用柔和的局部反光勾勒深色或细边框卡片的材质边界。
- **手感**：光斑坐标直连指针；光斑显隐用 `180ms --ease-out`。
- **做法**：用卡片上的 CSS 变量 `--gx`、`--gy` 控制一层 `radial-gradient` 伪元素，`opacity` 在悬停时从 `0` 升到 `1`，绝不用一个全屏跟着鼠标跑的大圆球挡视线。**什么时候不该用**：长篇阅读区、表单输入区、高对比浅底表格不用光标高光，会变成视觉噪点。触屏设备（`hover: none`）默认隐藏光斑，保持静态边框。
- **代码**：

```html
<button class="glow-card" type="button">
  <strong>局部材质高光</strong>
  <span>仅在指针掠过时照亮边框与表层</span>
</button>
```

```css
.glow-card { position: relative; display: grid; gap: 4px; width: 260px; padding: 14px; text-align: left; border: 1px solid #3f3f46; border-radius: 12px; background: #18181b; color: #f4f4f5; font: inherit; cursor: pointer; overflow: hidden; transition: scale 100ms var(--ease-out), border-color 180ms var(--ease-out); }
.glow-card::before { content: ""; position: absolute; inset: 0; pointer-events: none; opacity: 0; background: radial-gradient(160px circle at var(--gx, 50%) var(--gy, 50%), rgba(255,255,255,.14), transparent 75%); transition: opacity 180ms var(--ease-out); }
.glow-card:hover { border-color: #71717a; }
.glow-card:hover::before { opacity: 1; }
.glow-card:active { scale: 0.985; }
.glow-card span { font-size: 13px; color: #a1a1aa; }
@media (hover: none), (prefers-reduced-motion: reduce) { .glow-card::before { display: none; } }
```

```js
document.querySelectorAll('.glow-card').forEach((card) => {
  card.addEventListener('pointermove', (e) => {
    if (e.pointerType === 'touch') return; const r = card.getBoundingClientRect(); card.style.setProperty('--gx', `${Math.round(e.clientX - r.left)}px`); card.style.setProperty('--gy', `${Math.round(e.clientY - r.top)}px`);
  });
});
```

- **常见错法**：做一个全局自定义鼠标光球且带 `300ms` 延迟拖尾；光斑太亮导致白字看不清。
- **减少动态效果**：隐藏径向光斑层，悬停只保留边框变亮。
- **检查**：`--action "hover:.glow-card" --action "click:.glow-card"`。逐帧图里悬停时柔光在卡片内浮现，不溢出边界，点击有按压回应。

## 3D 倾斜卡片

- **目的**：品牌。给单张会员卡、徽章或硬件展示卡一点实体翻转的光泽。
- **手感**：倾斜角度用 `180ms --ease-out`；离开回正用 `glide`。
- **做法**：`perspective: 800px`，最大旋转角度严格控制在 `3–4deg` 以内。**什么时候不该用**：里面有可点击按钮、输入框、多行小字的业务卡片绝不用 3D 倾斜，因为倾斜会让文字发虚、按钮热区偏移；同屏最多 1 张展示卡使用。触屏设备不绑陀螺仪也不做触摸倾斜，直接保持平面。
- **代码**：

```html
<button class="tilt-card" type="button">
  <strong>纪念版黑卡 · 042</strong>
  <span>倾角上限 4°，离开顺滑回正</span>
</button>
```

```css
.tilt-card { display: grid; gap: 6px; width: 260px; padding: 16px; text-align: left; border: 1px solid #d4d4d8; border-radius: 12px; background: linear-gradient(135deg, #fff, #f4f4f5); font: inherit; cursor: pointer; transform: perspective(800px) rotateX(var(--rx, 0deg)) rotateY(var(--ry, 0deg)); transition: transform var(--spring-glide-duration) var(--spring-glide), box-shadow 200ms var(--ease-out), scale 100ms var(--ease-out); }
.tilt-card:hover { --rx: 3deg; --ry: -3deg; box-shadow: 0 10px 24px rgba(0,0,0,.1); transition: transform 180ms var(--ease-out), box-shadow 180ms var(--ease-out), scale 100ms var(--ease-out); }
.tilt-card:active { scale: 0.98; }
.tilt-card span { font-size: 13px; color: #52525b; }
@media (hover: none), (prefers-reduced-motion: reduce) { .tilt-card, .tilt-card:hover { transform: none; scale: 1; transition: none; } }
```

```js
document.querySelectorAll('.tilt-card').forEach((card) => {
  card.addEventListener('pointermove', (e) => {
    if (e.pointerType === 'touch') return; const r = card.getBoundingClientRect(); const rx = (((e.clientY - r.top) / r.height - 0.5) * -6).toFixed(2); const ry = (((e.clientX - r.left) / r.width - 0.5) * 6).toFixed(2); card.style.setProperty('--rx', `${rx}deg`); card.style.setProperty('--ry', `${ry}deg`); }); card.addEventListener('pointerleave', () => { card.style.setProperty('--rx', '0deg'); card.style.setProperty('--ry', '0deg');
  });
});
```

- **常见错法**：倾角干到 `15–20deg` 像扑克牌翻跟头；一排 8 张功能卡片全加 3D 倾斜，鼠标扫过去整排乱晃。
- **减少动态效果**：取消 3D 透视旋转，悬停只加深阴影。
- **检查**：`--action "hover:.tilt-card" --action "unhover" --action "click:.tilt-card"`。逐帧图里卡片微倾 3° 并带出柔和阴影，移开后平稳回正。

## 拖拽惯性

- **目的**：反馈和来路。松手后顺着脱手速度滑向最近的停靠点，到头有阻尼回弹。
- **手感**：跟手阶段直接写位移；松手归位用 `glide`，带上松手速度。
- **做法**：整条轨道交给 `drag()` 横向拖动，停靠点写进 `snaps`。松手时按脱手速度把落点往前投射，落入离投射落点最近的一档，所以轻轻一甩就能翻到下一档。已经在第一档或最后一档还继续拉，由 `drag()` 的橡皮筋给阻力（越拉越重），松手弹回边界。按钮是同一套位置的另一个入口。
- **代码**：

```html
<div class="flick-track" data-pos="0">
  <div class="flick-Shuttle"> <span class="flick-chip">第 1 组</span> <span class="flick-chip">第 2 组</span> </div> <button class="flick-next" type="button">拨向下一停靠点</button>
</div>
```

```css
.flick-track { width: 260px; padding: 12px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; overflow: hidden; }
.flick-Shuttle { display: flex; gap: 10px; margin-bottom: 10px; cursor: grab; user-select: none; }
.flick-chip { flex: 0 0 180px; padding: 14px; border-radius: 8px; background: #f4f4f5; font-weight: 500; }
.flick-next { padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.flick-next:active { scale: 0.96; }
```

```js
import { drag } from "./motion-kit.js";

document.querySelectorAll('.flick-track').forEach((track) => {
  const STOPS = [0, -110];
  const ctl = drag(track.querySelector('.flick-Shuttle'), {
    axis: 'x', min: STOPS[STOPS.length - 1], max: STOPS[0], snaps: STOPS,
    onSettle: (x) => { track.dataset.pos = String(STOPS.indexOf(x)); },
  });
  track.querySelector('.flick-next').addEventListener('click', () => ctl.set(ctl.get() === STOPS[0] ? STOPS[1] : STOPS[0]));
});
```

- **常见错法**：松手后立刻死停在半路不归位；只看拖了多远、不看甩得多快；已经拉到最后一页还毫无反应，看不出是卡住了还是没内容了；只有按钮能换档，手指拖不动。
- **减少动态效果**：跟手拖动保留；松手或点按钮后直接切换到目标停靠档位，不做惯性滑行与越界回弹。
- **检查**：`--action "click:.flick-next"`。逐帧图里轨道先迅速起速再阻尼停靠在第二组，无过冲乱晃。用手再确认：轻轻一甩能翻到下一档；在最后一档继续往左拉越来越重，松手弹回。
- **参考**：[WWDC Animate with springs](https://developer.apple.com/videos/play/wwdc2023/10158/) 关于手势脱手速度衔接无过冲弹簧的讲解。

## 横向卡片

- **目的**：引导和来路。让同一层级的画廊或推荐卡横向顺滑切换，并给桌面与触屏一致的入口。
- **手感**：卡片位移用 `glide`；悬停上浮用 `180ms --ease-out`。
- **做法**：触屏用原生横向滚动加 `scroll-snap-type: x mandatory`；桌面补齐左右切换按钮（触屏没有悬停，翻页入口不能只靠 `:hover` 才显示）。单张卡片悬停上浮不超过 `3px`。切页时整轨朝同一方向推进，到达首尾时轻轻顶一下（`10–12px`）再回弹。
- **代码**：

```html
<div class="rail-box" data-index="0">
  <div class="rail-head"> <strong>精选模板</strong> <button class="rail-btn" type="button">下一张</button> </div> <div class="rail-viewport"> <div class="rail-strip"> <div class="rail-card">01 财务看板</div> <div class="rail-card">02 研发周报</div> </div> </div>
</div>
```

```css
.rail-box { width: 280px; padding: 12px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; }
.rail-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
.rail-btn { padding: 5px 10px; border: 0; border-radius: 6px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.rail-btn:active { scale: 0.96; }
.rail-viewport { overflow: hidden; }
.rail-strip { display: flex; gap: 10px; translate: 0 0; transition: translate var(--spring-glide-duration) var(--spring-glide); }
.rail-box[data-index="1"] .rail-strip { translate: -150px 0; }
.rail-card { flex: 0 0 180px; padding: 16px 14px; border: 1px solid #e4e4e7; border-radius: 9px; background: #fafafa; translate: 0 0; transition: translate 180ms var(--ease-out), box-shadow 180ms var(--ease-out); }
.rail-card:hover { translate: 0 -3px; box-shadow: 0 6px 16px rgba(0,0,0,.08); }
@media (prefers-reduced-motion: reduce) { .rail-strip, .rail-card, .rail-card:hover { translate: 0 0; transition: none; } }
```

```js
document.querySelectorAll('.rail-box').forEach((box) => {
  box.querySelector('.rail-btn').addEventListener('click', () => {
    box.dataset.index = box.dataset.index === '1' ? '0' : '1';
  });
});
```

- **常见错法**：开启自动轮播每 2 秒自己乱跳，用户正要点击却滑走了；把左右翻页按钮藏在 `:hover` 里导致触屏和平板没法翻页。
- **减少动态效果**：点击翻页直接切到下一张位置，卡片悬停不上浮。
- **检查**：`--action "hover:.rail-card" --action "click:.rail-btn"`。逐帧图里悬停微浮 3px，点击后整轨向左顺滑停靠。

## 分步滚轮切换

- **目的**：来路和反馈。把同一次滚轮或触控板惯性序列合并为「一步一格」的章节切换（One-Gesture-One-Step），支持中途反向重定向与首尾越界 `12px` 顶头回弹。
- **何时用 / 何时不该用**：用于全屏作品封面、分步演示展厅或分镜切换（对应 GSAP Observer 模式）；普通长文阅读、商品列表和后台工作台绝不拦截滚轮做分步切换。
- **手感与具体数值**：章节舞台位移用 `glide`（约 `497ms` 无过冲）；越界回弹往返 `12px`（去程 `90ms --ease-out`，回程 `snap`）；惯性冷却锁 `420ms`，确保一次触控板轻扫只前进一格。
- **做法**：监听 `wheel` 与上/下按钮点击；切换中途若收到反向指令，由 `play()` 直接从当前计算位置平滑折返（`retarget`）；已到第 1 步再往上或最后一步再往下时，触发 `12px` 阻尼顶头反馈。
- **代码**：

```html
<div class="step-wheel" data-idx="0">
  <div class="sw-bar">
    <span class="sw-status">第 1 / 3 幕 · 惯性合并一步一格</span>
    <div class="sw-btns">
      <button class="sw-prev" type="button">↑ 上一幕</button>
      <button class="sw-next" type="button">↓ 下一幕</button>
    </div>
  </div>
  <div class="sw-viewport">
    <div class="sw-track">
      <div class="sw-slide">01 · 识别滚轮意图，锁定余波不连跳</div>
      <div class="sw-slide">02 · 中途反向输入立即从当前位置折返</div>
      <div class="sw-slide">03 · 首尾越界轻轻顶一下 12px 回弹</div>
    </div>
  </div>
</div>
```

```css
.step-wheel { width: 290px; padding: 12px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; }
.sw-bar { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; font-size: 12px; }
.sw-btns { display: flex; gap: 4px; }
.sw-prev, .sw-next { padding: 5px 9px; border: 1px solid #d4d4d8; border-radius: 6px; background: #faf8f1; color: #18181b; font: inherit; font-size: 11.5px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.sw-prev:active, .sw-next:active { scale: 0.96; }
.sw-viewport { height: 76px; border-radius: 9px; background: #18221e; color: #faf8f1; overflow: hidden; }
.sw-track { display: grid; grid-auto-rows: 76px; }
.sw-slide { display: flex; align-items: center; padding: 0 14px; font-size: 13px; }
```

```js
import { play } from "./motion-kit.js";

document.querySelectorAll('.step-wheel').forEach((box) => {
  const track = box.querySelector('.sw-track');
  const status = box.querySelector('.sw-status');
  const h = 76, max = 2;
  let idx = 0, locked = false;
  const go = async (dir) => {
    const next = idx + dir;
    if (next < 0 || next > max) {
      const base = -idx * h;
      const bump = base - dir * 12;
      await play(track, [{ translate: `0 ${base}px` }, { translate: `0 ${bump}px`, offset: 0.35 }, { translate: `0 ${base}px` }], { feel: 'snap', duration: 240 });
      return;
    }
    const prevY = -idx * h;
    idx = next;
    box.dataset.idx = String(idx);
    status.textContent = `第 ${idx + 1} / 3 幕 · 惯性合并一步一格`;
    play(track, [{ translate: `0 ${prevY}px` }, { translate: `0 ${-idx * h}px` }], { feel: 'glide' });
  };
  box.querySelector('.sw-next').addEventListener('click', () => go(1));
  box.querySelector('.sw-prev').addEventListener('click', () => go(-1));
  box.addEventListener('wheel', (e) => {
    e.preventDefault();
    if (locked || Math.abs(e.deltaY) < 8) return;
    locked = true;
    go(e.deltaY > 0 ? 1 : -1);
    setTimeout(() => { locked = false; }, 420);
  }, { passive: false });
});
```

- **常见错法**：直接按每次 `wheel` 事件触发切屏，苹果触控板一划连跳 3 屏；动画播放期间把反方向按键完全吞掉不响应。
- **减少动态效果**：`play()` 自动剥离 `translate` 垂直滚动动画，直接切换章节文字。
- **检查**：`--action "click:.sw-next" --action "click:.sw-prev"`。逐帧图里点击下一幕垂直顺滑推进一格，在第一幕点上一幕出现 `12px` 顶头回弹。

## 悬停链接浮动预览

- **目的**：引导和来路。在紧凑的作品目录或文章列表里，悬停或键盘聚焦某一行时，对应的缩略预览卡在行侧柔和浮出并随指针微移；移开后加速收起。
- **何时用 / 何时不该用**：用于作品索引、案例名录、脚注引用预览；预览浮层必须设 `pointer-events: none` 绝不遮挡链接本身的点击，且键盘 `focus-visible` 也能看到同等的预览。
- **手感与具体数值**：浮出用 `enter(..., { from: "up", distance: 8, scale: 0.96, feel: "glide" })`；指针在行内横向移动时，预览卡水平跟随偏移 `(px - 0.5) * 20px`（`180ms --ease-out`）；移开用 `exit()` 加速消失。
- **做法**：所有行共用同一个预览浮层 `.hlp-float`；行之间快速划过时只平滑切换浮层位置与封面色块，不反复销毁重建节点。
- **代码**：

```html
<div class="hlp-list">
  <a class="hlp-row" href="#case-1" data-tag="01 · 江南园林写生">
    <span>01 · 江南园林写生集</span><small>2026 展览 →</small>
  </a>
  <a class="hlp-row" href="#case-2" data-tag="02 · 宋代活字排版考">
    <span>02 · 宋代活字排版考</span><small>2026 专刊 →</small>
  </a>
  <div class="hlp-float" aria-hidden="true" hidden>
    <div class="hlp-thumb"></div>
    <span class="hlp-cap">01 · 江南园林写生</span>
  </div>
</div>
```

```css
.hlp-list { position: relative; width: 290px; padding: 10px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; display: grid; gap: 6px; }
.hlp-row { display: flex; justify-content: space-between; align-items: center; padding: 10px 12px; border-radius: 8px; background: #faf8f1; color: #18181b; text-decoration: none; font-size: 13px; transition: background-color 150ms var(--ease-out), scale 100ms var(--ease-out); }
.hlp-row:hover, .hlp-row:focus-visible { background: #ece8dc; }
.hlp-row:active { scale: 0.985; }
.hlp-row small { color: #71717a; font-size: 11.5px; }
.hlp-float { position: absolute; right: 16px; top: -6px; width: 148px; padding: 8px; border-radius: 10px; background: #18221e; color: #faf8f1; box-shadow: 0 12px 24px rgba(0,0,0,.18); pointer-events: none; z-index: 3; transform: translateX(var(--dx, 0px)); transition: transform 180ms var(--ease-out); }
.hlp-float[hidden] { display: none; }
.hlp-thumb { height: 44px; border-radius: 6px; background: linear-gradient(135deg, #5f7f6c, #d4af37); margin-bottom: 6px; }
.hlp-cap { display: block; font-size: 11px; color: #c9d3c8; }
@media (prefers-reduced-motion: reduce) { .hlp-float { transform: none !important; transition: none; } }
```

```js
import { enter, exit } from "./motion-kit.js";

document.querySelectorAll('.hlp-list').forEach((list) => {
  const floatEl = list.querySelector('.hlp-float');
  const cap = list.querySelector('.hlp-cap');
  const show = (row) => {
    cap.textContent = row.dataset.tag || '';
    if (floatEl.hidden) enter(floatEl, { from: 'up', distance: 8, scale: 0.96, feel: 'glide' });
  };
  const hide = () => { if (!floatEl.hidden) exit(floatEl, { to: 'down', distance: 6, scale: 0.96 }); };
  list.querySelectorAll('.hlp-row').forEach((row) => {
    row.addEventListener('pointerenter', () => show(row));
    row.addEventListener('focus', () => show(row));
    row.addEventListener('blur', hide);
    row.addEventListener('click', (e) => { e.preventDefault(); show(row); });
    row.addEventListener('pointermove', (e) => {
      const r = row.getBoundingClientRect();
      const px = (e.clientX - r.left) / r.width;
      floatEl.style.setProperty('--dx', `${((px - 0.5) * 20).toFixed(1)}px`);
    });
  });
  list.addEventListener('pointerleave', hide);
});
```

- **常见错法**：预览图没有设 `pointer-events: none`，浮出来正好挡在鼠标底下引发 `mouseleave / mouseenter` 疯狂闪烁；靠近视口右缘时预览图被截断。
- **减少动态效果**：预览卡直接原位淡入淡出，取消跟随指针的横向偏移。
- **检查**：`--action "hover:.hlp-row:first-child" --action "unhover"`。逐帧图里悬停第一行时预览小卡从下方 8px 柔和浮现，移开后迅速收起。
