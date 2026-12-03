# 反馈动效

主入口：[patterns.md](patterns.md)。

## 目录

- [按下](#按下)
- [开关](#开关)
- [勾选](#勾选)
- [复制成功](#复制成功)
- [点赞收藏](#点赞收藏)
- [提交中按钮](#提交中按钮)
- [输入出错](#输入出错)
- [拖拽拾起](#拖拽拾起)
- [长按进度](#长按进度)

## 按下

- **目的**：反馈。让用户立刻知道触点已经接住操作。
- **手感**：按下用 `--ease-out` 100ms；松开弹回用 `snap`。
- **做法**：按下瞬间缩到 `0.97`（大卡片取 `0.985`，小图标按钮取 `0.95`），不加延迟。松开时用 `--spring-snap` 弹回 `1`。悬停只改亮度或上浮 `2px`，不能代替按下反馈。
- **代码**：

```html
<button class="btn-press" type="button">保存更改</button>
```

```css
.btn-press { padding: 10px 18px; border: 0; border-radius: 10px; background: #18181b; color: #fff; font: inherit; cursor: pointer; scale: 1; translate: 0 0; transition: scale var(--spring-snap-duration) var(--spring-snap), translate 180ms var(--ease-out), background-color 160ms var(--ease-out); }
.btn-press:hover { translate: 0 -2px; background: #27272a; }
.btn-press:active { scale: 0.97; translate: 0 0; transition: scale 100ms var(--ease-out), translate 100ms var(--ease-out); }
@media (prefers-reduced-motion: reduce) { .btn-press, .btn-press:hover, .btn-press:active { scale: 1; translate: 0 0; transition: background-color 120ms var(--ease-out); } }
```

```js
import { press } from "./motion-kit.js";

document.querySelectorAll('.btn-press').forEach((btn) => press(btn, { scale: 0.97 }));
```

- **常见错法**：只写 `:hover` 不写 `:active`；按下缩到 `0.85` 以下显得塌陷；按下和松共用 `300ms ease`，轻点一下还没缩到位就已经松手。
- **减少动态效果**：去掉缩放和位移，只保留按下时背景色加深。
- **检查**：`--action "click:.btn-press"`。逐帧图前两帧内立刻缩小，松开后干脆回弹到位，不来回晃。
- **参考**：[Apple HIG Motion](https://developer.apple.com/design/human-interface-guidelines/motion) 与 [animations.dev](https://animations.dev) 对按压即时响应的约束。

## 开关

- **目的**：反馈和来路。圆点从一端滑到另一端，标明状态切换方向。
- **手感**：圆点位移用 `snap`；底色用 `--ease-out` 180ms。
- **做法**：用过渡（`transition`）不用关键帧，快速连点时圆点从半路直接折返。按下时圆点先横向拉宽一点（`scaleX(1.08)`），松开滑过 `20px` 到另一端。
- **代码**：

```html
<button class="switch" role="switch" aria-checked="false" aria-label="自动保存" type="button">
  <span class="switch-thumb"></span>
</button>
```

```css
.switch { position: relative; width: 48px; height: 28px; padding: 3px; border: 0; border-radius: 999px; background: #d4d4d8; cursor: pointer; transition: background-color 180ms var(--ease-out); }
.switch-thumb { display: block; width: 22px; height: 22px; border-radius: 50%; background: #fff; box-shadow: 0 1px 3px rgba(0,0,0,.18); transform-origin: center; translate: 0 0; scale: 1 1; transition: translate var(--spring-snap-duration) var(--spring-snap), scale 120ms var(--ease-out); }
.switch:active .switch-thumb { scale: 1.08 0.96; }
.switch[aria-checked="true"] { background: #18181b; }
.switch[aria-checked="true"] .switch-thumb { translate: 20px 0; }
@media (prefers-reduced-motion: reduce) { .switch-thumb { transition: none; } }
```

```js
document.querySelectorAll('.switch').forEach((btn) => {
  btn.addEventListener('click', () => {
    btn.setAttribute('aria-checked', btn.getAttribute('aria-checked') !== 'true');
  });
});
```

- **常见错法**：用 `left` 或 `margin-left` 推圆点；用 `@keyframes` 做滑动导致连点时跳回起点；时长超过 `400ms` 像拖泥带水。
- **减少动态效果**：圆点直接跳到新位置，只留底色过渡。
- **检查**：`--action "click:.switch" --action "spam:.switch"`。逐帧图里圆点连续滑到位；连点时半路顺滑折返，不重播。

## 勾选

- **目的**：反馈。用笔顺方向画出勾号，确认该项已完成。
- **手感**：外框缩放用 `snap`；勾号笔画用 `--ease-out` 180ms。
- **做法**：点中瞬间外框缩到 `0.94` 再弹回 `1`，底色在 `150ms` 内填满；SVG 勾号用 `stroke-dasharray` 和 `stroke-dashoffset` 从左到右一次画出，晚 `40ms` 起笔。取消勾选时直接 `120ms` 淡出，不倒着擦除笔画。
- **代码**：

```html
<button class="check-item" role="checkbox" aria-checked="false" type="button">
  <span class="check-box"><svg viewBox="0 0 16 16"><path d="M3.5 8.3 6.6 11.4 12.6 4.8"/></svg></span>
  <span>同步到云端</span>
</button>
```

```css
.check-item { display: inline-flex; align-items: center; gap: 10px; border: 0; background: none; font: inherit; cursor: pointer; }
.check-box { display: grid; place-items: center; width: 20px; height: 20px; border-radius: 6px; border: 1.5px solid #a1a1aa; background: #fff; scale: 1; transition: scale var(--spring-snap-duration) var(--spring-snap), background-color 150ms var(--ease-out), border-color 150ms var(--ease-out); }
.check-item:active .check-box { scale: 0.92; transition-duration: 90ms; }
.check-box svg { width: 14px; height: 14px; fill: none; stroke: #fff; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.check-box path { stroke-dasharray: 16; stroke-dashoffset: 16; opacity: 0; transition: stroke-dashoffset 130ms var(--ease-exit), opacity 120ms var(--ease-exit); }
.check-item[aria-checked="true"] .check-box { background: #18181b; border-color: #18181b; }
.check-item[aria-checked="true"] .check-box path { stroke-dashoffset: 0; opacity: 1; transition: stroke-dashoffset 180ms 40ms var(--ease-out), opacity 80ms var(--ease-out); }
@media (prefers-reduced-motion: reduce) { .check-box, .check-box path { transition: none; } }
```

```js
document.querySelectorAll('.check-item').forEach((el) => {
  el.addEventListener('click', () => el.setAttribute('aria-checked', el.getAttribute('aria-checked') !== 'true'));
});
```

- **常见错法**：整个勾号从 `scale(0)` 弹出来；取消勾选也慢吞吞倒放 `300ms`；勾号和底色各动各的，中间露出一帧白底白勾。
- **减少动态效果**：底色与勾号直接切换，不做描边动画。
- **检查**：`--action "click:.check-item"`。逐帧图里底色先填上，勾号从左往右画出，收尾无多余抖动。

## 复制成功

- **目的**：反馈。把看不见的剪贴板写入变成肉眼可见的确认。
- **手感**：图标切换用 `snap`；按压用 `--ease-out` 100ms。
- **做法**：复制图标与勾号叠在同一位置。点下后复制图标缩到 `0.85` 并淡出（`120ms --ease-exit`），勾号与「已复制」从 `0.88` 放大到 `1` 并淡入（`--spring-snap`）。`1500ms` 后自动换回原图标；期间再次点击不重播。
- **代码**：

```html
<button class="copy-btn" type="button" data-copied="false">
  <span class="copy-layer copy-idle">复制链接</span>
  <span class="copy-layer copy-done" aria-hidden="true">已复制</span>
</button>
```

```css
.copy-btn { position: relative; display: inline-grid; place-items: center; padding: 8px 14px; border: 1px solid #d4d4d8; border-radius: 8px; background: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out), border-color 160ms var(--ease-out); }
.copy-btn:active { scale: 0.96; }
.copy-layer { grid-area: 1 / 1; transition: opacity 120ms var(--ease-exit), scale 120ms var(--ease-exit), filter 120ms var(--ease-exit); }
.copy-done { opacity: 0; scale: 0.88; filter: blur(2px); color: #15803d; pointer-events: none; }
.copy-btn[data-copied="true"] .copy-idle { opacity: 0; scale: 0.88; filter: blur(2px); }
.copy-btn[data-copied="true"] .copy-done { opacity: 1; scale: 1; filter: blur(0); transition: opacity 180ms var(--ease-out), scale var(--spring-snap-duration) var(--spring-snap), filter 180ms var(--ease-out); }
@media (prefers-reduced-motion: reduce) { .copy-layer, .copy-done { scale: 1; filter: none; transition: opacity 100ms var(--ease-out); } }
```

```js
document.querySelectorAll('.copy-btn').forEach((btn) => {
  let timer;
    btn.addEventListener('click', () => { if (btn.dataset.copied === 'true') return; btn.dataset.copied = 'true'; clearTimeout(timer); timer = setTimeout(() => { btn.dataset.copied = 'false'; }, 1500);
  });
});
```

- **常见错法**：文字直接生硬替换导致按钮宽度跳一下；每次点击还在页面顶上弹一条大 Toast；从 `scale(0)` 旋转 360 度蹦出勾号。
- **减少动态效果**：只保留两层文案的透明度交叉切换，去掉缩放和模糊。
- **检查**：`--action "click:.copy-btn"`。逐帧图里按钮外框宽度纹丝不动，旧文案收拢淡出，新文案清晰浮现。
- **参考**：[Emil Kowalski 动效笔记](https://emilkowal.ski/ui/7-practical-animation-tips) 中同位图标微缩放加轻微模糊的做法。

## 点赞收藏

- **目的**：反馈和品牌。给情感表达一次轻盈的回弹。
- **手感**：选中用 `pop`；取消选中用 `--ease-exit` 140ms。
- **做法**：这是少数允许明显过冲的小物件。点亮时图标从 `0.85` 用 `--spring-pop` 弹到 `1`（过冲约 5%），数字往上滚入新值；取消点亮时不弹，直接 `140ms` 收回原色。只在未选中变选中时播放弹出，连点不叠烟花。
- **代码**：

```html
<button class="like-btn" type="button" aria-pressed="false">
  <svg class="like-icon" viewBox="0 0 20 20"><path d="M10 16.8s-6-3.9-6-8.4a3.4 3.4 0 0 1 6-2.1 3.4 3.4 0 0 1 6 2.1c0 4.5-6 8.4-6 8.4Z"/></svg>
  <span class="like-count">24</span>
</button>
```

```css
.like-btn { display: inline-flex; align-items: center; gap: 6px; padding: 7px 12px; border: 1px solid #e4e4e7; border-radius: 999px; background: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out), border-color 160ms var(--ease-out), background-color 160ms var(--ease-out); }
.like-btn:active { scale: 0.95; }
.like-icon { width: 18px; height: 18px; fill: transparent; stroke: #52525b; stroke-width: 1.6; scale: 1; transition: scale 140ms var(--ease-exit), fill 140ms var(--ease-out), stroke 140ms var(--ease-out); }
.like-btn:active .like-icon { scale: 0.85; }
.like-btn[aria-pressed="true"] { border-color: #fecdd3; background: #fff1f2; }
.like-btn[aria-pressed="true"] .like-icon { fill: #e11d48; stroke: #e11d48; scale: 1; transition: scale var(--spring-pop-duration) var(--spring-pop), fill 140ms var(--ease-out), stroke 140ms var(--ease-out); }
@media (prefers-reduced-motion: reduce) { .like-btn, .like-icon { scale: 1; transition: none; } }
```

```js
document.querySelectorAll('.like-btn').forEach((btn) => {
  const count = btn.querySelector('.like-count');
    btn.addEventListener('click', () => { const next = btn.getAttribute('aria-pressed') !== 'true'; btn.setAttribute('aria-pressed', next); count.textContent = Number(count.textContent) + (next ? 1 : -1);
  });
});
```

- **常见错法**：整颗心放大到 `1.5` 倍以上把旁边文字顶歪；取消点赞也做一次弹跳；用长关键帧动画导致快速取消时卡在半空。
- **减少动态效果**：颜色和数字立刻切换，不做弹性缩放。
- **检查**：`--action "click:.like-btn"`。逐帧图里心形随按压微缩后轻弹一下落定，外框与数字不晃动。

## 提交中按钮

- **目的**：反馈和来路。在原地把操作钮接力成等待态，锁住重复提交。
- **手感**：文案与指示器切换用 `snap`；加载圈旋转仅在等待期间开启。
- **做法**：按钮保持原宽度（用 `inline-grid` 叠放各状态，不塌缩），点下后原文字往上偏移 `6px` 并淡出（`130ms --ease-exit`），加载指示器从下往上移入（`--spring-snap`）。完成时直接切到成功态。平时绝不在后台跑隐藏的无限旋转动画。
- **代码**：

```html
<button class="submit-btn" type="button" data-state="idle">
  <span class="submit-slot submit-idle">提交订单</span> <span class="submit-slot submit-busy" aria-hidden="true"><i class="spinner"></i>处理中</span> <span class="submit-slot submit-ok" aria-hidden="true">已完成</span>
</button>
```

```css
.submit-btn { display: inline-grid; place-items: center; padding: 10px 20px; border: 0; border-radius: 10px; background: #18181b; color: #fff; font: inherit; cursor: pointer; overflow: hidden; transition: scale 100ms var(--ease-out), background-color 180ms var(--ease-out); }
.submit-btn:active { scale: 0.97; }
.submit-slot { grid-area: 1 / 1; display: inline-flex; align-items: center; gap: 8px; opacity: 0; translate: 0 8px; pointer-events: none; transition: opacity 130ms var(--ease-exit), translate 130ms var(--ease-exit); }
.submit-btn[data-state="idle"] .submit-idle, .submit-btn[data-state="busy"] .submit-busy, .submit-btn[data-state="ok"] .submit-ok { opacity: 1; translate: 0 0; transition: opacity 180ms var(--ease-out), translate var(--spring-snap-duration) var(--spring-snap); }
.submit-btn[data-state="busy"] .submit-idle, .submit-btn[data-state="ok"] .submit-busy { translate: 0 -8px; }
.spinner { width: 14px; height: 14px; border: 2px solid rgba(255,255,255,.3); border-top-color: #fff; border-radius: 50%; }
.submit-btn[data-state="busy"] .spinner { animation: spin 650ms linear infinite; }
@keyframes spin { to { rotate: 360deg; } }
@media (prefers-reduced-motion: reduce) { .submit-slot { translate: 0 0; transition: opacity 100ms var(--ease-out); } .submit-btn[data-state="busy"] .spinner { animation: none; border-color: #fff; } }
```

```js
document.querySelectorAll('.submit-btn').forEach((btn) => {
  const busy = btn.querySelector('.submit-busy');
  btn.addEventListener('click', () => { if (btn.dataset.state !== 'idle') return; btn.dataset.state = 'busy'; busy.addEventListener('transitionend', () => { btn.dataset.state = 'ok'; }, { once: true }); });
});
```

- **常见错法**：文字一换按钮宽度跟着忽长忽短；隐藏的 `.spinner` 从页面加载起就一直 `infinite` 空转；新旧文字往相反方向乱飞。
- **减少动态效果**：三层文字只做原位淡入淡出，加载圈静止不转。
- **检查**：`--action "click:.submit-btn"`。逐帧图里旧文字往上退、新状态从下补位，方向一致，按钮尺寸不变。

## 输入出错

- **目的**：反馈和引导。明确拒绝无效输入，并把视线带到错误说明。
- **手感**：输入框水平摇晃用 `260ms --ease-out`；错误提示滑出用 `snap`。
- **做法**：输入框左右轻晃 2 个来回，最大幅度 `6px` 并逐次衰减（`-6px → 5px → -3px → 0`），边框同时变红；下方错误文字晚 `40ms` 从 `-4px` 处淡入。再次触发时先复位再摇，且在用户输入第一个字符时立刻收起红框。
- **代码**：

```html
<div class="field-err" data-invalid="false">
  <div class="field-row"> <input class="field-input" type="text" value="wrong@" aria-label="邮箱"> <button class="field-verify" type="button">校验</button> </div> <p class="field-msg">请输入包含域名的完整邮箱</p>
</div>
```

```css
.field-row { display: flex; gap: 8px; }
.field-input { padding: 8px 12px; border: 1.5px solid #d4d4d8; border-radius: 8px; font: inherit; transition: border-color 150ms var(--ease-out), box-shadow 150ms var(--ease-out); }
.field-verify { padding: 8px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.field-verify:active { scale: 0.96; }
.field-msg { margin: 6px 0 0; font-size: 13px; color: #dc2626; opacity: 0; }
.field-err[data-invalid="true"] .field-input { border-color: #dc2626; box-shadow: 0 0 0 3px rgba(220,38,38,.12); }
```

```js
import { enter, play } from "./motion-kit.js";

document.querySelectorAll('.field-err').forEach((box) => {
  const input = box.querySelector('.field-input');
  const msg = box.querySelector('.field-msg');
  box.querySelector('.field-verify').addEventListener('click', () => {
    box.dataset.invalid = 'true';
    play(input, [
      { translate: '0 0' },
      { translate: '-6px 0', offset: 0.2 },
      { translate: '5px 0', offset: 0.45 },
      { translate: '-3px 0', offset: 0.7 },
      { translate: '0 0' },
    ], { feel: 'out', duration: 260 });
    enter(msg, { from: 'down', distance: 4, feel: 'snap', delay: 40 });
  });
});
```

- **常见错法**：左右猛甩 `16px` 以上、持续半秒多；整张表单一起晃；错误文字突然撑开布局把下面按钮顶跳。
- **减少动态效果**：不摇晃，只变红框并淡入错误原因。
- **检查**：`--action "click:.field-verify"`。逐帧图里输入框短促轻摇后立刻停稳，提示文字紧跟浮现。

## 拖拽拾起

- **目的**：反馈。把被拖项从平面抬高一层，和底下静止的列表拉开层次。
- **手感**：拾起与放下都用 `snap`；跟手时直接写位移。
- **做法**：按下那一刻卡片放大到 `1.02`、阴影加深，表示已经拿在手里；拖拽过程中位移直接跟手，不给跟手坐标加任何缓动；松手后用 `snap` 落位，落稳了再缩回 `1` 并收起阴影。位移交给 `drag()`（写在 `translate` 上），抬起只动 `scale` 和阴影，两者互不干扰。键盘用空格拾起、再按一次放下。
- **代码**：

```html
<button class="drag-card" type="button" data-lifted="false">
  <span>拖动排序：季度路线图</span>
</button>
```

```css
.drag-card { display: flex; align-items: center; justify-content: space-between; width: 240px; padding: 12px 14px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; font: inherit; cursor: grab; scale: 1; user-select: none; box-shadow: 0 1px 2px rgba(0,0,0,.06); transition: scale var(--spring-snap-duration) var(--spring-snap), box-shadow 180ms var(--ease-out), border-color 180ms var(--ease-out); }
.drag-card[data-lifted="true"] { cursor: grabbing; scale: 1.02; border-color: #a1a1aa; box-shadow: 0 10px 24px rgba(0,0,0,.14); }
@media (prefers-reduced-motion: reduce) { .drag-card, .drag-card[data-lifted="true"] { scale: 1; } }
```

```js
import { drag } from "./motion-kit.js";

document.querySelectorAll('.drag-card').forEach((card) => {
  const lift = (on) => { card.dataset.lifted = on; };
  // 示例里只有一张卡，松手落回原位；真实列表里把 snaps 换成各个槽位的位置
  drag(card, { axis: 'y', min: -48, max: 48, snaps: [0], feel: 'snap', onSettle: () => lift(false) });
  card.addEventListener('pointerdown', () => lift(true));
  card.addEventListener('click', (e) => { if (e.detail === 0) lift(card.dataset.lifted !== 'true'); }); // 键盘空格、回车
});
```

- **常见错法**：拾起时放大到 `1.1` 倍再歪斜 8 度；给跟手的 `translate` 也挂上 `300ms` 过渡导致卡片像栓了皮筋一样拖在鼠标后面；只有点击切换的抬起样式，卡片其实拖不动。
- **减少动态效果**：不做放大，只加深边框与阴影标明已被拾起；跟手拖动保留，松手直接落位。
- **检查**：`--action "click:.drag-card"`。逐帧图里按下时卡片轻微抬起并投下清晰阴影，松开后干脆落回平面。用手再拖一次确认卡片贴着指针走、没有拖尾。
- **参考**：[Material 3 Dragged state](https://m3.material.io/Foundations/interaction/states/state-layers) 对拾起高度与阴影层级的约定。

## 长按进度

- **目的**：反馈和引导。用走满一圈的进度挡住误触，同时告诉用户还要按多久。
- **手感**：按下填充用 `450ms --ease-out`；中途松手回退用 `140ms --ease-exit`；完成确认用 `snap`。
- **做法**：用底部填充层或 SVG 环从左到右推进（`scale` 横向从 `0` 到 `1`，`transform-origin: left`），按钮整体微缩到 `0.98`。按下开始计时，按满 `450ms` 才算数；中途松手、指针移出按钮或失去焦点都立即取消，进度条用 `140ms` 快速退回 `0`，让用户清楚知道操作已取消。走满后文案立刻切成「已重置」。键盘按住空格或回车同样计时。完成与否由计时器决定，不靠进度条的过渡结束事件：开了「减少动态效果」时进度条没有过渡，事件不会来。
- **代码**：

```html
<button class="hold-btn" type="button" data-done="false">
  <span class="hold-fill" aria-hidden="true"></span>
  <span class="hold-text">长按重置</span>
</button>
```

```css
.hold-btn { position: relative; overflow: hidden; padding: 10px 18px; border: 1px solid #fecaca; border-radius: 10px; background: #fff1f2; color: #be123c; font: inherit; cursor: pointer; scale: 1; user-select: none; -webkit-touch-callout: none; transition: scale 120ms var(--ease-out), background-color 160ms var(--ease-out), color 160ms var(--ease-out); }
.hold-fill { position: absolute; inset: 0; background: #fda4af; opacity: 0.45; transform-origin: left center; scale: 0 1; transition: scale 140ms var(--ease-exit), opacity 140ms var(--ease-exit); }
.hold-text { position: relative; z-index: 1; }
.hold-btn[data-holding="true"] { scale: 0.98; }
.hold-btn[data-holding="true"] .hold-fill { scale: 1 1; transition: scale 450ms var(--ease-out); }
.hold-btn[data-done="true"] { background: #be123c; border-color: #be123c; color: #fff; scale: 1; }
.hold-btn[data-done="true"] .hold-fill { opacity: 0; }
@media (prefers-reduced-motion: reduce) { .hold-btn, .hold-btn[data-holding="true"] { scale: 1; } .hold-fill { scale: 1 1; opacity: 0; transition: opacity 150ms var(--ease-out); } .hold-btn[data-holding="true"] .hold-fill { opacity: 0.45; } }
```

```js
document.querySelectorAll('.hold-btn').forEach((btn) => {
  const text = btn.querySelector('.hold-text');
  const HOLD = 450;
  let timer = 0;
  const start = () => {
    if (btn.dataset.done === 'true' || btn.dataset.holding === 'true') return;
    btn.dataset.holding = 'true';
    timer = setTimeout(() => {
      btn.dataset.holding = 'false';
      btn.dataset.done = 'true';
      text.textContent = '已重置';
      navigator.vibrate?.(10);
    }, HOLD);
  };
  const cancel = () => { clearTimeout(timer); btn.dataset.holding = 'false'; };
  btn.addEventListener('pointerdown', (e) => { if (e.pointerType !== 'mouse' || e.button === 0) start(); });
  ['pointerup', 'pointerleave', 'pointercancel', 'blur'].forEach((type) => btn.addEventListener(type, cancel));
  btn.addEventListener('keydown', (e) => { if ((e.key === ' ' || e.key === 'Enter') && !e.repeat) start(); });
  btn.addEventListener('keyup', (e) => { if (e.key === ' ' || e.key === 'Enter') cancel(); });
});
```

- **常见错法**：按住期间没有任何视觉推进，满时间突然弹窗；中途松手进度条还慢吞吞用 `500ms` 往回退；用 `width` 逐帧重排；轻点一下进度就自己走满并执行，根本没挡住误触。
- **减少动态效果**：不做横向推进，按住时底色加深，满时直接切换完成态。
- **检查**：`--action "click:.hold-btn"`（检查器的点击会按住一小会儿，够走满）。逐帧图里进度底色从左向右铺开，随后切换成深红完成态。用手再确认：轻点一下不会执行；按到一半松手，进度条快速退回。
