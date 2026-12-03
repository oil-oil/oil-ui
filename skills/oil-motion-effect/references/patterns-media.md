# 媒体与播放器动效

主入口：[patterns.md](patterns.md)。

## 目录

- [什么时候用 / 什么时候不该用](#什么时候用--什么时候不该用)
- [播放器控件](#播放器控件)
- [图片查看器](#图片查看器)
- [视频封面到播放](#视频封面到播放)

## 什么时候用 / 什么时候不该用

- **什么时候用**：音频/播客/视频播放条、作品集与社交帖子的图片放大细看、课程或产品演示视频从封面图原地切入播放态时使用。
- **什么时候不该用**：纯装饰用的无声背景循环小视频不加复杂播放控件变形；缩略图本来就已经占满宽度的单列长图无需再做一套弹窗查看器；列表中同时有十几个音频条时，只给当前正在播放的那一条激活波形与进度跟手。

## 播放器控件

- **目的**：反馈和来路。播放三角形与暂停双竖线在同一个按钮内接力变形，拖动或悬停进度条时轨道微微加粗、圆钮浮出并在松手时干脆吸附到位。
- **手感**：播放/暂停图标切换与进度条加粗用 `snap`；拖拽进度时 `transition: none` 零延迟跟手。
- **做法**：播放与暂停图标放在同一个 `28×28` 按钮内，点击时旧态缩至 `0.84` 并顺时针微转 `12deg` 淡出，新态从 `-12deg` 转正放大到 `1`（`--spring-snap`）。进度条轨道平时高 `4px`、圆钮缩在 `scale: 0.7; opacity: 0`；按下或悬停拖动时轨道升至 `6px`，圆钮用 `snap` 弹至 `scale: 1`，填充层用 `scaleX(var(--p))`（`transform-origin: left center`）推进，时间读数锁定 `tabular-nums`。
- **代码**：

```html
<div class="media-ctrl" data-playing="false" data-scrub="false" style="--p:0.32">
  <button class="mc-play" type="button" aria-label="播放或暂停">
    <span class="mc-ico is-play">▶</span>
    <span class="mc-ico is-pause" aria-hidden="true">❚❚</span>
  </button>
  <div class="mc-bar" role="slider" aria-label="播放进度" aria-valuenow="32" tabindex="0">
    <div class="mc-track"><span class="mc-fill"></span></div>
    <span class="mc-thumb"></span>
  </div>
  <span class="mc-time">01:18</span>
  <button class="mc-seek" type="button">拖动吸附进度</button>
</div>
```

```css
.media-ctrl { display: flex; align-items: center; gap: 10px; width: 320px; padding: 10px 12px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; font-variant-numeric: tabular-nums; }
.mc-play { position: relative; display: grid; place-items: center; width: 32px; height: 32px; border: 0; border-radius: 50%; background: #18181b; color: #fff; cursor: pointer; transition: scale 100ms var(--ease-out); }
.mc-play:active { scale: 0.92; }
.mc-ico { grid-area: 1 / 1; font-size: 11px; transition: scale var(--spring-snap-duration) var(--spring-snap), rotate var(--spring-snap-duration) var(--spring-snap), opacity 130ms var(--ease-out); }
.mc-ico.is-pause { opacity: 0; scale: 0.82; rotate: -14deg; }
.media-ctrl[data-playing="true"] .mc-ico.is-play { opacity: 0; scale: 0.82; rotate: 14deg; }
.media-ctrl[data-playing="true"] .mc-ico.is-pause { opacity: 1; scale: 1; rotate: 0deg; }
.mc-bar { position: relative; flex: 1; height: 20px; display: flex; align-items: center; cursor: pointer; }
.mc-track { width: 100%; height: 4px; border-radius: 99px; background: #e4e4e7; overflow: hidden; transition: scale var(--spring-snap-duration) var(--spring-snap); }
.mc-fill { display: block; width: 100%; height: 100%; background: #18181b; transform-origin: left center; scale: var(--p, 0.32) 1; transition: scale var(--spring-snap-duration) var(--spring-snap); }
.mc-thumb { position: absolute; left: calc(var(--p, 0.32) * 100%); width: 12px; height: 12px; margin-left: -6px; border-radius: 50%; background: #18181b; box-shadow: 0 0 0 2px #fff, 0 2px 6px rgba(0,0,0,.25); scale: 0.75; opacity: 0; transition: left var(--spring-snap-duration) var(--spring-snap), scale var(--spring-snap-duration) var(--spring-snap), opacity 140ms var(--ease-out); }
.media-ctrl[data-scrub="true"] .mc-track { scale: 1 1.4; }
.mc-bar:hover .mc-thumb, .media-ctrl[data-scrub="true"] .mc-thumb { scale: 1; opacity: 1; }
.mc-time { font-size: 12px; color: #52525b; }
.mc-seek { padding: 5px 9px; border: 1px solid #d4d4d8; border-radius: 7px; background: #fafafa; font: inherit; font-size: 11px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.mc-seek:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .mc-ico, .mc-track, .mc-fill, .mc-thumb { rotate: 0deg !important; scale: 1 !important; transition: none; } .mc-fill { scale: var(--p, 0.32) 1 !important; } }
```

```js
import { press } from "./motion-kit.js";

document.querySelectorAll('.media-ctrl').forEach((ctrl) => {
  const playBtn = ctrl.querySelector('.mc-play');
  const time = ctrl.querySelector('.mc-time');
  press(playBtn, { scale: 0.92 });
  playBtn.addEventListener('click', () => {
    ctrl.dataset.playing = ctrl.dataset.playing !== 'true';
  });
  ctrl.querySelector('.mc-seek').addEventListener('click', () => {
    const next = ctrl.dataset.scrub !== 'true';
    ctrl.dataset.scrub = next;
    ctrl.style.setProperty('--p', next ? '0.68' : '0.32');
    time.textContent = next ? '02:46' : '01:18';
  });
});
```

- **常见错法**：拖动进度条时还挂着 `300ms ease` 过渡，圆钮远远落在手指后面；播放和暂停切换时按钮外框宽高跟着忽大忽小。
- **减少动态效果**：播放/暂停图标与进度位置直接切换，不做旋转变形与圆钮缩放。
- **检查**：`--action "click:.mc-play" --action "click:.mc-seek"`。逐帧图里播放图标顺滑接力为双竖线，点击进度吸附时轨道加粗、圆钮浮出并干脆落位。

## 图片查看器

- **目的**：来路和反馈。双击哪处就以哪处为焦点放大细看；往下拖拽关闭时背景遮罩随下滑距离同步退淡，松手后图片原路缩回原位缩略图槽位，不是原地淡出消失。
- **手感**：双击焦点放大与松手缩回原位均用 `glide`；跟手下拉阶段直接写位移，不加过渡。
- **做法**：双击时把 `transform-origin` 设到双击的那一点再放大到 `1.65x`，那一点就钉在原地。下滑关闭交给 `drag()`：图片随手指下移，同时按 `1 - Math.min(0.35, dy / 420)` 缩小，遮罩透明度按 `1 - dy / 260` 同步变淡；松手时按速度投射出去的落点超过 `64px`（拖得不远但向下一甩也算）就关闭，用 `flip()` 把大图从此刻的位置缩回列表里原缩略图的槽位，否则弹回原位。放大状态下不接下滑关闭。两个按钮是双击和下滑的等价入口。
- **代码**：

```html
<div class="img-viewer" data-mode="open">
  <div class="iv-stage">
    <div class="iv-thumb-row">
      <span class="iv-origin-thumb"></span>
      <span class="iv-origin-meta">原位缩略图 · 池畔手记</span>
    </div>
    <div class="iv-overlay">
      <div class="iv-photo"><span>双击放大 · 下滑关闭</span></div>
    </div>
  </div>
  <div class="iv-actions">
    <button class="iv-zoom-btn" type="button">放大 / 还原</button>
    <button class="iv-dismiss-btn" type="button">关闭 / 打开</button>
  </div>
</div>
```

```css
.img-viewer { width: 310px; }
.iv-stage { position: relative; height: 158px; margin-bottom: 10px; border: 1px solid #e4e4e7; border-radius: 12px; background: #faf8f1; overflow: hidden; }
.iv-thumb-row { display: flex; align-items: center; gap: 10px; padding: 14px; }
.iv-origin-thumb { width: 88px; height: 62px; border-radius: 8px; background: linear-gradient(135deg, #3e5a4b, #1f2a24); flex-shrink: 0; }
.iv-origin-meta { font-size: 12.5px; color: #52525b; }
.iv-overlay { position: absolute; inset: 0; background: rgba(24,24,27, calc(.82 * var(--dim, 1))); display: grid; place-items: center; transition: background-color 240ms var(--ease-out); }
.iv-photo { width: 168px; height: 112px; border-radius: 10px; background: radial-gradient(circle at 68% 36%, #c8a97e 0%, #3e5a4b 52%, #1f2a24 100%); color: #faf8f1; font-size: 12px; display: grid; place-items: center; transform-origin: 68% 36%; scale: 1; cursor: grab; user-select: none; touch-action: none; transition: scale var(--spring-glide-duration) var(--spring-glide); }
.img-viewer.is-live .iv-overlay, .img-viewer.is-live .iv-photo { transition: none; } /* 手指在屏幕上：遮罩和大小直接跟着走 */
.img-viewer[data-mode="zoom"] .iv-photo { scale: 1.65; cursor: zoom-out; pointer-events: none; }
.img-viewer[data-mode="closed"] .iv-overlay { background: rgba(24,24,27,0); pointer-events: none; }
.img-viewer[data-mode="closed"] .iv-photo { position: absolute; left: 14px; top: 14px; width: 88px; height: 62px; border-radius: 8px; color: transparent; }
.iv-actions { display: flex; gap: 8px; }
.iv-actions button { padding: 7px 12px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; font-size: 12px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.iv-actions button:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .iv-photo, .iv-overlay { transition: none; } }
```

```js
import { drag, flip, measure } from "./motion-kit.js";

document.querySelectorAll('.img-viewer').forEach((box) => {
  const photo = box.querySelector('.iv-photo');
  const overlay = box.querySelector('.iv-overlay');
  const DISMISS = 64;
  let closing = false;
  // 换状态时图片的位置和大小会变：先量下现在的样子，换完再从那里过渡过去
  const setMode = (mode) => {
    const first = measure(photo);
    photo.style.translate = photo.style.scale = '';
    box.style.removeProperty('--dim');
    box.dataset.mode = mode;
    flip(photo, first, { feel: 'glide' });
  };
  drag(photo, {
    axis: 'y', min: 0, max: 140,
    onMove: (dy) => {
      const d = Math.max(0, dy);
      photo.style.scale = String(1 - Math.min(0.35, d / 420));
      box.style.setProperty('--dim', String(Math.max(0, 1 - d / 260)));
    },
    onRelease: ({ pos, projected }) => {
      closing = projected > DISMISS;
      return closing ? pos : 0; // 要关闭就停在原地，交给下面缩回缩略图；否则弹回
    },
    onSettle: () => {
      box.classList.remove('is-live');
      if (closing) { closing = false; setMode('closed'); }
    },
  });
  photo.addEventListener('pointerdown', () => box.classList.add('is-live'));
  overlay.addEventListener('dblclick', (e) => {
    if (box.dataset.mode === 'closed') return;
    if (box.dataset.mode === 'open') {
      const r = photo.getBoundingClientRect();
      photo.style.transformOrigin = `${e.clientX - r.left}px ${e.clientY - r.top}px`; // 双击哪里，哪里不动
    }
    box.dataset.mode = box.dataset.mode === 'zoom' ? 'open' : 'zoom';
  });
  box.querySelector('.iv-zoom-btn').addEventListener('click', () => {
    if (box.dataset.mode === 'closed') { setMode('open'); return; }
    box.dataset.mode = box.dataset.mode === 'zoom' ? 'open' : 'zoom';
  });
  box.querySelector('.iv-dismiss-btn').addEventListener('click', () => setMode(box.dataset.mode === 'closed' ? 'open' : 'closed'));
});
```

- **常见错法**：双击无论点哪里都死板地往画面正中央放大；关闭时黑底遮罩直到最后一毫秒才突然消失，大图在屏幕中间直接淡出，看不出缩回了哪张缩略图；下滑关闭只看拖了多远，向下一甩却被弹回去；只有按钮能关，手指拖不动。
- **减少动态效果**：跟手下拉保留；放大倍率与关闭返回直接切换，不播缩放与飞行轨迹。
- **检查**：`--action "click:.iv-zoom-btn" --action "click:.iv-zoom-btn" --action "click:.iv-dismiss-btn"`。逐帧图里图片围绕右上焦点平滑拉近再还原，点关闭时遮罩退淡且图片缩向左侧原缩略图。用手再确认：双击图片的左下角，左下角不动；往下拖时遮罩跟着变淡，轻轻一甩就关闭，拖一点慢慢松手弹回。

## 视频封面到播放

- **目的**：来路。点下视频封面上的播放按钮时，封面容器本身直接扩展成播放器舞台，播放按钮顺势化开，控制栏从底边浮现，不弹新窗口、不闪黑屏。
- **手感**：封面容器展开成播放器用 `glide`；顶部标题与底部控制栏晚 `60ms` 用 `enter`（`out`）浮现。
- **做法**：列表态与播放态共用同一个舞台或用 `flip(player, cover, { feel: 'glide' })` 从封面实测矩形插值到播放器矩形。点击时，中央圆形播放钮放大 `1.08` 倍并淡出，容器外框从紧凑封面撑开为 `16:9` 播放画幅，底部进度控制条晚 `60ms` 从下方 `8px` 滑入。收起时控制条先隐藏，播放器缩回封面原位。
- **代码**：

```html
<div class="vid-expand" data-playing="false">
  <div class="ve-stage">
    <button class="ve-cover" type="button">
      <span class="ve-play-pill">▶ 播放样片 · 01:42</span>
    </button>
    <div class="ve-player" hidden>
      <div class="ve-canvas"><strong>正在播放 · 器物釉色微距实录</strong></div>
      <div class="ve-bar">
        <span>❚❚ 00:14 / 01:42</span>
        <button class="ve-fold" type="button">收起回封面</button>
      </div>
    </div>
  </div>
</div>
```

```css
.vid-expand { width: 310px; }
.ve-stage { position: relative; height: 162px; padding: 12px; border: 1px solid #e4e4e7; border-radius: 14px; background: #faf8f1; overflow: hidden; }
.ve-cover { display: flex; align-items: flex-end; width: 176px; height: 104px; padding: 10px 12px; border: 0; border-radius: 10px; background: linear-gradient(135deg, #3e5a4b, #18221e); color: #faf8f1; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out), box-shadow 180ms var(--ease-out); }
.ve-cover:hover { box-shadow: 0 10px 22px -10px rgba(24,34,30,.45); }
.ve-cover:active { scale: 0.97; }
.ve-play-pill { padding: 4px 10px; border-radius: 999px; background: rgba(250,248,241,.92); color: #1f2a24; font-size: 11.5px; font-weight: 600; }
.ve-player { position: absolute; inset: 8px; border-radius: 11px; background: #141c18; color: #faf8f1; overflow: hidden; display: flex; flex-direction: column; justify-content: space-between; }
.ve-player[hidden] { display: none; }
.ve-canvas { flex: 1; display: grid; place-items: center; font-size: 13px; background: radial-gradient(circle at 50% 40%, #3e5a4b 0%, #141c18 75%); }
.ve-bar { display: flex; align-items: center; justify-content: space-between; padding: 8px 12px; background: rgba(0,0,0,.38); font-size: 11.5px; font-variant-numeric: tabular-nums; }
.ve-fold { padding: 4px 9px; border: 0; border-radius: 6px; background: rgba(255,255,255,.16); color: #fff; font: inherit; font-size: 11px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ve-fold:active { scale: 0.95; }
```

```js
import { enter, flip } from "./motion-kit.js";

document.querySelectorAll('.vid-expand').forEach((box) => {
  const cover = box.querySelector('.ve-cover');
  const player = box.querySelector('.ve-player');
  const bar = box.querySelector('.ve-bar');

  cover.addEventListener('click', () => {
    box.dataset.playing = 'true';
    player.hidden = false;
    flip(player, cover, { feel: 'glide' });
    enter(bar, { from: 'up', distance: 8, feel: 'out', delay: 60 });
  });

  box.querySelector('.ve-fold').addEventListener('click', () => {
    box.dataset.playing = 'false';
    flip(cover, player, { feel: 'glide' });
    player.hidden = true;
  });
});
```

- **常见错法**：点封面后封面留在原地不动，另外从屏幕中心 `scale(0)` 炸出一个黑底视频框；视频还没开始播先把页面闪白一帧。
- **减少动态效果**：封面与播放器直接原位切换，不播外框撑开变形。
- **检查**：`--action "click:.ve-cover" --action "click:.ve-fold"`。逐帧图里紧凑封面从原位置连续扩展为宽幅播放器，底部控制栏紧随浮现，点收起时原路缩回封面大小。
