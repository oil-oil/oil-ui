# AI 与对话界面动效

主入口：[patterns.md](patterns.md)。

## 目录

- [流式回复逐字出现](#流式回复逐字出现)
- [思考中](#思考中)
- [工具调用卡片展开与收起](#工具调用卡片展开与收起)
- [代码块出现](#代码块出现)
- [引用来源浮出](#引用来源浮出)
- [停止生成](#停止生成)
- [重新生成时旧回答收起](#重新生成时旧回答收起)

## 流式回复逐字出现

- **目的**：引导和反馈。让长回答像墨水落纸一样按语义词块顺滑浮现，视线不用追着闪烁光标乱跳。
- **手感**：每个词块用 `--ease-out` `180ms`；外框随内容长高用 `glide`。
- **做法**：按每次流式到达的词块（3–8 个字一个 `<span class="ai-chunk">`）追加节点，而不是把每个字符拆成独立 DOM 或用闪烁竖线一个字一个字硬跳。每个词块从 `opacity: 0; translate: 0 3px; filter: blur(2px)` 在 `180ms` 内过渡到清晰原位；已经落定的前文不再重排或重播动画。
- **代码**：

```html
<div class="ai-stream-box">
  <div class="ai-stream-out" aria-live="polite">
    <span class="ai-chunk is-in">动效先做三件事：</span>
  </div>
  <button class="ai-stream-btn" type="button">继续流式输出</button>
</div>
```

```css
.ai-stream-box { width: 300px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; }
.ai-stream-out { min-height: 54px; margin-bottom: 10px; font-size: 14px; line-height: 1.65; color: #18181b; }
.ai-chunk { display: inline-block; }
.ai-stream-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ai-stream-btn:active { scale: 0.97; }
```

```js
import { enter } from "./motion-kit.js";

document.querySelectorAll('.ai-stream-box').forEach((box) => {
  const out = box.querySelector('.ai-stream-out');
  const chunks = ['主操作的反馈、', '状态切换的来路、', '首次进入的一次出场，', '其余保持安静。'];
  box.querySelector('.ai-stream-btn').addEventListener('click', () => {
    out.innerHTML = '<span class="ai-chunk">动效先做三件事：</span>';
    chunks.forEach((text, i) => {
      setTimeout(() => {
        const span = document.createElement('span');
        span.className = 'ai-chunk';
        span.textContent = text;
        out.appendChild(span);
        enter(span, { from: 'up', distance: 3, feel: 'out' });
      }, (i + 1) * 95);
    });
  });
});
```

- **常见错法**：模拟打字机每个字切一次 `textContent` 并配一根高频闪烁的粗黑光标，读起来眼花；每次新词到达时把整段 `innerHTML` 重赋，导致前面的词反复闪。
- **减少动态效果**：新词块直接设 `opacity: 1` 追加显示，不做模糊显影。
- **检查**：`--action "click:.ai-stream-btn"`，或加 `--timeline 2000` 按真实时间录时间线图。逐帧图里前文稳如印刷，只有尾部最新词块由浅入深柔和凝结。

## 思考中

- **目的**：反馈。表明模型正在推理，界面没有卡死，同时不抢正文的注意力。
- **手感**：三点呼吸相位差 `140ms`，单周期 `1100ms`；完成收起用 `glide`。
- **做法**：整个会话区最多只留这一处循环动画。用三颗 `5px` 圆点做 `opacity: 0.3 → 1` 与 `translate: 0 0 → 0 -2px` 的轻微相位传递，或用摘要行左侧一枚慢速呼吸点；一旦首段文字开始流式输出，立刻停止循环并把思考耗时收成静态灰字。
- **代码**：

```html
<div class="ai-think" data-thinking="false">
  <div class="ai-think-bar">
    <span class="ai-think-dots" aria-hidden="true"><i></i><i></i><i></i></span>
    <span class="ai-think-label">已思考 2.4 秒 · 梳理完 3 条动效约束</span>
  </div>
  <button class="ai-think-btn" type="button">切换思考状态</button>
</div>
```

```css
.ai-think { width: 300px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; }
.ai-think-bar { display: flex; align-items: center; gap: 8px; margin-bottom: 10px; padding: 8px 10px; border-radius: 8px; background: #f4f4f5; font-size: 13px; color: #52525b; }
.ai-think-dots { display: inline-flex; gap: 4px; align-items: center; }
.ai-think-dots i { width: 5px; height: 5px; border-radius: 50%; background: #18181b; opacity: 0.35; translate: 0 0; transition: opacity 220ms var(--ease-out), translate 220ms var(--ease-out); }
.ai-think[data-thinking="true"] .ai-think-dots i { opacity: 1; translate: 0 -2px; }
.ai-think[data-thinking="true"] .ai-think-dots i:nth-child(2) { transition-delay: 80ms; }
.ai-think[data-thinking="true"] .ai-think-dots i:nth-child(3) { transition-delay: 160ms; }
.ai-think-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ai-think-btn:active { scale: 0.97; }
@media (prefers-reduced-motion: reduce) { .ai-think-dots i, .ai-think[data-thinking="true"] .ai-think-dots i { translate: 0 0; transition: none; } }
```

```js
import { reduced } from "./motion-kit.js";

document.querySelectorAll('.ai-think').forEach((box) => {
  const label = box.querySelector('.ai-think-label');
  const dots = [...box.querySelectorAll('.ai-think-dots i')];
  let anims = [];
  box.querySelector('.ai-think-btn').addEventListener('click', () => {
    const next = box.dataset.thinking !== 'true';
    box.dataset.thinking = next;
    label.textContent = next ? '正在推理手感与物理参数…' : '已思考 2.4 秒 · 梳理完 3 条动效约束';
    anims.forEach((a) => a.cancel());
    anims = [];
    if (next && !reduced()) {
      anims = dots.map((dot, i) => dot.animate([
        { opacity: 0.3, transform: 'translateY(0)' },
        { opacity: 1, transform: 'translateY(-2.5px)', offset: 0.45 },
        { opacity: 0.3, transform: 'translateY(0)' },
      ], { duration: 960, delay: i * 140, iterations: 2, easing: 'cubic-bezier(.4, 0, .2, 1)' }));
    }
  });
});
```

- **常见错法**：大面积彩色流光边框和旋转巨型图标同时狂转；思考已经结束、正文都出来了，顶部的思考条还在无限闪烁。
- **减少动态效果**：圆点不做上下位移，只切换静态「正在推理…」与「已思考 2.4 秒」文案。
- **检查**：`--action "click:.ai-think-btn"`。逐帧图里三颗小点按相位轻微起伏，切换到完成态后立即归于静止。

## 工具调用卡片展开与收起

- **目的**：来路。看清模型调用了哪个工具、参数与返回从标题行下方自然抽拉出来，不把下方对话生硬顶跳。
- **手感**：展开用 `glide`；收起用 `--ease-exit` `180ms`；箭头旋转用 `snap`。
- **做法**：外层用 `grid-template-rows: 0fr → 1fr` 做高度过渡，内层 `.tool-inner` 设 `overflow: hidden`，参数区晚 `40ms` 从 `opacity: 0; translate: 0 -4px` 淡入。收起时内容在 `120ms` 内先淡出，外框在 `180ms` 内收拢。
- **代码**：

```html
<div class="tool-card" data-open="false">
  <button class="tool-head" type="button" aria-expanded="false">
    <span class="tool-title">✓ 已运行 <code>spring.mjs --tokens</code></span>
    <span class="tool-chevron" aria-hidden="true">▾</span>
  </button>
  <div class="tool-grid">
    <div class="tool-inner">
      <pre class="tool-payload">--spring-snap: linear(0, 0.0543, ..., 1);
--spring-snap-duration: 229ms;</pre>
    </div>
  </div>
</div>
```

```css
.tool-card { width: 300px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fafafa; }
.tool-head { display: flex; align-items: center; justify-content: space-between; width: 100%; padding: 10px 12px; border: 0; background: none; font: inherit; font-size: 13px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.tool-head:active { scale: 0.985; }
.tool-chevron { display: inline-block; transition: rotate var(--spring-snap-duration) var(--spring-snap); }
.tool-grid { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 180ms var(--ease-exit); }
.tool-inner { overflow: hidden; }
.tool-payload { margin: 0; padding: 0 12px 10px; font: 12px/1.5 ui-monospace, SFMono-Regular, Menlo, monospace; color: #3f3f46; opacity: 0; translate: 0 -4px; transition: opacity 120ms var(--ease-exit), translate 120ms var(--ease-exit); }
.tool-card[data-open="true"] .tool-chevron { rotate: 180deg; }
.tool-card[data-open="true"] .tool-grid { grid-template-rows: 1fr; transition: grid-template-rows var(--spring-glide-duration) var(--spring-glide); }
.tool-card[data-open="true"] .tool-payload { opacity: 1; translate: 0 0; transition: opacity 200ms 40ms var(--ease-out), translate 200ms 40ms var(--ease-out); }
@media (prefers-reduced-motion: reduce) { .tool-chevron, .tool-grid, .tool-payload { translate: 0 0; transition: none; } }
```

```js
document.querySelectorAll('.tool-card').forEach((card) => {
  const btn = card.querySelector('.tool-head');
  btn.addEventListener('click', () => {
    const open = card.dataset.open !== 'true';
    card.dataset.open = open;
    btn.setAttribute('aria-expanded', open);
  });
});
```

- **常见错法**：用 `display: none` 硬切导致下方回答瞬间跳动；用 `max-height: 2000px` 过渡导致收起时前半秒毫无反应。
- **减少动态效果**：直接切换展开与收起，不做高度插值和箭头旋转。
- **检查**：`--action "click:.tool-head" --action "spam:.tool-head"`。逐帧图里工具返回内容从标题下方平滑推出，连点时从半途顺滑折返。

## 代码块出现

- **目的**：来路和反馈。流式输出遇到代码块时，代码容器先稳稳撑开落定，右上角复制按钮给出干脆的按压与勾号切换。
- **手感**：代码块容器浮现用 `glide`；复制按钮状态切换用 `snap`。
- **做法**：检测到围栏代码块时，先把深色或浅灰代码容器以 `transform-origin: top center` 从 `opacity: 0; translate: 0 6px; scale: 0.985` 展开到位（不从 `scale(0)` 放大），内部代码行按块淡入，避免每多一行整页边框闪一次。
- **代码**：

```html
<div class="code-stage" data-shown="true">
  <div class="code-card">
    <div class="code-top">
      <span>swift</span>
      <button class="code-copy" type="button" data-copied="false">
        <span class="cp-idle">复制</span>
        <span class="cp-done">✓ 已复制</span>
      </button>
    </div>
    <pre class="code-body">.spring(duration: 0.28, bounce: 0.12)</pre>
  </div>
  <button class="code-replay" type="button">重播代码块出现</button>
</div>
```

```css
.code-stage { width: 300px; }
.code-card { margin-bottom: 10px; border-radius: 10px; background: #18181b; color: #f4f4f5; overflow: hidden; transform-origin: top center; opacity: 0; translate: 0 6px; scale: 0.985; transition: opacity 150ms var(--ease-exit), translate 150ms var(--ease-exit), scale 150ms var(--ease-exit); }
.code-stage[data-shown="true"] .code-card { opacity: 1; translate: 0 0; scale: 1; transition: opacity 220ms var(--ease-out), translate var(--spring-glide-duration) var(--spring-glide), scale var(--spring-glide-duration) var(--spring-glide); }
.code-top { display: flex; align-items: center; justify-content: space-between; padding: 7px 12px; border-bottom: 1px solid #27272a; font-size: 12px; color: #a1a1aa; }
.code-copy { position: relative; width: 64px; height: 24px; border: 1px solid #3f3f46; border-radius: 6px; background: #27272a; color: #f4f4f5; font: inherit; font-size: 11px; cursor: pointer; overflow: hidden; transition: scale 100ms var(--ease-out); }
.code-copy:active { scale: 0.95; }
.code-copy span { position: absolute; inset: 0; display: grid; place-items: center; transition: translate var(--spring-snap-duration) var(--spring-snap), opacity 140ms var(--ease-out); }
.code-copy .cp-done { translate: 0 100%; opacity: 0; color: #86efac; }
.code-copy[data-copied="true"] .cp-idle { translate: 0 -100%; opacity: 0; }
.code-copy[data-copied="true"] .cp-done { translate: 0 0; opacity: 1; }
.code-body { margin: 0; padding: 12px; font: 12px/1.5 ui-monospace, SFMono-Regular, Menlo, monospace; }
.code-replay { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.code-replay:active { scale: 0.97; }
@media (prefers-reduced-motion: reduce) { .code-card, .code-stage[data-shown="true"] .code-card, .code-copy span { translate: 0 0; scale: 1; transition: opacity 120ms var(--ease-out); } }
```

```js
document.querySelectorAll('.code-stage').forEach((stage) => {
  const copy = stage.querySelector('.code-copy');
  copy.addEventListener('click', () => {
    copy.dataset.copied = copy.dataset.copied !== 'true';
  });
  stage.querySelector('.code-replay').addEventListener('click', () => {
    stage.dataset.shown = 'false';
    setTimeout(() => { stage.dataset.shown = 'true'; }, 170);
  });
});
```

- **常见错法**：流式还没收到闭合反引号前，代码块在普通段落和深色框之间反复闪烁跳变；代码块从 `scale(0)` 弹出来。
- **减少动态效果**：代码块只做 `120ms` 透明度显现，复制文案直接切换。
- **检查**：`--action "click:.code-copy" --action "click:.code-replay"`。逐帧图里代码块从上沿稳健落定，复制按钮上下滑动切换文案。

## 引用来源浮出

- **目的**：引导和来路。回答写完后，底部参考来源标签按紧凑错拍依次浮出；悬停或点角标时，摘要卡从角标处展开。
- **手感**：来源胶囊错拍浮出用 `--ease-out` `200ms`（错开 `45ms`）；预览气泡展开用 `--ease-out` `200ms`。
- **做法**：回答正文落定后，3 个来源胶囊从 `opacity: 0; translate: 0 4px` 依次浮出，总时长控制在 `300ms` 内。点击正文里的 `[1]` 角标时，来源预览卡以 `transform-origin: bottom left` 从 `scale: 0.96; translate: 0 4px; opacity: 0` 浮出。
- **代码**：

```html
<div class="cite-box" data-open="false">
  <p class="cite-text">弹簧刚度按无阻尼周期换算 <button class="cite-sup" type="button" aria-label="查看引用 1">[1]</button>，跨平台保持同一物理参数。</p>
  <div class="cite-pop" role="region" aria-label="引用预览" hidden>
    <strong>Apple HIG · Motion</strong>
    <span>Spring duration 对应无阻尼周期 response，bounce 对应 1 - ζ。</span>
  </div>
  <div class="cite-chips">
    <span class="cite-chip">1 · Apple HIG</span>
    <span class="cite-chip">2 · Web Animations</span>
    <span class="cite-chip">3 · Compose Spring</span>
  </div>
</div>
```

```css
.cite-box { position: relative; width: 300px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; }
.cite-text { margin: 0 0 10px; font-size: 13px; line-height: 1.6; }
.cite-sup { padding: 1px 6px; border: 0; border-radius: 5px; background: #e4e4e7; color: #18181b; font: 600 11px/1.4 inherit; cursor: pointer; transition: scale 100ms var(--ease-out), background-color 150ms var(--ease-out); }
.cite-sup:active { scale: 0.92; }
.cite-pop { margin-bottom: 10px; padding: 10px 12px; border: 1px solid #d4d4d8; border-radius: 10px; background: #fafafa; font-size: 12px; display: grid; gap: 2px; }
.cite-pop[hidden] { display: none; }
.cite-chips { display: flex; flex-wrap: wrap; gap: 6px; }
.cite-chip { padding: 3px 9px; border-radius: 999px; background: #f4f4f5; font-size: 11px; color: #52525b; }
```

```js
import { enter, exit, stagger } from "./motion-kit.js";

document.querySelectorAll('.cite-box').forEach((box) => {
  const pop = box.querySelector('.cite-pop');
  stagger(box.querySelectorAll('.cite-chip'), { gap: 45, distance: 4, feel: 'out' });
  box.querySelector('.cite-sup').addEventListener('click', () => {
    const next = box.dataset.open !== 'true';
    box.dataset.open = next;
    next ? enter(pop, { from: 'down', distance: 4, scale: 0.96, origin: 'top left', feel: 'out' })
         : exit(pop, { to: 'up', distance: 4, scale: 0.96, feel: 'out' });
  });
});
```

- **常见错法**：十几个来源卡片排着队花了 1.5 秒才出完；预览气泡从页面正中央弹出来，找不到和角标 `[1]` 的关系。
- **减少动态效果**：来源胶囊和预览卡只保留透明度变化，不做位移与缩放。
- **检查**：`--action "click:.cite-sup"`。逐帧图里引用预览卡从角标下方紧贴着展开，收起更快。

## 停止生成

- **目的**：反馈。用户点下「停止」的那一帧立刻截断输出并收住界面，绝不让文字继续往外冒半秒。
- **手感**：按钮按下用 `--ease-out` `100ms`；图标由方形停止块切回发送箭头用 `snap`。
- **做法**：点击瞬间立刻取消流式定时器或请求，尾部半截词块直接定格（不倒退删除），紧跟一枚静态的「已停止」浅灰标记，按钮内的方形图标原位缩隐、发送箭头用 `--spring-snap` 浮出归位。
- **代码**：

```html
<div class="stop-gen" data-running="true">
  <div class="stop-out">
    <span>正在按物理参数换算各平台代码</span>
    <em class="stop-tag">已停止</em>
  </div>
  <button class="stop-btn" type="button">
    <span class="st-ico is-stop">■ 停止生成</span>
    <span class="st-ico is-send">↑ 继续提问</span>
  </button>
</div>
```

```css
.stop-gen { width: 300px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; }
.stop-out { margin-bottom: 10px; font-size: 13px; line-height: 1.6; color: #18181b; }
.stop-tag { display: inline-block; margin-left: 6px; padding: 1px 7px; border-radius: 6px; background: #f4f4f5; color: #71717a; font-size: 11px; font-style: normal; opacity: 1; scale: 1; transition: opacity 160ms var(--ease-out), scale var(--spring-snap-duration) var(--spring-snap); }
.stop-gen[data-running="true"] .stop-tag { opacity: 0; scale: 0.92; pointer-events: none; }
.stop-btn { position: relative; width: 118px; height: 34px; border: 0; border-radius: 999px; background: #18181b; color: #fff; font: inherit; font-size: 13px; cursor: pointer; overflow: hidden; transition: scale 100ms var(--ease-out), background-color 180ms var(--ease-out); }
.stop-btn:active { scale: 0.96; }
.stop-gen[data-running="false"] .stop-btn { background: #3f3f46; }
.st-ico { position: absolute; inset: 0; display: grid; place-items: center; transition: translate var(--spring-snap-duration) var(--spring-snap), opacity 140ms var(--ease-out); }
.stop-gen[data-running="true"] .is-send { translate: 0 100%; opacity: 0; }
.stop-gen[data-running="false"] .is-stop { translate: 0 -100%; opacity: 0; }
.stop-gen[data-running="false"] .is-send { translate: 0 0; opacity: 1; }
@media (prefers-reduced-motion: reduce) { .stop-tag, .st-ico { translate: 0 0; scale: 1; transition: none; } }
```

```js
document.querySelectorAll('.stop-gen').forEach((box) => {
  box.querySelector('.stop-btn').addEventListener('click', () => {
    box.dataset.running = box.dataset.running !== 'true';
  });
});
```

- **常见错法**：点完停止后还要等当前缓冲队列播完才停，用户以为没点上又连点两次；停止后把已经生成的字整段清空。
- **减少动态效果**：按钮状态与「已停止」标记直接切换。
- **检查**：`--action "click:.stop-btn"`。逐帧图里按下即缩，松手瞬间停止图标上移退场、继续提问升起归位，正文末尾同步亮出「已停止」。

## 重新生成时旧回答收起

- **目的**：来路。交代旧回答被折起替换、新回答从同一位置重新长出，避免整屏突然闪白。
- **手感**：旧回答收拢用 `--ease-exit` `260ms`；新回答展开用 `glide`。
- **做法**：点击「重新生成」时，旧回答先在 `260ms` 内向顶部微收（`opacity: 0; translate: 0 -6px; scale: 0.985`），紧接着容器高度用 `grid-template-rows` 平滑接住新回答的首段词块，版本切换指示器（如 `2 / 2`）用 `snap` 翻页。
- **代码**：

```html
<div class="regen-box" data-phase="ready" data-ver="1">
  <div class="regen-head">
    <span class="regen-ver">版本 <b class="v-num">1 / 2</b></span>
    <button class="regen-btn" type="button">↻ 重新生成</button>
  </div>
  <div class="regen-body">
    <p class="regen-content">旧回答：用 CSS linear() 采样 24 个点还原弹簧曲线。</p>
  </div>
</div>
```

```css
.regen-box { width: 300px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; }
.regen-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; font-size: 12px; color: #71717a; }
.regen-btn { padding: 5px 11px; border: 1px solid #d4d4d8; border-radius: 7px; background: #fff; color: #18181b; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out), background-color 150ms var(--ease-out); }
.regen-btn:active { scale: 0.96; }
.regen-body { transform-origin: top center; }
.regen-content { margin: 0; padding: 10px 12px; border-radius: 8px; background: #f4f4f5; font-size: 13px; line-height: 1.55; color: #18181b; }
```

```js
import { enter, exit } from "./motion-kit.js";

document.querySelectorAll('.regen-box').forEach((box) => {
  const body = box.querySelector('.regen-body');
  const content = box.querySelector('.regen-content');
  const ver = box.querySelector('.v-num');
  box.querySelector('.regen-btn').addEventListener('click', async () => {
    const nextVer = box.dataset.ver === '1' ? '2' : '1';
    await exit(body, { to: 'up', distance: 6, scale: 0.985 });
    box.dataset.ver = nextVer;
    ver.textContent = `${nextVer} / 2`;
    content.textContent = nextVer === '2'
      ? '新回答：同一套 response 与 bounce 可直接换算成 SwiftUI、Compose 与 Motion 参数。'
      : '旧回答：用 CSS linear() 采样 24 个点还原弹簧曲线。';
    enter(body, { from: 'down', distance: 6, scale: 0.985, origin: 'top center', feel: 'glide' });
  });
});
```

- **常见错法**：点重新生成后旧回答瞬间消失，页面高度猛塌下去再猛顶回来；新旧回答叠在一起交叉淡化导致字迹重影。
- **减少动态效果**：旧回答与新回答只做 `120ms` 透明度替换，不播上收位移。
- **检查**：`--action "click:.regen-btn"`。逐帧图里旧回答先朝上轻收淡出，随即新回答从顶沿顺滑铺开，版本号同步更新。
