# 状态切换动效

主入口：[patterns.md](patterns.md)。

## 目录

- [展开收起](#展开收起)
- [模态弹窗](#模态弹窗)
- [底部面板与抽屉](#底部面板与抽屉)
- [Toast](#toast)
- [列表增删与重排](#列表增删与重排)
- [卡片展开成详情](#卡片展开成详情)
- [图标变形](#图标变形)
- [明暗切换](#明暗切换)
- [搜索框展开](#搜索框展开)

## 展开收起

- **目的**：来路。看清隐藏内容是从标题下方推开的，不是凭空闪出来的。
- **手感**：展开用 `glide`；收起用 `--ease-exit` 200ms。
- **做法**：支持 `interpolate-size: allow-keywords` 的浏览器可直接过渡 `height: 0` 到 `auto`；通用退路用外层 `display: grid` 把 `grid-template-rows` 从 `0fr` 过渡到 `1fr`，内层 `overflow: hidden`。内容同时从 `opacity: 0; translate: 0 -4px` 过渡到位，右侧箭头旋转 `180deg`。收起比展开快。
- **代码**：

```html
<div class="acc" data-open="false">
  <button class="acc-head" type="button" aria-expanded="false"> <span>发票与抬头设置</span><span class="acc-arrow" aria-hidden="true">▾</span> </button> <div class="acc-grid"><div class="acc-inner"><p class="acc-body">支持增值税普通发票与专用发票，提交后自动发送至绑定邮箱。</p></div></div>
</div>
```

```css
.acc { width: 320px; border: 1px solid #e4e4e7; border-radius: 10px; background: #fff; }
.acc-head { display: flex; justify-content: space-between; width: 100%; padding: 12px 14px; border: 0; background: none; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.acc-head:active { scale: 0.985; } .acc-arrow { transition: rotate var(--spring-snap-duration) var(--spring-snap); }
.acc-grid { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 200ms var(--ease-exit); } .acc-inner { overflow: hidden; }
.acc-body { margin: 0; padding: 0 14px 12px; color: #52525b; opacity: 0; translate: 0 -4px; transition: opacity 140ms var(--ease-exit), translate 140ms var(--ease-exit); }
.acc[data-open="true"] .acc-arrow { rotate: 180deg; }
.acc[data-open="true"] .acc-grid { grid-template-rows: 1fr; transition: grid-template-rows var(--spring-glide-duration) var(--spring-glide); }
.acc[data-open="true"] .acc-body { opacity: 1; translate: 0 0; transition: opacity 220ms 40ms var(--ease-out), translate 220ms 40ms var(--ease-out); }
@media (prefers-reduced-motion: reduce) { .acc-arrow, .acc-grid, .acc-body { translate: 0 0; transition: none; } }
```

```js
document.querySelectorAll('.acc').forEach((acc) => {
  const btn = acc.querySelector('.acc-head');
    btn.addEventListener('click', () => { const next = acc.dataset.open !== 'true'; acc.dataset.open = next; btn.setAttribute('aria-expanded', next);
  });
});
```

- **常见错法**：用 `max-height: 999px` 过渡导致收起时前半段空等；文字在容器还没撑开时就全亮着被腰斩。
- **减少动态效果**：直接展开与收起，不做高度与位移过渡。
- **检查**：`--action "click:.acc-head"`。逐帧图里外框顺滑推开，内文稍晚半拍浮现，箭头同步翻转。

## 模态弹窗

- **目的**：引导和来路。把焦点收拢到当前决策，关闭时干脆交还页面。
- **手感**：打开用 `glide`（或 `240ms --ease-out`）；关闭用 `160ms --ease-exit`。
- **做法**：遮罩层只做透明度变化；弹窗面板从 `scale: 0.96; translate: 0 8px; opacity: 0` 到 `1`。现代浏览器可配 `@starting-style` 给原生 `<dialog>` 赋初值；通用写法保留类名或 `data-open` 过渡，关闭时等 `160ms` 动画走完再隐藏。
- **代码**：

```html
<button class="modal-open" type="button">新建项目</button>
  <div class="modal-layer" data-open="false" role="dialog" aria-modal="true" aria-label="新建项目"> <div class="modal-card"> <strong>新建项目</strong> <p>创建后可在工作区配置成员权限。</p> <button class="modal-close" type="button">取消</button> </div>
</div>
```

```css
.modal-open, .modal-close { padding: 8px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.modal-open:active, .modal-close:active { scale: 0.97; }
.modal-layer { position: fixed; inset: 0; z-index: 40; display: grid; place-items: center; background: rgba(9,9,11,.45); opacity: 0; visibility: hidden; pointer-events: none; transition: opacity 160ms var(--ease-exit), visibility 0s 160ms; }
.modal-card { width: 300px; padding: 18px; border-radius: 12px; background: #fff; box-shadow: 0 20px 40px rgba(0,0,0,.18); opacity: 0; scale: 0.96; translate: 0 8px; transition: opacity 150ms var(--ease-exit), scale 150ms var(--ease-exit), translate 150ms var(--ease-exit); }
.modal-layer[data-open="true"] { opacity: 1; visibility: visible; pointer-events: auto; transition: opacity 220ms var(--ease-out), visibility 0s; }
.modal-layer[data-open="true"] .modal-card { opacity: 1; scale: 1; translate: 0 0; transition: opacity 220ms var(--ease-out), scale var(--spring-glide-duration) var(--spring-glide), translate var(--spring-glide-duration) var(--spring-glide); }
@media (prefers-reduced-motion: reduce) { .modal-card { scale: 1; translate: 0 0; } }
```

```js
document.querySelectorAll('.modal-open').forEach((btn) => {
  const layer = btn.nextElementSibling;
  btn.addEventListener('click', () => { layer.dataset.open = 'true'; });
  layer.querySelector('.modal-close').addEventListener('click', () => { layer.dataset.open = 'false'; });
});
```

- **常见错法**：从 `scale(0)` 或顶部 `-100px` 砸下来；大面积面板用带高回弹的弹簧导致整块弹窗晃动；关闭用 `display: none` 瞬间闪退。
- **减少动态效果**：去掉面板缩放与上浮，只保留遮罩与面板 `150ms` 淡入淡出。
- **检查**：`--action "click:.modal-open" --action "click:.modal-close"`。逐帧图里遮罩与面板同步浮现，面板微幅升起即停稳，无过冲。

## 底部面板与抽屉

- **目的**：来路。明确抽屉贴着哪条屏幕边缘进出，保持空间方向感。
- **手感**：滑入用 `glide`；滑出用 `200ms --ease-exit`。
- **做法**：本卡是点按钮开合的面板。需要用手拖、多档停靠时改用 [拖拽吸附的底部面板](patterns-gesture.md#拖拽吸附的底部面板)，同一个面板只用其中一种写法：`drag()` 把位移写在内联样式上，会压住本卡靠 `data-open` 切换的 CSS。从哪边出就往哪边回：底部面板从 `translate: 0 100%` 滑到 `0 0`，右侧抽屉从 `100% 0` 滑到 `0 0`。用 `glide`（无过冲阻尼弹簧，前 `250ms` 走完绝大部分行程），不露底边缝隙；收起时用加速曲线快速退场。
- **代码**：

```html
<button class="sheet-open" type="button">筛选条件</button>
  <div class="sheet-wrap" data-open="false"> <div class="sheet-mask"></div> <aside class="sheet-panel" aria-label="筛选条件"> <div class="sheet-handle"></div> <p>按更新时间与负责人筛选</p> <button class="sheet-close" type="button">完成</button> </aside>
</div>
```

```css
.sheet-open, .sheet-close { padding: 8px 14px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.sheet-open:active, .sheet-close:active { scale: 0.97; }
.sheet-wrap { position: fixed; inset: 0; z-index: 35; pointer-events: none; visibility: hidden; transition: visibility 0s 200ms; }
.sheet-mask { position: absolute; inset: 0; background: rgba(0,0,0,.35); opacity: 0; transition: opacity 180ms var(--ease-exit); }
.sheet-panel { position: absolute; inset-inline: 0; bottom: 0; padding: 12px 20px 20px; border-radius: 16px 16px 0 0; background: #fff; box-shadow: 0 -8px 30px rgba(0,0,0,.12); translate: 0 100%; transition: translate 200ms var(--ease-exit), opacity 180ms var(--ease-exit); }
.sheet-handle { width: 36px; height: 4px; margin: 0 auto 10px; border-radius: 99px; background: #d4d4d8; }
.sheet-wrap[data-open="true"] { pointer-events: auto; visibility: visible; transition: visibility 0s; }
.sheet-wrap[data-open="true"] .sheet-mask { opacity: 1; transition: opacity 240ms var(--ease-out); }
.sheet-wrap[data-open="true"] .sheet-panel { translate: 0 0; transition: translate var(--spring-glide-duration) var(--spring-glide); }
@media (prefers-reduced-motion: reduce) { .sheet-panel { translate: 0 0; opacity: 0; } .sheet-wrap[data-open="true"] .sheet-panel { opacity: 1; transition: opacity 150ms var(--ease-out); } }
```

```js
document.querySelectorAll('.sheet-open').forEach((btn) => {
  const wrap = btn.nextElementSibling;
  btn.addEventListener('click', () => { wrap.dataset.open = 'true'; });
  wrap.querySelector('.sheet-close').addEventListener('click', () => { wrap.dataset.open = 'false'; });
});
```

- **常见错法**：抽屉带过冲弹簧导致底边露出一条白缝；打开从底下升起、关闭却在原地淡出；用 `bottom` 属性做动画引发重排。
- **减少动态效果**：面板固定在底部原位，只做透明度淡入淡出。
- **检查**：`--action "click:.sheet-open" --action "click:.sheet-close"`。逐帧图里前几帧迅速升起，后半程顺滑刹停，关闭比打开更快。
- **参考**：[60fps.design](https://60fps.design) 中 iOS 原生底部面板的阻尼减速轨迹。

## Toast

- **目的**：反馈和引导。在不打断当前操作的前提下交代后台结果。
- **手感**：滑入用 `glide`；滑出用 `260ms --ease-exit`。
- **做法**：从停靠边往内滑入 `12px`、从 `scale: 0.96; opacity: 0` 到 `1`。新消息进来时，旧消息用 `translate` 往上或往下让出位置。自动消失或点关闭时向屏幕边缘退回 `8px` 并淡出。
- **代码**：

```html
<button class="toast-trigger" type="button">归档邮件</button>
<div class="toast-host" aria-live="polite">
  <div class="toast-item" hidden><span>已归档 1 封邮件</span><button class="toast-undo" type="button">撤销</button></div>
</div>
```

```css
.toast-trigger, .toast-undo { padding: 7px 12px; border: 0; border-radius: 8px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.toast-trigger:active, .toast-undo:active { scale: 0.97; }
.toast-host { position: fixed; right: 20px; bottom: 20px; z-index: 45; }
.toast-item { display: flex; align-items: center; gap: 12px; padding: 10px 14px; border-radius: 10px; background: #18181b; color: #fff; box-shadow: 0 10px 25px rgba(0,0,0,.18); }
.toast-item[hidden] { display: none; }
.toast-item .toast-undo { background: #3f3f46; padding: 4px 10px; font-size: 13px; }
```

```js
import { enter, exit } from "./motion-kit.js";

document.querySelectorAll('.toast-trigger').forEach((btn) => {
  const item = btn.nextElementSibling.querySelector('.toast-item');
  btn.addEventListener('click', () => enter(item, { from: 'up', distance: 12, scale: 0.96, feel: 'glide' }));
  item.querySelector('.toast-undo').addEventListener('click', () => exit(item, { to: 'down', distance: 8, scale: 0.96 }));
});
```

- **常见错法**：从屏幕正上方飞跨半个屏幕掉到底部；只写“操作成功”不说具体干了什么；退场动画长达 `500ms` 挡住底下按钮。
- **减少动态效果**：在停靠位置直接淡入淡出，不做位移和缩放。
- **检查**：`--action "click:.toast-trigger" --action "click:.toast-undo"`。逐帧图里提示条贴着右下角短距离浮起，点撤销后迅速收走。
- **参考**：[Emil Kowalski Sonner 设计复盘](https://emilkowal.ski/ui/building-a-toast-component) 对短位移与层叠让位的处理。

## 列表增删与重排

- **目的**：来路。分清哪一项走了、哪一项来了、哪些项只是顺移补位。
- **手感**：被删项退场用 `260ms --ease-exit`；其余项补位与新增项进场用 `glide`。
- **做法**：离开、加入、留下三者分开：被删项朝操作方向偏 `12px`、缩到 `0.96` 并淡出；留下的项用 FLIP（记录旧坐标 `top`，算出差值赋给 `translate`，下一帧过渡回 `0`）滑向新位置；新增项从 `0.96` 淡入。
- **多列网格筛选 / 翻页零穿帮要点**：
  - **网格筛选**：容器可平滑过渡 `min-height`（避免下方区块 1 帧瞬移砸上来），但网格须设 `align-content: start`，且**必须先切换显隐并量取 `lastRects`，最后再锁旧 `min-height` 做高度过渡**（若先锁高再量 `lastRects`，被撑开的网格行高会拉偏坐标导致下排卡跨排乱飞）；若用离场克隆淡出，必须在 JS 中内联写死 `clone.style.position = 'absolute'`、`clone.style.margin = '0'`、`clone.style.pointerEvents = 'none'` 与精确的 `left/top/width/height`，同时父容器加 `overflow: clip`（**不可只靠追加 CSS 类来设 `position: absolute`**，防止被 `.card { position: relative }` 覆盖引发版面塌陷）；仅对真正发生位移的留存卡播位移动画，且中途再次点击筛选时先清理上一次残余克隆。
  - **翻页双槽不断流**：画廊或详情预览翻页时，使用双槽位同步滑出旧页、滑入新页（同向推进），绝不先等旧图淡到 `0` 留出空白断层，且打开预览时立即赋值 `iframe.src` 不延迟加载。
  - **跑马灯悬停与暂停不死锁**：跑马灯的 `:hover` / `:focus-within` 减速或暂停只绑在轨道容器上，**不要把「暂停/继续」按钮包进 `:focus-within` 作用域**（否则点击「继续」后按钮保持焦点会一直锁死在暂停态）。
- **代码**：

```html
<div class="todo-box">
  <button class="todo-add" type="button">添加事项</button> <ul class="todo-list"> <li class="todo-row"><span>核对接口字段</span><button class="todo-del" type="button">删除</button></li> <li class="todo-row"><span>回归移动端视口</span><button class="todo-del" type="button">删除</button></li> </ul>
</div>
```

```css
.todo-add, .todo-del { padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.todo-add:active, .todo-del:active { scale: 0.96; }
.todo-list { list-style: none; margin: 10px 0 0; padding: 0; width: 280px; display: grid; gap: 8px; }
.todo-row { display: flex; justify-content: space-between; align-items: center; padding: 10px 12px; border: 1px solid #e4e4e7; border-radius: 9px; background: #fff; }
```

```js
import { enter, exit, measure, flip } from "./motion-kit.js";

document.querySelectorAll('.todo-box').forEach((box) => {
  const list = box.querySelector('.todo-list');
  box.querySelector('.todo-add').addEventListener('click', () => {
    const li = list.firstElementChild.cloneNode(true);
    li.querySelector('span').textContent = '新增检查项';
    list.appendChild(li);
    enter(li, { from: 'up', distance: 8, scale: 0.96, feel: 'glide' });
  });
  list.addEventListener('click', async (e) => {
    const row = e.target.closest('.todo-del')?.closest('.todo-row');
    if (!row || list.children.length <= 1) return;
    const rest = [...list.children].filter((el) => el !== row);
    await exit(row, { to: 'right', distance: 12, scale: 0.96 });
    const firsts = new Map(rest.map((el) => [el, measure(el)]));
    row.remove();
    rest.forEach((el) => flip(el, firsts.get(el), { feel: 'glide' }));
  });
});
```

- **常见错法**：删掉一行后底下所有行生硬往上跳一格；重排时整张列表一起淡出再淡入导致全屏闪烁。
- **减少动态效果**：被删项淡出后其余项直接落位，不做补位滑动。
- **检查**：`--action "click:.todo-del"`。逐帧图里被点那行往右收走淡出，下一行紧接着平滑上移填满空位。

## 卡片展开成详情

- **目的**：来路。让用户看清详情面板就是刚才那张卡片长出来的，不是另开一页。
- **手感**：外框变形用 `glide`；补充文字晚 `50ms` 用 `180ms --ease-out` 淡入。
- **做法**：只变形状时不做交叉淡化。外框直接用 FLIP 或等比缩放 + `clip-path` 从摘要尺寸过渡到展开尺寸，标题和主图保持原节点直接跟着移动，展开后多出来的正文晚 `50ms` 淡入；收起时正文先在 `100ms` 内淡出，外框同步缩回。**跨纵横比容器（如电脑↔手机视口切换、横卡↔竖卡、含文字或 `<iframe>` 的面板）严禁使用非等比 `scale(sx, sy)`**，也不要直接过渡大容器 `width`/`height` 露白边，必须改用等比微缩 `scale(0.96→1)` + `clip-path: inset(...)`（`morphClip()` 或带防拉伸护栏的 `flip()`）。
- **代码**：

```html
<div class="expand-card" data-expanded="false">
  <div class="expand-head"> <strong>周报自动汇总</strong> <button class="expand-toggle" type="button">展开详情</button> </div> <div class="expand-extra"><p>每天 18:00 自动拉取合并记录与线上报警，生成摘要发往群聊。</p></div>
</div>
```

```css
.expand-card { width: 300px; padding: 14px; border: 1px solid #e4e4e7; border-radius: 12px; background: #fff; transform-origin: top left; scale: 1; transition: scale var(--spring-glide-duration) var(--spring-glide), box-shadow 220ms var(--ease-out); }
.expand-head { display: flex; justify-content: space-between; align-items: center; }
.expand-toggle { padding: 6px 12px; border: 0; border-radius: 7px; background: #18181b; color: #fff; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.expand-toggle:active { scale: 0.96; }
.expand-extra { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 180ms var(--ease-exit); }
.expand-extra p { overflow: hidden; margin: 0; padding-top: 0; color: #52525b; opacity: 0; translate: 0 -4px; transition: opacity 100ms var(--ease-exit), translate 100ms var(--ease-exit), padding-top 180ms var(--ease-exit); }
.expand-card[data-expanded="true"] { scale: 1.02; box-shadow: 0 12px 28px rgba(0,0,0,.12); }
.expand-card[data-expanded="true"] .expand-extra { grid-template-rows: 1fr; transition: grid-template-rows var(--spring-glide-duration) var(--spring-glide); }
.expand-card[data-expanded="true"] .expand-extra p { padding-top: 10px; opacity: 1; translate: 0 0; transition: opacity 180ms 50ms var(--ease-out), translate 180ms 50ms var(--ease-out), padding-top var(--spring-glide-duration) var(--spring-glide); }
@media (prefers-reduced-motion: reduce) { .expand-card, .expand-card[data-expanded="true"], .expand-extra, .expand-extra p { scale: 1; translate: 0 0; transition: none; } }
```

```js
document.querySelectorAll('.expand-card').forEach((card) => {
  const btn = card.querySelector('.expand-toggle');
    btn.addEventListener('click', () => { const next = card.dataset.expanded !== 'true'; card.dataset.expanded = next; btn.textContent = next ? '收起' : '展开详情';
  });
});
```

- **常见错法**：把小卡片和大卡片做成两套 DOM 交叉淡化，中间帧出现两个错位的标题重影。
- **减少动态效果**：直接切换展开尺寸与补充段落，不做放大与位移。
- **检查**：`--action "click:.expand-toggle"`。逐帧图里标题始终只有一份，外框撑开后详情段落紧跟着浮现。

## 图标变形

- **目的**：反馈和来路。让菜单横线与关闭叉号、播放与暂停通过笔画接力看得出是同一个按钮。
- **手感**：`snap`。
- **做法**：同一个按钮里的两态如果能共用线条（如汉堡菜单变关闭叉），直接给线条做 `translate` 和 `rotate`；形状完全不同时（如播放变暂停、音量变静音），旧图标缩到 `0.85` 顺时针转 `15deg` 淡出，新图标从 `0.85` 逆时针 `-15deg` 转正并淡入。
- **代码**：

```html
<button class="morph-btn" type="button" aria-expanded="false" aria-label="切换菜单">
  <span class="morph-line line-top"></span> <span class="morph-line line-mid"></span> <span class="morph-line line-bot"></span>
</button>
```

```css
.morph-btn { position: relative; width: 38px; height: 38px; border: 1px solid #e4e4e7; border-radius: 9px; background: #fff; cursor: pointer; transition: scale 100ms var(--ease-out); }
.morph-btn:active { scale: 0.94; }
.morph-line { position: absolute; left: 10px; width: 16px; height: 2px; border-radius: 2px; background: #18181b; transform-origin: center; transition: translate var(--spring-snap-duration) var(--spring-snap), rotate var(--spring-snap-duration) var(--spring-snap), opacity 120ms var(--ease-out); }
.line-top { top: 12px; }
.line-mid { top: 17px; }
.line-bot { top: 22px; }
.morph-btn[aria-expanded="true"] .line-top { translate: 0 5px; rotate: 45deg; }
.morph-btn[aria-expanded="true"] .line-mid { opacity: 0; }
.morph-btn[aria-expanded="true"] .line-bot { translate: 0 -5px; rotate: -45deg; }
@media (prefers-reduced-motion: reduce) { .morph-line { transition: none; } }
```

```js
document.querySelectorAll('.morph-btn').forEach((btn) => {
  btn.addEventListener('click', () => btn.setAttribute('aria-expanded', btn.getAttribute('aria-expanded') !== 'true'));
});
```

- **常见错法**：旋转 `360deg` 或 `720deg` 炫技；两层图标同时保持半透明太久，叠成一团黑影。
- **减少动态效果**：线条直接切换到目标角度，不播旋转过程。
- **检查**：`--action "click:.morph-btn" --action "spam:.morph-btn"`。逐帧图里上下两根线向中心靠拢并交叉成叉号，连点时随时半路折返。
- **参考**：[Rauno Freiberg Interaction Design](https://rauno.me/craft/interaction-design) 对同位图标接力变形的拆解。

## 明暗切换

- **目的**：反馈。让整页换色有清晰切换，同时不因为几百个节点各自过渡而掉帧。
- **手感**：图标切换用 `snap`；底色与文字色统一用 `180ms --ease-out`。
- **做法**：切换主题时，不要给全页所有元素长期挂着 `transition: background-color, color`。只在点击切换的那 `200ms` 给容器加一个 `.theme-switching` 类，或者用 View Transitions API 做一次快照过渡；按钮里的太阳与月亮图标做短促的上下接力位移（`translate: 0 10px` 与 `0 -10px`）。
- **代码**：

```html
<div class="theme-stage" data-theme="light">
  <button class="theme-btn" type="button" aria-label="切换明暗"> <span class="theme-ico ico-sun">☀</span> <span class="theme-ico ico-moon" aria-hidden="true">☾</span> </button> <span class="theme-label">日间模式</span>
</div>
```

```css
.theme-stage { display: inline-flex; align-items: center; gap: 12px; padding: 12px 16px; border-radius: 12px; border: 1px solid #e4e4e7; background: #fff; color: #18181b; transition: background-color 180ms var(--ease-out), color 180ms var(--ease-out), border-color 180ms var(--ease-out); }
.theme-stage[data-theme="dark"] { background: #18181b; color: #f4f4f5; border-color: #3f3f46; }
.theme-btn { display: inline-grid; place-items: center; width: 34px; height: 34px; overflow: hidden; border: 1px solid currentColor; border-radius: 8px; background: none; color: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.theme-btn:active { scale: 0.94; }
.theme-ico { grid-area: 1 / 1; transition: translate var(--spring-snap-duration) var(--spring-snap), opacity 140ms var(--ease-out); }
.ico-moon { opacity: 0; translate: 0 10px; }
.theme-stage[data-theme="dark"] .ico-sun { opacity: 0; translate: 0 -10px; }
.theme-stage[data-theme="dark"] .ico-moon { opacity: 1; translate: 0 0; }
@media (prefers-reduced-motion: reduce) { .theme-stage, .theme-ico { translate: 0 0; transition: none; } }
```

```js
document.querySelectorAll('.theme-stage').forEach((stage) => {
  stage.querySelector('.theme-btn').addEventListener('click', () => {
    const dark = stage.dataset.theme !== 'dark'; stage.dataset.theme = dark ? 'dark' : 'light'; stage.querySelector('.theme-label').textContent = dark ? '夜间模式' : '日间模式';
  });
});
```

- **常见错法**：写 `* { transition: background-color .3s, color .3s }` 导致表格和长列表切换时整页卡顿且各区块变色不同步。
- **减少动态效果**：颜色与图标直接切换，不做滑入滑出。
- **检查**：`--action "click:.theme-btn"`。逐帧图里太阳往上退、月亮从下升起，背景与文字同步换色无残影。

## 搜索框展开

- **目的**：来路和引导。搜索图标原地拉长成输入框，视线顺着落到光标处。
- **手感**：展开用 `glide`；收起用 `180ms --ease-exit`。
- **做法**：形状接力：搜索按钮就是输入框的外框，保持放大镜图标在左侧不动，容器从紧凑宽度展开，右侧输入框与清除按钮晚 `40ms` 淡入并自动 `focus()`。小指示块或单个搜索框可在固定顶栏槽位里用 `scaleX` 或受控宽度过渡，不挤跳旁边的导航链接。
- **代码**：

```html
<div class="search-morph" data-open="false">
  <button class="search-trigger" type="button" aria-label="展开搜索">⌕</button> <input class="search-field" type="search" placeholder="搜索文档与快捷键"> <button class="search-fold" type="button" aria-label="收起搜索">×</button>
</div>
```

```css
.search-morph { display: inline-flex; align-items: center; height: 38px; padding: 0 6px; border: 1px solid #d4d4d8; border-radius: 10px; background: #fff; overflow: hidden; transform-origin: left center; }
.search-trigger, .search-fold { width: 28px; height: 28px; border: 0; border-radius: 6px; background: none; font: inherit; cursor: pointer; transition: scale 100ms var(--ease-out); }
.search-trigger:active, .search-fold:active { scale: 0.92; }
.search-field { width: 0; padding: 0; border: 0; outline: 0; font: inherit; opacity: 0; transition: width 180ms var(--ease-exit), opacity 120ms var(--ease-exit), padding 180ms var(--ease-exit); }
.search-fold { opacity: 0; scale: 0.85; pointer-events: none; transition: opacity 120ms var(--ease-exit), scale 120ms var(--ease-exit); }
.search-morph[data-open="true"] .search-field { width: 180px; padding: 0 6px; opacity: 1; transition: width var(--spring-glide-duration) var(--spring-glide), opacity 180ms 40ms var(--ease-out), padding var(--spring-glide-duration) var(--spring-glide); }
.search-morph[data-open="true"] .search-fold { opacity: 1; scale: 1; pointer-events: auto; transition: opacity 180ms 60ms var(--ease-out), scale var(--spring-snap-duration) 60ms var(--spring-snap); }
@media (prefers-reduced-motion: reduce) { .search-field, .search-fold { scale: 1; transition: none; } }
```

```js
document.querySelectorAll('.search-morph').forEach((box) => {
  const input = box.querySelector('.search-field');
  box.querySelector('.search-trigger').addEventListener('click', () => { box.dataset.open = 'true'; input.focus(); });
  box.querySelector('.search-fold').addEventListener('click', () => { box.dataset.open = 'false'; });
});
```

- **常见错法**：点搜索图标后图标突然消失，另一个位置冒出输入框；动画播完 `500ms` 才允许用户打字。
- **减少动态效果**：直接展开到目标宽度并聚焦输入框。
- **检查**：`--action "click:.search-trigger" --action "click:.search-fold"`。逐帧图里放大镜留在原地，外框向右顺滑延展，占位文字随即浮现。
