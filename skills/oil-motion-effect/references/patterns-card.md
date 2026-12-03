# 卡片动效

主入口：[patterns.md](patterns.md)。

## 目录

- [叠卡滑走](#叠卡滑走)
- [扇形展开](#扇形展开)
- [翻转卡片（带扫光）](#翻转卡片带扫光)
- [环形轮播](#环形轮播)
- [滚动叠放](#滚动叠放)
- [卡片展开成整页](#卡片展开成整页)
- [卡片悬停倾斜与光泽](#卡片悬停倾斜与光泽)
- [手风琴横向展开卡](#手风琴横向展开卡)

## 叠卡滑走

- **目的**：来路和反馈。往哪边甩，顶卡就带着倾角往哪边飞出，底下那张顺势升上顶层接替。
- **手感**：跟手时直接写位移和倾角；脱手飞出或弹回用 `glide`，带上松手速度；底卡递进升起用 `glide`。
- **做法**：三张卡叠放，第 2、3 张分别缩小并下移。顶卡交给 `drag()` 横向拖动，倾角按 `位移 × 0.06deg` 跟着走（上限 `±12deg`）。松手时看按速度投射出去的落点：超过 `80px` 就朝那一侧飞出（飞到 `±260px`，越远越透明），否则弹回原位；所以拖得不远但甩得快，一样能甩走。决定飞出的那一刻，底下两张立刻开始递进，不等顶卡飞完。顶卡停稳后挪到队尾复位，下一张成为新的顶卡。
- **代码**：

```html
<div class="deck-swipe">
  <div class="deck-stage">
    <article class="deck-card" data-pos="0"><strong>西泠印社 · 暮春</strong><span>距你 1.2 公里 · 园林写生</span></article>
    <article class="deck-card" data-pos="1"><strong>虎跑泉 · 晨雾</strong><span>距你 2.8 公里 · 山径茶寮</span></article>
    <article class="deck-card" data-pos="2"><strong>九溪烟树 · 溪涧</strong><span>距你 4.5 公里 · 水石步栈</span></article>
  </div>
  <button class="deck-toss" type="button">滑走顶卡</button>
</div>
```

```css
.deck-swipe { width: 280px; }
.deck-stage { position: relative; height: 146px; margin-bottom: 12px; }
.deck-card { position: absolute; inset: 0 0 24px 0; display: grid; align-content: space-between; padding: 14px 16px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; box-shadow: 0 8px 20px -10px rgba(24,24,27,.14); transform-origin: 50% 90%; user-select: none; transition: translate var(--spring-glide-duration) var(--spring-glide), scale var(--spring-glide-duration) var(--spring-glide), opacity 220ms var(--ease-out); }
.deck-card span { font-size: 12.5px; color: #71717a; }
.deck-card[data-pos="0"] { z-index: 3; scale: 1; translate: 0 0; opacity: 1; cursor: grab; }
.deck-card[data-pos="1"] { z-index: 2; scale: 0.94; translate: 0 10px; opacity: 0.82; }
.deck-card[data-pos="2"] { z-index: 1; scale: 0.88; translate: 0 20px; opacity: 0.56; }
.deck-card[data-live="true"] { z-index: 4; transition: none; } /* 在手里或正在飞：位移、倾角、透明度都由脚本直接写 */
.deck-toss { padding: 7px 14px; border: 0; border-radius: 999px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.deck-toss:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .deck-card { transition: none; } }
```

```js
import { drag } from "./motion-kit.js";

document.querySelectorAll('.deck-swipe').forEach((box) => {
  const cards = [...box.querySelectorAll('.deck-card')];
  const OUT = 260, DECIDE = 80;
  let ctl = null, leaving = false;
  const topCard = () => cards.find((c) => c.dataset.pos === '0');
  const advance = (top) => cards.forEach((c) => { if (c !== top) c.dataset.pos = String(Number(c.dataset.pos) - 1); });
  const bind = () => {
    const top = topCard();
    const grab = () => { top.dataset.live = 'true'; };
    top.addEventListener('pointerdown', grab);
    ctl = drag(top, {
      axis: 'x', min: -OUT, max: OUT,
      onMove: (x) => {
        top.style.rotate = `${Math.max(-12, Math.min(12, x * 0.06))}deg`;
        top.style.opacity = String(1 - Math.min(1, Math.max(0, (Math.abs(x) - DECIDE) / (OUT - DECIDE))));
      },
      onRelease: ({ projected }) => {
        if (Math.abs(projected) <= DECIDE) return 0;
        leaving = true;
        top.style.pointerEvents = 'none'; // 已经甩出去的卡不能再被抓回来
        advance(top);                      // 底下两张现在就开始递进
        return Math.sign(projected) * OUT;
      },
      onSettle: (x) => {
        if (x === 0) { delete top.dataset.live; return; }
        ctl.destroy();
        top.removeEventListener('pointerdown', grab);
        top.style.translate = top.style.rotate = top.style.opacity = top.style.pointerEvents = '';
        top.dataset.pos = '2';            // 仍是 live（无过渡）：直接出现在队尾，不从远处飞回来
        void top.offsetWidth;
        delete top.dataset.live;
        leaving = false;
        bind();
      },
    });
  };
  bind();
  box.querySelector('.deck-toss').addEventListener('click', () => {
    if (leaving) return;
    const top = topCard();
    leaving = true;
    top.dataset.live = 'true';
    top.style.pointerEvents = 'none';
    advance(top);
    ctl.set(OUT);
  });
});
```

- **常见错法**：顶卡直接原地 `opacity: 0` 消失，看不出被甩向哪边；底下那张卡等顶卡完全消失后才突然硬跳到 `scale(1)`；拖拽途中挂着 `300ms` 过渡导致卡片拖泥带水；只看拖了多远、不看甩得多快；只有按钮能滑走，手指拖不动。
- **减少动态效果**：跟手拖动保留；松手或点按钮后不播甩出弧线和旋转，直接切换三张卡的前后层级。
- **检查**：`--action "click:.deck-toss"`。逐帧图里顶卡向右倾斜飞出，同时第 2 张卡平滑放大升上顶层，队尾归位时不闪烁。用手再确认：拖一小段轻轻一甩能甩走；拖过去又慢慢拖回来松手，卡片弹回原位、底下两张不动。

## 扇形展开

- **目的**：引导和品牌。像手里捏着一叠相片，点一下沿圆弧依次摊开，再点选中间那张时它单独抬高到面前。
- **手感**：摊开与点选抬高用 `glide`；其余卡片收拢用 `220ms --ease-exit`。
- **做法**：5 张卡同位叠放，旋转支点定在卡底下方（`transform-origin: 50% 125%`）。展开时按序号 `i`（`-2` 到 `2`）旋转 `i * 9deg`（`-18deg` 到 `18deg`）、横向错开 `i * 26px`、两侧按 `Math.abs(i) * 4px` 压出弧线，每张卡错开 `25ms`。再点一次进入选定态：中间那张回正并上浮 `-16px`、放大到 `1.04`，其余 4 张收回背面（`scale: 0.92; opacity: 0.45`）。
- **代码**：

```html
<div class="fan-box" data-state="stack">
  <div class="fan-stage">
    <div class="fan-card" style="--i:-2;--d:0ms"><span>01</span><b>湖畔晨雾</b></div>
    <div class="fan-card" style="--i:-1;--d:25ms"><span>02</span><b>松林石阶</b></div>
    <div class="fan-card is-hero" style="--i:0;--d:50ms"><span>03</span><b>青瓷执壶</b></div>
    <div class="fan-card" style="--i:1;--d:75ms"><span>04</span><b>暮色画室</b></div>
    <div class="fan-card" style="--i:2;--d:100ms"><span>05</span><b>晚照长堤</b></div>
  </div>
  <button class="fan-btn" type="button">摊开卡组</button>
</div>
```

```css
.fan-box { width: 290px; }
.fan-stage { position: relative; height: 150px; margin-bottom: 12px; display: grid; place-items: center; }
.fan-card { position: absolute; width: 108px; height: 126px; padding: 10px; border: 1px solid #d4d4d8; border-radius: 10px; background: #fff; box-shadow: 0 6px 16px -8px rgba(24,24,27,.18); display: flex; flex-direction: column; justify-content: space-between; transform-origin: 50% 125%; translate: 0 0; rotate: calc(var(--i) * 1.5deg); scale: 1; transition: translate var(--spring-glide-duration) var(--d) var(--spring-glide), rotate var(--spring-glide-duration) var(--d) var(--spring-glide), scale var(--spring-glide-duration) var(--d) var(--spring-glide), opacity 200ms var(--ease-out); }
.fan-card span { font-size: 11px; color: #71717a; }
.fan-card b { font-size: 13px; }
.fan-box[data-state="open"] .fan-card { translate: calc(var(--i) * 28px) 0; rotate: calc(var(--i) * 9deg); }
.fan-box[data-state="pick"] .fan-card { translate: 0 6px; rotate: 0deg; scale: 0.92; opacity: 0.45; transition-delay: 0ms; }
.fan-box[data-state="pick"] .fan-card.is-hero { z-index: 3; translate: 0 -14px; rotate: 0deg; scale: 1.04; opacity: 1; box-shadow: 0 16px 30px -12px rgba(24,24,27,.26); }
.fan-btn { padding: 7px 14px; border: 0; border-radius: 999px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.fan-btn:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .fan-card { transition: none; } }
```

```js
document.querySelectorAll('.fan-box').forEach((box) => {
  const btn = box.querySelector('.fan-btn');
  const states = ['stack', 'open', 'pick'];
  const labels = { stack: '摊开卡组', open: '挑出中间那张', pick: '收拢成叠' };
  btn.addEventListener('click', () => {
    const next = states[(states.indexOf(box.dataset.state) + 1) % states.length];
    box.dataset.state = next;
    btn.textContent = labels[next];
  });
});
```

- **常见错法**：旋转支点留在卡片正中心，转开后像一团乱转的风车；倾角超过 `35deg` 导致两侧卡片横躺着读不出字；所有卡片同一毫秒生硬弹开。
- **减少动态效果**：直接切换到摊开或选中位置，不播扇形旋转过程。
- **检查**：`--action "click:.fan-btn" --action "click:.fan-btn"`。逐帧图里五张卡以底部为轴依次沿弧线摊开，第二次点击时中心卡抬高放大、其余卡安静退回后方。

## 翻转卡片（带扫光）

- **目的**：来路和品牌。把会员卡或藏品凭证翻到背面查看卡号与核验码，翻面途中一道高光掠过卡面，做出硬质卡片迎光翻转的实体感。
- **手感**：翻转用 `glide`；扫光带与翻转同步滑过。
- **做法**：外层设 `perspective: 900px`，内层 `.flip-inner` 设 `transform-style: preserve-3d`，正反两面均设 `backface-visibility: hidden`，背面预置 `rotateY(180deg)`。点击翻面时内层绕纵轴转到 `180deg`（`--spring-glide`）；正反两面各铺一层 `115deg` 斜向白色光泽带，随翻面从 `translate: -130% 0` 扫到 `130% 0`，在卡面转过中线时正好反光。
- **代码**：

```html
<div class="flip-scene">
  <button class="flip-card" type="button" data-flipped="false" aria-label="翻转查看背面卡号">
    <span class="flip-inner">
      <span class="flip-face flip-front">
        <small>暮色画廊 · 藏家黑卡</small>
        <strong>LIN ZHIHUANG</strong>
        <em>点击翻面看凭证 →</em>
      </span>
      <span class="flip-face flip-back">
        <small>永久席位编号</small>
        <strong>NO. 2026 · 0418</strong>
        <em>已核验 · 凭码入场</em>
      </span>
    </span>
  </button>
</div>
```

```css
.flip-scene { width: 270px; perspective: 900px; }
.flip-card { display: block; width: 100%; height: 148px; padding: 0; border: 0; background: none; font: inherit; text-align: left; cursor: pointer; transition: scale 100ms var(--ease-out); }
.flip-card:active { scale: 0.97; }
.flip-inner { position: relative; display: block; width: 100%; height: 100%; transform-style: preserve-3d; rotate: y 0deg; transition: rotate var(--spring-glide-duration) var(--spring-glide); }
.flip-card[data-flipped="true"] .flip-inner { rotate: y 180deg; }
.flip-face { position: absolute; inset: 0; padding: 16px 18px; border-radius: 14px; backface-visibility: hidden; overflow: hidden; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 12px 26px -12px rgba(24,24,27,.35); }
.flip-front { background: #1f2a24; color: #faf8f1; }
.flip-back { background: #3e5a4b; color: #faf8f1; transform: rotateY(180deg); }
.flip-face small, .flip-face em { font-size: 12px; font-style: normal; opacity: 0.78; }
.flip-face strong { font-size: 17px; letter-spacing: 0.04em; font-variant-numeric: tabular-nums; }
.flip-face::after { content: ""; position: absolute; inset: -20%; pointer-events: none; background: linear-gradient(115deg, transparent 36%, rgba(255,255,255,.36) 50%, transparent 64%); translate: -130% 0; transition: translate var(--spring-glide-duration) var(--spring-glide); }
.flip-card[data-flipped="true"] .flip-face::after { translate: 130% 0; }
@media (prefers-reduced-motion: reduce) { .flip-inner { rotate: none; transition: none; } .flip-face { transition: opacity 150ms var(--ease-out); } .flip-back { transform: none; opacity: 0; } .flip-card[data-flipped="true"] .flip-front { opacity: 0; } .flip-card[data-flipped="true"] .flip-back { opacity: 1; } .flip-face::after { display: none; } }
```

```js
document.querySelectorAll('.flip-card').forEach((card) => {
  card.addEventListener('click', () => {
    card.dataset.flipped = card.dataset.flipped !== 'true';
  });
});
```

- **常见错法**：忘记写 `backface-visibility: hidden` 导致背面文字成了水平镜像反字；翻转时放大到 `1.3` 倍冲出容器；扫光写成 `infinite` 平时也一直乱闪。
- **减少动态效果**：不做 3D 翻转和扫光，正反两面在原位做 `150ms` 透明度切换。
- **检查**：`--action "click:.flip-card"`。逐帧图里卡片绕纵轴顺滑转过 180 度，中段卡面掠过一道斜向白光，落定时背面字迹正向清晰。

## 环形轮播

- **目的**：来路和引导。五张画册卡排在一圈看不见的圆环上，正面一张最大最亮，点右侧那张，整圈顺着圆弧转到面前。
- **手感**：整圈转位与景深缩放用 `glide`。
- **做法**：按每张卡离当前主卡的环形步差 `d`（取 `-2, -1, 0, 1, 2`）赋位：正面（`d = 0`）`translate: 0 0; scale: 1; rotateY(0deg); opacity: 1; z-index: 3`；左右邻卡（`d = ±1`）`translate: ±76px 4px; scale: 0.85; rotateY(∓16deg); opacity: 0.74; z-index: 2`；后排（`d = ±2`）`translate: ±118px 10px; scale: 0.72; rotateY(∓26deg); opacity: 0.32; z-index: 1`。点侧卡或「转到下一张」时更新每张卡的 `data-slot`，整圈用 `--spring-glide` 同步换位。
- **代码**：

```html
<div class="ring-box">
  <div class="ring-stage">
    <div class="ring-card" data-slot="-2"><small>卷一</small><b>溪山行旅</b></div>
    <div class="ring-card" data-slot="-1"><small>卷二</small><b>早春图</b></div>
    <div class="ring-card" data-slot="0"><small>卷三</small><b>万壑松风</b></div>
    <div class="ring-card" data-slot="1"><small>卷四</small><b>富春山居</b></div>
    <div class="ring-card" data-slot="2"><small>卷五</small><b>鹊华秋色</b></div>
  </div>
  <button class="ring-next" type="button">转到右侧那张</button>
</div>
```

```css
.ring-box { width: 296px; }
.ring-stage { position: relative; height: 146px; margin-bottom: 12px; display: grid; place-items: center; perspective: 800px; overflow: hidden; }
.ring-card { position: absolute; width: 116px; height: 128px; padding: 12px; border: 1px solid #d4d4d8; border-radius: 12px; background: #fff; box-shadow: 0 10px 22px -12px rgba(24,24,27,.22); display: flex; flex-direction: column; justify-content: space-between; transition: translate var(--spring-glide-duration) var(--spring-glide), scale var(--spring-glide-duration) var(--spring-glide), transform var(--spring-glide-duration) var(--spring-glide), opacity 220ms var(--ease-out); }
.ring-card small { font-size: 11px; color: #71717a; }
.ring-card[data-slot="0"] { z-index: 3; translate: 0 0; scale: 1; transform: rotateY(0deg); opacity: 1; border-color: #18181b; }
.ring-card[data-slot="1"] { z-index: 2; translate: 76px 4px; scale: 0.85; transform: rotateY(-16deg); opacity: 0.74; }
.ring-card[data-slot="-1"] { z-index: 2; translate: -76px 4px; scale: 0.85; transform: rotateY(16deg); opacity: 0.74; }
.ring-card[data-slot="2"] { z-index: 1; translate: 118px 10px; scale: 0.72; transform: rotateY(-26deg); opacity: 0.32; }
.ring-card[data-slot="-2"] { z-index: 1; translate: -118px 10px; scale: 0.72; transform: rotateY(26deg); opacity: 0.32; }
.ring-next { padding: 7px 14px; border: 0; border-radius: 999px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ring-next:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .ring-card { transform: none !important; transition: none; } }
```

```js
document.querySelectorAll('.ring-box').forEach((box) => {
  const cards = [...box.querySelectorAll('.ring-card')];
  const order = ['-2', '-1', '0', '1', '2'];
  box.querySelector('.ring-next').addEventListener('click', () => {
    cards.forEach((c) => {
      const idx = order.indexOf(c.dataset.slot);
      c.dataset.slot = order[(idx + 4) % 5];
    });
  });
});
```

- **常见错法**：所有卡片一样大、一样亮，分不出谁在正前谁在后排；从右侧绕到左侧后排时横穿正中央挡住主角；开启每 2 秒自动狂转。
- **减少动态效果**：去掉 `rotateY` 和平移过渡，点击后直接切换各槽位的卡片。
- **检查**：`--action "click:.ring-next"`。逐帧图里右侧邻卡顺滑放大移到正中，原主卡向左退居次席，后排层级过渡自然。

## 滚动叠放

- **目的**：引导和来路。往下滚时，读完的卡片在顶部粘住并微缩退后，下一张卡片从下方滑上来盖住它。
- **手感**：随容器滚动直连，或按步推进时用 `glide`。
- **做法**：容器内每张卡 `position: sticky; top: 8px`。当第 `k + 1` 张卡向上滑并盖住第 `k` 张卡时，被盖住的旧卡缩到 `0.94`（再早一张缩到 `0.89`）、往上留出 `10px` 顶边、透明度降到 `0.78`，形成清楚的前后景深。无论是真滚动还是点击步进，往回滚时上层卡退下、底层卡原路恢复 `scale: 1`。
- **代码**：

```html
<div class="stack-scroll" data-step="0">
  <div class="stack-viewport">
    <article class="stack-sheet sheet-0"><small>第一章 · 选泥</small><strong>龙泉原矿紫金土</strong></article>
    <article class="stack-sheet sheet-1"><small>第二章 · 拉坯</small><strong>湿坯修足至三毫米</strong></article>
    <article class="stack-sheet sheet-2"><small>第三章 · 入窑</small><strong>一千二百八十度还原焰</strong></article>
  </div>
  <button class="stack-advance" type="button">往下滚一章</button>
</div>
```

```css
.stack-scroll { width: 280px; }
.stack-viewport { position: relative; height: 142px; margin-bottom: 12px; padding: 10px; border: 1px solid #e4e4e7; border-radius: 12px; background: #f4f4f5; overflow: hidden; }
.stack-sheet { position: absolute; inset: 12px 12px 16px 12px; padding: 14px 16px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; box-shadow: 0 -4px 16px -6px rgba(24,24,27,.12); display: flex; flex-direction: column; justify-content: space-between; transform-origin: top center; transition: translate var(--spring-glide-duration) var(--spring-glide), scale var(--spring-glide-duration) var(--spring-glide), opacity 220ms var(--ease-out); }
.stack-sheet small { font-size: 12px; color: #71717a; }
.sheet-0 { z-index: 1; translate: 0 0; scale: 1; }
.sheet-1 { z-index: 2; translate: 0 130px; scale: 1; }
.sheet-2 { z-index: 3; translate: 0 130px; scale: 1; }
.stack-scroll[data-step="1"] .sheet-0 { translate: 0 -4px; scale: 0.94; opacity: 0.78; }
.stack-scroll[data-step="1"] .sheet-1 { translate: 0 8px; scale: 1; }
.stack-scroll[data-step="2"] .sheet-0 { translate: 0 -8px; scale: 0.89; opacity: 0.54; }
.stack-scroll[data-step="2"] .sheet-1 { translate: 0 0; scale: 0.94; opacity: 0.78; }
.stack-scroll[data-step="2"] .sheet-2 { translate: 0 10px; scale: 1; }
.stack-advance { padding: 7px 14px; border: 0; border-radius: 999px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.stack-advance:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .stack-sheet { transition: none; } }
```

```js
document.querySelectorAll('.stack-scroll').forEach((box) => {
  box.querySelector('.stack-advance').addEventListener('click', () => {
    box.dataset.step = String((Number(box.dataset.step) + 1) % 3);
  });
});
```

- **常见错法**：旧卡粘住后一点不缩小也不压暗，新旧两张白卡边缘糊成一片；顶部堆了七八层卡片占掉半个屏幕。
- **减少动态效果**：切换章节时卡片直接到位，不播滑上与后退缩放过渡。
- **检查**：`--action "click:.stack-advance" --action "click:.stack-advance"`。逐帧图里新卡从底部滑上盖住旧卡，旧卡同步缩至 0.94 并露出清晰顶边。

## 卡片展开成整页

- **目的**：来路。点列表里的一张文章卡，它的外框直接扩展成占满容器的阅读页，配图长成页首主图，不跳页也不闪白；点返回时阅读页收起、露出列表。
- **手感**：展开用 `glide`；文章正文晚 `60ms` 用 `200ms --ease-out` 淡入；收起返回用 `260ms --ease-exit`。
- **做法**：被点的卡片保持同一个视觉容器（或同位共享层），外框从卡片槽位扩展到全幅，圆角与阴影同步过渡，没被点中的兄弟卡片往下偏移 `12px` 并淡出；展开到位时页首返回按钮与正文段落浮现。点返回时阅读页下沉 `8px`、缩到 `0.94` 并淡出，兄弟卡片回到原位。
- **代码**：

```html
<div class="card-full" data-open="false">
  <div class="cf-list">
    <button class="cf-item is-target" type="button">
      <span class="cf-thumb"></span>
      <span class="cf-meta"><b>宋代建盏的兔毫结晶</b><small>器物志 · 4 分钟阅读</small></span>
    </button>
    <div class="cf-item is-sibling">
      <span class="cf-thumb alt"></span>
      <span class="cf-meta"><b>草木灰釉的配比手记</b><small>窑务录 · 6 分钟阅读</small></span>
    </div>
  </div>
  <article class="cf-page" aria-hidden="true">
    <div class="cf-hero"><button class="cf-back" type="button">← 返回列表</button></div>
    <div class="cf-body">
      <strong>宋代建盏的兔毫结晶</strong>
      <p>高铁胎土在一千三百度还原气氛中析出细密结晶，冷却速率决定了毫纹的长短与银蓝光泽。</p>
    </div>
  </article>
</div>
```

```css
.card-full { position: relative; width: 296px; height: 186px; padding: 12px; border: 1px solid #e4e4e7; border-radius: 14px; background: #faf8f1; overflow: hidden; }
.cf-list { display: grid; gap: 10px; }
.cf-item { display: flex; align-items: center; gap: 12px; width: 100%; padding: 10px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; font: inherit; text-align: left; cursor: pointer; transition: scale 100ms var(--ease-out), translate 220ms var(--ease-out), opacity 180ms var(--ease-out); }
.cf-item.is-target:active { scale: 0.98; }
.cf-thumb { width: 48px; height: 48px; border-radius: 7px; background: linear-gradient(135deg, #3e5a4b, #1f2a24); flex-shrink: 0; }
.cf-thumb.alt { background: linear-gradient(135deg, #78716c, #44403c); }
.cf-meta { display: grid; gap: 2px; }
.cf-meta b { font-size: 13.5px; }
.cf-meta small { font-size: 11.5px; color: #71717a; }
.cf-page { position: absolute; inset: 0; background: #fff; opacity: 0; pointer-events: none; }
.cf-hero { height: 74px; padding: 10px 12px; background: linear-gradient(135deg, #3e5a4b, #1f2a24); display: flex; align-items: flex-start; }
.cf-back { padding: 5px 10px; border: 0; border-radius: 999px; background: rgba(250,248,241,.92); color: #1f2a24; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.cf-back:active { scale: 0.95; }
.cf-body { padding: 12px 14px; }
.cf-body p { margin: 4px 0 0; font-size: 12.5px; color: #52525b; line-height: 1.5; }
.card-full[data-open="true"] .is-sibling { translate: 0 14px; opacity: 0; }
.card-full[data-open="true"] .is-target { opacity: 0; }
.card-full[data-open="true"] .cf-page { opacity: 1; pointer-events: auto; }
@media (prefers-reduced-motion: reduce) { .cf-item { translate: 0 0 !important; transition: opacity 120ms var(--ease-out); } }
```

```js
import { enter, exit, flip } from "./motion-kit.js";

document.querySelectorAll('.card-full').forEach((box) => {
  const target = box.querySelector('.is-target');
  const page = box.querySelector('.cf-page');
  const body = box.querySelector('.cf-body');
  target.addEventListener('click', () => {
    box.dataset.open = 'true';
    page.hidden = false;
    page.setAttribute('aria-hidden', 'false');
    flip(page, target, { feel: 'glide' });
    enter(body, { from: 'up', distance: 8, feel: 'out', delay: 60 });
  });
  box.querySelector('.cf-back').addEventListener('click', async () => {
    await exit(page, { to: 'down', distance: 8, scale: 0.94 });
    box.dataset.open = 'false';
    page.hidden = false;
    page.setAttribute('aria-hidden', 'true');
  });
});
```

- **常见错法**：不管点哪张卡，阅读页都从屏幕正中央 `scale(0)` 弹出来；点返回后整个列表重新播一遍入场动画。
- **减少动态效果**：去掉放大与位移，列表与整页阅读层直接做 `120ms` 透明度替换。
- **检查**：`--action "click:.cf-item.is-target" --action "click:.cf-back"`。逐帧图里第一张卡向上下两端撑满成阅读页、第二张卡向下退让，正文紧随页首浮现；点返回后阅读页下沉缩小并淡出，两张卡回到原位。

## 卡片悬停倾斜与光泽

- **目的**：品牌和反馈。指针掠过单张展品卡或纪念卡时，卡面迎着指针轻微侧倾，同时一束柔光沿倾角在表层游走。
- **手感**：悬停倾斜与光泽移动用 `180ms --ease-out`；移开回正用 `glide`；按下用 `100ms --ease-out`。
- **做法**：把微倾与表层光泽合在一张实体卡上：`perspective: 800px`，最大倾角严格控制在 `±3.5deg` 以内（悬停默认 `--rx: 3deg; --ry: -3deg`，随指针移动实时换算），同时用 `--gx`、`--gy` 控制表层径向柔光的位置。按下时缩到 `0.985`。多行正文卡片或密集列表不用；触屏设备（`hover: none`）自动关闭倾斜与光泽。
- **代码**：

```html
<button class="sheen-tilt" type="button">
  <span class="sheen-tag">年度典藏 · 019</span>
  <strong>池畔暮色写生原作</strong>
  <span class="sheen-sub">亚麻布面油彩 · 60 × 80 cm</span>
</button>
```

```css
.sheen-tilt { position: relative; display: grid; gap: 6px; width: 270px; padding: 16px 18px; text-align: left; border: 1px solid #3c4840; border-radius: 14px; background: linear-gradient(145deg, #22302a, #18221e); color: #faf8f1; font: inherit; cursor: pointer; overflow: hidden; transform: perspective(800px) rotateX(var(--rx, 0deg)) rotateY(var(--ry, 0deg)); scale: 1; transition: transform var(--spring-glide-duration) var(--spring-glide), box-shadow 200ms var(--ease-out), scale 100ms var(--ease-out), border-color 180ms var(--ease-out); }
.sheen-tilt::before { content: ""; position: absolute; inset: 0; pointer-events: none; opacity: 0; background: radial-gradient(180px circle at var(--gx, 72%) var(--gy, 28%), rgba(250,248,241,.22), transparent 72%); transition: opacity 180ms var(--ease-out); }
.sheen-tilt:hover { --rx: 3deg; --ry: -3deg; border-color: #5f7f6c; box-shadow: 0 14px 28px -12px rgba(24,34,30,.45); transition: transform 180ms var(--ease-out), box-shadow 180ms var(--ease-out), scale 100ms var(--ease-out), border-color 180ms var(--ease-out); }
.sheen-tilt:hover::before { opacity: 1; }
.sheen-tilt:active { scale: 0.985; }
.sheen-tag { font-size: 11.5px; color: #a3b1a8; letter-spacing: 0.04em; }
.sheen-sub { font-size: 12.5px; color: #c9d3c8; }
@media (hover: none), (prefers-reduced-motion: reduce) { .sheen-tilt, .sheen-tilt:hover, .sheen-tilt:active { transform: none; scale: 1; transition: none; } .sheen-tilt::before { display: none; } }
```

```js
document.querySelectorAll('.sheen-tilt').forEach((card) => {
  card.addEventListener('pointermove', (e) => {
    if (e.pointerType === 'touch') return;
    const r = card.getBoundingClientRect();
    const px = (e.clientX - r.left) / r.width;
    const py = (e.clientY - r.top) / r.height;
    card.style.setProperty('--rx', `${((0.5 - py) * 7).toFixed(2)}deg`);
    card.style.setProperty('--ry', `${((px - 0.5) * 7).toFixed(2)}deg`);
    card.style.setProperty('--gx', `${Math.round((1 - px) * 100)}%`);
    card.style.setProperty('--gy', `${Math.round((1 - py) * 100)}%`);
  });
  card.addEventListener('pointerleave', () => {
    card.style.setProperty('--rx', '0deg');
    card.style.setProperty('--ry', '0deg');
  });
});
```

- **常见错法**：倾角设到 `15deg` 以上导致字迹变形发虚；反光层不随倾角移动或亮成刺眼的纯白斑块；一排六个普通设置卡片全加倾斜。
- **减少动态效果**：关闭 3D 透视旋转与径向光泽，悬停只保留边框提亮。
- **检查**：`--action "hover:.sheen-tilt" --action "unhover" --action "click:.sheen-tilt"`。逐帧图里悬停时卡片微倾 3 度并浮现表层柔光，移开平稳回正，点击有干脆的按压回应。

## 手风琴横向展开卡

- **目的**：来路和引导。在单行画廊里同时保留 3–4 个选项的空间线索：点中哪张卡，哪张就横向舒展为主舞台露出详情，其余邻项顺势收窄成保留编号与标题的细条。
- **何时用 / 何时不该用**：用于桌面端方案对比、空间系列展品或核心特性预览（3–5 项）；严禁加自动轮播定时器擅自切走用户正在阅读的卡片；手机窄屏应直接改为纵向折叠或标准卡片列表。
- **手感与具体数值**：选中项与邻项的布局变形用 `measure()` + `flip(..., { feel: "glide" })`（或 `grid-template-columns` 配 `glide`），展开项内的说明文字晚 `60ms` 用 `enter()` 从下方 `6px` 淡入。
- **做法**：用 CSS Grid 的 `grid-template-columns`（如激活第 1 项为 `2.6fr 0.8fr 0.8fr`）切换比例，点击或键盘回车触发时先对各卡调 `measure()`，改完 `data-active` 后统一调 `flip()` 平滑插值位置与宽度。
- **代码**：

```html
<div class="squeeze-deck" data-active="0">
  <button class="sq-panel" type="button" data-idx="0" aria-expanded="true">
    <b>01 · 咔嗒 Snap</b>
    <span class="sq-desc">229ms 干脆落位，用于开关、滑块与小控件</span>
  </button>
  <button class="sq-panel" type="button" data-idx="1" aria-expanded="false">
    <b>02 · 滑入 Glide</b>
    <span class="sq-desc">497ms 临界阻尼无过冲，用于抽屉与面板</span>
  </button>
  <button class="sq-panel" type="button" data-idx="2" aria-expanded="false">
    <b>03 · 流淌 Flow</b>
    <span class="sq-desc">592ms 从容舒展，用于跨视图切换与首屏主角</span>
  </button>
</div>
```

```css
.squeeze-deck { width: 290px; display: grid; grid-template-columns: 2.4fr 0.9fr 0.9fr; gap: 6px; height: 118px; }
.squeeze-deck[data-active="1"] { grid-template-columns: 0.9fr 2.4fr 0.9fr; }
.squeeze-deck[data-active="2"] { grid-template-columns: 0.9fr 0.9fr 2.4fr; }
.sq-panel { padding: 12px 10px; border: 1px solid #d4d4d8; border-radius: 10px; background: #faf8f1; color: #18181b; font: inherit; text-align: left; cursor: pointer; overflow: hidden; display: flex; flex-direction: column; justify-content: space-between; transition: background-color 180ms var(--ease-out), color 180ms var(--ease-out); }
.sq-panel[aria-expanded="true"] { background: #22302a; color: #faf8f1; border-color: #22302a; }
.sq-panel b { font-size: 12.5px; white-space: nowrap; }
.sq-desc { font-size: 11.5px; color: #c9d3c8; display: none; line-height: 1.4; }
.sq-panel[aria-expanded="true"] .sq-desc { display: block; }
```

```js
import { measure, flip, enter } from "./motion-kit.js";

document.querySelectorAll('.squeeze-deck').forEach((deck) => {
  const panels = [...deck.querySelectorAll('.sq-panel')];
  panels.forEach((panel) => {
    panel.addEventListener('click', () => {
      const idx = panel.dataset.idx;
      if (deck.dataset.active === idx) return;
      const snaps = panels.map((p) => measure(p));
      deck.dataset.active = idx;
      panels.forEach((p, i) => {
        const active = p.dataset.idx === idx;
        p.setAttribute('aria-expanded', String(active));
        flip(p, snaps[i], { feel: 'glide' });
        if (active) enter(p.querySelector('.sq-desc'), { from: 'up', distance: 6, feel: 'out', delay: 60 });
      });
    });
  });
});
```

- **常见错法**：被压缩的卡片窄到连标题都截断看不见，用户根本不知道点它会出什么；鼠标只是路过 `:hover` 就剧烈弹开，导致满屏乱晃。
- **减少动态效果**：`flip()` 自动降级为原位透明度过渡，卡片宽度直接切换。
- **检查**：`--action "click:.sq-panel[data-idx='1']"`。逐帧图里第 2 张卡向左右两侧平滑撑宽并變为深绿底色，第 1 张卡同步收窄退回左侧，说明文字在展开后柔和浮现。
