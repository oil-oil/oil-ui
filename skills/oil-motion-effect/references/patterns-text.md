# 文字与排版动效

主入口：[patterns.md](patterns.md)。文字动效最容易被滥用成噪音，每张卡动手前先读「什么时候不该用」。

## 目录

- [标题按词浮现](#标题按词浮现)
- [字符乱码换字](#字符乱码换字)
- [无缝跑马灯](#无缝跑马灯)
- [数字计数](#数字计数)
- [渐变流光扫过一次](#渐变流光扫过一次)
- [关键词轮换](#关键词轮换)

## 标题按词浮现

- **目的**：引导。把首屏主标题按语义词组依次托起，带领视线读完第一句话。
- **手感**：每个词用 `--ease-out` `360ms`，词间错拍 `45ms`，整句总长控制在 `600ms` 以内。
- **做法**：按词组（中文按 2–4 字语义词块，英文按单词）拆成 `<span class="word-unit">`，从 `opacity: 0; translate: 0 8px; filter: blur(3px)` 升到原位。**什么时候不该用**：长段落正文、文档说明、聊天回复、列表项标题以及任何需要用户快速扫读的文字，绝不拆词做浮现；同一屏最多只给一句主标题用。
- **代码**：

```html
<div class="word-reveal">
  <h2 class="wr-title" aria-label="让每一次按下都有真实的物理回响">
    <span class="wr-w">让每一次按下</span>
    <span class="wr-w">都有真实的</span>
    <span class="wr-w">物理回响</span>
  </h2>
  <button class="wr-btn" type="button">重播按词浮现</button>
</div>
```

```css
.word-reveal { width: 300px; }
.wr-title { margin: 0 0 12px; font-size: 18px; line-height: 1.4; display: flex; flex-wrap: wrap; gap: 4px; }
.wr-w { display: inline-block; }
.wr-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.wr-btn:active { scale: 0.97; }
```

```js
import { stagger } from "./motion-kit.js";

document.querySelectorAll('.word-reveal').forEach((box) => {
  const words = box.querySelectorAll('.wr-w');
  const run = () => stagger(words, { gap: 45, distance: 8, feel: 'out' });
  run();
  box.querySelector('.wr-btn').addEventListener('click', run);
});
```

- **常见错法**：把整篇几百字的正文都按单个汉字拆成几百个 `<span>`，首屏播了 3 秒还没出完；位移拉到 `30px` 以上像歌词弹幕。
- **减少动态效果**：所有词组直接清晰显示，不做位移与模糊过渡。
- **检查**：`--action "click:.wr-btn"`。逐帧图里三个语义词块在 `480ms` 内自左向右柔和托起凝结。

## 字符乱码换字

- **目的**：品牌和反馈。模拟终端解码或翻牌器，从简短的等宽候选字符里快速收敛成目标词。
- **手感**：总时长控制在 `360–480ms` 内，从左到右按位锁定。
- **做法**：用 `font-variant-numeric: tabular-nums` 或等宽字体锁死字宽；前 `60%` 时间随机替位，同时从左向右逐位锁定为真实目标字符。**什么时候不该用**：非技术、非实验室气质的品牌（如人文阅读、母婴、医疗、政务、金融账单）绝不用；报错提示、表单校验、价格与余额数字绝不用，不能让用户怀疑数字是不是算错了。
- **代码**：

```html
<div class="scramble-box">
  <div class="sc-readout" data-target="SPRING · 229MS">SPRING · 229MS</div>
  <button class="sc-btn" type="button">触发解码换字</button>
</div>
```

```css
.scramble-box { width: 280px; }
.sc-readout { margin-bottom: 10px; padding: 10px 12px; border: 1px solid #e4e4e7; border-radius: 9px; background: #18181b; color: #e4e4e7; font: 600 14px/1.4 ui-monospace, SFMono-Regular, Menlo, monospace; letter-spacing: 0.04em; }
.sc-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.sc-btn:active { scale: 0.97; }
```

```js
import { reduced } from "./motion-kit.js";

document.querySelectorAll('.scramble-box').forEach((box) => {
  const el = box.querySelector('.sc-readout');
  const pool = '0123456789ABCDEF×+·';
  const targets = ['SPRING · 229MS', 'STIFF · 503.6', 'BOUNCE · 0.12'];
  let idx = 0;
  box.querySelector('.sc-btn').addEventListener('click', () => {
    idx = (idx + 1) % targets.length;
    const target = targets[idx];
    if (reduced()) { el.textContent = target; return; }
    const total = 420;
    let start; // 起点取第一帧自己的时间戳，不和 performance.now() 混用
    const tick = (now) => {
      start ??= now;
      const p = Math.min(1, (now - start) / total);
      const locked = Math.floor(p * target.length);
      let out = '';
      for (let i = 0; i < target.length; i++) {
        out += (i < locked || target[i] === ' ') ? target[i] : pool[(i + Math.floor(now / 35)) % pool.length];
      }
      el.textContent = out;
      if (p < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  });
});
```

- **常见错法**：在非等宽字体上跑乱码换字，导致整行宽度每帧剧烈抖动；乱码闪了 2 秒还停不下来。
- **减少动态效果**：直接替换为新文案，不播中间随机字符。
- **检查**：`--action "click:.sc-btn"`，或加 `--timeline 2000` 按真实时间录时间线图。逐帧图里字符从左向右依次锁死，外框宽度纹丝不动，约 `420ms` 彻底停稳。

## 无缝跑马灯

- **目的**：引导。展示连续的合作伙伴标识或灵感贴片流；鼠标移上去看细节时平滑减速到慢速巡航，而不是猛地急刹卡死。
- **手感**：常态匀速推进，悬停时用指数阻尼在 `280ms` 内把速度倍率平滑降到 `0.25`，移开后平滑恢复到 `1`。
- **做法**：内容复制一份拼成两段完全相同的轨道，位移满一段宽度 `halfWidth` 时无缝折返（`x %= halfWidth`）；用 `requestAnimationFrame`（或 Web Animations `playbackRate`）插值当前速度 `v += (targetV - v) * 0.12`。**什么时候不该用**：警告通知、用户必须读完的操作说明、后台工作台与表单页绝不用跑马灯；同一页面严禁出现两条以上同时滚动的跑马灯。
- **代码**：

```html
<div class="marquee-box" data-active="true">
  <div class="mq-viewport">
    <div class="mq-track">
      <span class="mq-pill">SwiftUI Spring</span>
      <span class="mq-pill">Compose Physics</span>
      <span class="mq-pill">CSS linear()</span>
      <span class="mq-pill">Motion Layout</span>
      <span class="mq-pill" aria-hidden="true">SwiftUI Spring</span>
      <span class="mq-pill" aria-hidden="true">Compose Physics</span>
      <span class="mq-pill" aria-hidden="true">CSS linear()</span>
      <span class="mq-pill" aria-hidden="true">Motion Layout</span>
    </div>
  </div>
  <button class="mq-slow-btn" type="button">切换悬停减速 (0.25×)</button>
</div>
```

```css
.marquee-box { width: 280px; }
.mq-viewport { overflow: hidden; margin-bottom: 10px; padding: 10px 0; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; mask-image: linear-gradient(90deg, transparent, #000 12%, #000 88%, transparent); }
.mq-track { display: flex; gap: 8px; width: max-content; will-change: transform; }
.mq-pill { padding: 5px 11px; border-radius: 999px; background: #f4f4f5; font-size: 12px; color: #18181b; white-space: nowrap; }
.mq-slow-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.mq-slow-btn:active { scale: 0.97; }
```

```js
import { lerp, reduced } from "./motion-kit.js";

document.querySelectorAll('.marquee-box').forEach((box) => {
  const track = box.querySelector('.mq-track');
  let x = 0, speed = 0.55, targetSpeed = 0.55;
  const step = () => {
    if (reduced()) return;
    speed = lerp(speed, targetSpeed, 0.12);
    x -= speed;
    const half = track.scrollWidth / 2;
    if (half > 0 && -x >= half) x += half;
    track.style.transform = `translate3d(${x.toFixed(2)}px, 0, 0)`;
    requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
  box.querySelector('.mq-viewport').addEventListener('mouseenter', () => { targetSpeed = 0.14; });
  box.querySelector('.mq-viewport').addEventListener('mouseleave', () => { targetSpeed = 0.55; });
  box.querySelector('.mq-slow-btn').addEventListener('click', () => {
    targetSpeed = targetSpeed < 0.3 ? 0.55 : 0.14;
  });
});
```

- **常见错法**：悬停时直接改 `animation-duration` 导致轨道瞬间跳回起点；或者 `animation-play-state: paused` 硬生生急刹；首尾没按 `halfWidth` 对齐，每滚完一轮闪跳一下。
- **减少动态效果**：停止自动滚动，允许横向静态浏览。
- **检查**：`--action "click:.mq-slow-btn"`，并加 `--timeline 2000` 按真实时间录时间线图。时间线图里胶囊流连续左移，无跳回起点，减速后每帧步长明显收短且依然顺滑。

## 数字计数

- **目的**：反馈和来路。金额、指标或点赞数更新时，体现数值的增减方向与幅度。
- **手感**：小步长（+1 / -1）用单列上下翻滚 `snap`；大跨度数值变更用 `480ms` 三次减速（`1 - (1 - t)^3`）插值。
- **做法**：全程锁定 `font-variant-numeric: tabular-nums` 防止千分位与小数点左右抖动；不从 `0` 开始漫长地往上跑，而是从旧值（或目标值的 `82%`）起跳，在 `480ms` 内干净收尾。**什么时候不该用**：页码、版本号、日期年份、手机号、订单号这类非度量标识绝不做数字递增动画；高频每秒刷新多次的表格只在变动的单元格闪一下底色，不做连续滚字。
- **代码**：

```html
<div class="count-card">
  <div class="cc-num" data-val="1280">1,280</div>
  <button class="cc-btn" type="button">更新指标 (+360)</button>
</div>
```

```css
.count-card { width: 280px; }
.cc-num { margin-bottom: 10px; font-size: 26px; font-weight: 700; font-variant-numeric: tabular-nums; letter-spacing: -0.02em; color: #18181b; }
.cc-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.cc-btn:active { scale: 0.97; }
```

```js
import { lerp, reduced } from "./motion-kit.js";

document.querySelectorAll('.count-card').forEach((card) => {
  const numEl = card.querySelector('.cc-num');
  let current = 1280;
  card.querySelector('.cc-btn').addEventListener('click', () => {
    const from = current;
    const to = current + 360;
    current = to;
    if (reduced()) {
      numEl.textContent = to.toLocaleString('en-US');
      return;
    }
    const dur = 480;
    let t0; // 起点取第一帧自己的时间戳，不和 performance.now() 混用
    const out = (t) => 1 - Math.pow(1 - t, 3);
    const frame = (now) => {
      t0 ??= now;
      const p = Math.min(1, (now - t0) / dur);
      const val = Math.round(lerp(from, to, out(p)));
      numEl.textContent = val.toLocaleString('en-US');
      if (p < 1) requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  });
});
```

- **常见错法**：没加 `tabular-nums`，数字滚动时后面的单位跟着左右抽搐；每次打开页面都把所有卡片从 `0` 花 2 秒滚到 `99,800`。
- **减少动态效果**：直接显示更新后的最终数值。
- **检查**：`--action "click:.cc-btn"`，或加 `--timeline 2000` 按真实时间录时间线图。数字在 `480ms` 内先快后慢递增到位，各位字宽对齐不晃动。

## 渐变流光扫过一次

- **目的**：品牌和反馈。在状态达成、勋章解锁或首屏核心短语落定那一刻，让一道高光贴着字面从左向右掠过一次，随即恢复扎实纯色。
- **手感**：单次扫光 `650ms cubic-bezier(0.22, 1, 0.36, 1)`，只播 `1` 次。
- **做法**：用 `background-clip: text; -webkit-background-clip: text; color: transparent` 配一条含窄亮带的 `linear-gradient(110deg, #18181b 38%, #71717a 46%, #d4af37 50%, #71717a 54%, #18181b 62%)`，`background-size: 240% 100%`；触发时把 `background-position-x` 从 `120%` 推到 `-20%` 扫过一次即止。**什么时候不该用**：严禁挂上 `infinite` 当成霓虹灯一直闪；正文段落、表单标签、次级按钮、错误提示绝不用流光字；同一屏最多只给一处短词或徽章使用。
- **代码**：

```html
<div class="shimmer-text" data-shine="false">
  <div class="st-phrase">Oil Motion · 物理手感已就绪</div>
  <button class="st-btn" type="button">单次流光掠过</button>
</div>
```

```css
.shimmer-text { width: 280px; }
.st-phrase { margin-bottom: 10px; font-size: 17px; font-weight: 700; background-image: linear-gradient(110deg, #18181b 36%, #92702a 47%, #e5c158 50%, #92702a 53%, #18181b 64%); background-size: 240% 100%; background-position: 120% 0; -webkit-background-clip: text; background-clip: text; color: transparent; }
.shimmer-text[data-shine="true"] .st-phrase { background-position: -20% 0; transition: background-position 600ms cubic-bezier(0.22, 1, 0.36, 1); }
.st-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.st-btn:active { scale: 0.97; }
@media (prefers-reduced-motion: reduce) { .st-phrase, .shimmer-text[data-shine="true"] .st-phrase { background-image: none; color: #18181b; transition: none; } }
```

```js
document.querySelectorAll('.shimmer-text').forEach((box) => {
  box.querySelector('.st-btn').addEventListener('click', () => {
    box.dataset.shine = 'false';
    void box.offsetWidth;
    box.dataset.shine = 'true';
  });
});
```

- **常见错法**：写成 `animation: text-shimmer 2s linear infinite`，整页标题像街边招牌一样没完没了地闪；亮带对比度太低把字原本的笔画吃空了。
- **减少动态效果**：去掉渐变背景裁切，直接显示稳重的纯色文字。
- **检查**：`--action "click:.st-btn"`。逐帧图里一道暖金高光从左至右顺着字面扫过一次，结束后字面回归沉稳深色，没有任何循环动画。

## 关键词轮换

- **目的**：引导和品牌。在首屏固定句式里只让一个核心词位按垂直遮罩槽翻牌切换，外框宽度平滑过渡包裹新词，前后缀纹丝不动。
- **何时用 / 何时不该用**：用于产品定位句（如「为 [设计师 / 工程师 / 产品团队] 打造」）；优先由用户点击或切换场景触发，若自动轮换间隔不得短于 `2800ms` 且滚出视口即停。正文段落、警告提示与表头严禁轮换。
- **手感与具体数值**：旧词向上滑出 `translate: 0 -100%; opacity: 0`（`140ms --ease-exit`），新词从下方 `translate: 0 70%; opacity: 0` 升入原位（`snap` 或 `240ms --ease-out`），词槽宽度用 `measure()` + `flip()`（或 `width` 过渡 `snap`）同步自适应。
- **做法**：词槽 `.rot-slot` 设 `overflow: hidden; display: inline-flex`，外层标题补充完整 `aria-label` 避免读屏软件在切词时反复打断朗读。
- **代码**：

```html
<div class="rot-box">
  <h3 class="rot-heading" aria-label="用物理手感打磨每一处弹层转场、微交互与滚动叙事">
    <span>打磨每一处</span>
    <span class="rot-slot"><strong class="rot-word">弹层转场</strong></span>
  </h3>
  <button class="rot-next" type="button">换下一个关键词</button>
</div>
```

```css
.rot-box { width: 280px; }
.rot-heading { margin: 0 0 10px; font-size: 16px; font-weight: 600; color: #18181b; display: flex; align-items: center; gap: 6px; }
.rot-slot { display: inline-flex; padding: 2px 10px; border-radius: 7px; background: #22302a; color: #faf8f1; overflow: hidden; }
.rot-word { display: inline-block; white-space: nowrap; }
.rot-next { padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.rot-next:active { scale: 0.96; }
```

```js
import { enter, measure, flip } from "./motion-kit.js";

document.querySelectorAll('.rot-box').forEach((box) => {
  const slot = box.querySelector('.rot-slot');
  const word = box.querySelector('.rot-word');
  const list = ['弹层转场', '按下反馈', '一镜到底'];
  let idx = 0;
  box.querySelector('.rot-next').addEventListener('click', () => {
    const first = measure(slot);
    idx = (idx + 1) % list.length;
    word.textContent = list[idx];
    flip(slot, first, { feel: 'snap' });
    enter(word, { from: 'up', distance: 12, feel: 'snap' });
  });
});
```

- **常见错法**：词槽没有平滑适应新词宽度，每换一个长短不同的词，右边的句号就生硬跳一下；把整句话都淡出再淡入。
- **减少动态效果**：`flip()` 与 `enter()` 自动去掉垂直位移与缩放，直接替换词面。
- **检查**：`--action "click:.rot-next"`。逐帧图里深绿词槽随字数平滑伸缩，新词从下沿升起落定，左侧前缀稳如磐石。
