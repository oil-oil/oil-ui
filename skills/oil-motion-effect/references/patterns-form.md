# 表单、引导与流程动效

主入口：[patterns.md](patterns.md)。

## 目录

- [什么时候用 / 什么时候不该用](#什么时候用--什么时候不该用)
- [多步表单](#多步表单)
- [引导页](#引导页)
- [权限请求](#权限请求)
- [提交成功](#提交成功)

## 什么时候用 / 什么时候不该用

- **什么时候用**：分步注册与结账向导、首次启动的 2–3 屏功能引导、相机/麦克风/通知等敏感权限的前置解释说明，以及最终提交按钮变形成确认回执的时刻。
- **什么时候不该用**：只有两三个输入框的普通登录或搜索表单不拆多步；用户每次打开 App 都强行弹出的多屏引导绝不加；高频的「保存草稿」或表格内联修改只做短促勾号反馈，不做整块面板变形。

## 多步表单

- **目的**：来路和引导。点「下一步」时新步骤从右侧滑入、旧步骤向左退去（点「上一步」方向反转），同时卡片外框高度平滑过渡到新步骤所需的高度，不把底部按钮生硬顶跳。
- **手感**：外框高度变化与步骤内容滑动均用 `glide`。
- **做法**：切换步骤前先用 `measure(card)` 记录当前卡片尺寸，更新步骤 DOM 后调用 `flip(card, first, { feel: 'glide' })`（或过渡容器高度）让外框平滑伸缩；新步骤面板根据前进/后退方向调用 `enter(pane, { from: dir > 0 ? 'left' : 'right', distance: 16, feel: 'glide' })`。
- **代码**：

```html
<div class="step-form" data-step="1">
  <div class="sf-card">
    <div class="sf-head"><span>步骤 <b class="sf-num">1 / 2</b></span><span class="sf-title">作品基本信息</span></div>
    <div class="sf-body">
      <div class="sf-pane is-1">
        <div class="sf-field">名称：雾青执壶 · 480ml</div>
      </div>
      <div class="sf-pane is-2" hidden>
        <div class="sf-field">窑口：龙泉青瓷还原焰</div>
        <div class="sf-field">包装：桐木礼盒与收藏证书</div>
      </div>
    </div>
    <div class="sf-foot">
      <button class="sf-prev" type="button">← 上一步</button>
      <button class="sf-next" type="button">下一步 →</button>
    </div>
  </div>
</div>
```

```css
.step-form { width: 300px; font-variant-numeric: tabular-nums; }
.sf-card { padding: 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; overflow: hidden; }
.sf-head { display: flex; justify-content: space-between; margin-bottom: 10px; font-size: 12px; color: #71717a; }
.sf-title { font-weight: 600; color: #18181b; }
.sf-pane { display: grid; gap: 8px; }
.sf-pane[hidden] { display: none; }
.sf-field { padding: 8px 10px; border: 1px solid #e4e4e7; border-radius: 8px; background: #fafafa; font-size: 12.5px; }
.sf-foot { display: flex; justify-content: space-between; margin-top: 12px; }
.sf-prev, .sf-next { padding: 6px 12px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.sf-prev { background: #e4e4e7; color: #18181b; }
.sf-prev:active, .sf-next:active { scale: 0.96; }
```

```js
import { enter, flip, measure } from "./motion-kit.js";

document.querySelectorAll('.step-form').forEach((form) => {
  const card = form.querySelector('.sf-card');
  const p1 = form.querySelector('.is-1'), p2 = form.querySelector('.is-2');
  const num = form.querySelector('.sf-num'), title = form.querySelector('.sf-title');

  function go(to) {
    const cur = Number(form.dataset.step);
    if (to === cur) return;
    const dir = to > cur ? 1 : -1;
    const first = measure(card);
    form.dataset.step = String(to);
    p1.hidden = to !== 1;
    p2.hidden = to !== 2;
    num.textContent = `${to} / 2`;
    title.textContent = to === 1 ? '作品基本信息' : '烧制与装帧规格';
    flip(card, first, { feel: 'glide' });
    enter(to === 1 ? p1 : p2, { from: dir > 0 ? 'left' : 'right', distance: 16, feel: 'glide' });
  }

  form.querySelector('.sf-next').addEventListener('click', () => go(2));
  form.querySelector('.sf-prev').addEventListener('click', () => go(1));
});
```

- **常见错法**：第二步比第一步多两行输入框，切换瞬间卡片底边硬跳 `48px`；点「上一步」时新内容依然从右边滑进来，方向感完全错乱。
- **减少动态效果**：外框直接切到新高度，步骤内容只做原位淡入。
- **检查**：`--action "click:.sf-next" --action "click:.sf-prev"`。逐帧图里外框平滑长高、第二步从右侧滑入；点上一步时外框收矮、第一步从左侧滑回。

## 引导页

- **目的**：引导和品牌。翻页时主插画与说明文字同向移动，但插画先走且幅度稍大、标题与副文晚 `45ms` 以更小幅度跟上，形成柔和的前后景视差。
- **手感**：插画位移用 `flow`；标题与说明跟进用 `glide`（错峰 `45ms`）；底部页码滑块用 `snap`。
- **做法**：用 `stagger([art, title, desc], { gap: 45, from: dir > 0 ? 'left' : 'right', distance: 18, feel: 'glide' })` 驱动当前屏的三个层级按序滑入；底部进度圆点做成独立滑块或通过宽度过渡标明当前页。引导总屏数不超过 3 屏，且右上角始终留「跳过」。
- **代码**：

```html
<div class="onboard-card" data-idx="0">
  <div class="ob-stage">
    <div class="ob-art">◐ 弹簧物理采样</div>
    <strong class="ob-title">用物理周期定手感</strong>
    <p class="ob-desc">所有动效只从 snap、glide、flow、pop 四档里选，不手写曲线。</p>
  </div>
  <div class="ob-bar">
    <div class="ob-dots"><i class="is-on"></i><i></i></div>
    <button class="ob-next" type="button">下一屏 →</button>
  </div>
</div>
```

```css
.onboard-card { width: 300px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 14px; background: #fff; overflow: hidden; }
.ob-stage { display: grid; gap: 6px; margin-bottom: 12px; }
.ob-art { height: 68px; border-radius: 10px; background: linear-gradient(135deg, #3e5a4b, #1f2a24); color: #faf8f1; display: grid; place-items: center; font-size: 13px; font-weight: 600; }
.ob-title { font-size: 14px; }
.ob-desc { margin: 0; font-size: 12px; color: #52525b; line-height: 1.5; }
.ob-bar { display: flex; align-items: center; justify-content: space-between; }
.ob-dots { display: flex; gap: 5px; }
.ob-dots i { width: 7px; height: 7px; border-radius: 99px; background: #d4d4d8; transition: width var(--spring-snap-duration) var(--spring-snap), background-color 180ms var(--ease-out); }
.ob-dots i.is-on { width: 20px; background: #18181b; }
.ob-next { padding: 6px 12px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ob-next:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .ob-dots i { transition: none; } }
```

```js
import { stagger } from "./motion-kit.js";

document.querySelectorAll('.onboard-card').forEach((card) => {
  const art = card.querySelector('.ob-art');
  const title = card.querySelector('.ob-title');
  const desc = card.querySelector('.ob-desc');
  const dots = [...card.querySelectorAll('.ob-dots i')];
  const slides = [
    ['◐ 弹簧物理采样', '用物理周期定手感', '所有动效只从 snap、glide、flow、pop 四档里选，不手写曲线。'],
    ['▣ 放慢逐帧自检', '亲眼看每一帧来路', '用脚本把动画放慢十倍截成网格图，起点、方向与落定一目了然。'],
  ];

  card.querySelector('.ob-next').addEventListener('click', () => {
    const next = card.dataset.idx === '0' ? 1 : 0;
    const dir = next > Number(card.dataset.idx) ? 'left' : 'right';
    card.dataset.idx = String(next);
    [art.textContent, title.textContent, desc.textContent] = slides[next];
    dots.forEach((d, i) => d.classList.toggle('is-on', i === next));
    stagger([art, title, desc], { gap: 45, from: dir, distance: 18, feel: 'glide' });
  });
});
```

- **常见错法**：插画和文字死板地绑在一个大 `<div>` 里以完全相同的速度平移，没有任何视差层次；或者插画往左飞、文字却从上往下掉，方向打架。
- **减少动态效果**：插画与文字只做原位透明度替换，圆点直接切换。
- **检查**：`--action "click:.ob-next"`。逐帧图里插画先从右侧滑入，标题与正文晚半拍依次跟上，底部当前页圆点拉长锁定。

## 权限请求

- **目的**：来路和引导。不冷不防直接弹浏览器/系统原生权限框，而是让被点击的「开启相机 / 陀螺仪」按钮自己展开成一张前置说明卡，交代清楚为什么需要这项权限，用户点「继续授权」后再调系统接口。
- **手感**：从按钮展开成说明卡用 `glide`；说明条目浮现用 `out`；收起用 `exit`。
- **做法**：点击触发按钮时，用 `flip(card, btn, { feel: 'glide' })` 让说明卡从按钮的实测矩形长出来，内部说明与「继续授权」主按钮用 `enter()` 晚 `50ms` 浮现；取消时缩回原按钮。
- **代码**：

```html
<div class="perm-box" data-open="false">
  <button class="perm-trigger" type="button">◎ 开启实景试摆（需相机权限）</button>
  <div class="perm-card" hidden>
    <strong>需要访问相机以预览器物比例</strong>
    <p>画面仅在本机实时合成，不上传任何影像。</p>
    <div class="perm-actions">
      <button class="perm-cancel" type="button">暂不开启</button>
      <button class="perm-grant" type="button">继续授权</button>
    </div>
  </div>
</div>
```

```css
.perm-box { position: relative; width: 300px; min-height: 118px; }
.perm-trigger { padding: 9px 14px; border: 1px solid #d4d4d8; border-radius: 10px; background: #fff; font: inherit; font-size: 13px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.perm-trigger:active { scale: 0.97; }
.perm-card { padding: 14px; border: 1px solid #3e5a4b; border-radius: 12px; background: #faf8f1; display: grid; gap: 6px; }
.perm-card[hidden] { display: none; }
.perm-card strong { font-size: 13.5px; color: #1f2a24; }
.perm-card p { margin: 0; font-size: 12px; color: #52525b; line-height: 1.5; }
.perm-actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 4px; }
.perm-cancel, .perm-grant { padding: 6px 12px; border: 0; border-radius: 8px; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.perm-cancel { background: #e4e4e7; color: #18181b; }
.perm-grant { background: #3e5a4b; color: #fff; }
.perm-cancel:active, .perm-grant:active { scale: 0.96; }
```

```js
import { enter, flip } from "./motion-kit.js";

document.querySelectorAll('.perm-box').forEach((box) => {
  const btn = box.querySelector('.perm-trigger');
  const card = box.querySelector('.perm-card');
  const actions = box.querySelector('.perm-actions');

  btn.addEventListener('click', () => {
    box.dataset.open = 'true';
    card.hidden = false;
    btn.hidden = true;
    flip(card, btn, { feel: 'glide' });
    enter(actions, { from: 'up', distance: 6, feel: 'out', delay: 50 });
  });

  const close = (granted) => {
    box.dataset.open = 'false';
    btn.hidden = false;
    if (granted) btn.textContent = '✓ 已授权实景试摆';
    flip(btn, card, { feel: 'glide' });
    card.hidden = true;
  };
  box.querySelector('.perm-cancel').addEventListener('click', () => close(false));
  box.querySelector('.perm-grant').addEventListener('click', () => close(true));
});
```

- **常见错法**：一进页面就弹系统权限框，用户还没看清功能就直接点拒绝；前置说明弹窗从屏幕正中心 `scale(0)` 蹦出来，看不出是哪个按钮触发的。
- **减少动态效果**：按钮与说明卡直接原位淡入替换。
- **检查**：`--action "click:.perm-trigger" --action "click:.perm-grant"`。逐帧图里触发按钮连续撑开成暖纸色说明卡，点继续授权后顺滑收拢回按钮并更新为已授权状态。

## 提交成功

- **目的**：来路和反馈。点击提交后，同一个表面先从宽按钮收拢成正中一枚圆标并画出对勾，停顿一瞬后再从这枚圆标展开成完整的预约回执卡，全程不换节点。
- **手感**：按钮收拢成圆与展开成回执卡均用 `glide`；对勾圆标轻弹用 `pop`。
- **做法**：遵循「组件内的一镜到底」规则，按钮、对勾圆标、结果回执卡共用同一个 `.sub-surface` 容器。点击后先把按钮收拢成 `40×40` 圆标（**收拢成圆要用 `clip-path: inset(... round 20px)` 或直接过渡宽高与圆角，用 `scale` 会把圆角拉方**），画出白色对勾；`360ms` 后同一个表面再度打开裁切并长高为 `108px` 的回执卡片，回执明细从下方 `6px` 淡入。
- **代码**：

```html
<div class="submit-morph" data-stage="idle">
  <div class="sm-surface">
    <button class="sm-btn-label" type="button">确认预约展厅导览</button>
    <span class="sm-check" aria-hidden="true">
      <svg viewBox="0 0 24 24"><path d="M6.5 12.5 10.2 16.2 17.8 8.5"/></svg>
    </span>
    <div class="sm-receipt" hidden>
      <strong>✓ 预约已确认 · 编号 A-204</strong>
      <span>周六 14:30 · 南山器物馆二层 · 点击可重置</span>
    </div>
  </div>
</div>
```

```css
.submit-morph { width: 300px; min-height: 92px; display: grid; place-items: center; }
.sm-surface { position: relative; width: 220px; height: 42px; border-radius: 21px; background: #1f2a24; color: #faf8f1; overflow: hidden; display: grid; place-items: center; cursor: pointer; transition: width var(--spring-glide-duration) var(--spring-glide), height var(--spring-glide-duration) var(--spring-glide), border-radius var(--spring-glide-duration) var(--spring-glide), background-color 220ms var(--ease-out); }
.sm-btn-label { width: 100%; height: 100%; border: 0; background: none; color: inherit; font: inherit; font-size: 13px; cursor: pointer; transition: opacity 120ms var(--ease-exit); }
.sm-check { position: absolute; width: 24px; height: 24px; opacity: 0; pointer-events: none; transition: opacity 140ms var(--ease-out); }
.sm-check svg { width: 24px; height: 24px; fill: none; stroke: #fff; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 20; stroke-dashoffset: 20; transition: stroke-dashoffset 220ms 120ms var(--ease-out); }
.sm-receipt { padding: 12px 16px; width: 100%; display: grid; gap: 4px; text-align: left; }
.sm-receipt[hidden] { display: none; }
.sm-receipt strong { font-size: 13.5px; }
.sm-receipt span { font-size: 11.5px; color: #d5dfd7; }
.submit-morph[data-stage="tick"] .sm-surface { width: 42px; height: 42px; border-radius: 21px; background: #3e5a4b; }
.submit-morph[data-stage="tick"] .sm-btn-label { opacity: 0; pointer-events: none; }
.submit-morph[data-stage="tick"] .sm-check { opacity: 1; }
.submit-morph[data-stage="tick"] .sm-check svg { stroke-dashoffset: 0; }
.submit-morph[data-stage="done"] .sm-surface { width: 290px; height: 76px; border-radius: 14px; background: #3e5a4b; }
.submit-morph[data-stage="done"] .sm-btn-label, .submit-morph[data-stage="done"] .sm-check { opacity: 0; pointer-events: none; }
@media (prefers-reduced-motion: reduce) { .sm-surface, .sm-check svg { transition: none; } }
```

```js
import { enter, play, reduced } from "./motion-kit.js";

document.querySelectorAll('.submit-morph').forEach((box) => {
  const surface = box.querySelector('.sm-surface');
  const receipt = box.querySelector('.sm-receipt');

  surface.addEventListener('click', () => {
    if (box.dataset.stage === 'done') {
      receipt.hidden = true;
      box.dataset.stage = 'idle';
      return;
    }
    if (box.dataset.stage !== 'idle') return;
    if (reduced()) {
      box.dataset.stage = 'done';
      receipt.hidden = false;
      return;
    }
    box.dataset.stage = 'tick';
    play(surface, [{ scale: '1' }, { scale: '1.08', offset: 0.5 }, { scale: '1' }], { feel: 'pop', delay: 140 });
    setTimeout(() => {
      box.dataset.stage = 'done';
      receipt.hidden = false;
      enter(receipt, { from: 'up', distance: 6, feel: 'out', delay: 80 });
    }, 460);
  });
});
```

- **常见错法**：用 `scaleX(0.19)` 把胶囊按钮压成窄方块，圆角被拉得像刀片；按钮消失后在另一个位置突然闪出一张结果卡片。
- **减少动态效果**：跳过中间收圆状态，按钮直接展开为预约确认回执卡。
- **检查**：`--action "click:.sm-surface"`，并配 `--timeline 1100@.submit-morph` 看逐帧图。胶囊按钮先向中心收拢成正圆并画出白勾，紧接着同一枚绿圆向外长宽长高成预约回执卡。
