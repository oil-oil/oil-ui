# 氛围与背景动效

主入口：[patterns.md](patterns.md)。

## 目录

- [什么时候用 / 什么时候不该用](#什么时候用--什么时候不该用)
- [克制的流体渐变背景](#克制的流体渐变背景)
- [颗粒质感](#颗粒质感)
- [极光光带](#极光光带)
- [随陀螺仪轻微倾斜的视差](#随陀螺仪轻微倾斜的视差)

## 什么时候用 / 什么时候不该用

- **什么时候用**：品牌官网首屏、活动专题头图、音乐或冥想类 App 的焦点舞台、年度报告封面，需要一层极慢、低对比度的底色呼吸或空间微倾来烘托材质与情绪时使用。
- **什么时候不该用**：长文阅读页、数据后台、高密度表格、表单录入页、设置页与代码编辑器绝不用氛围动效；正文段落底下不铺会动的渐变或噪点。
- **性能上限（每张卡都必须守住）**：
  1. **同屏最多一个**：同一视口内最多只跑 1 处背景或氛围动效，不把流体、极光和浮动粒子叠在一起（避免触发 `idle-loops`）。
  2. **离开视口暂停**：必须挂 `IntersectionObserver` 与 `document.hidden`（`visibilitychange`）监听，滚出视口或切到后台标签页时立即暂停动画循环或设 `animation-play-state: paused`。
  3. **低端设备降级**：当 `navigator.hardwareConcurrency <= 4`、`navigator.deviceMemory <= 4` 或帧耗时连续高于 `24ms` 时，直接停在首帧静态渐变，不跑实时模糊或高频重绘。
  4. **减少动态效果时静止**：`prefers-reduced-motion: reduce` 开启时，所有流体、噪点、光带与陀螺仪位移一律静止，只保留静态配色与纹理。

## 克制的流体渐变背景

- **目的**：品牌。在首屏底图上用两团低饱和色块做极慢速的错位漫游，像画布底层的湿水彩自然交融，不抢前景文字。
- **手感**：单周期 `14–20s` 慢速正弦漫游（或交互唤醒时用 `flow` 推向新色温），位移幅度不超过容器的 `12%`。
- **做法**：用两层大圆角径向渐变色块叠在深色或暖纸底上，只动 `translate3d` 和微幅 `scale(1 → 1.06)`，绝不在动画里每帧改 `filter: blur()` 半径（模糊在静态层一次合成好）。**性能上限**：同屏最多一个流体背景；用 `IntersectionObserver` 在离开视口时暂停 `requestAnimationFrame`；`navigator.hardwareConcurrency <= 4` 等低端设备直接回退为静态双色 `radial-gradient`。
- **代码**：

```html
<div class="ambient-fluid" data-running="false">
  <div class="af-stage">
    <span class="af-blob b1" aria-hidden="true"></span>
    <span class="af-blob b2" aria-hidden="true"></span>
    <div class="af-copy">
      <strong>暮色水彩底幕</strong>
      <span>视口外自动停表 · 低端设备静态降级</span>
    </div>
  </div>
  <button class="af-toggle" type="button">唤醒 / 暂停流体漫游</button>
</div>
```

```css
.ambient-fluid { width: 300px; }
.af-stage { position: relative; height: 132px; margin-bottom: 10px; padding: 16px; border-radius: 14px; background: #18221e; color: #faf8f1; overflow: hidden; display: flex; align-items: flex-end; }
.af-blob { position: absolute; width: 170px; height: 170px; border-radius: 50%; pointer-events: none; opacity: 0.55; will-change: transform; }
.af-blob.b1 { left: -30px; top: -40px; background: radial-gradient(circle, #3e5a4b 0%, transparent 70%); }
.af-blob.b2 { right: -30px; bottom: -50px; background: radial-gradient(circle, #8d7456 0%, transparent 70%); }
.af-copy { position: relative; z-index: 1; display: grid; gap: 2px; }
.af-copy strong { font-size: 14px; }
.af-copy span { font-size: 11.5px; color: #c9d3c8; }
.af-toggle { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.af-toggle:active { scale: 0.97; }
@media (prefers-reduced-motion: reduce) { .af-blob { transform: none !important; } }
```

```js
import { play, reduced } from "./motion-kit.js";

document.querySelectorAll('.ambient-fluid').forEach((box) => {
  const b1 = box.querySelector('.b1'), b2 = box.querySelector('.b2');
  const lowEnd = (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 4) || (navigator.deviceMemory && navigator.deviceMemory <= 4);

  function pulse() {
    if (reduced() || lowEnd) return;
    const next = box.dataset.running !== 'true';
    box.dataset.running = next;
    play(b1, [
      { translate: '0 0', scale: '1' },
      { translate: next ? '22px 14px' : '0 0', scale: next ? '1.06' : '1' },
    ], { feel: 'flow' });
    play(b2, [
      { translate: '0 0', scale: '1' },
      { translate: next ? '-18px -12px' : '0 0', scale: next ? '1.05' : '1' },
    ], { feel: 'flow' });
  }

  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) box.getAnimations({ subtree: true }).forEach((a) => a.pause());
    });
  });
  io.observe(box);
  box.querySelector('.af-toggle').addEventListener('click', pulse);
});
```

- **常见错法**：放五六个高饱和霓虹色球在背后每 2 秒快速乱撞；在 `@keyframes` 里动态过渡 `filter: blur(40px → 80px)` 把笔记本风扇跑满；滚到第三屏了首屏背景还在后台占满 GPU。
- **减少动态效果**：流体色块完全静止在初始构图位置，不执行位移与缩放。
- **检查**：`--action "click:.af-toggle"`。逐帧图里两团柔和底色慢速交错位移，前景文字对比度始终清晰稳定。

## 颗粒质感

- **目的**：品牌。给暗色画布或纸质背景覆一层极淡的胶片/纸张颗粒，消除数码渐变的塑料色带（banding）。
- **手感**：默认静态或随交互切换做单次 `180ms` 微相移，不做高频雪花闪烁。
- **做法**：用内联 SVG `<feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves="2"/>` 渲染成固定的背景图案，`opacity` 严格压在 `0.04–0.07` 之间，`pointer-events: none`。**性能上限**：同屏最多一个颗粒覆层；绝不用每帧重算 `<feTurbulence>` 的 `seed` 属性（那是 CPU 杀手），若需胶片呼吸感只对预渲染好的大图层做步进 `steps(2)` 微平移，且离开视口时立刻由 `IntersectionObserver` 暂停、低端设备直接保持静态纹理。
- **代码**：

```html
<div class="ambient-grain" data-shift="false">
  <div class="ag-stage">
    <span class="ag-noise" aria-hidden="true"></span>
    <div class="ag-copy">
      <strong>亚麻微粒纸纹</strong>
      <span>透明度 0.06 · 消除数码渐变色阶</span>
    </div>
  </div>
  <button class="ag-btn" type="button">切换光源与颗粒相位</button>
</div>
```

```css
.ambient-grain { width: 300px; }
.ag-stage { position: relative; height: 124px; margin-bottom: 10px; padding: 16px; border-radius: 14px; background: linear-gradient(135deg, #2b3530, #19201c); color: #faf8f1; overflow: hidden; display: flex; align-items: flex-end; transition: background-color 240ms var(--ease-out); }
.ag-noise { position: absolute; inset: -16px; pointer-events: none; opacity: 0.07; background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.82' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='120' height='120' filter='url(%23n)'/%3E%3C/svg%3E"); translate: 0 0; transition: translate var(--spring-flow-duration) var(--spring-flow), opacity 220ms var(--ease-out); }
.ambient-grain[data-shift="true"] .ag-noise { translate: 10px -8px; opacity: 0.1; }
.ag-copy { position: relative; z-index: 1; display: grid; gap: 2px; }
.ag-copy strong { font-size: 14px; }
.ag-copy span { font-size: 11.5px; color: #c9d3c8; }
.ag-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ag-btn:active { scale: 0.97; }
@media (prefers-reduced-motion: reduce) { .ag-noise, .ambient-grain[data-shift="true"] .ag-noise { translate: 0 0; transition: none; } }
```

```js
import { reduced } from "./motion-kit.js";

document.querySelectorAll('.ambient-grain').forEach((box) => {
  const lowEnd = (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 4);
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => { if (!e.isIntersecting) box.dataset.shift = 'false'; });
  });
  io.observe(box);
  box.querySelector('.ag-btn').addEventListener('click', () => {
    if (reduced() || lowEnd) return;
    box.dataset.shift = box.dataset.shift !== 'true';
  });
});
```

- **常见错法**：噪点透明度设到 `0.25` 以上把页面搞得像老电视雪花台；用 `requestAnimationFrame` 每帧动态改 SVG `<feTurbulence seed>` 导致主线程卡死。
- **减少动态效果**：颗粒层保持固定位置静态呈现，不做任何相位偏移。
- **检查**：`--action "click:.ag-btn"`。逐帧图里纸纹质感细腻克制，切换时随光源微移，不闪烁、不干扰文字阅读。

## 极光光带

- **目的**：品牌和引导。在深色首屏或发布页顶栏掠过一条柔和的弧形光带，把视线轻轻引向核心标题。
- **手感**：光带舒展与角度微调使用 `flow`。
- **做法**：用一层斜向椭圆形渐变光带（`scaleY: 0.45`，配合旋转 `-12deg`），只在首次进入或用户切换主题章节时做一次缓慢的横向舒展与倾角微调（`translate: -14px 0 → 14px -4px`）。**性能上限**：同屏最多一条极光光带；离开视口时通过 `IntersectionObserver` 暂停动画并释放 `will-change`；低端设备（`hardwareConcurrency <= 4`）直接退化为静态斜向渐变，不跑连续变换。
- **代码**：

```html
<div class="ambient-aurora" data-lit="false">
  <div class="aa-stage">
    <span class="aa-ribbon" aria-hidden="true"></span>
    <div class="aa-copy">
      <strong>北纬夜空极光带</strong>
      <span>单条受控光束 · 离开视口自动休眠</span>
    </div>
  </div>
  <button class="aa-btn" type="button">掠过极光光带</button>
</div>
```

```css
.ambient-aurora { width: 300px; }
.aa-stage { position: relative; height: 132px; margin-bottom: 10px; padding: 16px; border-radius: 14px; background: #111715; color: #f4f7f5; overflow: hidden; display: flex; align-items: flex-end; }
.aa-ribbon { position: absolute; left: -20%; right: -20%; top: 10px; height: 68px; border-radius: 50%; pointer-events: none; background: linear-gradient(90deg, rgba(62,90,75,0) 0%, rgba(95,158,126,.45) 45%, rgba(200,169,126,.35) 75%, rgba(62,90,75,0) 100%); filter: blur(12px); transform: rotate(-10deg) translate3d(-16px, 0, 0) scaleY(0.85); transition: transform var(--spring-flow-duration) var(--spring-flow), opacity 260ms var(--ease-out); opacity: 0.68; }
.ambient-aurora[data-lit="true"] .aa-ribbon { transform: rotate(-5deg) translate3d(18px, -6px, 0) scaleY(1.08); opacity: 0.95; }
.aa-copy { position: relative; z-index: 1; display: grid; gap: 2px; }
.aa-copy strong { font-size: 14px; }
.aa-copy span { font-size: 11.5px; color: #a3b1a8; }
.aa-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.aa-btn:active { scale: 0.97; }
@media (prefers-reduced-motion: reduce) { .aa-ribbon, .ambient-aurora[data-lit="true"] .aa-ribbon { transform: rotate(-10deg); transition: opacity 150ms var(--ease-out); } }
```

```js
import { reduced } from "./motion-kit.js";

document.querySelectorAll('.ambient-aurora').forEach((box) => {
  const ribbon = box.querySelector('.aa-ribbon');
  const lowEnd = (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 4);
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => { ribbon.style.willChange = e.isIntersecting ? 'transform' : 'auto'; });
  });
  io.observe(box);
  box.querySelector('.aa-btn').addEventListener('click', () => {
    if (lowEnd || reduced()) { box.dataset.lit = box.dataset.lit !== 'true'; return; }
    box.dataset.lit = box.dataset.lit !== 'true';
  });
});
```

- **常见错法**：三四条红紫蓝绿的高饱和光带像迪斯科灯球一样快速旋转；光带直接压在正文段落上导致字看不清。
- **减少动态效果**：光带固定在 `-10deg` 静止位置，不发生倾角与平移变化。
- **检查**：`--action "click:.aa-btn"`。逐帧图里光带在暗色背景上方柔和舒展微倾，前景字迹清晰稳定。

## 随陀螺仪轻微倾斜的视差

- **目的**：品牌和反馈。手机轻微侧倾（或桌面指针移动）时，卡片前景徽章与背景光影产生几像素的错位景深，像握着一张有厚度的实体藏品卡。
- **手感**：跟手或跟机身倾角时用指数阻尼（或 `flow`）平滑；复位用 `glide`。最大位移严格锁在 `±8px`、倾角 `±3.5deg` 以内。
- **做法**：
  1. **iOS 权限请求与桌面指针替代**：iOS 13+ 必须在用户点击按钮的同步手势回调里调用 `DeviceOrientationEvent.requestPermission()`，获批后监听 `deviceorientation`（取 `gamma` 横倾与 `beta` 纵倾，夹在 `±20°` 映射到 `±8px`）；桌面端无陀螺仪或未授权时，自动用容器上的 `pointermove` 替代。
  2. **性能上限与减少动态效果**：同屏最多一张陀螺仪视差卡；用 `IntersectionObserver` 在卡片滚出视口时立刻解绑或暂停更新；低端设备（`hardwareConcurrency <= 4`）直接降级为静态平面卡片；开启「减少动态效果」时锁定 `0px / 0deg` 完全静止。
- **代码**：

```html
<div class="gyro-card" data-tilted="false">
  <div class="gc-stage">
    <span class="gc-bg" aria-hidden="true"></span>
    <div class="gc-fg">
      <small>实体景深视差</small>
      <strong>青瓷纪念章 · 07</strong>
    </div>
  </div>
  <button class="gc-btn" type="button">启用陀螺仪 / 模拟微倾</button>
</div>
```

```css
.gyro-card { width: 300px; }
.gc-stage { position: relative; height: 132px; margin-bottom: 10px; padding: 16px; border: 1px solid #d4d4d8; border-radius: 14px; background: #1f2a24; color: #faf8f1; overflow: hidden; display: flex; align-items: flex-end; }
.gc-bg { position: absolute; inset: -12px; border-radius: 16px; background: radial-gradient(circle at 65% 35%, rgba(200,169,126,.35), rgba(62,90,75,.2) 55%, transparent 75%); translate: var(--bx, 0px) var(--by, 0px); transition: translate var(--spring-glide-duration) var(--spring-glide); pointer-events: none; }
.gc-fg { position: relative; z-index: 1; display: grid; gap: 2px; translate: var(--fx, 0px) var(--fy, 0px); transition: translate var(--spring-glide-duration) var(--spring-glide); }
.gc-fg small { font-size: 11px; color: #a3b1a8; }
.gc-fg strong { font-size: 15px; }
.gyro-card[data-tilted="true"] .gc-bg { --bx: -5px; --by: -3px; }
.gyro-card[data-tilted="true"] .gc-fg { --fx: 7px; --fy: 4px; }
.gc-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.gc-btn:active { scale: 0.97; }
@media (prefers-reduced-motion: reduce) { .gc-bg, .gc-fg, .gyro-card[data-tilted="true"] .gc-bg, .gyro-card[data-tilted="true"] .gc-fg { translate: 0 0 !important; transition: none; } }
```

```js
import { reduced } from "./motion-kit.js";

document.querySelectorAll('.gyro-card').forEach((card) => {
  const stage = card.querySelector('.gc-stage');
  const bg = card.querySelector('.gc-bg'), fg = card.querySelector('.gc-fg');
  const lowEnd = (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 4);
  let active = true;

  const applyShift = (nx, ny) => {
    if (!active || lowEnd || reduced()) return;
    bg.style.setProperty('--bx', `${(-nx * 5).toFixed(1)}px`);
    bg.style.setProperty('--by', `${(-ny * 4).toFixed(1)}px`);
    fg.style.setProperty('--fx', `${(nx * 7).toFixed(1)}px`);
    fg.style.setProperty('--fy', `${(ny * 5).toFixed(1)}px`);
  };

  stage.addEventListener('pointermove', (e) => {
    const r = stage.getBoundingClientRect();
    const nx = ((e.clientX - r.left) / r.width - 0.5) * 2;
    const ny = ((e.clientY - r.top) / r.height - 0.5) * 2;
    applyShift(Math.max(-1, Math.min(1, nx)), Math.max(-1, Math.min(1, ny)));
  });
  stage.addEventListener('pointerleave', () => applyShift(0, 0));

  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => { active = e.isIntersecting; });
  });
  io.observe(card);

  card.querySelector('.gc-btn').addEventListener('click', async () => {
    if (reduced() || lowEnd) return;
    card.dataset.tilted = card.dataset.tilted !== 'true';
    if (typeof DeviceOrientationEvent !== 'undefined' && typeof DeviceOrientationEvent.requestPermission === 'function') {
      try {
        const state = await DeviceOrientationEvent.requestPermission();
        if (state === 'granted') {
          window.addEventListener('deviceorientation', (e) => {
            const nx = Math.max(-1, Math.min(1, (e.gamma || 0) / 20));
            const ny = Math.max(-1, Math.min(1, ((e.beta || 0) - 45) / 20));
            applyShift(nx, ny);
          }, { passive: true });
        }
      } catch { /* 未获授权时自动保留指针替代 */ }
    }
  });
});
```

- **常见错法**：在页面 `DOMContentLoaded` 时直接调 `DeviceOrientationEvent.requestPermission()`，被 iOS Safari 因非用户手势直接静默拒绝；没有夹紧 `gamma/beta` 上限，手机平放或翻身时前景字直接飞出卡片外。
- **减少动态效果**：不请求陀螺仪、不响应指针位移，前后景始终保持 `0 0` 静态对齐。
- **检查**：`--action "click:.gc-btn" --action "hover:.gc-stage" --action "unhover"`。逐帧图里前景标题与后景光斑反向微移产生温润景深，移开后平稳回中。
