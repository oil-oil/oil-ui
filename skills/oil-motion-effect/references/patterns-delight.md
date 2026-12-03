# 高光时刻

主入口：[patterns.md](patterns.md)。

## 目录

- [什么时候用](#什么时候用)
- [红色满溢晕开（点赞）](#红色满溢晕开点赞)
- [水面涟漪（戳破）](#水面涟漪戳破)
- [液体灌满](#液体灌满)
- [挤压与拉伸](#挤压与拉伸)
- [果冻落定](#果冻落定)
- [纸飞机飞出](#纸飞机飞出)
- [吞入（购物袋）](#吞入购物袋)
- [太阳变月亮](#太阳变月亮)
- [扫光](#扫光)
- [星光一闪](#星光一闪)

## 什么时候用

高光时刻不是通用反馈，而是让用户做完一个动作后心里动一下、忍不住想再点一次的那一处打磨。动手前先核对四条边界：

- **每页只留一两处**：整页绝大多数控件应该干脆安静，只挑一两处做出具体的物理质感（水面、液体、软胶、折纸、星芒）。到处都弹、到处撒粒子，高光就变成了噪音。
- **放在情绪最高的那一下**：留给用户表达喜爱、完成心愿或确认交付的一刻——双击喜欢一张作品、发出一条消息、把挑中的器物收进购物袋、上传或打卡完成；高频的切标签、翻页、开菜单绝不加高光。
- **不挡下一步操作**：业务状态在点击那一下立刻生效，高光层全部设 `pointer-events: none` 在旁边或背景里自己播完，用户随时可以继续滚动或点别的按钮。
- **最长 1.2 秒**：主体形变在 `400–650ms` 内完成，余韵（如光晕消散、星芒淡去）在 `1.2s` 内收干净；水面折射余波的前半段主能量也在 `1s` 内走完，结尾彻底静止，不留任何无限循环的尾巴。

## 红色满溢晕开（点赞）

- **目的**：品牌和反馈。物理感受：双击画面时，大心形像一滴落在画布上的红色颜料先压扁鼓起，停顿蓄力并向外胀满到极限后被戳破，红色顺着心形轮廓向外荡开两圈由粗变细的心形涟漪，同时沿着法线方向甩出 7 颗先拉长再收圆下坠的小液滴，照片底层晕开一团柔和暖色后慢慢退去；下方操作栏的小心形液面同步涨满轻弹，数字顺势上滚。适合场景：摄影、插画、手账与内容社区的双击喜欢。
- **手感**：大心形鼓起、胀满到戳破用 `640ms`（鼓起 `cubic-bezier(.3, .7, .3, 1)`，蓄力 `cubic-bezier(.5, 0, .75, 0)`，胀满戳破 `cubic-bezier(.3, 0, .2, 1)`）；两圈心形涟漪在 `420ms`（戳破瞬间）荡开，时长 `760ms` 与 `940ms`，用 `cubic-bezier(.2, .75, .3, 1)`；小液滴飞出 `720ms`；暖色晕开 `1100ms`；底部小心形液面上升 `380ms cubic-bezier(.3, .7, .2, 1)`，数字翻滚用 `snap`。
- **做法**：
  1. **鼓起、胀满、戳破三拍节奏**：大心形 `.pop` 从 `scale(0.2)` 压扁弹到 `scale(1.12, 0.96)`（`offset: 0.26`），回收到 `scale(0.96, 1.04)`（`offset: 0.4`）与 `scale(1)`（`offset: 0.5`），接着在 `offset: 0.66` 向外鼓胀到 `scale(1.16)`，随即迅速收小到 `scale(0.6); opacity: 0` 被戳破。
  2. **顺着心形轮廓荡开两圈涟漪**：与主心形共用同一条 `<path>` 的两圈空心描边 `.ring`，在 `420ms`（心形被戳破那一刻）错开 `120ms` 出发，从 `scale(1)`、`stroke-width: 7 / 4.5` 扩散到 `scale(1.6 / 1.95)`、`stroke-width: 0.5; opacity: 0`，越往外越细越淡。
  3. **甩出拉伸液滴与暖色晕开**：7 颗贴着心形边缘起飞的 `<circle class="drop">`，飞出前段沿运动方向拉长（`scale(1.5r, 0.75r)`），中段收圆（`scale(r)`），末段带 `8px` 重力下坠缩小消失；底层径向渐变 `.glow` 同步晕开后退去。不要用 SVG 粘连滤镜（`feGaussianBlur` + `feColorMatrix` 会把心形挤成一团不规则色块）。
- **代码**：

```html
<div class="post" id="scene-like" data-liked="false">
  <div class="post-head"><i></i>池畔写生</div>
  <div class="post-photo">
    <div class="splash" aria-hidden="true">
      <span class="glow"></span>
      <svg viewBox="0 0 260 260">
        <g transform="translate(15,-30)">
          <path class="ring r1" d="M130 214 124 208.8C102.8 189.6 88.8 177.2 88.8 160.4 88.8 146.8 99.4 136.2 113 136.2c7.8 0 15.2 3.6 17 9.4 1.8-5.8 9.2-9.4 17-9.4 13.6 0 24.2 10.6 24.2 24.2 0 16.8-14 29.2-35.2 48.4L130 214Z"/>
          <path class="ring r2" d="M130 214 124 208.8C102.8 189.6 88.8 177.2 88.8 160.4 88.8 146.8 99.4 136.2 113 136.2c7.8 0 15.2 3.6 17 9.4 1.8-5.8 9.2-9.4 17-9.4 13.6 0 24.2 10.6 24.2 24.2 0 16.8-14 29.2-35.2 48.4L130 214Z"/>
          <g class="pop"><path class="heart" d="M130 214 124 208.8C102.8 189.6 88.8 177.2 88.8 160.4 88.8 146.8 99.4 136.2 113 136.2c7.8 0 15.2 3.6 17 9.4 1.8-5.8 9.2-9.4 17-9.4 13.6 0 24.2 10.6 24.2 24.2 0 16.8-14 29.2-35.2 48.4L130 214Z"/></g>
          <g class="drops"></g>
        </g>
      </svg>
    </div>
  </div>
  <div class="post-bar">
    <span class="like" aria-hidden="true">
      <svg viewBox="-10 -10 44 42">
        <defs><clipPath id="hc"><path d="M12 21.2 10.5 19.9C5.2 15.1 1.7 12 1.7 8.1 1.7 5 4.1 2.6 7.2 2.6c1.8 0 3.5.8 4.8 2.2 1.3-1.4 3-2.2 4.8-2.2 3.1 0 5.5 2.4 5.5 5.5 0 3.9-3.5 7-8.8 11.8L12 21.2Z"/></clipPath></defs>
        <g clip-path="url(#hc)"><rect class="level" x="0" y="0" width="24" height="24" fill="#d0625a"/></g>
        <path class="outline" d="M12 21.2 10.5 19.9C5.2 15.1 1.7 12 1.7 8.1 1.7 5 4.1 2.6 7.2 2.6c1.8 0 3.5.8 4.8 2.2 1.3-1.4 3-2.2 4.8-2.2 3.1 0 5.5 2.4 5.5 5.5 0 3.9-3.5 7-8.8 11.8L12 21.2Z"/>
      </svg>
    </span>
    <span class="count"><span>1,20</span><span class="roll"><b class="from">3</b><b class="to">4</b></span></span>
    <span style="color:#8a918b">次喜欢</span>
    <button class="like-trigger" type="button">双击点赞</button>
  </div>
</div>
```

```css
.post { position: relative; width: 320px; border-radius: 16px; overflow: hidden; background: #fff; border: 1px solid #e4e4e7; }
.post-head { display: flex; align-items: center; gap: 8px; padding: 10px 14px; font-size: 13px; font-weight: 600; }
.post-head i { width: 24px; height: 24px; border-radius: 50%; background: linear-gradient(135deg, #5f7f6c, #22302a); }
.post-photo { position: relative; height: 190px; overflow: hidden; background: linear-gradient(145deg, #3e5a4b 0%, #22302a 58%, #c8a97e 100%); }
.post-bar { display: flex; align-items: center; gap: 8px; padding: 10px 14px 12px; font-size: 13px; }
.splash { position: absolute; left: 160px; top: 95px; width: 300px; height: 300px; margin: -150px 0 0 -150px; pointer-events: none; }
.splash svg { position: absolute; inset: 0; width: 100%; height: 100%; overflow: visible; }
.splash .heart { fill: #d65f55; filter: drop-shadow(0 6px 14px rgba(120,24,18,.35)); }
.splash .ring { fill: none; stroke: #d65f55; opacity: 0; }
.splash .pop, .splash .drop { opacity: 0; }
.splash .drop { fill: #d65f55; }
.splash .glow { position: absolute; inset: 22%; border-radius: 50%; background: radial-gradient(circle, rgba(236,120,104,.45), rgba(236,120,104,0) 65%); opacity: 0; }
.splash svg * { transform-box: fill-box; transform-origin: center; }
.like { position: relative; width: 24px; height: 22px; }
.like svg { position: absolute; left: -10px; top: -10px; width: 44px; height: 42px; overflow: visible; }
.like .outline { fill: none; stroke: #1f2a24; stroke-width: 1.6; transition: stroke 160ms var(--ease-out) 260ms; }
.like .level { transform: translateY(22px); transition: transform 380ms cubic-bezier(.3,.7,.2,1); }
.post[data-liked="true"] .like .level { transform: translateY(0); }
.post[data-liked="true"] .like .outline { stroke: #d0625a; }
.count { position: relative; display: inline-flex; height: 18px; overflow: hidden; font-variant-numeric: tabular-nums; font-weight: 600; }
.count .roll { position: relative; display: inline-block; width: .62em; }
.count .roll b { position: absolute; left: 0; top: 0; font-weight: 600; transition: translate var(--spring-snap-duration) var(--spring-snap), opacity 140ms var(--ease-out); }
.count .roll .to { translate: 0 100%; opacity: 0; }
.post[data-liked="true"] .count .from { translate: 0 -100%; opacity: 0; }
.post[data-liked="true"] .count .to { translate: 0 0; opacity: 1; }
.like-trigger { margin-left: auto; padding: 6px 12px; border: 0; border-radius: 999px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.like-trigger:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .like .level, .count .roll b { transition: none; } }
```

```js
import { reduced } from "./motion-kit.js";

document.querySelectorAll('.post').forEach((root) => {
  const splash = root.querySelector('.splash');
  const pop = splash.querySelector('.pop');
  const rings = [...splash.querySelectorAll('.ring')];
  const glow = splash.querySelector('.glow');
  const dropsG = splash.querySelector('.drops');
  const SVG = 'http://www.w3.org/2000/svg';
  const DROPS = [[100, 150, -150, 38, 4.2], [96, 182, 175, 34, 3.4], [112, 204, 135, 30, 3], [148, 204, 45, 30, 3], [164, 182, 5, 34, 3.4], [160, 150, -30, 38, 4.2], [130, 146, -90, 30, 3.2]];
  const drops = DROPS.map(([x, y]) => {
    const c = document.createElementNS(SVG, 'circle');
    c.setAttribute('class', 'drop'); c.setAttribute('cx', x); c.setAttribute('cy', y); c.setAttribute('r', '1');
    dropsG.appendChild(c); return c;
  });
  const SOFT = 'cubic-bezier(.2,.75,.3,1)';

  function trigger(x = 160, y = 95) {
    root.dataset.liked = 'false';
    void root.offsetWidth;
    root.dataset.liked = 'true';
    if (reduced()) return;
    splash.style.left = `${x}px`; splash.style.top = `${y}px`;
    pop.animate([
      { transform: 'scale(.2)', opacity: 0 },
      { transform: 'scale(1.12, .96)', opacity: 1, offset: .26, easing: 'cubic-bezier(.3,.7,.3,1)' },
      { transform: 'scale(.96, 1.04)', opacity: 1, offset: .4 },
      { transform: 'scale(1.0)', opacity: 1, offset: .5, easing: 'cubic-bezier(.5,0,.75,0)' },
      { transform: 'scale(1.16)', opacity: 1, offset: .66, easing: 'cubic-bezier(.3,0,.2,1)' },
      { transform: 'scale(.6)', opacity: 0 },
    ], { duration: 640, fill: 'forwards' });
    const burst = 420;
    rings.forEach((r, i) => {
      r.animate([
        { transform: 'scale(1)', strokeWidth: 7 - i * 2.5, opacity: .9 - i * .25 },
        { transform: `scale(${1.6 + i * .35})`, strokeWidth: .5, opacity: 0 },
      ], { duration: 760 + i * 180, delay: burst + i * 120, easing: SOFT, fill: 'forwards' });
    });
    drops.forEach((c, i) => {
      const [, , deg, dist, r] = DROPS[i];
      const a = (deg * Math.PI) / 180, dx = Math.cos(a) * dist, dy = Math.sin(a) * dist;
      c.animate([
        { transform: `translate(0,0) rotate(${deg}deg) scale(0)`, opacity: 1 },
        { transform: `translate(${dx * .45}px,${dy * .45}px) rotate(${deg}deg) scale(${r * 1.5}, ${r * .75})`, opacity: 1, offset: .25 },
        { transform: `translate(${dx * .9}px,${dy * .9}px) rotate(${deg}deg) scale(${r})`, opacity: 1, offset: .6 },
        { transform: `translate(${dx}px,${dy + 8}px) rotate(${deg}deg) scale(${r * .3})`, opacity: 0 },
      ], { duration: 720, delay: burst + 10, easing: SOFT, fill: 'forwards' });
    });
    glow.animate([{ opacity: 0, transform: 'scale(.5)' }, { opacity: 1, transform: 'scale(1)', offset: .3 }, { opacity: 0, transform: 'scale(1.35)' }], { duration: 1100, delay: burst, easing: SOFT, fill: 'forwards' });
    root.querySelector('.like svg').animate([{ transform: 'scale(1)' }, { transform: 'scale(1.2)', offset: .4 }, { transform: 'scale(.95)', offset: .72 }, { transform: 'scale(1)' }], { duration: 460, delay: 340, easing: 'cubic-bezier(.3,.7,.3,1)' });
  }

  root.querySelector('.like-trigger').addEventListener('click', () => trigger());
  root.querySelector('.post-photo').addEventListener('dblclick', (e) => {
    const r = e.currentTarget.getBoundingClientRect();
    trigger(e.clientX - r.left, e.clientY - r.top);
  });
});
```

- **常见错法**：用 SVG `feGaussianBlur` + `feColorMatrix` 粘连滤镜把心形和液滴糊在一起，结果心形轮廓被挤成一团不规则色块；涟漪用正圆而不是顺着心形轮廓扩散；心形一出来就匀速放大淡出，没有「鼓起 → 胀满 → 被戳破」的蓄力顿挫。
- **减少动态效果**：不播大心形戳破、心形涟漪与液滴飞溅，直接把下方小心形填红并将数字切到 `1,204`。
- **检查**：`--action "click:.like-trigger"`，并配 `--timeline 1400@.post` 看逐帧图。画面中心红心先压扁鼓起、向外胀满，约 `420ms` 被戳破收隐，同一刻两圈红色心形涟漪贴着轮廓向外荡开并甩出细小液滴，暖色光晕柔和散去。

## 水面涟漪（戳破）

- **目的**：品牌和反馈。物理感受：心形在手指处像水泡一样鼓起，停顿一瞬后被戳破化开，同一刻把底下的照片像水面一样荡开两圈折射涟漪与波峰反光，再慢慢平复。适合场景：摄影、画作与设计社区的双击点赞，地图落针，灵感画布点亮高光。
- **手感**：水泡鼓起用 `cubic-bezier(.3, .7, .3, 1)`，戳破散开用 `cubic-bezier(.45, 0, .9, .55)`，总长 `560ms`；水面折射由 [../assets/water.js](../assets/water.js) 逐帧驱动。
- **做法**：把图片交给 `createWater(canvas, imageUrl, { posX: .5, posY: .55 })` 绘制。双击或点击时，大心形在触点 `(x, y)` 处从 `scale(0.35)` 鼓到 `scale(1.16, 1.07)`（`offset: 0.26`），回收到 `scale(0.97, 1.02)`（`offset: 0.38`）停一瞬，再在 `offset: 0.46 → 1` 胀大到 `scale(1.8)` 并加 `blur(8px)` 化开；在 `250ms`（戳破那一刻）和 `400ms` 连续调两次 `water.poke(x, y, ...)`（主波 `amp: 15, wavelength: 30, speed: 0.22`，次波 `amp: 7, wavelength: 22, speed: 0.18`），让波前折射图像并在波峰朝光一侧提亮。
- **代码**：

```html
<div class="water-card">
  <div class="water-photo">
    <canvas class="water-canvas" aria-label="池畔暮色写生"></canvas>
    <div class="water-burst" aria-hidden="true">
      <svg class="water-heart" viewBox="0 0 24 22"><path d="M12 21.2 10.5 19.9C5.2 15.1 1.7 12 1.7 8.1 1.7 5 4.1 2.6 7.2 2.6c1.8 0 3.5.8 4.8 2.2 1.3-1.4 3-2.2 4.8-2.2 3.1 0 5.5 2.4 5.5 5.5 0 3.9-3.5 7-8.8 11.8L12 21.2Z"/></svg>
    </div>
  </div>
  <button class="water-trigger" type="button">双击戳破水波点赞</button>
</div>
```

```css
.water-card { width: 280px; }
.water-photo { position: relative; height: 156px; margin-bottom: 10px; border-radius: 12px; overflow: hidden; background: #2a2f2b; }
.water-canvas { position: absolute; inset: 0; width: 100%; height: 100%; display: block; }
.water-burst { position: absolute; left: 140px; top: 78px; width: 0; height: 0; pointer-events: none; }
.water-heart { position: absolute; left: -34px; top: -31px; width: 68px; height: 62px; opacity: 0; filter: drop-shadow(0 6px 12px rgba(120,30,30,.35)); }
.water-heart path { fill: #fff; }
.water-trigger { padding: 7px 14px; border: 0; border-radius: 999px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.water-trigger:active { scale: 0.96; }
```

```js
import { createWater } from './water.js';
import { play, reduced } from './motion-kit.js';

document.querySelectorAll('.water-card').forEach((card) => {
  const canvas = card.querySelector('.water-canvas');
  const heart = card.querySelector('.water-heart');
  const sampleSvg = 'data:image/svg+xml;utf8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="560" height="320"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#3e5a4b"/><stop offset="55%" stop-color="#22302a"/><stop offset="100%" stop-color="#c8a97e"/></linearGradient></defs><rect width="560" height="320" fill="url(#g)"/><circle cx="390" cy="110" r="46" fill="#faf8f1" fill-opacity="0.28"/><path d="M0 220 Q140 185 280 215 T560 205 V320 H0 Z" fill="#18221e" fill-opacity="0.55"/></svg>');
  const water = createWater(canvas, sampleSvg, { posX: 0.5, posY: 0.5 });

  card.querySelector('.water-trigger').addEventListener('click', () => {
    if (reduced()) return;
    play(heart, [
      { opacity: 0, transform: 'scale(.35)', filter: 'blur(0px)' },
      { opacity: 1, transform: 'scale(1.16, 1.07)', filter: 'blur(0px)', offset: .26, easing: 'cubic-bezier(.3,.7,.3,1)' },
      { opacity: 1, transform: 'scale(.97, 1.02)', filter: 'blur(0px)', offset: .38 },
      { opacity: 1, transform: 'scale(1.02)', filter: 'blur(0px)', offset: .46, easing: 'cubic-bezier(.45,0,.9,.55)' },
      { opacity: 0, transform: 'scale(1.8)', filter: 'blur(8px)' },
    ], { duration: 560 });
    water.poke(140, 78, { delay: 250, amp: 15, wavelength: 30, speed: .22, duration: 1500 });
    water.poke(140, 78, { delay: 400, amp: 7, wavelength: 22, speed: .18, duration: 1200 });
  });
});
```

- **常见错法**：心形一出来就匀速放大淡出，没有「先鼓起停住、再被戳破」的那一下顿挫；水波在点击第 0 毫秒就跟心形同时散开，看不出是心形破裂激起的涟漪。
- **用作会动的背景画时**：首屏油画、风景大图这类「整片水面」比一次点赞更容易做过头，按下面的量收着：
  - 斜看的水面传 `squash: 0.4` 左右，涟漪是压扁的椭圆；正圆只适合正对着看的照片。
  - 触发要稀：一次滚动手势只荡一圈（停滚超过 `400ms` 再滚才算新手势），持续快速滚动最多每 `1.2s` 补一圈；指针划过要同时满足「距上次 `≥ 420ms`」和「移动 `≥ 90px`」才荡一圈；闲置落滴间隔 `4–7s` 随机。
  - 量要小：背景里 `amp` 取 `5–10`（点击 `11` 左右），`speed: 0.12–0.15`，`duration: 1500–2200`；只有点赞这类高光时刻才用到 `15`。
  - 常见错法：按固定节流（每 `100–150ms`）在滚动和划过时连续戳，水面一直在抖，看起来像故障而不是水。
- **减少动态效果**：`water.js` 内置判断 `prefers-reduced-motion: reduce`，开启时不画水波、不播大心形爆开，只直接切换下方点赞状态。
- **检查**：`--action "click:.water-trigger"`，并加 `--timeline 2000` 按真实时间录时间线图。画面中心先鼓起白心，约 `250ms` 处白心胀开雾化，同一刻底图向外荡出两圈带高光的折射水纹，最后平复回原图。

## 液体灌满

- **目的**：品牌和反馈。物理感受：颜色不是瞬间填上的，而是像带波纹的温热液体从底部晃着往上涨满，灌满那一刻器壁轻轻弹一下，外围荡开一圈极淡的光晕，旁边数字顺势向上翻滚。适合场景：作品点赞心形、收藏容器、习惯打卡水杯、蓄力徽章。
- **手感**：液面上升用 `420ms cubic-bezier(.3, .7, .2, 1)`，波浪横移用 `420ms`；灌满后器壁轻弹用 `pop`（或 `440ms cubic-bezier(.3, .7, .3, 1)`）；数字翻滚用 `snap`。
- **做法**：用 SVG `<clipPath>` 裁出心形内部，里面放一条宽于容器的波浪路径 `.wave`。未点亮时液面 `.liquid` 设 `translateY(20px)` 沉在底外；点亮时液面升到 `translateY(-2px)`，同时 `.wave` 横移 `translateX(-22px)` 让液面边晃边涨；`300ms` 时外框描边换成同色 `#d0625a`；`420ms` 灌满瞬间，整颗心做一次 `1 → 1.22 → 0.95 → 1` 轻弹，外圈 `.halo` 从 `scale(0.5); opacity: 0.9` 扩到 `scale(1.5); opacity: 0`。
- **代码**：

```html
<button class="liquid-like" type="button" data-liked="false">
  <span class="ll-heart" aria-hidden="true">
    <svg viewBox="0 0 24 22">
      <defs><clipPath id="ll-clip"><path d="M12 21.2 10.5 19.9C5.2 15.1 1.7 12 1.7 8.1 1.7 5 4.1 2.6 7.2 2.6c1.8 0 3.5.8 4.8 2.2 1.3-1.4 3-2.2 4.8-2.2 3.1 0 5.5 2.4 5.5 5.5 0 3.9-3.5 7-8.8 11.8L12 21.2Z"/></clipPath></defs>
      <g clip-path="url(#ll-clip)"><g class="ll-liquid"><path class="ll-wave" d="M0 2 Q5.5 0 11 2 T22 2 T33 2 T44 2 T55 2 V40 H0 Z"/></g></g>
      <path class="ll-outline" d="M12 21.2 10.5 19.9C5.2 15.1 1.7 12 1.7 8.1 1.7 5 4.1 2.6 7.2 2.6c1.8 0 3.5.8 4.8 2.2 1.3-1.4 3-2.2 4.8-2.2 3.1 0 5.5 2.4 5.5 5.5 0 3.9-3.5 7-8.8 11.8L12 21.2Z"/>
    </svg>
    <span class="ll-halo"></span>
  </span>
  <span class="ll-count"><span>1,20</span><span class="ll-roll"><b class="from">3</b><b class="to">4</b></span></span>
  <span class="ll-label">次喜欢</span>
</button>
```

```css
.liquid-like { display: inline-flex; align-items: center; gap: 8px; padding: 8px 14px; border: 1px solid #e4e4e7; border-radius: 999px; background: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out), border-color 180ms var(--ease-out); }
.liquid-like:active { scale: 0.96; }
.ll-heart { position: relative; width: 22px; height: 20px; }
.ll-heart svg { width: 22px; height: 20px; overflow: visible; }
.ll-outline { fill: none; stroke: #1f2a24; stroke-width: 1.7; transition: stroke 160ms var(--ease-out); }
.ll-wave { fill: #d0625a; translate: 0 0; transition: translate 420ms var(--ease-out); }
.ll-liquid { translate: 0 20px; transition: translate 420ms cubic-bezier(.3, .7, .2, 1); }
.liquid-like[data-liked="true"] .ll-liquid { translate: 0 -2px; }
.liquid-like[data-liked="true"] .ll-wave { translate: -22px 0; }
.liquid-like[data-liked="true"] .ll-outline { stroke: #d0625a; transition-delay: 300ms; }
.ll-halo { position: absolute; left: 50%; top: 50%; width: 30px; height: 30px; margin: -15px; border-radius: 50%; border: 1.5px solid rgba(208,98,90,.55); opacity: 0; pointer-events: none; }
.ll-count { display: inline-flex; height: 18px; overflow: hidden; font-variant-numeric: tabular-nums; font-weight: 600; }
.ll-roll { position: relative; display: inline-block; width: 0.65em; }
.ll-roll b { position: absolute; left: 0; top: 0; transition: translate var(--spring-snap-duration) var(--spring-snap), opacity 140ms var(--ease-out); }
.ll-roll .to { translate: 0 100%; opacity: 0; }
.liquid-like[data-liked="true"] .ll-roll .from { translate: 0 -100%; opacity: 0; }
.liquid-like[data-liked="true"] .ll-roll .to { translate: 0 0; opacity: 1; }
.ll-label { color: #71717a; font-size: 13px; }
@media (prefers-reduced-motion: reduce) { .ll-liquid, .ll-wave, .ll-roll b { transition: none; } }
```

```js
import { play, reduced } from "./motion-kit.js";

document.querySelectorAll('.liquid-like').forEach((btn) => {
  const svg = btn.querySelector('svg');
  const halo = btn.querySelector('.ll-halo');
  btn.addEventListener('click', () => {
    const next = btn.dataset.liked !== 'true';
    btn.dataset.liked = next;
    if (!next || reduced()) return;
    play(svg, [{ transform: 'scale(1)' }, { transform: 'scale(1.22)', offset: .4 }, { transform: 'scale(.95)', offset: .72 }, { transform: 'scale(1)' }], { feel: 'pop', delay: 400 });
    play(halo, [{ opacity: .9, transform: 'scale(.5)' }, { opacity: 0, transform: 'scale(1.5)' }], { feel: 'out', duration: 540, delay: 440 });
  });
});
```

- **常见错法**：液面只做直上直下的矩形遮罩，没有波峰横移的晃动感；液面还没涨到顶，整颗心在点击第 0 毫秒就已经弹完。
- **减少动态效果**：心形直接填满红色、数字直接切到 `1,204`，不播液面上升与光晕。
- **检查**：`--action "click:.liquid-like"`。逐帧图里红色波纹从心底晃着涨满，满溢瞬间心形轻弹并荡开一圈细环，末位数字同步上滚。

## 挤压与拉伸

- **目的**：品牌和来路。物理感受：软胶圆钮或水滴滑块在快速横移时，顺着运动方向被拉长、垂直方向微微收窄，撞到终点停下时收圆落定，同时轨道颜色像液体一样从圆钮一侧流满。适合场景：核心开关（如开启自动备份）、日周月分段滑块的液滴拉移。
- **手感**：位置横移用 `snap`；拉伸形变与轨道流满在 `280ms` 内完成；联动展开的子项用 `glide`。
- **做法**：保持体积感近似守恒（横向拉宽到 `1.28` 倍时，纵向收到 `0.88` 倍）。圆钮从左向右滑过 `22px` 的途中，用 Web Animations 叠加一段 `scale(1, 1) → scale(1.28, 0.88) → scale(0.95, 1.04) → scale(1, 1)`；轨道内层的有色填充层以左侧为原点（`transform-origin: left center`）从 `scaleX(0)` 流满到 `scaleX(1)`。
- **代码**：

```html
<div class="squash-box" data-on="false">
  <button class="squash-switch" type="button" role="switch" aria-checked="false">
    <span class="sq-label">自动云端备份</span>
    <span class="sq-track"><span class="sq-fill"></span><span class="sq-thumb"></span></span>
  </button>
</div>
```

```css
.squash-box { width: 270px; }
.squash-switch { display: flex; align-items: center; justify-content: space-between; width: 100%; padding: 12px 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.squash-switch:active { scale: 0.98; }
.sq-track { position: relative; width: 48px; height: 26px; padding: 3px; border-radius: 999px; background: #e4e4e7; overflow: hidden; }
.sq-fill { position: absolute; inset: 0; background: #3e5a4b; transform-origin: left center; scale: 0 1; transition: scale 260ms var(--ease-out); }
.sq-thumb { position: relative; z-index: 1; display: block; width: 20px; height: 20px; border-radius: 50%; background: #fff; box-shadow: 0 1px 3px rgba(0,0,0,.22); translate: 0 0; transition: translate var(--spring-snap-duration) var(--spring-snap); }
.squash-box[data-on="true"] .sq-fill { scale: 1 1; }
.squash-box[data-on="true"] .sq-thumb { translate: 22px 0; }
@media (prefers-reduced-motion: reduce) { .sq-fill, .sq-thumb { transition: none; } }
```

```js
import { play } from "./motion-kit.js";

document.querySelectorAll('.squash-box').forEach((box) => {
  const btn = box.querySelector('.squash-switch');
  const thumb = box.querySelector('.sq-thumb');
  btn.addEventListener('click', () => {
    const next = box.dataset.on !== 'true';
    box.dataset.on = next;
    btn.setAttribute('aria-checked', next);
    play(thumb, [
      { transform: 'scale(1, 1)' },
      { transform: 'scale(1.28, 0.88)', offset: 0.42 },
      { transform: 'scale(0.95, 1.04)', offset: 0.78 },
      { transform: 'scale(1, 1)' },
    ], { feel: 'out', duration: 280 });
  });
});
```

- **常见错法**：横向拉长时纵向也一起放大，看起来像圆钮突然肿了一圈；形变幅度拉到 `2` 倍以上像橡皮泥拉丝。
- **减少动态效果**：圆钮与轨道底色直接切到位，不做中途拉长与回缩。
- **检查**：`--action "click:.squash-switch"`。逐帧图里圆钮在横移半途明显横向拉长、纵向微扁，轨道绿底从左向右同步流满，到位时圆钮收圆停稳。

## 果冻落定

- **目的**：品牌和来路。物理感受：新发出的消息气泡或落下的标记到位那一刻，像有弹性的果冻轻轻坐实在桌面上，底部微压扁、纵向轻回弹一次便干净停稳。适合场景：聊天窗口发送新消息气泡、地图选点落针触地、卡片松手落入看板槽位。
- **手感**：外层空间推开与气泡升起用 `glide`；到位落定叠加一次 `440ms` 的两拍微弹性形变。
- **做法**：用外层 `grid-template-rows: 0fr → 1fr` 把上方的旧消息平滑往上推开；新气泡以右下角为支点（`transform-origin: 100% 100%`）从 `translate: 0 14px; scale: 0.96; opacity: 0` 升起到位，并在落定阶段（`140ms` 处）叠加一次 `scale(1, 1) → scale(1.04, 0.94) → scale(0.98, 1.02) → scale(1, 1)`，形变幅度不超过 `6%`，只回弹一次。
- **代码**：

```html
<div class="jelly-chat" data-sent="false">
  <div class="jc-stream">
    <div class="jc-bubble is-in">首屏动效样板调好了吗？</div>
    <div class="jc-row-new"><div><div class="jc-bubble is-out">稿子发群里了，先看首屏</div></div></div>
  </div>
  <button class="jc-send" type="button">发送消息气泡</button>
</div>
```

```css
.jelly-chat { width: 280px; }
.jc-stream { display: flex; flex-direction: column; justify-content: flex-end; gap: 8px; height: 118px; margin-bottom: 10px; padding: 12px; border: 1px solid #e4e4e7; border-radius: 12px; background: #faf8f1; overflow: hidden; }
.jc-bubble { max-width: 82%; padding: 8px 12px; font-size: 13px; line-height: 1.45; }
.jc-bubble.is-in { align-self: flex-start; border-radius: 14px 14px 14px 4px; background: #eceae2; color: #1f2a24; }
.jc-bubble.is-out { align-self: flex-end; border-radius: 14px 14px 4px 14px; background: #3e5a4b; color: #f6f8f4; transform-origin: 100% 100%; opacity: 0; translate: 0 14px; scale: 0.96; transition: opacity 200ms var(--ease-out), translate var(--spring-glide-duration) var(--spring-glide), scale var(--spring-glide-duration) var(--spring-glide); }
.jc-row-new { display: grid; grid-template-rows: 0fr; transition: grid-template-rows var(--spring-glide-duration) var(--spring-glide); }
.jc-row-new > div { min-height: 0; display: flex; flex-direction: column; align-items: flex-end; }
.jelly-chat[data-sent="true"] .jc-row-new { grid-template-rows: 1fr; }
.jelly-chat[data-sent="true"] .jc-bubble.is-out { opacity: 1; translate: 0 0; scale: 1; }
.jc-send { padding: 7px 14px; border: 0; border-radius: 999px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.jc-send:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .jc-row-new, .jc-bubble.is-out { translate: 0 0; scale: 1; transition: none; } }
```

```js
import { play } from "./motion-kit.js";

document.querySelectorAll('.jelly-chat').forEach((chat) => {
  const out = chat.querySelector('.jc-bubble.is-out');
  chat.querySelector('.jc-send').addEventListener('click', () => {
    chat.dataset.sent = 'false';
    void chat.offsetWidth;
    chat.dataset.sent = 'true';
    play(out, [
      { transform: 'scale(1, 1)' },
      { transform: 'scale(1.05, 0.94)', offset: 0.45 },
      { transform: 'scale(0.98, 1.02)', offset: 0.76 },
      { transform: 'scale(1, 1)' },
    ], { feel: 'out', duration: 420, delay: 130 });
  });
});
```

- **常见错法**：上方旧消息生硬跳上去一截，而不是被顺滑推上去；气泡来回晃三四下像水球，导致里面的字没法立刻阅读。
- **减少动态效果**：旧消息与新气泡直接就位，不播上推与果冻回弹。
- **检查**：`--action "click:.jc-send"`。逐帧图里上方灰气泡被顺滑推高，绿气泡从右下升起，到位时做一次极克制的压扁回弹后迅速静止。

## 纸飞机飞出

- **目的**：反馈和品牌。物理感受：点下发送按钮时，按钮里的折纸箭头先向后下方蓄力一压，松手瞬间像纸飞机一样向右上方飞出按钮、留下一道淡淡的尾迹后消散，随后新箭头从下方升起归位。适合场景：聊天发送按钮、评论发布、邮件或工单投递。
- **手感**：蓄力下压 `90ms --ease-out`；破框飞出 `380ms cubic-bezier(.22, .8, .36, 1)`；新箭头升起归位用 `snap`。
- **做法**：发送按钮内放一个箭头 SVG 和一条斜向尾迹线。点击时箭头先压到 `translate(-2px, 2px) scale(0.88)`（`offset: 0.2`），接着朝右上方飞向 `translate(22px, -22px) scale(0.72)` 并降下透明度（`offset: 0.65`），尾迹线同步闪现一次；最后在 `offset: 0.68 → 1` 从左下方 `translate(-10px, 10px)` 升回 `0 0` 原位。
- **代码**：

```html
<button class="plane-btn" type="button">
  <span class="plane-circle" aria-hidden="true">
    <i class="plane-trail"></i>
    <svg class="plane-ico" viewBox="0 0 16 16"><path d="M2.5 7.6 13.5 2.5 10.2 13.5 7.6 9.2 2.5 7.6ZM7.6 9.2 13.5 2.5"/></svg>
  </span>
  <span class="plane-text">发送稿件</span>
</button>
```

```css
.plane-btn { display: inline-flex; align-items: center; gap: 10px; padding: 8px 16px 8px 10px; border: 1px solid #d4d4d8; border-radius: 999px; background: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out), border-color 180ms var(--ease-out); }
.plane-btn:active { scale: 0.96; }
.plane-circle { position: relative; display: grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; background: #3e5a4b; color: #fff; overflow: hidden; }
.plane-ico { width: 15px; height: 15px; fill: none; stroke: currentColor; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; }
.plane-trail { position: absolute; width: 14px; height: 1.5px; border-radius: 2px; background: rgba(255,255,255,.75); rotate: -45deg; translate: -6px 6px; opacity: 0; }
```

```js
import { play } from "./motion-kit.js";

document.querySelectorAll('.plane-btn').forEach((btn) => {
  const ico = btn.querySelector('.plane-ico');
  const trail = btn.querySelector('.plane-trail');
  const text = btn.querySelector('.plane-text');
  btn.addEventListener('click', () => {
    text.textContent = '已飞出投递';
    play(ico, [
      { transform: 'translate(0, 0) scale(1)', opacity: 1 },
      { transform: 'translate(-2px, 2px) scale(.88)', opacity: 1, offset: .18 },
      { transform: 'translate(22px, -22px) scale(.72)', opacity: 0, offset: .62 },
      { transform: 'translate(-12px, 12px) scale(.85)', opacity: 0, offset: .66 },
      { transform: 'translate(0, 0) scale(1)', opacity: 1 },
    ], { feel: 'out', duration: 620 });
    play(trail, [
      { opacity: 0, transform: 'translate(-6px, 6px) scaleX(.4)' },
      { opacity: .85, transform: 'translate(2px, -2px) scaleX(1.1)', offset: .38 },
      { opacity: 0, transform: 'translate(10px, -10px) scaleX(.2)' },
    ], { feel: 'out', duration: 420 });
  });
});
```

- **常见错法**：没有先往后下方蓄力下压的那一下，直接硬邦邦往外飞；飞出去之后按钮空在那里半天没有新图标补上来。
- **减少动态效果**：图标留在原位不动，只更新文案确认已发送。
- **检查**：`--action "click:.plane-btn"`。逐帧图里纸飞机先向左下微缩蓄力，随即朝右上掠出并亮起斜向尾迹，末段新箭头从左下顺滑升回圆心。

## 吞入（购物袋）

- **目的**：来路和品牌。物理感受：商品缩成一颗有速度的小圆，沿向上拱起的抛物线投进右上角购物袋，途中顺着速度方向微拉长；落入袋口那一刹那，购物袋像吞了一口东西似的先向下一沉并横向鼓开，再弹回原位，角标数字从上方落下轻弹。适合场景：电商加入购物袋、素材收入收藏夹、文件归档入盒。
- **手感**：抛物线飞行 `580ms`（横向减速 `cubic-bezier(.25, .8, .35, 1)`，纵向先上抛再加速下落 `cubic-bezier(.6, -0.35, .8, .6)`）；袋子吞入回弹 `380ms`；角标与按钮文字切换用 `snap`。
- **做法**：用两层嵌套节点合成弧线：外层 `.gulp-fly` 走水平位移 `dx`，内层 `i` 走垂直位移 `dy` 并从 `scale(1)` 缩到 `scale(0.34)`，中途加一点拉伸 `scale(1.14, 0.88)`。在飞行抵达袋口的 `540ms` 处，让购物袋 SVG 做一次吞入形变：`translateY(0) scale(1)` → `translateY(3px) scale(1.18, 0.86)` → `translateY(-1px) scale(0.95, 1.05)` → `translateY(0) scale(1)`，角标数字由 `1` 滚成 `2`。
- **代码**：

```html
<div class="gulp-shop" data-count="1" data-added="false">
  <div class="gs-top">
    <span class="gs-title">雾青执壶 · ¥268</span>
    <span class="gs-bag">
      <svg viewBox="0 0 20 20"><path d="M4 7h12l-1 10H5L4 7Z"/><path d="M7.5 7V5.5a2.5 2.5 0 0 1 5 0V7"/></svg>
      <span class="gs-badge"><b class="n-old">1</b><b class="n-new">2</b></span>
    </span>
  </div>
  <div class="gs-body">
    <div class="gs-thumb"></div>
    <button class="gs-add" type="button"><span class="t-add">加入购物袋</span><span class="t-done">✓ 已加入</span></button>
  </div>
  <span class="gs-fly" aria-hidden="true"><i></i></span>
</div>
```

```css
.gulp-shop { position: relative; width: 290px; padding: 12px 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; overflow: hidden; }
.gs-top { display: flex; align-items: center; justify-content: space-between; padding-bottom: 10px; margin-bottom: 12px; border-bottom: 1px solid #efede6; font-size: 13px; font-weight: 600; }
.gs-bag { position: relative; width: 26px; height: 26px; display: grid; place-items: center; }
.gs-bag svg { width: 20px; height: 20px; fill: none; stroke: #1f2a24; stroke-width: 1.6; stroke-linejoin: round; transform-origin: 50% 80%; }
.gs-badge { position: absolute; top: -4px; right: -6px; width: 16px; height: 16px; border-radius: 50%; background: #3e5a4b; color: #fff; font-size: 10px; line-height: 16px; text-align: center; overflow: hidden; }
.gs-badge b { position: absolute; inset: 0; transition: translate var(--spring-snap-duration) var(--spring-snap), opacity 160ms var(--ease-out); }
.gs-badge .n-new { translate: 0 -100%; opacity: 0; }
.gulp-shop[data-count="2"] .gs-badge .n-old { translate: 0 100%; opacity: 0; }
.gulp-shop[data-count="2"] .gs-badge .n-new { translate: 0 0; opacity: 1; }
.gs-body { display: flex; align-items: center; justify-content: space-between; gap: 14px; }
.gs-thumb { width: 52px; height: 52px; border-radius: 8px; background: linear-gradient(135deg, #5f7f6c, #22302a); }
.gs-add { position: relative; flex: 1; height: 38px; border: 0; border-radius: 999px; background: #22302a; color: #faf8f1; font: inherit; font-size: 13px; cursor: pointer; overflow: hidden; transition: scale 100ms var(--ease-out), background-color 200ms var(--ease-out); }
.gs-add:active { scale: 0.96; }
.gs-add span { position: absolute; inset: 0; display: grid; place-items: center; transition: translate var(--spring-snap-duration) var(--spring-snap), opacity 160ms var(--ease-out); }
.gs-add .t-done { translate: 0 75%; opacity: 0; }
.gulp-shop[data-added="true"] .gs-add { background: #3e5a4b; }
.gulp-shop[data-added="true"] .t-add { translate: 0 -75%; opacity: 0; }
.gulp-shop[data-added="true"] .t-done { translate: 0 0; opacity: 1; }
.gs-fly { position: absolute; z-index: 5; left: 40px; top: 76px; width: 34px; height: 34px; margin: -17px 0 0 -17px; pointer-events: none; opacity: 0; }
.gs-fly i { position: absolute; inset: 0; border-radius: 50%; background: linear-gradient(135deg, #5f7f6c, #22302a); box-shadow: 0 6px 14px rgba(31,41,38,.25); }
@media (prefers-reduced-motion: reduce) { .gs-badge b, .gs-add span { translate: 0 0; transition: none; } }
```

```js
import { play, reduced } from "./motion-kit.js";

document.querySelectorAll('.gulp-shop').forEach((shop) => {
  const fly = shop.querySelector('.gs-fly');
  const dot = fly.querySelector('i');
  const bagSvg = shop.querySelector('.gs-bag svg');
  shop.querySelector('.gs-add').addEventListener('click', () => {
    shop.dataset.added = 'true';
    if (reduced()) { shop.dataset.count = '2'; return; }
    const s = shop.getBoundingClientRect();
    const from = shop.querySelector('.gs-thumb').getBoundingClientRect();
    const to = shop.querySelector('.gs-bag').getBoundingClientRect();
    const x0 = from.left - s.left + from.width / 2, y0 = from.top - s.top + from.height / 2;
    const dx = to.left - s.left + to.width / 2 - x0, dy = to.top - s.top + to.height / 2 - y0;
    fly.style.left = `${x0}px`; fly.style.top = `${y0}px`;
    fly.animate([{ opacity: 0, translate: '0 0' }, { opacity: 1, offset: .12 }, { opacity: 1, offset: .85 }, { opacity: 0, translate: `${dx}px 0` }], { duration: 560, easing: 'cubic-bezier(.25,.8,.35,1)' });
    dot.animate([{ translate: '0 0', transform: 'scale(1, 1)' }, { transform: 'scale(1.14, .88)', offset: .45 }, { translate: `0 ${dy}px`, transform: 'scale(.32, .32)' }], { duration: 560, easing: 'cubic-bezier(.6,-0.35,.8,.6)' });
    setTimeout(() => {
      shop.dataset.count = '2';
      play(bagSvg, [
        { transform: 'translateY(0) scale(1, 1)' },
        { transform: 'translateY(3px) scale(1.18, 0.86)', offset: .36 },
        { transform: 'translateY(-1px) scale(0.95, 1.05)', offset: .72 },
        { transform: 'translateY(0) scale(1, 1)' },
      ], { feel: 'out', duration: 380 });
    }, 520);
  });
});
```

- **常见错法**：小圆沿一条僵直的斜线匀速滑进袋子；小圆还在半空时角标就已经变成 `2`；袋子只是单纯放大，没有往下沉并压扁的那一下吞咽感。
- **减少动态效果**：不播小圆飞行与袋子形变，点击后直接切换「已加入」与角标 `2`。
- **检查**：`--action "click:.gs-add"`，或加 `--timeline 2000` 按真实时间录时间线图。小圆向上拱起再加速落入右上袋口，抵达瞬间袋子下沉鼓开再弹回，角标数字同时从上方落入。

## 太阳变月亮

- **目的**：反馈和品牌。物理感受：切到夜间时，太阳先把四周的光芒收回圆盘，同时右上角一颗隐形圆滑进来把太阳"咬"成一弯新月，顶栏边角亮起三颗小星，轻轻闪一下便静止。适合场景：日间/夜间模式切换、阅读器护眼夜读开关、睡眠模式。
- **手感**：光芒收拢用 `180ms --ease-exit`；遮罩圆咬入成月用 `snap`；三颗小星点亮用 `420ms --ease-out`（只闪一次）。
- **做法**：用 SVG `<mask>` 里的白色底加一颗黑色挖空圆 `<circle class="bite"/>` 罩住太阳圆盘。日间态下挖空圆停在右上角 `(20, 3)` 不碰圆盘，8 根光芒 `scale: 1`；切到夜间态时，光芒缩到 `scale: 0.4; rotate: -45deg; opacity: 0`，挖空圆用 `--spring-snap` 滑到 `(14.5, 8.5)` 把圆盘咬成弯月；旁边的三颗小星错开 `40ms` 从 `scale: 0.5; opacity: 0` 亮到 `1.15` 再停在 `1`。
- **代码**：

```html
<button class="celestial-btn" type="button" data-night="false" aria-label="切换日夜模式">
  <svg class="cb-sky" viewBox="0 0 24 24" aria-hidden="true">
    <defs>
      <mask id="moon-bite">
        <rect width="24" height="24" fill="#fff"/>
        <circle class="cb-bite" cx="20" cy="4" r="5.2" fill="#000"/>
      </mask>
    </defs>
    <g class="cb-rays" stroke="currentColor" stroke-width="1.7" stroke-linecap="round">
      <line x1="12" y1="2.2" x2="12" y2="4.2"/><line x1="12" y1="19.8" x2="12" y2="21.8"/>
      <line x1="2.2" y1="12" x2="4.2" y2="12"/><line x1="19.8" y1="12" x2="21.8" y2="12"/>
      <line x1="5.1" y1="5.1" x2="6.5" y2="6.5"/><line x1="17.5" y1="17.5" x2="18.9" y2="18.9"/>
      <line x1="18.9" y1="5.1" x2="17.5" y2="6.5"/><line x1="6.5" y1="17.5" x2="5.1" y2="18.9"/>
    </g>
    <circle class="cb-disc" cx="12" cy="12" r="5.2" fill="currentColor" mask="url(#moon-bite)"/>
    <g class="cb-stars" fill="currentColor">
      <circle class="s1" cx="4.5" cy="6" r="1"/><circle class="s2" cx="19" cy="17.5" r="0.85"/><circle class="s3" cx="6" cy="18.5" r="0.75"/>
    </g>
  </svg>
  <span class="cb-text">日间画室</span>
</button>
```

```css
.celestial-btn { display: inline-flex; align-items: center; gap: 10px; padding: 9px 16px; border: 1px solid #d4d4d8; border-radius: 999px; background: #faf8f1; color: #1f2a24; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out), background-color 240ms var(--ease-out), color 240ms var(--ease-out), border-color 240ms var(--ease-out); }
.celestial-btn:active { scale: 0.96; }
.cb-sky { width: 22px; height: 22px; overflow: visible; }
.cb-rays { transform-origin: 12px 12px; scale: 1; rotate: 0deg; opacity: 1; transition: scale 180ms var(--ease-out), rotate var(--spring-snap-duration) var(--spring-snap), opacity 160ms var(--ease-out); }
.cb-disc { transform-origin: 12px 12px; scale: 1; transition: scale var(--spring-snap-duration) var(--spring-snap); }
.cb-bite { translate: 0 0; transition: translate var(--spring-snap-duration) var(--spring-snap); }
.cb-stars circle { transform-origin: center; opacity: 0; scale: 0.5; transition: opacity 140ms var(--ease-exit), scale 140ms var(--ease-exit); }
.celestial-btn[data-night="true"] { background: #1f2a24; color: #faf8f1; border-color: #3e5a4b; }
.celestial-btn[data-night="true"] .cb-rays { scale: 0.45; rotate: -45deg; opacity: 0; transition: scale 160ms var(--ease-exit), rotate 160ms var(--ease-exit), opacity 130ms var(--ease-exit); }
.celestial-btn[data-night="true"] .cb-disc { scale: 1.12; }
.celestial-btn[data-night="true"] .cb-bite { translate: -5.2px 4.6px; }
.celestial-btn[data-night="true"] .cb-stars circle { opacity: 0.9; scale: 1; transition: opacity 220ms 140ms var(--ease-out), scale var(--spring-pop-duration) 140ms var(--spring-pop); }
.celestial-btn[data-night="true"] .cb-stars .s2 { transition-delay: 190ms; }
.celestial-btn[data-night="true"] .cb-stars .s3 { transition-delay: 240ms; }
@media (prefers-reduced-motion: reduce) { .celestial-btn, .cb-rays, .cb-disc, .cb-bite, .cb-stars circle { transition: none; } }
```

```js
document.querySelectorAll('.celestial-btn').forEach((btn) => {
  const text = btn.querySelector('.cb-text');
  btn.addEventListener('click', () => {
    const night = btn.dataset.night !== 'true';
    btn.dataset.night = night;
    text.textContent = night ? '暮色夜读' : '日间画室';
  });
});
```

- **常见错法**：直接把一个太阳 SVG 和一个月亮 SVG 叠在一起交叉淡化，中间帧变成一团糊影；小星星挂上 `infinite` 一直在顶栏一闪一闪。
- **减少动态效果**：直接切换弯月遮罩位置与深色底色，不播光芒旋转和小星弹出。
- **检查**：`--action "click:.celestial-btn"`。逐帧图里太阳光芒先向内收拢，同时遮罩圆从右上滑入把圆盘咬成新月，随后三颗小星依次轻弹亮起并静止。

## 扫光

- **目的**：品牌和反馈。物理感受：一道柔和的斜向反光从左向右掠过表面，像金属铭牌或覆膜画卡迎着窗光扫过一下，随即干净收走；若用在内容加载，扫光掠过之后占位块从微模糊凝结成清晰图文，位置分毫不跳。适合场景：勋章或会员权益解锁、内容加载完成前的单次光泽掠过、重要凭证生成。
- **手感**：扫光带横掠用 `520ms cubic-bezier(.22, 1, .36, 1)`；内容去模糊显影用 `280ms --ease-out`。
- **做法**：在卡片内放一层 `pointer-events: none` 的 `.sheen-band`，背景为 `linear-gradient(110deg, transparent 32%, rgba(255,255,255,.55) 50%, transparent 68%)`，初始 `translate: -130% 0`。触发时单次滑到 `translate: 130% 0`（**只扫一次**，不循环）；若配合骨架屏换内容，扫光到半程（`220ms`）时让真实内容从 `filter: blur(5px); opacity: 0` 原位凝结为 `blur(0); opacity: 1`。
- **代码**：

```html
<div class="sheen-reveal" data-ready="false">
  <div class="sr-card">
    <span class="sr-band" aria-hidden="true"></span>
    <div class="sr-skel" aria-hidden="true"><i></i><b></b><em></em></div>
    <div class="sr-real">
      <span class="sr-badge">已核验藏品</span>
      <strong>溪山清远 · 手卷局部</strong>
    </div>
  </div>
  <button class="sr-btn" type="button">扫光显影内容</button>
</div>
```

```css
.sheen-reveal { width: 280px; }
.sr-card { position: relative; height: 92px; margin-bottom: 10px; padding: 14px 16px; border: 1px solid #d4d4d8; border-radius: 12px; background: #faf8f1; overflow: hidden; display: grid; align-items: center; }
.sr-band { position: absolute; inset: -20%; z-index: 3; pointer-events: none; background: linear-gradient(110deg, transparent 34%, rgba(255,255,255,.72) 50%, transparent 66%); translate: -130% 0; }
.sheen-reveal[data-ready="true"] .sr-band { translate: 130% 0; transition: translate 520ms cubic-bezier(.22, 1, .36, 1); }
.sr-skel, .sr-real { grid-area: 1 / 1; }
.sr-skel { display: grid; gap: 8px; transition: opacity 180ms 180ms var(--ease-exit); }
.sr-skel i { width: 64px; height: 14px; border-radius: 4px; background: #e4e2d8; }
.sr-skel b { width: 170px; height: 18px; border-radius: 4px; background: #e4e2d8; }
.sr-skel em { width: 120px; height: 12px; border-radius: 4px; background: #eae8df; }
.sr-real { display: grid; gap: 4px; opacity: 0; filter: blur(5px); transition: opacity 280ms 200ms var(--ease-out), filter 280ms 200ms var(--ease-out); }
.sr-badge { justify-self: start; padding: 2px 8px; border-radius: 999px; background: #dfe6dc; color: #3e5a4b; font-size: 11px; font-weight: 600; }
.sheen-reveal[data-ready="true"] .sr-skel { opacity: 0; pointer-events: none; }
.sheen-reveal[data-ready="true"] .sr-real { opacity: 1; filter: blur(0); }
.sr-btn { padding: 7px 14px; border: 0; border-radius: 999px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.sr-btn:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .sr-band { display: none; } .sr-skel, .sr-real { filter: none; transition: opacity 120ms var(--ease-out); } }
```

```js
document.querySelectorAll('.sheen-reveal').forEach((box) => {
  box.querySelector('.sr-btn').addEventListener('click', () => {
    box.dataset.ready = 'false';
    void box.offsetWidth;
    box.dataset.ready = 'true';
  });
});
```

- **常见错法**：给按钮或骨架屏挂上 `animation: shimmer 1.5s infinite` 没完没了地闪；占位块和真实内容高度不一致，显影那一刻把下面的布局顶跳一截。
- **减少动态效果**：隐藏扫光带，去掉模糊滤镜，占位块与真实内容只做 `120ms` 原位淡入淡出。
- **检查**：`--action "click:.sr-btn"`。逐帧图里一道斜向白光从左向右扫过卡片，光带掠过之处占位块化为清晰图文，外框尺寸纹丝不动。

## 星光一闪

- **目的**：反馈和品牌。物理感受：进度圆环走满后，圆环自己向内收拢并折成一枚对勾；对勾画完的那一刻，向四周轻轻迸出 6 颗极细的光点，短距离散开、闪一下便在半秒内消散。适合场景：上传文件完成、里程碑达成、导出或校验全部通过。
- **手感**：圆环走满 `340ms --ease-out`；对勾画出 `220ms 240ms --ease-out`；6 颗光点散开 `460ms cubic-bezier(.2, .8, .3, 1)`。
- **做法**：用同一个 SVG 承载圆环 `<circle>`（`stroke-dasharray: 63`）与对勾 `<path>`（`stroke-dasharray: 18`）。触发后圆环先从 `stroke-dashoffset: 63` 走满到 `0` 并微缩到 `0.92`，紧接着在 `240ms` 处画出中央对勾；对勾落笔同时，外围 6 颗按 `60deg` 排布的 `4px` 小光点从半径 `8px` 推到 `21px`、透明度由 `1` 归 `0`（只闪一次）。
- **代码**：

```html
<button class="spark-upload" type="button" data-done="false">
  <span class="su-icon" aria-hidden="true">
    <svg viewBox="0 0 24 24">
      <circle class="su-ring" cx="12" cy="12" r="10"/>
      <path class="su-tick" d="M7.5 12.3 10.6 15.4 16.8 8.8"/>
    </svg>
    <span class="su-sparks">
      <i style="--a:0deg"></i><i style="--a:60deg"></i><i style="--a:120deg"></i>
      <i style="--a:180deg"></i><i style="--a:240deg"></i><i style="--a:300deg"></i>
    </span>
  </span>
  <span class="su-label">上传画册原稿.pdf</span>
</button>
```

```css
.spark-upload { display: inline-flex; align-items: center; gap: 10px; padding: 9px 16px; border: 1px solid #d4d4d8; border-radius: 999px; background: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out), border-color 180ms var(--ease-out); }
.spark-upload:active { scale: 0.96; }
.su-icon { position: relative; width: 24px; height: 24px; display: grid; place-items: center; }
.su-icon svg { width: 24px; height: 24px; fill: none; stroke: #3e5a4b; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
.su-ring { stroke-dasharray: 63; stroke-dashoffset: 48; transform-origin: center; rotate: -90deg; transition: stroke-dashoffset 320ms var(--ease-out), fill 180ms 240ms var(--ease-out); }
.su-tick { stroke: #3e5a4b; stroke-dasharray: 18; stroke-dashoffset: 18; transition: stroke-dashoffset 220ms 240ms var(--ease-out); }
.spark-upload[data-done="true"] { border-color: #3e5a4b; }
.spark-upload[data-done="true"] .su-ring { stroke-dashoffset: 0; }
.spark-upload[data-done="true"] .su-tick { stroke-dashoffset: 0; }
.su-sparks { position: absolute; inset: 0; pointer-events: none; }
.su-sparks i { position: absolute; left: 50%; top: 50%; width: 4px; height: 4px; margin: -2px; border-radius: 50%; background: #3e5a4b; opacity: 0; transform: rotate(var(--a)) translateY(-8px) scale(0.4); }
@media (prefers-reduced-motion: reduce) { .su-ring, .su-tick { transition: none; } .su-sparks { display: none; } }
```

```js
import { play, reduced } from "./motion-kit.js";

document.querySelectorAll('.spark-upload').forEach((btn) => {
  const label = btn.querySelector('.su-label');
  const dots = [...btn.querySelectorAll('.su-sparks i')];
  btn.addEventListener('click', () => {
    btn.dataset.done = 'false';
    void btn.offsetWidth;
    btn.dataset.done = 'true';
    label.textContent = '已上传 · 画册原稿.pdf';
    if (reduced()) return;
    dots.forEach((dot) => {
      play(dot, [
        { opacity: 0, transform: `rotate(${dot.style.getPropertyValue('--a')}) translateY(-8px) scale(.4)` },
        { opacity: 1, transform: `rotate(${dot.style.getPropertyValue('--a')}) translateY(-16px) scale(1)`, offset: .35 },
        { opacity: 0, transform: `rotate(${dot.style.getPropertyValue('--a')}) translateY(-22px) scale(.2)` },
      ], { feel: 'out', duration: 460, delay: 260 });
    });
  });
});
```

- **常见错法**：炸出几十颗红黄蓝绿的彩纸掉满全屏、持续两秒多；光点还没等对勾画出来就已经先炸完。
- **减少动态效果**：圆环与对勾直接显示为完成态，不播描边与星光散开。
- **检查**：`--action "click:.spark-upload"`。逐帧图里圆环先顺时针走满，接着中央画出对勾，对勾落笔瞬间外围散开 6 颗细小青绿光点并迅速消散。
