# 游戏化与激励动效

主入口：[patterns.md](patterns.md)。

## 目录

- [什么时候用 / 什么时候不该用](#什么时候用--什么时候不该用)
- [连续打卡](#连续打卡)
- [成就解锁](#成就解锁)
- [进度里程碑](#进度里程碑)
- [成功庆祝](#成功庆祝)

## 什么时候用 / 什么时候不该用

- **什么时候用**：学习、健身、阅读或创作工具里的每日打卡完成、阶段性成就勋章点亮、多节点进度条跨过里程碑，以及完成核心目标时的单次庆祝时刻。
- **什么时候不该用**：严肃的金融交易、医疗记录、企业后台审批、报错警告页绝不用彩纸和弹跳徽章；同一屏不要同时放打卡火苗、翻面勋章和满屏彩纸，高光每次只给当前真正达成的那一件事。

## 连续打卡

- **目的**：反馈和品牌。点下今日打卡时，火苗图标由灰暗点亮为暖橙并向上跃动一次，旁边连续天数用滚轮槽顺势加一，今日圆点打上对勾。
- **手感**：火苗点亮跃动用 `pop`；天数滚轮翻页与今日勾选点亮用 `snap`。
- **做法**：天数显示区锁死 `font-variant-numeric: tabular-nums`，旧数字向上滑出 `-100%`、新数字从下方 `+100%` 升入；火苗 SVG 从 `scale(0.88)` 弹至 `scale(1.18, 0.92)` 再到 `scale(0.96, 1.06)` 落回 `1`，只弹一次即静止，不挂无限跳动循环。
- **代码**：

```html
<div class="streak-card" data-checked="false">
  <div class="sk-main">
    <span class="sk-flame" aria-hidden="true">
      <svg viewBox="0 0 24 24"><path d="M12.5 2.5c.6 3.4-1.8 5.2-1.8 7.8 0 1.4 1 2.4 2.3 2.4 1.6 0 2.5-1.3 2.7-2.9 2.4 1.8 3.8 4.2 3.8 6.9 0 4.1-3.3 7.3-7.5 7.3S4.5 20.8 4.5 16.7c0-3.9 2.6-6.8 5.3-9.2.2 1.4 1 2.2 1.8 2.2.8 0 1.3-.8.9-7.2Z"/></svg>
    </span>
    <div class="sk-copy">
      <div class="sk-count">连续 <span class="sk-roll"><b class="from">14</b><b class="to">15</b></span> 天写生</div>
      <small>今日目标：完成 1 张速写</small>
    </div>
    <button class="sk-btn" type="button">打卡今日</button>
  </div>
</div>
```

```css
.streak-card { width: 300px; padding: 12px 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; font-variant-numeric: tabular-nums; }
.sk-main { display: flex; align-items: center; gap: 10px; }
.sk-flame { width: 34px; height: 34px; border-radius: 10px; background: #f4f4f5; color: #a1a1aa; display: grid; place-items: center; transition: background-color 200ms var(--ease-out), color 200ms var(--ease-out); }
.sk-flame svg { width: 20px; height: 20px; fill: currentColor; }
.streak-card[data-checked="true"] .sk-flame { background: #ffedd5; color: #ea580c; }
.sk-copy { flex: 1; display: grid; gap: 2px; }
.sk-count { font-weight: 600; font-size: 14px; display: flex; align-items: center; gap: 4px; }
.sk-roll { position: relative; display: inline-block; width: 1.3em; height: 20px; overflow: hidden; }
.sk-roll b { position: absolute; left: 0; top: 0; transition: translate var(--spring-snap-duration) var(--spring-snap), opacity 140ms var(--ease-out); }
.sk-roll .to { translate: 0 100%; opacity: 0; }
.streak-card[data-checked="true"] .sk-roll .from { translate: 0 -100%; opacity: 0; }
.streak-card[data-checked="true"] .sk-roll .to { translate: 0 0; opacity: 1; }
.sk-copy small { font-size: 11.5px; color: #71717a; }
.sk-btn { padding: 7px 12px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out), background-color 180ms var(--ease-out); }
.sk-btn:active { scale: 0.96; }
.streak-card[data-checked="true"] .sk-btn { background: #3e5a4b; }
@media (prefers-reduced-motion: reduce) { .sk-roll b { transition: none; } }
```

```js
import { play } from "./motion-kit.js";

document.querySelectorAll('.streak-card').forEach((card) => {
  const flame = card.querySelector('.sk-flame svg');
  const btn = card.querySelector('.sk-btn');
  btn.addEventListener('click', () => {
    const next = card.dataset.checked !== 'true';
    card.dataset.checked = next;
    btn.textContent = next ? '✓ 已打卡' : '打卡今日';
    if (!next) return;
    play(flame, [
      { transform: 'scale(0.85)' },
      { transform: 'scale(1.22, 0.9)', offset: 0.38 },
      { transform: 'scale(0.95, 1.06)', offset: 0.72 },
      { transform: 'scale(1)' },
    ], { feel: 'pop' });
  });
});
```

- **常见错法**：火苗点亮后挂上 `infinite` 永远在列表里跳动；数字递增没开 `tabular-nums` 把后面的「天」字顶得左右抖动。
- **减少动态效果**：火苗直接切为暖橙色、天数直接切到 `15`，不播弹性缩放与上下滚轮。
- **检查**：`--action "click:.sk-btn"`。逐帧图里火苗变暖橙并轻弹一次，天数 `14` 向上滑出、`15` 从底部接上。

## 成就解锁

- **目的**：品牌和反馈。未解锁的暗色浮雕徽章在达成条件时绕纵轴翻面点亮，金属表面同步掠过一道斜向高光，底部解锁铭文紧随浮现。
- **手感**：徽章翻面与点亮用 `glide`；到位微弹用 `pop`；底部铭文跟进用 `enter`（`out`）。
- **做法**：徽章默认呈低饱和灰暗态（`opacity: 0.55; filter: saturate(0)`）。触发解锁时，徽章用 `play()` 从 `rotateY(-90deg) scale(0.92)` 翻转至 `rotateY(0deg) scale(1)`，切换为暖金青绿配色；同时表层 `.badge-sheen` 斜向高光带从 `-130%` 扫到 `130%`（只扫一次），说明文字晚 `80ms` 从下方 `6px` 浮出。
- **代码**：

```html
<div class="badge-unlock" data-unlocked="false">
  <div class="bu-stage">
    <div class="bu-medal">
      <span class="bu-sheen" aria-hidden="true"></span>
      <span class="bu-icon">✦</span>
    </div>
    <div class="bu-meta">
      <strong class="bu-title">千帧守门人</strong>
      <span class="bu-sub">尚未解锁 · 完成 10 次逐帧动效审查</span>
    </div>
  </div>
  <button class="bu-btn" type="button">解锁成就徽章</button>
</div>
```

```css
.badge-unlock { width: 300px; }
.bu-stage { display: flex; align-items: center; gap: 12px; margin-bottom: 10px; padding: 12px 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; perspective: 600px; }
.bu-medal { position: relative; width: 46px; height: 46px; border-radius: 12px; background: #e4e4e7; color: #71717a; display: grid; place-items: center; font-size: 20px; overflow: hidden; flex-shrink: 0; transition: background-color 220ms var(--ease-out), color 220ms var(--ease-out), box-shadow 220ms var(--ease-out); }
.badge-unlock[data-unlocked="true"] .bu-medal { background: linear-gradient(135deg, #3e5a4b, #1f2a24); color: #e5c158; box-shadow: 0 8px 18px -6px rgba(62,90,75,.45); }
.bu-sheen { position: absolute; inset: -20%; background: linear-gradient(115deg, transparent 35%, rgba(255,255,255,.65) 50%, transparent 65%); translate: -130% 0; pointer-events: none; }
.badge-unlock[data-unlocked="true"] .bu-sheen { translate: 130% 0; transition: translate 520ms cubic-bezier(.22, 1, .36, 1); }
.bu-meta { display: grid; gap: 2px; }
.bu-title { font-size: 13.5px; }
.bu-sub { font-size: 11.5px; color: #71717a; }
.bu-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.bu-btn:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .bu-sheen { display: none; } }
```

```js
import { enter, play } from "./motion-kit.js";

document.querySelectorAll('.badge-unlock').forEach((box) => {
  const medal = box.querySelector('.bu-medal');
  const sub = box.querySelector('.bu-sub');
  box.querySelector('.bu-btn').addEventListener('click', () => {
    const next = box.dataset.unlocked !== 'true';
    box.dataset.unlocked = next;
    sub.textContent = next ? '已解锁 · 全部卡片通过浏览器实测' : '尚未解锁 · 完成 10 次逐帧动效审查';
    if (!next) return;
    play(medal, [
      { transform: 'rotateY(-90deg) scale(0.92)' },
      { transform: 'rotateY(12deg) scale(1.06)', offset: 0.65 },
      { transform: 'rotateY(0deg) scale(1)' },
    ], { feel: 'glide' });
    enter(sub, { from: 'up', distance: 5, feel: 'out', delay: 70 });
  });
});
```

- **常见错法**：徽章从 `scale(0)` 旋转 720 度飞出来；解锁后的高光写成 `infinite` 没完没了地扫。
- **减少动态效果**：徽章直接切换为点亮配色并更新解锁说明，不播 3D 翻面与扫光。
- **检查**：`--action "click:.bu-btn"`。逐帧图里灰暗徽章绕纵轴翻面点亮为青绿金星，斜向高光掠过一次后静止。

## 进度里程碑

- **目的**：来路和反馈。进度条从左向右流过阶段节点时，不是所有节点同时亮，而是进度前锋抵达哪个节点，哪个节点才在那一刻轻弹点亮。
- **手感**：进度条推进用 `glide`；节点被经过时轻弹用 `pop`。
- **做法**：轨道底层铺 `.ms-fill`（`transform-origin: left center`，用 `scale: var(--p) 1` 过渡）。当进度从 `25%` 推向 `100%` 时，按进度前锋到达各节点的时间点（如 `120ms` 经过第 2 节点、`280ms` 抵达第 3 节点）依次设置节点的 `data-hit="true"` 并调用 `play(node, [{ scale: '1' }, { scale: '1.22' }, { scale: '1' }], { feel: 'pop', delay })`。
- **代码**：

```html
<div class="milestone-bar" data-stage="1" style="--p:0.15">
  <div class="ms-track-wrap">
    <div class="ms-track"><span class="ms-fill"></span></div>
    <span class="ms-node is-hit" style="left:15%">1</span>
    <span class="ms-node n2" style="left:55%">2</span>
    <span class="ms-node n3" style="left:92%">✓</span>
  </div>
  <button class="ms-btn" type="button">推进并跨过里程碑</button>
</div>
```

```css
.milestone-bar { width: 300px; }
.ms-track-wrap { position: relative; height: 34px; margin-bottom: 10px; display: flex; align-items: center; }
.ms-track { width: 100%; height: 6px; border-radius: 99px; background: #e4e4e7; overflow: hidden; }
.ms-fill { display: block; width: 100%; height: 100%; background: #3e5a4b; transform-origin: left center; scale: var(--p, 0.15) 1; transition: scale var(--spring-glide-duration) var(--spring-glide); }
.ms-node { position: absolute; width: 24px; height: 24px; margin-left: -12px; border: 2px solid #d4d4d8; border-radius: 50%; background: #fff; color: #71717a; font-size: 11px; font-weight: 600; display: grid; place-items: center; transition: background-color 160ms var(--ease-out), border-color 160ms var(--ease-out), color 160ms var(--ease-out); }
.ms-node.is-hit { background: #3e5a4b; border-color: #3e5a4b; color: #fff; }
.ms-btn { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ms-btn:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .ms-fill { transition: none; } }
```

```js
import { play } from "./motion-kit.js";

document.querySelectorAll('.milestone-bar').forEach((bar) => {
  const n2 = bar.querySelector('.n2'), n3 = bar.querySelector('.n3');
  bar.querySelector('.ms-btn').addEventListener('click', () => {
    const full = bar.dataset.stage !== '3';
    bar.dataset.stage = full ? '3' : '1';
    bar.style.setProperty('--p', full ? '1' : '0.15');
    if (!full) {
      n2.classList.remove('is-hit');
      n3.classList.remove('is-hit');
      return;
    }
    setTimeout(() => {
      n2.classList.add('is-hit');
      play(n2, [{ scale: '1' }, { scale: '1.22', offset: 0.45 }, { scale: '1' }], { feel: 'pop' });
    }, 110);
    setTimeout(() => {
      n3.classList.add('is-hit');
      play(n3, [{ scale: '1' }, { scale: '1.24', offset: 0.45 }, { scale: '1' }], { feel: 'pop' });
    }, 240);
  });
});
```

- **常见错法**：进度条才刚开始走第 1 帧，最右边的终点圆圈已经在第 0 毫秒变绿弹起；用 `width` 过渡进度条引发每帧重排。
- **减少动态效果**：进度条与节点亮起状态直接同步到位，不做节点回弹。
- **检查**：`--action "click:.ms-btn"`。逐帧图里绿条从左向右推进，越过中点时节点 2 轻弹变绿，抵达右端时终点勾号节点紧接着轻弹点亮。

## 成功庆祝

- **目的**：品牌和反馈。在完成整套课程、年度目标或首单发布时，从完成卡片上方轻轻抛出一小撮低饱和纸片，带着旋转与空气阻力在两秒内落完消散。
- **手感**：中心完成徽标用 `pop`；彩纸初速上抛后受重力下落，总时长严格控制在 `900–1400ms`（2 秒内彻底落完清空）。
- **做法**：严格守住「**一次、少量、两秒内落完**」三条红线：
  1. **一次**：只在用户达成操作的那一下触发一次，绝不循环喷射。
  2. **少量**：控制在 `10–12` 片以内，配色取与产品主色协调的 3 种暖纸/青绿/暗金，不用刺眼的高饱和纯红纯绿。
  3. **两秒内落完**：每片彩纸用 Web Animations 从发射点向上抛出再加速下落淡出（`duration <= 1200ms`），动画结束后保持 `opacity: 0` 彻底干净。
- **代码**：

```html
<div class="confetti-card" data-done="false">
  <div class="cf-stage">
    <div class="cf-burst" aria-hidden="true"></div>
    <span class="cf-badge">✓</span>
    <strong>首期画册已全部校对完毕</strong>
    <small>一次 · 12 片 · 1.1 秒内落定清场</small>
  </div>
  <button class="cf-trigger" type="button">完成并庆祝一次</button>
</div>
```

```css
.confetti-card { width: 300px; }
.cf-stage { position: relative; height: 132px; margin-bottom: 10px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #faf8f1; overflow: hidden; display: grid; justify-items: center; align-content: center; gap: 4px; text-align: center; }
.cf-burst { position: absolute; left: 50%; top: 44%; width: 0; height: 0; pointer-events: none; }
.cf-piece { position: absolute; width: 7px; height: 4px; border-radius: 1.5px; opacity: 0; }
.cf-badge { width: 32px; height: 32px; border-radius: 50%; background: #3e5a4b; color: #fff; font-weight: 700; display: grid; place-items: center; }
.cf-stage strong { font-size: 13.5px; color: #1f2a24; }
.cf-stage small { font-size: 11px; color: #71717a; }
.cf-trigger { padding: 7px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.cf-trigger:active { scale: 0.96; }
```

```js
import { play, reduced } from "./motion-kit.js";

document.querySelectorAll('.confetti-card').forEach((card) => {
  const burst = card.querySelector('.cf-burst');
  const badge = card.querySelector('.cf-badge');
  const COLORS = ['#3e5a4b', '#c8a97e', '#d65f55', '#5f7f6c'];
  const PIECES = [
    [-64, -42, 48, -140], [-46, -54, 42, 110], [-28, -48, 52, -90],
    [-12, -58, 38, 160], [12, -56, 44, -120], [28, -50, 50, 140],
    [46, -52, 40, -160], [64, -40, 46, 120], [-52, -28, 56, 85],
    [-20, -34, 54, -75], [22, -36, 52, 95], [54, -26, 58, -110],
  ];
  const els = PIECES.map((_, i) => {
    const s = document.createElement('i');
    s.className = 'cf-piece';
    s.style.background = COLORS[i % COLORS.length];
    burst.appendChild(s);
    return s;
  });

  card.querySelector('.cf-trigger').addEventListener('click', () => {
    card.dataset.done = 'true';
    if (reduced()) return;
    play(badge, [{ scale: '0.88' }, { scale: '1.16', offset: 0.45 }, { scale: '1' }], { feel: 'pop' });
    els.forEach((el, i) => {
      const [dx, peakY, endY, rot] = PIECES[i];
      el.animate([
        { opacity: 1, transform: 'translate(0, 0) rotate(0deg)' },
        { opacity: 1, transform: `translate(${dx * 0.65}px, ${peakY}px) rotate(${rot * 0.5}deg)`, offset: 0.36 },
        { opacity: 0, transform: `translate(${dx}px, ${endY}px) rotate(${rot}deg)` },
      ], { duration: 1050 + (i % 3) * 80, easing: 'cubic-bezier(.22, .75, .36, 1)', fill: 'forwards' });
    });
  });
});
```

- **常见错法**：满屏洒下两百片荧光彩纸、持续 5 秒还不消失，把底下的按钮和文案全盖住；随便保存一个普通设置项也放礼花。
- **减少动态效果**：不抛洒彩纸，直接显示完成勾号与确认文案。
- **检查**：`--action "click:.cf-trigger"`，并配 `--timeline 1300@.confetti-card` 看逐帧图。中心绿圆标轻弹一下，12 片低饱和纸片向两侧上抛后柔和飘落，约 1.1 秒内全部消散殆尽。
