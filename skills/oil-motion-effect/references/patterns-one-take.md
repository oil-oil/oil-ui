# 一镜到底

主入口：[patterns.md](patterns.md)。

## 目录

- [怎么做一镜到底](#怎么做一镜到底)
- [组件内的一镜到底](#组件内的一镜到底)
- [搜索：按钮长成输入框再长成结果面板](#搜索按钮长成输入框再长成结果面板)
- [上传：文件块落成一行，进度条收成对勾](#上传文件块落成一行进度条收成对勾)
- [滚动驱动的购物一镜到底](#滚动驱动的购物一镜到底)
- [点击驱动的列表到详情再到全屏](#点击驱动的列表到详情再到全屏)
- [跨页的视图过渡一镜到底](#跨页的视图过渡一镜到底)

## 怎么做一镜到底

一镜到底不是把四五个页面拼在一起淡入淡出，而是让用户觉得镜头从头到尾没有切过一次。动手前守住七件事：

1. **一个主体贯穿全程**：选定那件从头走到尾的核心视觉主体（如被挑中的那张商品图、作品封面）。列表原位里的图片设为 `visibility: hidden`，真正移动的是舞台顶层唯一的一块浮层节点 `.ot-float`；从列表到详情再到购物袋，始终是这同一个 DOM 节点在变尺寸和位置，不换节点、不做新旧两张图交叉淡化。
2. **量出各关键状态的矩形并逐帧插值**：在初始化和 `resize` 时，先把会动的抽屉或浮层临时归位，用 `getBoundingClientRect()` 量出主体在每一幕的目标槽位矩形（网格缩略图 `K0`、详情主图 `K1`、购物袋圆缩略图 `K2`、结算按钮 `CO`），换算为舞台内的未缩放坐标 `{ x, y, w, h }`。渲染时按分段进度 `seg(p, a, b)` 对坐标与圆角 `borderRadius` 逐帧线性插值（`lerp`）。如果目标槽位所在的购物袋抽屉自己正在从右侧滑入，插值终点要加上抽屉当时的水平位移 `(1 - drawerIn) * 抽屉宽`，图片才能严丝合缝落进槽位。
3. **滚动驱动 + 惯性跟随**：外层区域给足滚动行程（如 `height: 420vh`），内层舞台 `position: sticky; top: 0; height: 100vh` 粘在视口中央。`scroll` 事件只更新目标进度 `target`（`0` 到 `1`），在 `requestAnimationFrame` 循环里用 `current += (target - current) * 0.16` 做阻尼跟随，差值小于 `0.0005` 时停表；就算用户拨的是咔哒一格一格的机械滚轮，镜头也是顺滑推进的。
4. **背景用遮罩整体退后，而不是让文字半透明**：当购物袋抽屉或前景层滑入时，在底层界面上方铺一层与页面纸底同色（如 `#faf8f1`）的遮罩 `.ot-scrim`，把遮罩透明度推到 `0.72`，让背后的图文整体退进一层薄雾里；不要直接把背后文字和图片的 `opacity` 改成 `0.3`，否则笔画透出底纹会显得脏乱。
5. **按钮长成下一页**：最后一幕从「去结算」按钮切到「订单已提交」完成页时，让完成页铺满舞台，用 `clip-path: inset(上 右 下 左 round 圆角)` 从结算按钮的精确矩形 `CO` 和胶囊圆角（`24px`）插值展开到整屏（`0 0 0 0 round 14px`）。视觉上就是那颗绿色按钮自己长成了整张完成页。
6. **全程可倒放**：所有元素的位移、尺寸、圆角、遮罩透明度、SVG 描边（`stroke-dashoffset`）和章节字幕都写成进度 `p` 的纯函数 `render(p)`，中途不绑一次性定时器或不可逆的布尔锁；用户往回滚或点后退时，`p` 减小，镜头原路退回。
7. **减少动态效果时停在关键帧**：当 `matchMedia('(prefers-reduced-motion: reduce)').matches` 为真时，外层高度改回 `auto`，不挂滚动监听，直接调用一次 `render(0.45)` 停在信息最完整的详情那一帧；点击驱动的一镜到底则直接切到目标状态。

## 组件内的一镜到底

一镜到底不只用于整页转场。组件里的每一次状态变化，也按同一条规则做：

1. **新东西从旧东西变来。** 画面上新出现的元素，必须由屏幕上已有的元素变形而来，或从触发它的位置长出来；不允许凭空淡入一个新面板、新图标、新状态。
2. **同一个表面一路变到底。** 按钮、输入框、结果面板、完成标记，如果在用户眼里是“同一件事的不同阶段”，就用同一个元素改变尺寸、圆角、颜色，而不是隐藏一个、显示另一个。
3. **先腾出位置，再放东西进去。** 要插入的内容先让周围元素顺势让位（高度从 0 撑开），再让内容落进这个位置。
4. **尺寸变化用裁切或尺寸过渡，不用缩放。** 缩放会把圆角和文字一起拉变形；要把一块区域收成一个圆或一条线，用 `clip-path: inset(... round ...)` 或直接过渡宽高（小元素）。
5. **离开沿原路退回，而且更快。** 收起时按展开的逆序：先收矮再收窄，颜色变化等形状收完再变。

检查时，逐帧图里每一帧都问一句：这一帧里的每个东西，上一帧在哪里？答不上来的那个，就是“换”出来的，要改成“变”出来的。一镜到底的三种接缝（尺度穿透、遮挡转场、形状匹配）与停帧阅读规则见 [principles.md](principles.md#滚动叙事与按材质出场)。

## 搜索：按钮长成输入框再长成结果面板

- **目的**：来路和引导。从点下搜索按钮到挑中结果更新主图，始终是右上角那块表面在长宽、长高、收拢，选中的缩略图直接飞向主图槽位长成大图。
- **手感**：表面宽高与圆角展开、放大镜滑移、结果行浮现用 `glide`；高亮滑块换位用 `snap`；缩略图飞向主图用 `flow`；收起先收矮（`200ms --ease-exit`）再延迟 `90ms` 收窄（`240ms --ease-exit`）。
- **做法**：右上角 `.surface` 锚定 `right: 18px; top: 47px`，初始是 `36×36`、圆角 `18px` 的圆形按钮。第一步点开输入框（`data-field="true"`）：同一个 `.surface` 向左拉宽到 `300px`，放大镜 `.lens` 滑到左侧，输入区晚 `120ms` 淡入；尺寸变化直接过渡宽高与圆角（收拢成圆或展开面板要用宽高或 `clip-path`，用 `scale` 会把圆角拉方）。第二步出结果（`data-open="true"`）：同一个 `.surface` 向下长高到 `228px`、圆角变为 `14px`、背景变白并浮现阴影，分隔线 `.rule` 从中心向两侧画出，结果行从输入框下沿以 `35ms` 间隔逐行落位，底层页面铺一层 `#faf8f1` 纸色遮罩 `.dim`（`opacity: 0.55`）整体退后，当前项底色是一块独立的滑块 `.hl`。第三步选中结果：缩略图用 `flip()` 飞到页面 `.hero` 位置长成主图，同时面板设 `data-closing="true"` 按逆序先收矮再收窄回圆形按钮。
- **代码**：

```html
<div class="win-search" id="scene-search" data-field="false" data-open="false" data-closing="false">
  <div class="ws-top"><b>素材库</b><small>128 幅</small><button class="ws-demo-btn" type="button">演示搜索一镜到底</button></div>
  <div class="ws-content">
    <div class="ws-hero"><div class="img" style="background:linear-gradient(135deg,#5f7f6c,#22302a)"></div><span class="cap">晨雾池塘</span></div>
    <div class="ws-grid">
      <i style="background:linear-gradient(135deg,#7d9483,#31453b)"></i>
      <i style="background:linear-gradient(135deg,#a39887,#4a443b)"></i>
      <i style="background:linear-gradient(135deg,#6b7f82,#29383a)"></i>
      <i style="background:linear-gradient(135deg,#8d7e6a,#3d352b)"></i>
    </div>
  </div>
  <div class="ws-dim"></div>
  <div class="ws-surface">
    <span class="ws-lens"><svg viewBox="0 0 18 18"><circle cx="7.5" cy="7.5" r="5.2"/><path d="m11.5 11.5 4 4"/></svg></span>
    <div class="ws-field"><span class="q"></span><span class="caret"></span><span class="ph">搜索素材</span></div>
    <span class="ws-rule"></span>
    <span class="ws-hl"></span>
    <div class="ws-results">
      <div class="ws-row" data-idx="0"><i style="background:linear-gradient(135deg,#5f7f6c,#22302a)"></i><b>晨雾池塘</b><small>油画 · 风景</small></div>
      <div class="ws-row" data-idx="1"><i style="background:linear-gradient(135deg,#4b606e,#1f2b33)"></i><b>暮色渡口</b><small>油画 · 水岸</small></div>
      <div class="ws-row" data-idx="2"><i style="background:linear-gradient(135deg,#7d9483,#31453b)"></i><b>睡莲水面</b><small>油画 · 局部</small></div>
    </div>
  </div>
  <span class="ws-fly" aria-hidden="true"></span>
</div>
```

```css
.win-search { position: relative; width: 360px; height: 270px; border-radius: 12px; overflow: hidden; background: #fff; border: 1px solid #e6e3da; }
.ws-top { height: 48px; display: flex; align-items: center; gap: 8px; padding: 0 16px; border-bottom: 1px solid #efede6; }
.ws-top b { font: 600 15px/1 "Songti SC", Georgia, serif; }
.ws-top small { color: #8a918b; font-size: 12px; }
.ws-demo-btn { position: absolute; left: 16px; bottom: 10px; z-index: 7; padding: 5px 10px; border: 0; border-radius: 999px; background: #1f2a24; color: #fff; font: inherit; font-size: 11px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ws-demo-btn:active { scale: 0.96; }
.ws-content { padding: 14px 16px; }
.ws-hero { position: relative; height: 118px; border-radius: 10px; overflow: hidden; background: #efede6; }
.ws-hero .img { position: absolute; inset: 0; }
.ws-hero .cap { position: absolute; left: 10px; bottom: 10px; padding: 3px 9px; border-radius: 999px; background: rgba(255,255,255,.9); font-size: 11px; font-weight: 600; }
.ws-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 10px; }
.ws-grid i { height: 48px; border-radius: 7px; }
.ws-dim { position: absolute; inset: 48px 0 0 0; background: #faf8f1; opacity: 0; pointer-events: none; transition: opacity 220ms var(--ease-out); }
.win-search[data-open="true"] .ws-dim { opacity: .58; }
.ws-surface { position: absolute; z-index: 5; right: 14px; top: 6px; width: 36px; height: 36px; border-radius: 18px; background: #f2f1ec; overflow: hidden; cursor: pointer; transition: width var(--spring-glide-duration) var(--spring-glide), height var(--spring-glide-duration) var(--spring-glide), border-radius var(--spring-glide-duration) var(--spring-glide), background-color 200ms var(--ease-out), box-shadow 240ms var(--ease-out); }
.win-search[data-field="true"] .ws-surface { width: 250px; }
.win-search[data-open="true"] .ws-surface { height: 180px; border-radius: 14px; background: #fff; box-shadow: 0 0 0 1px rgba(31,41,38,.08), 0 18px 36px -16px rgba(25,32,28,.38); }
.ws-lens { position: absolute; left: 9px; top: 9px; width: 18px; height: 18px; transition: translate var(--spring-glide-duration) var(--spring-glide); }
.win-search[data-field="true"] .ws-lens { translate: 4px 0; }
.ws-lens svg { width: 18px; height: 18px; fill: none; stroke: #1f2a24; stroke-width: 1.8; stroke-linecap: round; }
.ws-field { position: absolute; left: 36px; right: 12px; top: 0; height: 36px; display: flex; align-items: center; font-size: 13px; white-space: nowrap; opacity: 0; transition: opacity 160ms var(--ease-out); }
.win-search[data-field="true"] .ws-field { opacity: 1; transition-delay: 120ms; }
.ws-field .ph { color: #a3a9a2; }
.ws-field .caret { width: 1.5px; height: 15px; margin-left: 1px; background: #3e5a4b; }
.ws-rule { position: absolute; left: 10px; right: 10px; top: 36px; height: 1px; background: #efede6; scale: 0 1; transition: scale 260ms var(--ease-out); }
.win-search[data-open="true"] .ws-rule { scale: 1 1; }
.ws-results { position: absolute; left: 6px; right: 6px; top: 42px; }
.ws-row { position: relative; display: flex; align-items: center; gap: 8px; height: 42px; padding: 0 8px; border-radius: 9px; opacity: 0; translate: 0 -10px; transition: opacity 200ms var(--ease-out), translate var(--spring-glide-duration) var(--spring-glide); }
.ws-row i { width: 28px; height: 28px; border-radius: 6px; flex-shrink: 0; }
.ws-row b { font-size: 12.5px; font-weight: 500; }
.ws-row small { margin-left: auto; color: #a3a9a2; font-size: 11px; }
.win-search[data-open="true"] .ws-row { opacity: 1; translate: 0 0; }
.win-search[data-open="true"] .ws-row:nth-child(2) { transition-delay: 35ms; }
.win-search[data-open="true"] .ws-row:nth-child(3) { transition-delay: 70ms; }
.ws-hl { position: absolute; left: 6px; right: 6px; top: 42px; height: 42px; border-radius: 9px; background: #f2f1ec; opacity: 0; translate: 0 calc(var(--i, 0) * 42px); transition: translate var(--spring-snap-duration) var(--spring-snap), opacity 160ms var(--ease-out); }
.win-search[data-open="true"] .ws-hl { opacity: 1; }
.win-search[data-closing="true"] .ws-surface { transition: height 200ms var(--ease-exit), width 240ms var(--ease-exit) 90ms, border-radius 200ms var(--ease-exit), background-color 140ms var(--ease-out) 190ms, box-shadow 160ms var(--ease-out); }
.win-search[data-closing="true"] .ws-row, .win-search[data-closing="true"] .ws-hl { transition: opacity 100ms var(--ease-exit), translate 140ms var(--ease-exit); transition-delay: 0ms !important; }
.win-search[data-closing="true"] .ws-field { transition-delay: 0ms; transition-duration: 100ms; }
.ws-fly { position: absolute; z-index: 9; left: 0; top: 0; border-radius: 10px; pointer-events: none; opacity: 0; }
@media (prefers-reduced-motion: reduce) { .ws-surface, .ws-lens, .ws-row, .ws-hl, .ws-rule { transition-property: opacity, background-color !important; } }
```

```js
import { enter, flip, play, reduced } from "./motion-kit.js";

document.querySelectorAll('.win-search').forEach((root) => {
  const q = root.querySelector('.q'), ph = root.querySelector('.ph');
  const hero = root.querySelector('.ws-hero'), heroImg = root.querySelector('.ws-hero .img'), heroCap = root.querySelector('.ws-hero .cap');
  const fly = root.querySelector('.ws-fly');

  function flyToHero(row) {
    const thumb = row.querySelector('i');
    const src = thumb.style.background;
    if (reduced()) {
      heroImg.style.background = src;
      heroCap.textContent = row.querySelector('b').textContent;
      return;
    }
    const winR = root.getBoundingClientRect(), from = thumb.getBoundingClientRect(), to = hero.getBoundingClientRect();
    fly.style.background = src;
    fly.style.opacity = '1';
    play(fly, [
      { left: `${from.left - winR.left}px`, top: `${from.top - winR.top}px`, width: `${from.width}px`, height: `${from.height}px`, borderRadius: '6px' },
      { left: `${to.left - winR.left}px`, top: `${to.top - winR.top}px`, width: `${to.width}px`, height: `${to.height}px`, borderRadius: '10px' },
    ], { feel: 'flow' }).then(() => {
      heroImg.style.background = src;
      heroCap.textContent = row.querySelector('b').textContent;
      enter(heroCap, { from: 'up', distance: 6, feel: 'out' });
      play(fly, [{ opacity: 1 }, { opacity: 0 }], { duration: 120 });
    });
  }

  function runSequence() {
    if (root.dataset.open === 'true') {
      const row = root.querySelector('.ws-row:nth-child(2)');
      root.style.setProperty('--i', '1');
      flyToHero(row);
      root.dataset.closing = 'true';
      root.dataset.open = 'false';
      setTimeout(() => { root.dataset.field = 'false'; }, 110);
      setTimeout(() => { root.dataset.closing = 'false'; q.textContent = ''; ph.style.display = ''; root.style.setProperty('--i', '0'); }, 420);
      return;
    }
    root.dataset.closing = 'false';
    root.dataset.field = 'true';
    setTimeout(() => {
      ph.style.display = 'none';
      q.textContent = '油画';
      root.dataset.open = 'true';
    }, 180);
  }

  root.querySelector('.ws-demo-btn').addEventListener('click', runSequence);
  root.querySelector('.ws-surface').addEventListener('click', runSequence);
});
```

- **常见错法**：点搜索按钮后把按钮 `display: none`、在旁边凭空淡入一个输入框，打字后又凭空淡入一个独立下拉框；收起时用 `scale` 缩放面板导致圆角被拉成扁方角。
- **减少动态效果**：表面尺寸直接切到位，只保留透明度与背景色变化；选中结果直接替换主图。
- **检查**：`--action "click:.ws-demo-btn" --action "click:.ws-demo-btn"`。逐帧图里每一帧的每个元素都能在上一帧找到来路：圆按钮向左拉长成输入框、向下长成结果面板，选中项缩略图连续放大落入主图，面板先收矮再收窄退回圆按钮。

## 上传：文件块落成一行，进度条收成对勾

- **目的**：来路和反馈。拖入的文件块自己变形落入列表新腾出的一行，行的底色就是进度条，走满后同一块底色向右收拢成圆并画出对勾。
- **手感**：列表腾出空行、文件块变形落位、满格底色收拢成圆均用 `glide`；完成圆环轻弹用 `pop`；百分比与完成信息上下接力用 `out` / `exit`。
- **做法**：文件拖入时列表边缘亮起虚线框（`data-over="true"`）；松手后（`data-landed="true"`）顶部 `.slot` 先用 `grid-template-rows: 0fr → 1fr` 让下方文件顺势让出位置，被拖的文件块 `.chip` 从带 `-3deg` 倾角的悬浮卡片直接插值宽高、圆角与坐标落进新行。新行的浅绿底色 `.fill` 就是进度条（`scale: 0 1 → 1 1` 非匀速推进）。走满 `100%` 时，**收拢成圆要用 `clip-path: inset(上 右 下 左 round 半径)`，用 `scale` 会把圆角拉方**：先把 `.fill` 定在满格 `scale: 1 1`，再用 `clip-path` 从整行一路裁到右端状态圆的位置并加深为 `#3e5a4b`，紧接着圆内画出对勾、百分比向上退场、「2.4 MB · 刚刚」从下方补位。
- **代码**：

```html
<div class="win-upload" id="scene-upload" data-over="false" data-landed="false">
  <div class="wu-top"><b>画稿</b><small>4 个文件</small><button class="wu-btn" type="button">拖入并上传文件</button></div>
  <div class="wu-list">
    <span class="wu-drop"></span>
    <div class="wu-slot"><div>
      <div class="wu-row new">
        <span class="fill"></span>
        <span class="thumb" style="background:linear-gradient(135deg,#5f7f6c,#22302a)"></span>
        <span class="name"><b>晨雾池塘.webp</b><small>上传到 画稿</small></span>
        <span class="pct">0%</span><span class="done">2.4 MB · 刚刚</span>
        <span class="status"><svg viewBox="0 0 22 22"><circle class="disc" cx="11" cy="11" r="10"/><circle cx="11" cy="11" r="10"/><path d="M6.5 11.3 9.6 14.2 15.5 8"/></svg></span>
      </div>
    </div></div>
    <div class="wu-row"><span class="thumb" style="background:linear-gradient(135deg,#7d9483,#31453b)"></span><span class="name"><b>雾青执壶.webp</b><small>周二</small></span><span class="meta">1.8 MB</span></div>
    <div class="wu-row"><span class="thumb" style="background:linear-gradient(135deg,#a39887,#4a443b)"></span><span class="name"><b>花园手记.webp</b><small>上周</small></span><span class="meta">3.1 MB</span></div>
  </div>
  <div class="wu-chip"><span class="thumb"></span><span><b>晨雾池塘.webp</b><small>2.4 MB</small></span></div>
</div>
```

```css
.win-upload { position: relative; width: 360px; height: 240px; border-radius: 12px; overflow: hidden; background: #fff; border: 1px solid #e6e3da; }
.wu-top { display: flex; align-items: center; gap: 8px; padding: 12px 16px 8px; }
.wu-top b { font: 600 15px/1 "Songti SC", Georgia, serif; }
.wu-top small { color: #8a918b; font-size: 12px; }
.wu-btn { margin-left: auto; padding: 5px 10px; border: 0; border-radius: 999px; background: #1f2a24; color: #fff; font: inherit; font-size: 11px; cursor: pointer; transition: scale 100ms var(--ease-out); }
.wu-btn:active { scale: 0.96; }
.wu-list { position: relative; margin: 0 12px; }
.wu-drop { position: absolute; inset: -4px 0; border-radius: 12px; border: 1.5px dashed transparent; background: transparent; transition: border-color 180ms var(--ease-out), background-color 180ms var(--ease-out); pointer-events: none; }
.win-upload[data-over="true"] .wu-drop { border-color: #9fb3a6; background: rgba(62,90,75,.05); }
.wu-slot { display: grid; grid-template-rows: 0fr; transition: grid-template-rows var(--spring-glide-duration) var(--spring-glide); }
.wu-slot > div { min-height: 0; overflow: hidden; }
.win-upload[data-landed="true"] .wu-slot { grid-template-rows: 1fr; }
.wu-row { position: relative; display: flex; align-items: center; gap: 10px; height: 50px; padding: 0 10px; border-radius: 10px; overflow: hidden; }
.wu-row + .wu-row, .wu-slot + .wu-row { border-top: 1px solid #f2f0ea; }
.wu-row .thumb { position: relative; z-index: 1; width: 32px; height: 32px; border-radius: 7px; flex-shrink: 0; }
.wu-row .name { position: relative; z-index: 1; }
.wu-row .name b { display: block; font-weight: 500; font-size: 12.5px; }
.wu-row .name small { color: #8a918b; font-size: 11px; }
.wu-row .meta { position: relative; z-index: 1; margin-left: auto; color: #8a918b; font-size: 11.5px; font-variant-numeric: tabular-nums; }
.wu-row.new .fill { position: absolute; inset: 0; border-radius: 10px; background: #e6ece6; transform-origin: 0 50%; scale: 0 1; }
.wu-row.new .status { position: relative; z-index: 1; margin-left: auto; width: 22px; height: 22px; }
.wu-row.new .status svg { width: 22px; height: 22px; fill: none; stroke-linecap: round; stroke-linejoin: round; }
.wu-row.new .status circle { stroke: #3e5a4b; stroke-width: 1.8; opacity: 0; transform-origin: center; }
.wu-row.new .status .disc { fill: #3e5a4b; stroke: none; opacity: 0; transform-origin: center; }
.wu-row.new .status path { stroke: #fff; stroke-width: 2; stroke-dasharray: 16; stroke-dashoffset: 16; }
.wu-row.new .pct, .wu-row.new .done { position: absolute; z-index: 1; right: 42px; top: 50%; translate: 0 -50%; font-size: 11.5px; color: #3c4840; font-variant-numeric: tabular-nums; }
.wu-row.new .done { color: #8a918b; opacity: 0; }
.wu-chip { position: absolute; z-index: 8; left: 0; top: 0; display: flex; align-items: center; gap: 8px; width: 180px; height: 46px; padding: 6px 10px 6px 6px; border-radius: 12px; background: #fff; box-shadow: 0 0 0 1px rgba(31,41,38,.08), 0 16px 32px -12px rgba(25,32,28,.42); rotate: -3deg; opacity: 0; pointer-events: none; }
.wu-chip .thumb { width: 32px; height: 32px; border-radius: 7px; background: linear-gradient(135deg,#5f7f6c,#22302a); }
.wu-chip b { font-weight: 500; font-size: 12px; }
.wu-chip small { display: block; color: #8a918b; font-size: 10.5px; }
@media (prefers-reduced-motion: reduce) { .wu-slot { transition: none; } }
```

```js
import { feel, play, reduced } from "./motion-kit.js";

document.querySelectorAll('.win-upload').forEach((root) => {
  const chip = root.querySelector('.wu-chip');
  const row = root.querySelector('.wu-row.new');
  const fill = row.querySelector('.fill'), pct = row.querySelector('.pct'), done = row.querySelector('.done');
  const disc = row.querySelector('.disc'), tick = row.querySelector('.status path'), statusSvg = row.querySelector('.status svg');
  const rel = (el) => { const w = root.getBoundingClientRect(), r = el.getBoundingClientRect(); return { x: r.left - w.left, y: r.top - w.top, w: r.width, h: r.height }; };

  function complete() {
    const s = rel(row.querySelector('.status')), r = rel(row);
    const left = s.x - r.x, top = s.y - r.y;
    const inset = `inset(${top}px ${r.w - left - s.w}px ${r.h - top - s.h}px ${left}px round ${s.w / 2}px)`;
    fill.getAnimations().forEach((a) => a.cancel());
    fill.style.scale = '1 1';
    // 收拢成圆要用 clip-path，用 scale 会把圆角拉方
    play(fill, [
      { clipPath: 'inset(0px 0px 0px 0px round 10px)', backgroundColor: '#e6ece6' },
      { clipPath: inset, backgroundColor: '#3e5a4b', offset: 0.7 },
      { clipPath: inset, backgroundColor: '#3e5a4b' },
    ], { feel: 'glide', duration: 460 }).then(() => {
      disc.style.opacity = '1';
      play(fill, [{ opacity: 1 }, { opacity: 0 }], { duration: 60 });
      play(statusSvg, [{ transform: 'scale(1)' }, { transform: 'scale(1.12)', offset: 0.4 }, { transform: 'scale(1)' }], { feel: 'pop' });
      tick.animate([{ strokeDashoffset: 16 }, { strokeDashoffset: 0 }], { duration: 260, easing: feel.out.easing, fill: 'forwards' });
    });
    play(pct, [{ opacity: 1, translate: '0 -50%' }, { opacity: 0, translate: '0 -90%' }], { feel: 'exit' });
    play(done, [{ opacity: 0, translate: '0 -10%' }, { opacity: 1, translate: '0 -50%' }], { feel: 'out', duration: 240, delay: 140 });
  }

  function progress() {
    const total = 650;
    fill.animate([{ scale: '0 1' }, { scale: '.46 1', offset: .3 }, { scale: '.54 1', offset: .48 }, { scale: '.92 1', offset: .82 }, { scale: '1 1' }], { duration: total, easing: 'linear', fill: 'forwards' });
    const t0 = performance.now();
    const step = () => {
      const k = Math.min(1, (performance.now() - t0) / total);
      pct.textContent = `${Math.round(k * 100)}%`;
      if (k < 1) row._raf = requestAnimationFrame(step); else complete();
    };
    row._raf = requestAnimationFrame(step);
  }

  root.querySelector('.wu-btn').addEventListener('click', () => {
    cancelAnimationFrame(row._raf);
    root.getAnimations({ subtree: true }).forEach((a) => a.cancel());
    Object.assign(root.dataset, { over: 'true', landed: 'false' });
    disc.style.opacity = '0'; fill.style.opacity = '1'; fill.style.clipPath = 'none'; fill.style.scale = '0 1';
    pct.style.opacity = '1'; done.style.opacity = '0'; pct.textContent = '0%';
    if (reduced()) {
      root.dataset.over = 'false'; root.dataset.landed = 'true';
      disc.style.opacity = '1'; tick.style.strokeDashoffset = '0'; pct.style.opacity = '0'; done.style.opacity = '1';
      return;
    }
    root.dataset.landed = 'true';
    root.dataset.over = 'false';
    setTimeout(() => {
      const target = rel(row);
      row.style.visibility = 'hidden';
      play(chip, [
        { translate: '150px 120px', width: '180px', height: '46px', rotate: '-3deg', borderRadius: '12px', opacity: 1 },
        { translate: `${target.x}px ${target.y}px`, width: `${target.w}px`, height: `${target.h}px`, rotate: '0deg', borderRadius: '10px', opacity: 1 },
      ], { feel: 'glide' }).then(() => {
        row.style.visibility = '';
        play(chip, [{ opacity: 1 }, { opacity: 0 }], { duration: 80 });
        progress();
      });
    }, 90);
  });
});
```

- **常见错法**：松手后悬浮文件块直接消失、列表顶上突然硬插一行；进度条走满后把进度条隐藏、在右边凭空淡入一枚绿色对勾；用 `scaleX` 把整行进度条缩成右端圆点，导致圆角被挤压成方角。
- **减少动态效果**：列表直接展开新行并显示完成圆标与「2.4 MB · 刚刚」，不播拖拽落位与裁切收拢。
- **检查**：`--action "click:.wu-btn"`，并配 `--timeline 1600@.win-upload` 查看逐帧图。列表先往下让出空位，悬浮卡片落入成行，浅绿进度底色走满后从左向右以圆形裁切收拢到右端圆标，对勾随即画出。

## 滚动驱动的购物一镜到底

- **目的**：来路和品牌。滚动推动一个镜头从商品列表挑中器物、放大成详情、收进滑入的购物袋，再到结算按钮长成完成页，全程不切镜头且可随时倒放。
- **手感**：滚动进度带 `0.16` 惯性跟随；各章节分段用三次缓入缓出 `ease(t)` 与三次减速 `out(t)` 插值。
- **做法**：外层 `420vh`，内层 `sticky` 舞台 `1040×620`（按视口等比缩放）。进度 `p` 分四幕：`0–0.18` 选中项上浮 `8px` 并加深阴影；`0.18–0.40` 浮层图片从网格槽位 `K0` 插值放大到详情大图 `K1`（圆角 `8px → 12px`），其余商品按离选中项的距离错峰下移淡出，右侧详情文字依次从 `24px` 滑入；`0.46–0.70` 加入按钮轻压，`#faf8f1` 纸色遮罩推到 `0.72` 让详情整体退后，右侧购物袋抽屉滑入，同时浮层图片沿向上拱起 `70px` 的正弦弧线从 `K1` 缩成圆形飞进抽屉里的缩略图 `K2`，袋子角标在到达瞬间弹至 `1.25` 倍并由 `1` 变 `2`；`0.76–0.97` 完成页用 `clip-path: inset(...)` 从结算按钮 `CO` 长成整屏，圆环与对勾随 `stroke-dashoffset` 画出。
- **代码**：

```html
<section class="ot" id="onetake">
  <div class="ot-sticky">
    <div class="ot-frame">
      <div class="ot-screen">
        <div class="ot-top"><span class="ot-brand">暮色器物</span><nav class="ot-nav"><span>新品</span><span>器皿</span><span>茶具</span></nav>
          <span class="ot-bag"><svg viewBox="0 0 20 20"><path d="M4 7h12l-1 10H5L4 7Z"/><path d="M7.5 7V5.5a2.5 2.5 0 0 1 5 0V7"/></svg><span class="ot-badge">1</span></span></div>
        <div class="ot-grid">
          <div class="ot-item"><div class="img" style="background:#d6d3c9"></div><h5>暮色陶瓶</h5><p>¥ 320</p></div>
          <div class="ot-item is-pick"><div class="img" id="k0"></div><h5>雾青执壶</h5><p>¥ 268</p></div>
          <div class="ot-item"><div class="img" style="background:#cbd2c9"></div><h5>手札茶盏</h5><p>¥ 128</p></div>
          <div class="ot-item"><div class="img" style="background:#ddd8ce"></div><h5>画室小碟</h5><p>¥ 96</p></div>
          <div class="ot-item"><div class="img" style="background:#c7cfc8"></div><h5>晨雾公道杯</h5><p>¥ 158</p></div>
          <div class="ot-item"><div class="img" style="background:#d2cec4"></div><h5>池畔花器</h5><p>¥ 240</p></div>
        </div>
        <div class="ot-detail"><span class="cat">茶具 · 手作</span><h3>雾青执壶</h3><p class="desc">手拉坯，青瓷釉，壶身留着窑火的流痕。480ml，适合两三人慢慢喝。</p><p class="price">¥ 268</p><button class="add" type="button">加入购物袋</button></div>
        <div class="ot-scrim" aria-hidden="true"></div>
        <aside class="ot-drawer"><h4>购物袋</h4><div class="ot-row"><span class="thumb" id="k2"></span><span><b>雾青执壶</b><small>× 1</small></span><span class="p">¥ 268</span></div>
          <div class="ot-total"><span>合计</span><b>¥ 268</b></div><button class="ot-checkout" type="button">去结算</button></aside>
        <div class="ot-done"><div><svg viewBox="0 0 80 80"><circle cx="40" cy="40" r="35"/><path d="M25 41 35 51 56 30"/></svg><h3>订单已提交</h3><p>预计三天内送达</p></div></div>
        <span class="ot-float" aria-hidden="true"></span>
      </div>
      <div class="ot-caption" aria-live="polite"><span>在列表里挑中一件</span><span>它放大成详情</span><span>收进购物袋</span><span>一路走到下单完成</span></div>
    </div>
  </div>
</section>
```

```css
.ot { position: relative; height: 420vh; }
.ot-sticky { position: sticky; top: 0; height: 100vh; display: grid; place-items: center; overflow: hidden; }
.ot-frame { position: relative; width: 1040px; height: 620px; transform-origin: center; }
.ot-screen { position: absolute; inset: 0; overflow: hidden; border-radius: 14px; background: #fff; box-shadow: 0 2px 6px rgba(31,41,38,.06), 0 40px 90px -40px rgba(31,41,38,.5); }
.ot-caption { position: absolute; left: 0; right: 0; bottom: -64px; height: 30px; text-align: center; font: 500 22px/30px "Songti SC", "STSong", Georgia, serif; color: #1f2a24; }
.ot-caption span { position: absolute; inset: 0; opacity: 0; }
.ot-top { position: absolute; left: 0; right: 0; top: 0; height: 56px; display: flex; align-items: center; gap: 26px; padding: 0 28px; border-bottom: 1px solid #efede6; background: #fff; z-index: 3; }
.ot-brand { font: 500 17px/1 "Songti SC", "STSong", Georgia, serif; }
.ot-nav { display: flex; gap: 18px; font-size: 13px; color: #8a918b; }
.ot-bag { position: relative; margin-left: auto; width: 26px; height: 26px; display: grid; place-items: center; }
.ot-bag svg { width: 20px; height: 20px; fill: none; stroke: #1f2a24; stroke-width: 1.6; stroke-linejoin: round; }
.ot-badge { position: absolute; top: -4px; right: -7px; width: 16px; height: 16px; border-radius: 50%; background: #3e5a4b; color: #fff; font-size: 10px; font-weight: 600; line-height: 16px; text-align: center; }
.ot-grid { position: absolute; left: 28px; right: 28px; top: 84px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 34px 28px; }
.ot-item .img { height: 176px; border-radius: 8px; background-size: cover; background-position: center; }
.ot-item h5 { margin: 12px 0 2px; font: 500 16px/1.3 "Songti SC", "STSong", Georgia, serif; }
.ot-item p { margin: 0; font-size: 13px; color: #8a918b; }
.ot-item.is-pick .img { visibility: hidden; }
.ot-detail { position: absolute; left: 560px; top: 120px; width: 420px; }
.ot-detail .cat { font-size: 12px; color: #8a918b; letter-spacing: .06em; }
.ot-detail h3 { margin: 8px 0 0; font: 500 38px/1.15 "Songti SC", "STSong", Georgia, serif; letter-spacing: -.01em; }
.ot-detail .desc { margin: 16px 0 0; color: #3c4840; line-height: 1.8; }
.ot-detail .price { margin: 22px 0 0; font-size: 22px; font-weight: 600; font-variant-numeric: tabular-nums; }
.ot-detail .add { display: block; width: 100%; height: 48px; margin-top: 28px; border: 0; border-radius: 999px; background: #22302a; color: #faf8f1; font-size: 15px; }
.ot-scrim { position: absolute; inset: 56px 0 0 0; z-index: 4; background: #faf8f1; opacity: 0; pointer-events: none; }
.ot-drawer { position: absolute; top: 56px; right: 0; bottom: 0; width: 360px; padding: 26px 26px 24px; background: #fff; box-shadow: -24px 0 50px -30px rgba(31,41,38,.35); border-left: 1px solid #efede6; display: flex; flex-direction: column; z-index: 5; }
.ot-drawer h4 { margin: 0 0 18px; font: 500 20px/1.2 "Songti SC", "STSong", Georgia, serif; }
.ot-row { display: flex; align-items: center; gap: 14px; padding-bottom: 18px; border-bottom: 1px solid #efede6; }
.ot-row .thumb { width: 58px; height: 58px; border-radius: 50%; }
.ot-row b { display: block; font-weight: 600; font-size: 14px; }
.ot-row small { color: #8a918b; font-size: 12px; }
.ot-row .p { margin-left: auto; font-weight: 600; font-variant-numeric: tabular-nums; }
.ot-total { margin-top: auto; display: flex; justify-content: space-between; font-size: 14px; color: #3c4840; }
.ot-total b { color: #1f2a24; font-size: 18px; }
.ot-checkout { position: relative; height: 48px; margin-top: 16px; border: 0; border-radius: 999px; background: #3e5a4b; color: #fff; font-size: 15px; }
.ot-done { position: absolute; inset: 0; z-index: 7; background: #3e5a4b; color: #f6f8f4; display: grid; place-items: center; text-align: center; }
.ot-done svg { width: 74px; height: 74px; fill: none; stroke: #f6f8f4; stroke-width: 3; stroke-linecap: round; stroke-linejoin: round; }
.ot-done circle { stroke-dasharray: 220; }
.ot-done path { stroke-dasharray: 60; }
.ot-done h3 { margin: 18px 0 6px; font: 500 34px/1.2 "Songti SC", "STSong", Georgia, serif; }
.ot-done p { margin: 0; opacity: .8; }
.ot-float { position: absolute; z-index: 6; left: 0; top: 0; background: linear-gradient(135deg, #5f7f6c, #22302a); will-change: left, top, width, height; }
@media (prefers-reduced-motion: reduce) { .ot { height: auto; } .ot-sticky { position: static; height: auto; padding: 40px 0 120px; } }
```

```js
import { scrub, segment as seg, ease, lerp, lerpRect } from "./motion-kit.js";

const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const out = (t) => 1 - Math.pow(1 - t, 3);

const section = document.getElementById('onetake');
const frame = section.querySelector('.ot-frame');
const screen = section.querySelector('.ot-screen');
const $ = (s) => screen.querySelector(s);
const float = $('.ot-float');
const items = [...screen.querySelectorAll('.ot-item')];
const pick = $('.ot-item.is-pick');
const detailParts = [...$('.ot-detail').children];
const drawer = $('.ot-drawer');
const addBtn = $('.add');
const checkout = $('.ot-checkout');
const done = $('.ot-done');
const doneParts = { circle: done.querySelector('circle'), tick: done.querySelector('path'), h: done.querySelector('h3'), p: done.querySelector('p') };
const captions = [...section.querySelectorAll('.ot-caption span')];
const badge = $('.ot-badge');

let K0, K1, K2, CO, lastP = 0;
function rectOf(el) {
  const s = screen.getBoundingClientRect(), r = el.getBoundingClientRect(), k = s.width / screen.offsetWidth;
  return { x: (r.left - s.left) / k, y: (r.top - s.top) / k, w: r.width / k, h: r.height / k };
}
function measure() {
  drawer.style.transform = 'none';
  K0 = rectOf(document.getElementById('k0'));
  K1 = { x: 28, y: 84, w: 496, h: 508 };
  K2 = rectOf(document.getElementById('k2'));
  CO = rectOf(checkout);
  const scale = Math.min(1, (innerWidth - 32) / 1040, (innerHeight - 140) / 620);
  frame.style.transform = `scale(${scale})`;
}

function render(p) {
  lastP = p;
  const lift = ease(seg(p, .06, .16)), toDetail = ease(seg(p, .18, .40));
  const press = seg(p, .46, .52), toBag = ease(seg(p, .52, .70)), drawerIn = out(seg(p, .50, .64));
  const expand = ease(seg(p, .76, .90)), tick = out(seg(p, .86, .97));
  let x, y, w, h, radius;
  if (p < .52) {
    ({ x, y, w, h } = lerpRect(K0, K1, toDetail));
    y -= lift * 8 * (1 - toDetail);
    radius = lerp(8, 12, toDetail);
  } else {
    const drawerShift = (1 - drawerIn) * 360, t = toBag;
    x = lerp(K1.x, K2.x + drawerShift, t); y = lerp(K1.y, K2.y, t) - Math.sin(t * Math.PI) * 70;
    w = lerp(K1.w, K2.w, t); h = lerp(K1.h, K2.h, t); radius = lerp(12, K2.w / 2, Math.min(1, t * 1.3));
  }
  Object.assign(float.style, { left: `${x}px`, top: `${y}px`, width: `${w}px`, height: `${h}px`, borderRadius: `${radius}px`,
    boxShadow: `0 ${lerp(2, 22, lift * (1 - toDetail))}px ${lerp(6, 40, lift * (1 - toDetail))}px -${lerp(0, 16, lift)}px rgba(31,41,38,${.18 + .2 * lift * (1 - toDetail)})` });
  items.forEach((el, i) => {
    if (el === pick) { el.querySelectorAll('h5,p').forEach((t) => (t.style.opacity = 1 - seg(toDetail, 0, .4))); return; }
    const d = Math.abs(i - 1) * .12, t = clamp((toDetail - d) / (1 - d));
    el.style.opacity = 1 - t; el.style.transform = `translateY(${t * 24}px) scale(${1 - t * .04})`;
  });
  detailParts.forEach((el, i) => { const t = out(seg(p, .30 + i * .015, .42 + i * .015)); el.style.opacity = t; el.style.transform = `translateX(${(1 - t) * 24}px)`; });
  addBtn.style.transform = `scale(${1 - .03 * Math.sin(press * Math.PI)})`;
  drawer.style.transform = `translateX(${(1 - drawerIn) * 100}%)`;
  $('.ot-scrim').style.opacity = .72 * drawerIn;
  drawer.style.visibility = drawerIn > 0 ? 'visible' : 'hidden';
  const arrived = seg(toBag, .85, 1);
  badge.style.transform = `scale(${arrived > 0 && arrived < 1 ? 1 + .25 * Math.sin(arrived * Math.PI) : 1})`;
  badge.textContent = toBag > .92 ? '2' : '1';
  const inset = { t: lerp(CO.y, 0, expand), r: lerp(1040 - CO.x - CO.w, 0, expand), b: lerp(620 - CO.y - CO.h, 0, expand), l: lerp(CO.x, 0, expand) };
  done.style.clipPath = `inset(${inset.t}px ${inset.r}px ${inset.b}px ${inset.l}px round ${lerp(24, 14, expand)}px)`;
  done.style.visibility = p > .76 ? 'visible' : 'hidden';
  doneParts.circle.style.strokeDashoffset = 220 * (1 - out(seg(p, .84, .95)));
  doneParts.tick.style.strokeDashoffset = 60 * (1 - tick);
  [doneParts.h, doneParts.p].forEach((el, i) => { const t = out(seg(p, .88 + i * .02, .97 + i * .02)); el.style.opacity = t; el.style.transform = `translateY(${(1 - t) * 10}px)`; });
  float.style.opacity = expand > .6 ? 0 : 1;
  const chapter = p < .18 ? 0 : p < .46 ? 1 : p < .74 ? 2 : 3;
  captions.forEach((c, i) => { c.style.opacity = i === chapter ? 1 : 0; c.style.transform = `translateY(${i === chapter ? 0 : 6}px)`; });
}

measure();
addEventListener('resize', () => { measure(); render(lastP); });
scrub(section, render, { follow: 0.16, still: 0.45 });
```

- **常见错法**：在网格、详情、购物袋里放三张不同的 `<img>` 各自淡入淡出；抽屉还没滑到位就把图片飞向固定终点导致落空；把背后文字设成 `opacity: 0.25` 而不是铺一层纸色遮罩。
- **减少动态效果**：取消 `420vh` 滚动行程，直接停在 `p = 0.45` 的商品详情关键帧。
- **检查**：用 `scrollshots.mjs` 在 `p = 0, 0.12, 0.24, 0.32, 0.42, 0.55, 0.62, 0.70, 0.80, 0.86, 0.92, 1` 连续截 12 个进度点。时间线图里同一张商品图从网格放大为详情、沿弧线收进滑入的购物袋，最后结算按钮展开成完成页，往回滚完全对称可逆。

## 点击驱动的列表到详情再到全屏

- **目的**：来路和引导。点击列表项进入详情，再点主图铺满成全屏细看，每一步都由同一块主视觉容器连续接力，点后退原路退回上一级。
- **手感**：主图变形与背景退后用 `glide`；说明文字晚 `50ms` 用 `200ms --ease-out` 淡入；后退收拢用 `220ms --ease-exit`。
- **做法**：舞台分三级状态 `data-stage="list | detail | full"`。预先量好主图在列表缩略槽 `S0`、详情左侧主图槽 `S1`、全屏画幅槽 `S2` 的坐标与宽高，用同一个 `.ct-float` 节点按当前 `data-stage` 插值过渡 `translate`、`scale`（或未缩放矩形）与圆角（`8px → 10px → 0px`）。从列表到详情时，其余列表项向下退去，详情栏从右侧滑入；从详情到全屏时，纸色遮罩盖住详情文字，顶部浮现「退出全屏」与局部釉色批注。
- **代码**：

```html
<div class="click-take" data-stage="list">
  <div class="ct-stage">
    <div class="ct-float" aria-hidden="true"></div>
    <div class="ct-list">
      <div class="ct-row is-pick"><span class="ct-slot" id="ct-s0"></span><div><b>青瓷执壶 · 雾青</b><small>宋式手拉坯 · 480ml</small></div></div>
      <div class="ct-row"><span class="ct-slot alt"></span><div><b>白瓷斗笠盏</b><small>草木灰釉 · 110ml</small></div></div>
    </div>
    <div class="ct-detail">
      <b>青瓷执壶 · 雾青</b>
      <p>壶流短促有力，出水断水干脆，釉层在侧光下泛出微润雾气。</p>
      <span class="ct-tag">点击左侧主图可全屏细看釉面</span>
    </div>
    <div class="ct-full-bar"><span>全屏细看 · 壶腹开片与流痕</span></div>
  </div>
  <div class="ct-controls">
    <button class="ct-next" type="button">推进下一幕</button>
    <button class="ct-prev" type="button">倒回上一幕</button>
  </div>
</div>
```

```css
.click-take { width: 310px; }
.ct-stage { position: relative; height: 176px; margin-bottom: 10px; border: 1px solid #e4e4e7; border-radius: 14px; background: #faf8f1; overflow: hidden; }
.ct-float { position: absolute; z-index: 4; left: 12px; top: 12px; width: 52px; height: 52px; border-radius: 8px; background: linear-gradient(135deg, #5f7f6c, #1f2a24); transform-origin: top left; translate: 0 0; scale: 1 1; transition: translate var(--spring-glide-duration) var(--spring-glide), scale var(--spring-glide-duration) var(--spring-glide), border-radius var(--spring-glide-duration) var(--spring-glide), box-shadow 220ms var(--ease-out); }
.ct-list { padding: 12px; display: grid; gap: 10px; }
.ct-row { display: flex; align-items: center; gap: 12px; padding: 0; transition: translate 220ms var(--ease-out), opacity 180ms var(--ease-out); }
.ct-row b { display: block; font-size: 13.5px; }
.ct-row small { font-size: 12px; color: #71717a; }
.ct-slot { width: 52px; height: 52px; border-radius: 8px; flex-shrink: 0; }
.ct-slot.alt { background: #d6d3c9; }
.ct-detail { position: absolute; left: 140px; right: 14px; top: 18px; opacity: 0; translate: 16px 0; pointer-events: none; transition: opacity 160ms var(--ease-exit), translate 160ms var(--ease-exit); }
.ct-detail p { margin: 6px 0 8px; font-size: 12px; color: #52525b; line-height: 1.5; }
.ct-tag { font-size: 11px; color: #3e5a4b; }
.ct-full-bar { position: absolute; inset: auto 12px 12px 12px; z-index: 5; padding: 7px 12px; border-radius: 999px; background: rgba(31,42,36,.82); color: #faf8f1; font-size: 12px; opacity: 0; translate: 0 8px; pointer-events: none; transition: opacity 180ms var(--ease-exit), translate 180ms var(--ease-exit); }
.click-take[data-stage="detail"] .ct-float { left: 14px; top: 16px; width: 112px; height: 140px; border-radius: 10px; box-shadow: 0 14px 28px -12px rgba(31,42,36,.35); }
.click-take[data-stage="detail"] .ct-row.is-pick div { opacity: 0; }
.click-take[data-stage="detail"] .ct-row:not(.is-pick) { translate: 0 18px; opacity: 0; }
.click-take[data-stage="detail"] .ct-detail { opacity: 1; translate: 0 0; pointer-events: auto; transition: opacity 220ms 50ms var(--ease-out), translate var(--spring-glide-duration) 50ms var(--spring-glide); }
.click-take[data-stage="full"] .ct-float { left: 0; top: 0; width: 310px; height: 176px; border-radius: 0px; }
.click-take[data-stage="full"] .ct-row { opacity: 0; }
.click-take[data-stage="full"] .ct-detail { opacity: 0; translate: 10px 0; }
.click-take[data-stage="full"] .ct-full-bar { opacity: 1; translate: 0 0; transition: opacity 220ms 70ms var(--ease-out), translate var(--spring-glide-duration) 70ms var(--spring-glide); }
.ct-controls { display: flex; gap: 8px; }
.ct-next, .ct-prev { padding: 7px 13px; border: 0; border-radius: 999px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.ct-prev { background: #e4e4e7; color: #18181b; }
.ct-next:active, .ct-prev:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) { .ct-float, .ct-row, .ct-detail, .ct-full-bar { transition: none; } }
```

```js
import { measure, flip } from "./motion-kit.js";

document.querySelectorAll('.click-take').forEach((box) => {
  const order = ['list', 'detail', 'full'];
  const float = box.querySelector('.ct-float');
  const go = (delta) => {
    const i = order.indexOf(box.dataset.stage);
    const next = order[Math.min(2, Math.max(0, i + delta))];
    if (next === box.dataset.stage) return;
    const first = measure(float);
    box.dataset.stage = next;
    flip(float, first, { feel: 'glide' });
  };
  box.querySelector('.ct-next').addEventListener('click', () => go(1));
  box.querySelector('.ct-prev').addEventListener('click', () => go(-1));
});
```

- **常见错法**：从列表进详情是一套弹窗、从详情进全屏又弹第二个 Lightbox 遮罩，两层黑底叠在一起；点后退时直接跳回列表，跳过了详情中间态。
- **减少动态效果**：点击推进或倒回时，主图和各阶段说明直接切到位，不播连续缩放过渡。
- **检查**：`--action "click:.ct-next" --action "click:.ct-next" --action "click:.ct-prev"`。逐帧图里同一张青瓷主图先从列表格放大到详情左栏，第二次点击继续铺满整个舞台并浮现底部图注，点倒回时严丝合缝退回详情左栏。

## 跨页的视图过渡一镜到底

- **目的**：来路。在跨路由或跨页面的切换中，让被点的那件封面与标题直接飞向新页面的主视觉槽位，消除页面刷新或路由硬切的割裂感。
- **手感**：共享主图变形用 `flow`（或 `380ms --ease-out`）；旧页非共享背景 `180ms --ease-exit` 退去，新页正文晚 `60ms` 滑入。
- **做法**：给前后两屏代表同一物件的封面图和标题赋予同一对 `view-transition-name`（如 `vt-vessel-cover`、`vt-vessel-title`），持久顶栏固定为 `vt-header`。同页路由切换调用 `document.startViewTransition(() => updateDOM())`，多页同源跳转在 CSS 声明 `@view-transition { navigation: auto; }`。**不支持时的退路**：先检查 `'startViewTransition' in document && !matchMedia('(prefers-reduced-motion: reduce)').matches`；不支持时，同页直接走共享容器类名过渡（主角位移缩放 + 其余内容淡入淡出），跨页直接放行浏览器原生跳转，绝不拦截链接做慢速白屏等待。
- **代码**：

```html
<div class="vt-onetake" data-route="catalog">
  <header class="vt-top"><span>暮色器物</span><span class="vt-path">/ 器皿名录</span></header>
  <div class="vt-body">
    <div class="vt-hero-media"></div>
    <div class="vt-copy">
      <strong class="vt-title">雾青执壶 · 编号 04</strong>
      <p class="vt-sub">名录摘要：点击进入单品页，封面与标题贯穿前后两页。</p>
      <p class="vt-full-desc">单品详述：胎骨坚致，釉色如雨后远山，配同窑手拉公道杯与两只小盏。</p>
    </div>
  </div>
  <button class="vt-jump" type="button">跳转单品页 →</button>
</div>
```

```css
@view-transition { navigation: auto; }
::view-transition-group(vt-vessel-cover), ::view-transition-group(vt-vessel-title) {
  animation-duration: 420ms;
  animation-timing-function: cubic-bezier(0.23, 1, 0.32, 1);
}
.vt-onetake { width: 310px; padding: 12px; border: 1px solid #e4e4e7; border-radius: 14px; background: #fff; overflow: hidden; }
.vt-top { display: flex; justify-content: space-between; padding-bottom: 10px; margin-bottom: 12px; border-bottom: 1px solid #efede6; font-size: 12.5px; color: #71717a; view-transition-name: vt-header; }
.vt-body { position: relative; min-height: 118px; margin-bottom: 10px; }
.vt-hero-media { width: 64px; height: 64px; border-radius: 8px; background: linear-gradient(135deg, #3e5a4b, #1f2a24); transform-origin: top left; translate: 0 0; scale: 1 1; view-transition-name: vt-vessel-cover; transition: translate var(--spring-flow-duration) var(--spring-flow), scale var(--spring-flow-duration) var(--spring-flow); }
.vt-copy { position: absolute; left: 78px; right: 0; top: 0; translate: 0 0; transition: translate var(--spring-flow-duration) var(--spring-flow); }
.vt-title { display: block; font-size: 14px; view-transition-name: vt-vessel-title; }
.vt-sub, .vt-full-desc { margin: 6px 0 0; font-size: 12px; color: #52525b; line-height: 1.5; transition: opacity 180ms var(--ease-out), translate 220ms var(--ease-out); }
.vt-full-desc { position: absolute; left: 0; right: 0; top: 24px; opacity: 0; translate: 0 8px; pointer-events: none; }
.vt-onetake[data-route="item"] .vt-hero-media { translate: 0 0; scale: 1.5 1.75; }
.vt-onetake[data-route="item"] .vt-copy { translate: 34px 0; }
.vt-onetake[data-route="item"] .vt-sub { opacity: 0; translate: 0 -6px; pointer-events: none; }
.vt-onetake[data-route="item"] .vt-full-desc { opacity: 1; translate: 0 0; transition-delay: 50ms; }
.vt-jump { padding: 7px 14px; border: 0; border-radius: 999px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.vt-jump:active { scale: 0.96; }
@media (prefers-reduced-motion: reduce) {
  @view-transition { navigation: none; }
  .vt-hero-media, .vt-copy, .vt-sub, .vt-full-desc { translate: 0 0 !important; scale: 1 1 !important; transition: none; }
  .vt-onetake[data-route="item"] .vt-copy { left: 78px; }
}
```

```js
import { reduced } from "./motion-kit.js";

document.querySelectorAll('.vt-onetake').forEach((box) => {
  const btn = box.querySelector('.vt-jump');
  const path = box.querySelector('.vt-path');
  btn.addEventListener('click', () => {
    const toItem = box.dataset.route !== 'item';
    const apply = () => {
      box.dataset.route = toItem ? 'item' : 'catalog';
      path.textContent = toItem ? '/ 雾青执壶' : '/ 器皿名录';
      btn.textContent = toItem ? '← 返回器皿名录' : '跳转单品页 →';
    };
    if ('startViewTransition' in document && !reduced()) {
      document.startViewTransition(apply);
    } else {
      apply();
    }
  });
});
```

- **常见错法**：给列表里 20 张卡片同时挂同一个 `view-transition-name`，导致浏览器报重名错误直接放弃过渡；在不支持 View Transitions 的浏览器里用 `setTimeout` 把整页黑屏 500ms 假装转场。
- **减少动态效果**：关闭 `@view-transition` 与 `startViewTransition`，直接切换目标路由内容。
- **检查**：`--action "click:.vt-jump" --action "click:.vt-jump"`。逐帧图里顶栏保持不动，左侧器物封面与标题连续变形移向单品页槽位，再点返回时原路退回名录。
