# 出场动效

主入口：[patterns.md](patterns.md)。

## 目录

- [首屏编排](#首屏编排)
- [文字逐行出现](#文字逐行出现)
- [图片揭开](#图片揭开)
- [骨架屏换成内容](#骨架屏换成内容)
- [空状态](#空状态)

## 首屏编排

- **目的**：引导。主角先定调，第一层操作紧跟其后，不让十几个区块排长队。
- **手感**：主标题与主视觉用 `flow`（或 `420ms --ease-out`）；次级操作晚 `60ms` 跟上。
- **做法**：首屏最多分成三拍：主角（`0ms`）、副文（`60ms`）、主按钮（`120ms`），总时长控制在 `600ms` 以内（上限 `800ms`）。位移只取 `8–12px`，配 `0 → 1` 透明度。用 `sessionStorage` 或状态位记录，客户端路由往返和重渲染时不重播。
- **代码**：

```html
<section class="hero-stage">
  <h2 class="hero-step">更快交付界面动效</h2>
  <p class="hero-step">先改掉生硬的默认缓动，再用逐帧图看清每一次呼应。</p>
  <div class="hero-step"><button class="hero-btn" type="button">重播首屏</button></div>
</section>
```

```css
.hero-stage { padding: 18px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; }
.hero-step { margin: 0 0 10px; }
.hero-btn { padding: 8px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.hero-btn:active { scale: 0.97; }
```

```js
import { stagger } from "./motion-kit.js";

document.querySelectorAll('.hero-stage').forEach((stage) => {
  const steps = stage.querySelectorAll('.hero-step');
  const run = () => stagger(steps, { gap: 60, distance: 10, feel: 'flow' });
  run();
  stage.querySelector('.hero-btn').addEventListener('click', run);
});
```

- **常见错法**：导航栏、徽章、标题、四个统计卡、页脚一共十几个元素按 `150ms` 间隔排到 2 秒开外；每次切回首页都重播一遍。
- **减少动态效果**：首屏直接静态呈现，不播位移与淡入。
- **检查**：`--action "click:.hero-btn"`。逐帧图里标题先起、副文与按钮紧咬在后，约半秒内全部静止落定。

## 文字逐行出现

- **目的**：引导和品牌。让大标题按阅读节奏一行行浮现，不拆碎字词。
- **手感**：每行 `380ms --ease-out`，行间错开 `60ms`。
- **做法**：按“行”或“意群块”包裹，不按单字拆 `<span>`。每行外层套一个 `overflow: hidden` 的行槽，内层从 `translate: 0 14px; opacity: 0` 升到原位，可配 `blur(3px) → blur(0)` 增加柔和感。保持完整句子可被读屏软件连读、可被鼠标整句拖选复制。
- **代码**：

```html
<div class="line-reveal">
  <div class="line-mask"><span class="line-unit" style="--line:0">好动效藏在分寸里</span></div> <div class="line-mask"><span class="line-unit" style="--line:1">短距离、明来路、快收尾</span></div> <button class="line-replay" type="button">重播文字</button>
</div>
```

```css
.line-reveal { display: grid; gap: 6px; padding: 16px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; }
.line-mask { overflow: hidden; line-height: 1.35; font-weight: 600; font-size: 18px; }
.line-unit { display: inline-block; animation: line-up 380ms var(--ease-out) both; animation-delay: calc(var(--line, 0) * 65ms); }
.line-replay { justify-self: start; margin-top: 6px; padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.line-replay:active { scale: 0.96; }
@keyframes line-up { from { opacity: 0; translate: 0 14px; filter: blur(3px); } to { opacity: 1; translate: 0 0; filter: blur(0); } }
@media (prefers-reduced-motion: reduce) { .line-unit { animation: none; } }
```

```js
document.querySelectorAll('.line-reveal').forEach((box) => {
  box.querySelector('.line-replay').addEventListener('click', () => {
    box.querySelectorAll('.line-unit').forEach((el) => { el.style.animation = 'none'; void el.offsetWidth; el.style.animation = ''; });
  });
});
```

- **常见错法**：把一段正文拆成八十个单字 `<span>` 逐字蹦出，既破坏屏幕阅读器，又让用户干等；每行从 `40px` 外大幅飞入。
- **减少动态效果**：去掉位移与模糊，整段文字直接显示。
- **检查**：`--action "click:.line-replay"`。逐帧图里第一行先升起过半，第二行随即跟上，字迹由微柔迅速变实。
- **参考**：[Rauno Freiberg Interaction Design](https://rauno.me/craft/interaction-design) 对微位移加轻量模糊的文字出场探讨。

## 图片揭开

- **目的**：引导。避免大图未解码时闪一下白底，让画面从框内稳稳落定。
- **手感**：外框遮罩或透明度用 `420ms --ease-out`；内图微缩用 `flow`。
- **做法**：容器定好宽高比（`aspect-ratio`）占住位置，绝不让图片加载后把下方文字顶跳。等图片解码完成（`img.decode()` 或 `complete`）后再把 `data-ready` 设为 `true`：图片从 `scale: 1.03; opacity: 0` 落回 `scale: 1; opacity: 1`，外框 `overflow: hidden` 裁齐边缘。
- **代码**：

```html
<div class="img-reveal" data-ready="true">
  <div class="img-frame"> <svg class="img-canvas" viewBox="0 0 240 120" aria-label="示例封面"> <rect width="240" height="120" fill="#e4e4e7"/> <circle cx="72" cy="58" r="24" fill="#18181b"/> <path d="M90 120 155 62l65 58Z" fill="#71717a"/> </svg> </div> <button class="img-trigger" type="button">重播揭开</button>
</div>
```

```css
.img-reveal { display: grid; gap: 8px; width: 260px; }
.img-frame { overflow: hidden; border-radius: 10px; background: #f4f4f5; aspect-ratio: 2 / 1; }
.img-canvas { display: block; width: 100%; height: 100%; opacity: 0; scale: 1.03; transition: opacity 360ms var(--ease-out), scale var(--spring-flow-duration) var(--spring-flow); }
.img-reveal[data-ready="true"] .img-canvas { opacity: 1; scale: 1; }
.img-trigger { justify-self: start; padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.img-trigger:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .img-canvas { scale: 1; transition: opacity 150ms var(--ease-out); } }
```

```js
document.querySelectorAll('.img-reveal').forEach((box) => {
  box.querySelector('.img-trigger').addEventListener('click', () => {
    box.dataset.ready = 'false';
    requestAnimationFrame(() => requestAnimationFrame(() => { box.dataset.ready = 'true'; }));
  });
});
```

- **常见错法**：没等图片加载完就开始播揭开动画，播完还是白框；图片从 `1.25` 倍大幅缩进来像镜头猛拉。
- **减少动态效果**：不做 `1.03 → 1` 的缩放，只保留柔和淡入。
- **检查**：`--action "click:.img-trigger"`。逐帧图里画框尺寸始终固定，画面在框内由微放大轻轻收拢到位。

## 骨架屏换成内容

- **目的**：来路和反馈。把等待占位平滑交接给真实数据，不闪屏、不跳高。
- **手感**：骨架淡出 `140ms --ease-exit`；真实内容淡入 `220ms --ease-out`。
- **做法**：骨架块与真实卡片在同一网格格子里叠放（`grid-area: 1 / 1`），尺寸与行高对齐。数据到达前骨架只做柔和明暗呼吸；数据到达后骨架立即停止呼吸并淡出，真实内容在原位直接淡入（位移不超过 `4px` 或纯淡入），不再做花哨飞入。
- **代码**：

```html
<div class="skel-swap" data-loaded="true">
  <div class="skel-stage"> <div class="skel-layer skel-ghost" aria-hidden="true"> <span class="skel-bar"></span><span class="skel-bar short"></span> </div> <div class="skel-layer skel-real"> <strong>本月结余 ¥12,480</strong><span>较上月提升 8.2%</span> </div> </div> <button class="skel-btn" type="button">模拟加载</button>
</div>
```

```css
.skel-swap { display: grid; gap: 8px; width: 260px; } .skel-stage { display: grid; padding: 14px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; } .skel-layer { grid-area: 1 / 1; display: grid; gap: 6px; } .skel-bar { height: 16px; border-radius: 5px; background: #e4e4e7; } .skel-bar.short { width: 60%; height: 13px; }
.skel-swap[data-loaded="false"] .skel-bar { animation: skel-pulse 1.1s var(--ease-in-out) infinite alternate; }
.skel-ghost { opacity: 1; transition: opacity 140ms var(--ease-exit); }
.skel-real { opacity: 0; translate: 0 4px; transition: opacity 140ms var(--ease-exit), translate 140ms var(--ease-exit); }
.skel-swap[data-loaded="true"] .skel-ghost { opacity: 0; pointer-events: none; }
.skel-swap[data-loaded="true"] .skel-real { opacity: 1; translate: 0 0; transition: opacity 220ms var(--ease-out), translate 220ms var(--ease-out); }
.skel-btn { justify-self: start; padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.skel-btn:active { scale: 0.96; }
@keyframes skel-pulse { from { opacity: 0.55; } to { opacity: 1; } }
@media (prefers-reduced-motion: reduce) { .skel-real { translate: 0 0; } .skel-swap[data-loaded="false"] .skel-bar { animation: none; } }
```

```js
document.querySelectorAll('.skel-swap').forEach((box) => {
  const ghost = box.querySelector('.skel-ghost');
  box.querySelector('.skel-btn').addEventListener('click', () => { box.dataset.loaded = 'false'; ghost.addEventListener('transitionend', () => { box.dataset.loaded = 'true'; }, { once: true }); });
});
```

- **常见错法**：骨架屏高 `80px`、真实内容高 `140px`，切换瞬间整页上下猛跳；内容已经渲染好了，骨架屏的无限闪光动画还在后台偷偷跑。
- **减少动态效果**：骨架静态占位，数据就绪后只做透明度替换。
- **检查**：`--action "click:.skel-btn"`。逐帧图里外框高度不变，灰条淡去的同时真实文字在同位置浮现。

## 空状态

- **目的**：引导。当筛选无结果或列表清空时，温和托底并把视线引向破局按钮。
- **手感**：插图与文案用 `260ms --ease-out`；破局按钮晚 `50ms` 用 `snap`。
- **做法**：空状态不是庆祝时刻，动作要轻：图标或小插画从 `scale: 0.96; translate: 0 6px; opacity: 0` 落定，说明文字与「清空筛选 / 新建」按钮晚 `50ms` 跟上。绝不给空状态插画加永久上下漂浮的循环动画。
- **代码**：

```html
<div class="empty-box" data-empty="true">
  <div class="empty-card"> <div class="empty-ico" aria-hidden="true">∅</div> <p class="empty-text">没有匹配的筛选结果</p> <button class="empty-action" type="button">重置筛选</button> </div>
</div>
```

```css
.empty-box { width: 260px; padding: 18px; border: 1px dashed #d4d4d8; border-radius: 12px; background: #fafafa; text-align: center; }
.empty-ico { display: inline-grid; place-items: center; width: 36px; height: 36px; border-radius: 50%; background: #e4e4e7; color: #52525b; }
.empty-text { margin: 8px 0 12px; color: #52525b; }
.empty-action { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.empty-action:active { scale: 0.96; }
```

```js
import { stagger } from "./motion-kit.js";

document.querySelectorAll('.empty-box').forEach((box) => {
  const parts = box.querySelectorAll('.empty-ico, .empty-text, .empty-action');
  box.querySelector('.empty-action').addEventListener('click', () => {
    stagger(parts, { gap: 45, distance: 6, scale: 0.96, feel: 'out' });
  });
});
```

- **常见错法**：空状态的放大镜或盒子图标永远上下漂浮吸引注意；从 `scale(0)` 弹出来像中奖弹窗。
- **减少动态效果**：直接显示图标、说明与操作钮。
- **检查**：`--action "click:.empty-action"`。逐帧图里图标先稳稳出现，说明与重置按钮紧随其后，停稳后画面完全安静。
