# 滚动叙事与固定舞台动效

主入口：[patterns.md](patterns.md)。落地页、品牌页、产品发布页的滚动驱动叙事专用卡片；全部基于 [assets/motion-kit.js](../assets/motion-kit.js) 的 `scrub`、`segment`、`ease`、`lerp`、`flip` 与 `morphClip` 实现，支持随时停手、往回滚原路倒放和「减少动态效果」静态定格。

## 目录

- [固定分段](#固定分段)
- [横向滚动](#横向滚动)
- [图片序列](#图片序列)
- [文字按滚动揭示](#文字按滚动揭示)
- [视差层次](#视差层次)
- [网格展开](#网格展开)

## 固定分段

- **目的**：引导和来路。把一屏舞台粘在视口中央，随滚动进度依次完成「透视陈列归正 → 小窗扩展为主舞台 → 参数浮现」，让用户在一个连续镜头里看清产品全貌。
- **何时用 / 何时不该用**：用于产品发布页或旗舰功能章节的主叙事（整页最多 1 段）；文档、文章、后台工作台、表单页绝不固定滚屏。
- **手感与具体数值**：外层行程 `260vh`（手机 `180vh`），内层 `position: sticky; top: 0`；`scrub` 惯性系数 `follow: 0.16`；第一段 `p ∈ [0, 0.45]` 容器从 `rotateX(16deg) scale(0.86)` 归正为 `0deg` 与 `1`，第二段 `p ∈ [0.45, 0.85]` 媒体窗从 `clip-path: inset(14% 18% round 16px)` 扩满舞台 `inset(0% 0% round 12px)`，文字在 `p > 0.75` 的静止段浮现。
- **做法**：所有样式写成进度 `p`（`0–1`）的纯函数交给 `scrub(section, render, { follow: 0.16, still: 0.85 })`。同时提供章节快捷按钮方便键盘与点击直接跳到关键进度。
- **代码**：

```html
<section class="pin-story" id="pin-story">
  <div class="pin-sticky">
    <div class="pin-bar">
      <strong>01 · 舞台固定分段</strong>
      <button class="pin-jump" type="button">推进到归正展开态</button>
    </div>
    <div class="pin-frame">
      <div class="pin-media">
        <span class="pin-badge">实时渲染管线 · 60fps</span>
        <p class="pin-caption">归正后停留阅读：窗口扩满舞台，参数在静止段浮现</p>
      </div>
    </div>
  </div>
</section>
```

```css
.pin-story { position: relative; height: 220vh; border: 1px solid #e4e4e7; border-radius: 14px; background: #faf8f1; }
.pin-sticky { position: sticky; top: 0; height: 240px; padding: 14px; display: grid; grid-template-rows: auto 1fr; gap: 10px; overflow: hidden; }
.pin-bar { display: flex; justify-content: space-between; align-items: center; font-size: 13px; }
.pin-jump { padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.pin-jump:active { scale: 0.96; }
.pin-frame { perspective: 900px; display: grid; place-items: center; }
.pin-media { width: 100%; height: 100%; border-radius: 12px; background: linear-gradient(135deg, #22302a, #3e5a4b); color: #faf8f1; padding: 16px; box-sizing: border-box; display: flex; flex-direction: column; justify-content: space-between; transform: rotateX(16deg) scale(0.86); clip-path: inset(12% 14% 12% 14% round 16px); transition: transform 280ms var(--ease-out), clip-path 280ms var(--ease-out); }
.pin-badge { align-self: flex-start; padding: 3px 9px; border-radius: 99px; background: rgba(250,248,241,.16); font-size: 11.5px; }
.pin-caption { margin: 0; font-size: 13px; opacity: 0.25; translate: 0 8px; transition: opacity 240ms var(--ease-out), translate 240ms var(--ease-out); }
@media (prefers-reduced-motion: reduce) { .pin-story { height: auto; } .pin-media { transform: none; clip-path: inset(0% 0% 0% 0% round 12px); transition: none; } .pin-caption { opacity: 1; translate: 0 0; transition: none; } }
```

```js
import { scrub, segment, ease, lerp } from "./motion-kit.js";

document.querySelectorAll('.pin-story').forEach((sec) => {
  const media = sec.querySelector('.pin-media');
  const cap = sec.querySelector('.pin-caption');
  const render = (p) => {
    const t1 = ease(segment(p, 0, 0.5));
    const t2 = ease(segment(p, 0.35, 0.85));
    const t3 = ease(segment(p, 0.7, 0.95));
    const rx = lerp(16, 0, t1).toFixed(2);
    const sc = lerp(0.86, 1, t1).toFixed(3);
    const iy = lerp(12, 0, t2).toFixed(1);
    const ix = lerp(14, 0, t2).toFixed(1);
    media.style.transform = `rotateX(${rx}deg) scale(${sc})`;
    media.style.clipPath = `inset(${iy}% ${ix}% ${iy}% ${ix}% round ${lerp(16, 12, t2).toFixed(0)}px)`;
    cap.style.opacity = String(lerp(0.25, 1, t3));
    cap.style.translate = `0 ${lerp(8, 0, t3).toFixed(1)}px`;
  };
  scrub(sec, render, { follow: 0.18, still: 0.9 });
  let expanded = false;
  sec.querySelector('.pin-jump').addEventListener('click', () => {
    expanded = !expanded;
    render(expanded ? 0.95 : 0);
  });
});
```

- **常见错法**：固定舞台长达 `600vh` 却只有一个小点在动；文字在画面剧烈缩放时就弹出来让人边晃边读；画面永远斜着不归正。
- **减少动态效果**：`scrub()` 自动停在 `still: 0.9` 的归正展开帧，外层高度改回 `auto`，不锁视口。
- **检查**：`--scroll-film "#pin-story"` 或 `--action "click:.pin-jump"`。逐帧图里画框先由斜转正、再由小窗扩满舞台，最后说明文字在静止画面上清晰浮现，倒回 50% 能原路退回。

## 横向滚动

- **目的**：引导和来路。在纵向页面中辟出一段粘性画廊，把纵向滚动距离 `1:1` 映射为卡片轨道的水平推进，让三四张并列作品或流程步骤像胶片一样横向滑过。
- **何时用 / 何时不该用**：用于作品集画廊、四步硬件拆解或时间线章节；普通商品网格或需要对比参数的数据表不该改成强制横向滚动。
- **手感与具体数值**：外层高 `240vh`，内层 `sticky`；轨道总位移 `-(track.scrollWidth - viewport.clientWidth)`，随 `scrub`（`follow: 0.16`）平滑插值，顶部进度指示同步从 `0%` 推到 `100%`。
- **做法**：用 `scrub()` 计算 `0–1` 进度 `p`，把 `.hscroll-track` 的 `translate` 设为 `${-maxShift * p}px 0`；同时提供「下一幕」按钮供键盘与无滚轮环境切换。
- **代码**：

```html
<section class="hscroll-sec" id="hscroll-sec">
  <div class="hscroll-sticky">
    <div class="hscroll-head">
      <strong>02 · 纵向驱动横向画廊</strong>
      <button class="hscroll-step" type="button">推进画廊 →</button>
    </div>
    <div class="hscroll-viewport">
      <div class="hscroll-track">
        <article class="hscroll-card"><b>第一幕 · 采集</b><span>真实浏览器录制首屏与交互帧</span></article>
        <article class="hscroll-card"><b>第二幕 · 慢放</b><span>10 倍慢放捕捉起跑顺序与过冲</span></article>
        <article class="hscroll-card"><b>第三幕 · 体检</b><span>自动开关弹层检验进出场闭环</span></article>
      </div>
    </div>
  </div>
</section>
```

```css
.hscroll-sec { position: relative; height: 220vh; border: 1px solid #e4e4e7; border-radius: 14px; background: #fff; }
.hscroll-sticky { position: sticky; top: 0; height: 210px; padding: 14px; display: grid; grid-template-rows: auto 1fr; gap: 10px; overflow: hidden; }
.hscroll-head { display: flex; justify-content: space-between; align-items: center; font-size: 13px; }
.hscroll-step { padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.hscroll-step:active { scale: 0.96; }
.hscroll-viewport { overflow: hidden; display: flex; align-items: center; }
.hscroll-track { display: flex; gap: 12px; translate: 0 0; transition: translate 260ms var(--ease-out); }
.hscroll-card { flex: 0 0 210px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 10px; background: #faf8f1; display: grid; gap: 6px; font-size: 12.5px; color: #52525b; }
.hscroll-card b { font-size: 13.5px; color: #18181b; }
@media (prefers-reduced-motion: reduce) { .hscroll-sec { height: auto; } .hscroll-track { flex-wrap: wrap; translate: 0 0 !important; transition: none; } }
```

```js
import { scrub, lerp } from "./motion-kit.js";

document.querySelectorAll('.hscroll-sec').forEach((sec) => {
  const vp = sec.querySelector('.hscroll-viewport');
  const track = sec.querySelector('.hscroll-track');
  const render = (p) => {
    const max = Math.max(180, track.scrollWidth - vp.clientWidth);
    track.style.translate = `${-Math.round(lerp(0, max, p))}px 0`;
  };
  scrub(sec, render, { follow: 0.18, still: 0 });
  let step = 0;
  sec.querySelector('.hscroll-step').addEventListener('click', () => {
    step = (step + 1) % 3;
    render(step / 2);
  });
});
```

- **常见错法**：拦截 `wheel` 事件调 `preventDefault()` 自己算滚动，导致触控板卡顿或滚出画廊后卡死在页面中间；减少动态效果时横向轨道被截断看不见后两张卡。
- **减少动态效果**：外层高度恢复 `auto`，`.hscroll-track` 改为 `flex-wrap: wrap` 直接平铺展示全部卡片。
- **检查**：`--scroll-film "#hscroll-sec"` 或 `--action "click:.hscroll-step"`。13 帧滚动录制中卡片轨道从第一幕平滑横移到第三幕，倒回 50% 准确停在第二幕。

## 图片序列

- **目的**：来路和引导。把滚动进度映射到多张关键状态帧或 Canvas 矢量/位图序列上，让用户在滚动中连续拆解硬件结构或观察参数变化，停在任意一帧都清晰不糊。
- **何时用 / 何时不该用**：用于硬件剖面、结构开合、光学/声学过程演示；简单的整图平移或淡入直接用 DOM `transform`，不杀鸡用牛刀建序列帧画布。
- **手感与具体数值**：`scrub` 连续擦洗（`follow: 0.2`），帧索引 `frameIndex = Math.round(p * (totalFrames - 1))`；在单个 `<canvas>`（或单张精灵图 `background-position`）上原地重绘，绝不叠放几十张 `<img>` 交叉淡化。
- **做法**：预先准备好每一帧的状态数据（或 `await img.decode()` 解码完位图序列），在 `scrub` 回调里按 `p` 绘制当前帧并同步更新左侧阶段标签。
- **代码**：

```html
<section class="seq-sec" id="seq-sec">
  <div class="seq-sticky">
    <div class="seq-meta">
      <span class="seq-phase">帧 01 / 24 · 闭合待机</span>
      <button class="seq-play" type="button">擦洗到剖面帧</button>
    </div>
    <canvas class="seq-canvas" width="280" height="110" aria-label="组件结构拆解序列"></canvas>
  </div>
</section>
```

```css
.seq-sec { position: relative; height: 210vh; border: 1px solid #e4e4e7; border-radius: 14px; background: #18221e; color: #faf8f1; }
.seq-sticky { position: sticky; top: 0; height: 190px; padding: 14px; display: grid; grid-template-rows: auto 1fr; gap: 10px; }
.seq-meta { display: flex; justify-content: space-between; align-items: center; font-size: 12.5px; }
.seq-phase { font-variant-numeric: tabular-nums; color: #c9d3c8; }
.seq-play { padding: 5px 11px; border: 0; border-radius: 7px; background: #faf8f1; color: #18221e; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.seq-play:active { scale: 0.96; }
.seq-canvas { width: 100%; height: 110px; border-radius: 10px; background: #111815; display: block; }
@media (prefers-reduced-motion: reduce) { .seq-sec { height: auto; } }
```

```js
import { scrub, lerp } from "./motion-kit.js";

document.querySelectorAll('.seq-sec').forEach((sec) => {
  const canvas = sec.querySelector('.seq-canvas');
  const ctx = canvas.getContext('2d');
  const label = sec.querySelector('.seq-phase');
  const total = 24;
  const draw = (p) => {
    const idx = Math.min(total, Math.max(1, Math.round(p * (total - 1)) + 1));
    const names = ['闭合待机', '顶盖分离', '阻尼弹簧展开', '磁芯完全显露'];
    const stage = names[Math.min(3, Math.floor(p * 3.99))];
    label.textContent = `帧 ${String(idx).padStart(2, '0')} / ${total} · ${stage}`;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    const spread = lerp(6, 36, p);
    const cx = canvas.width / 2, cy = canvas.height / 2;
    [-1, 0, 1].forEach((layer, i) => {
      const y = cy + layer * spread;
      const w = 130 - Math.abs(layer) * 18;
      ctx.fillStyle = ['#4e6e5d', '#d4af37', '#7d9483'][i];
      ctx.beginPath();
      ctx.roundRect(cx - w / 2, y - 10, w, 20, 6);
      ctx.fill();
    });
  };
  scrub(sec, draw, { follow: 0.2, still: 0.65 });
  let toggled = false;
  sec.querySelector('.seq-play').addEventListener('click', () => {
    toggled = !toggled;
    draw(toggled ? 0.85 : 0.1);
  });
});
```

- **常见错法**：在 DOM 里放 60 个 `<img style="opacity:0">` 滚动时改 `opacity` 引发显存暴涨与闪烁；图片还没解码就切换导致中间黑屏。
- **减少动态效果**：`scrub()` 自动渲染 `still: 0.65`（结构拆开、信息最清楚的那一帧），不随滚动频繁重绘。
- **检查**：`--scroll-film "#seq-sec"` 或 `--action "click:.seq-play"`。滚动录制 13 帧里三层结构从紧贴逐步拉开到剖面态，帧号连续递增，倒回 50% 同步收拢。

## 文字按滚动揭示

- **目的**：引导和品牌。在品牌宣言或核心结论段落，让句子随滚动进度按语义词块由暗（`opacity: 0.22`）依次点亮到实色（`opacity: 1`），视线跟着高亮走到句尾。
- **何时用 / 何时不该用**：整页最多用于 1 段不超过 3 行的核心宣言；普通正文、帮助文档、条款列表绝不用滚动点亮，否则用户必须狂滚鼠标才能看清字。
- **手感与具体数值**：未读词保持 `opacity: 0.22`（不设为 `0`，确保用户一眼知道这里有整段话），当前词在局部区间 `[i / N, (i + 1.5) / N]` 内从 `0.22` 插值到 `1` 并伴随 `translate: 0 3px → 0 0`。
- **做法**：把宣言按语义词组包成 `<span class="sr-word">`，外层保留完整文本可读性；用 `scrub()` 和 `segment()` 按词索引分配进度区间。
- **代码**：

```html
<section class="sr-text-sec" id="sr-text-sec">
  <div class="sr-text-sticky">
    <p class="sr-paragraph">
      <span class="sr-word">好的动效</span>
      <span class="sr-word">从不抢戏：</span>
      <span class="sr-word">按下有回应，</span>
      <span class="sr-word">切换有来路，</span>
      <span class="sr-word">视线被安静带向</span>
      <span class="sr-word">下一步。</span>
    </p>
    <button class="sr-step-btn" type="button">点亮全部宣言</button>
  </div>
</section>
```

```css
.sr-text-sec { position: relative; height: 190vh; border: 1px solid #e4e4e7; border-radius: 14px; background: #faf8f1; }
.sr-text-sticky { position: sticky; top: 0; height: 170px; padding: 16px; display: flex; flex-direction: column; justify-content: space-between; }
.sr-paragraph { margin: 0; font-size: 17px; font-weight: 600; line-height: 1.6; color: #18181b; display: flex; flex-wrap: wrap; gap: 4px 6px; }
.sr-word { opacity: 0.22; translate: 0 3px; transition: opacity 180ms var(--ease-out), translate 180ms var(--ease-out); }
.sr-step-btn { align-self: flex-start; padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.sr-step-btn:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .sr-text-sec { height: auto; } .sr-word { opacity: 1 !important; translate: 0 0 !important; transition: none; } }
```

```js
import { scrub, segment, lerp } from "./motion-kit.js";

document.querySelectorAll('.sr-text-sec').forEach((sec) => {
  const words = [...sec.querySelectorAll('.sr-word')];
  const n = words.length;
  const render = (p) => {
    words.forEach((w, i) => {
      const a = (i / n) * 0.78;
      const t = segment(p, a, a + 0.22);
      w.style.opacity = lerp(0.22, 1, t).toFixed(2);
      w.style.translate = `0 ${lerp(3, 0, t).toFixed(1)}px`;
    });
  };
  scrub(sec, render, { follow: 0.2, still: 1 });
  let lit = false;
  sec.querySelector('.sr-step-btn').addEventListener('click', () => {
    lit = !lit;
    render(lit ? 1 : 0.15);
  });
});
```

- **常见错法**：未点亮的文字设成 `opacity: 0` 导致页面像缺了一大块空白；按单字拆分上百字长段导致 DOM 节点爆炸。
- **减少动态效果**：`scrub()` 定格在 `still: 1`，所有词直接以 `opacity: 1` 完整显示。
- **检查**：`--scroll-film "#sr-text-sec"` 或 `--action "click:.sr-step-btn"`。逐帧图里六个词组按阅读顺序从浅灰渐次点亮为深黑，往回滚同步变浅。

## 视差层次

- **目的**：品牌和来路。首屏满版品牌字标随滚动沿路径缩进顶栏成为导航标志，同时前景卡片与背景纹理以克制的速度差拉开景深，让出首屏舞台。
- **何时用 / 何时不该用**：用于品牌官网、工作室或专题首屏（结合「字标收进导航」与「首屏景深」）；正文段落、按钮和表单控件不做视差位移，确保点击位置稳定。
- **手感与具体数值**：滚动行程 `60–120vh`；字标用同一个节点从 `scale(1)` 缩到顶栏标志尺寸 `scale(0.38)`（只动 `transform`，不动画 `font-size`），前景层上移 `-24px`、中景层 `-12px`、背景层 `-4px`。
- **做法**：顶栏不再放第二个重复标志；用 `scrub()` 同步插值字标的 `translate/scale` 与前后景的 `translate`，字标落入顶栏槽位的同时正文卡片刚好升入视口。
- **代码**：

```html
<section class="depth-sec" id="depth-sec">
  <div class="depth-sticky">
    <header class="depth-nav">
      <span class="depth-wordmark">ATELIER</span>
      <button class="depth-toggle" type="button">模拟滚入顶栏</button>
    </header>
    <div class="depth-stage">
      <div class="depth-bg">远景层 · 宣纸肌理（-4px）</div>
      <div class="depth-mid">中景层 · 展厅主视觉（-12px）</div>
      <div class="depth-fg">前景层 · 首屏导览卡（-24px）</div>
    </div>
  </div>
</section>
```

```css
.depth-sec { position: relative; height: 200vh; border: 1px solid #e4e4e7; border-radius: 14px; background: #faf8f1; }
.depth-sticky { position: sticky; top: 0; height: 210px; padding: 14px; display: grid; grid-template-rows: auto 1fr; gap: 10px; overflow: hidden; }
.depth-nav { display: flex; justify-content: space-between; align-items: center; height: 32px; border-bottom: 1px solid #e4e4e7; }
.depth-wordmark { display: inline-block; font-size: 28px; font-weight: 800; letter-spacing: 0.08em; color: #18181b; transform-origin: left top; transform: translate(0, 34px) scale(1); transition: transform 260ms var(--ease-out); }
.depth-toggle { padding: 5px 11px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.depth-toggle:active { scale: 0.96; }
.depth-stage { position: relative; padding-top: 32px; display: grid; gap: 6px; }
.depth-bg, .depth-mid, .depth-fg { padding: 8px 12px; border-radius: 8px; font-size: 12px; transition: translate 260ms var(--ease-out); }
.depth-bg { background: #ece8dc; color: #71717a; }
.depth-mid { background: #dce3dd; color: #22302a; margin-left: 12px; }
.depth-fg { background: #fff; color: #18181b; border: 1px solid #d4d4d8; margin-left: 24px; box-shadow: 0 6px 16px rgba(0,0,0,.06); }
@media (prefers-reduced-motion: reduce) { .depth-sec { height: auto; } .depth-wordmark { transform: translate(0, 0) scale(0.48) !important; transition: none; } .depth-bg, .depth-mid, .depth-fg { translate: 0 0 !important; transition: none; } }
```

```js
import { scrub, ease, lerp } from "./motion-kit.js";

document.querySelectorAll('.depth-sec').forEach((sec) => {
  const mark = sec.querySelector('.depth-wordmark');
  const bg = sec.querySelector('.depth-bg');
  const mid = sec.querySelector('.depth-mid');
  const fg = sec.querySelector('.depth-fg');
  const render = (p) => {
    const t = ease(p);
    mark.style.transform = `translate(0, ${lerp(34, 0, t).toFixed(1)}px) scale(${lerp(1, 0.48, t).toFixed(3)})`;
    bg.style.translate = `0 ${lerp(0, -4, t).toFixed(1)}px`;
    mid.style.translate = `0 ${lerp(0, -12, t).toFixed(1)}px`;
    fg.style.translate = `0 ${lerp(0, -24, t).toFixed(1)}px`;
  };
  scrub(sec, render, { follow: 0.18, still: 1 });
  let docked = false;
  sec.querySelector('.depth-toggle').addEventListener('click', () => {
    docked = !docked;
    render(docked ? 1 : 0);
  });
});
```

- **常见错法**：直接过渡 `font-size` 导致字标在缩放途中每帧重排抖动；首屏字标还没缩上去，顶栏里已经摆着另一个一模一样的 Logo。
- **减少动态效果**：字标直接固定在顶栏标志尺寸，三层内容取消视差位移直接对齐。
- **检查**：`--scroll-film "#depth-sec"` 或 `--action "click:.depth-toggle"`。逐帧图里大字标平滑收进左上角顶栏，远中近三层按 4px、12px、24px 的梯度同向上升。

## 网格展开

- **目的**：来路。从 2×2 紧凑画廊网格切到单张主舞台特写时，被选中的格子用 `measure()` + `flip()`（或 `morphClip`）一路放大占满舞台，其余格子原地淡出退让；收起时准确缩回原网格槽位。
- **何时用 / 何时不该用**：用于摄影画廊、Bento 功能格点击查看详情、案例库展开；纯文字列表或不需要看大图细节的条目直接用行内展开。
- **手感与具体数值**：选中格展开为主舞台用 `glide`（约 `497ms` 无过冲），说明文字晚 `60ms` 用 `enter()` 上浮 `8px` 淡入；收起回网格用 `glide` 并同步恢复其余格子的透明度。
- **做法**：展开前先对当前格子调 `const first = measure(tile)`，切换容器 `data-expanded="true"` 让选中格占满网格区，再调 `flip(tile, first, { feel: "glide" })`。
- **代码**：

```html
<div class="grid-expand" data-expanded="false">
  <div class="ge-board">
    <button class="ge-tile is-featured" type="button">
      <b>01 · 园林晨雾</b>
      <span class="ge-detail">展开态：主图从原网格槽位平滑长满舞台，再次点击缩回原位</span>
    </button>
    <div class="ge-tile"><b>02 · 石桥倒影</b></div>
    <div class="ge-tile"><b>03 · 竹影窗格</b></div>
    <div class="ge-tile"><b>04 · 苔痕石阶</b></div>
  </div>
</div>
```

```css
.grid-expand { width: 280px; padding: 12px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; }
.ge-board { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; min-height: 148px; }
.ge-tile { padding: 12px; border: 1px solid #d4d4d8; border-radius: 10px; background: #faf8f1; text-align: left; font: inherit; font-size: 12.5px; color: #18181b; display: flex; flex-direction: column; justify-content: space-between; transition: opacity 160ms var(--ease-out); }
button.ge-tile { cursor: pointer; background: #22302a; color: #faf8f1; border-color: #22302a; }
.ge-detail { font-size: 11.5px; color: #c9d3c8; display: none; margin-top: 8px; }
.grid-expand[data-expanded="true"] .ge-tile:not(.is-featured) { display: none; }
.grid-expand[data-expanded="true"] .ge-tile.is-featured { grid-column: 1 / -1; min-height: 148px; }
.grid-expand[data-expanded="true"] .ge-detail { display: block; }
@media (prefers-reduced-motion: reduce) { .ge-tile { transition: none; } }
```

```js
import { measure, flip, enter } from "./motion-kit.js";

document.querySelectorAll('.grid-expand').forEach((box) => {
  const tile = box.querySelector('.ge-tile.is-featured');
  const detail = box.querySelector('.ge-detail');
  tile.addEventListener('click', () => {
    const first = measure(tile);
    const next = box.dataset.expanded !== 'true';
    box.dataset.expanded = String(next);
    flip(tile, first, { feel: 'glide' });
    if (next) enter(detail, { from: 'up', distance: 6, feel: 'out', delay: 60 });
  });
});
```

- **常见错法**：点第一格却从屏幕正中间 `scale(0)` 弹出一个跟原格子毫无位置关系的新框；收起时直接 `display: none` 闪回四宫格。
- **减少动态效果**：`flip()` 自动退化为 `200ms` 原位淡入，不做跨槽位缩放位移。
- **检查**：`--action "click:.ge-tile.is-featured"`。逐帧图里左上角深色格从自身位置向右下方平滑铺满整个四宫格区域，再次点击原路缩回左上格。
