# 界面动效效果库

主入口：[SKILL.md](../SKILL.md)。按要做的元素找到对应的卡片，只读用得到的那几张。

## 目录

- [分类](#分类)
- [卡片怎么读](#卡片怎么读)
- [示范卡：分段控件与标签的滑块](#示范卡分段控件与标签的滑块)
- [示范卡：弹出菜单与气泡](#示范卡弹出菜单与气泡)

## 分类

| 分类 | 收录 | 文件 |
| --- | --- | --- |
| 反馈 | 按下、开关、勾选、复制成功、点赞收藏、提交中按钮、输入出错、拖拽拾起、长按进度 | [patterns-feedback.md](patterns-feedback.md) |
| 状态切换 | 展开收起、模态弹窗、底部面板与抽屉、Toast、列表增删与重排、卡片展开成详情、图标变形、明暗切换、搜索框展开 | [patterns-transition.md](patterns-transition.md) |
| 出场 | 首屏编排、文字逐行出现、图片揭开、骨架屏换成内容、空状态 | [patterns-entrance.md](patterns-entrance.md) |
| 滚动与指针 | 滚动进度、滚动驱动章节、吸附章节、克制的视差、吸顶栏收缩、磁吸按钮、光标高光、3D 倾斜卡片、拖拽惯性、横向卡片、分步滚轮切换、悬停链接浮动预览 | [patterns-scroll.md](patterns-scroll.md) |
| 滚动叙事与固定舞台 | 固定分段、横向滚动、图片序列、文字按滚动揭示、视差层次、网格展开 | [patterns-scroll-story.md](patterns-scroll-story.md) |
| 页面转场 | 同页视图过渡、跨页视图过渡、遮罩式转场、列表到详情、返回时恢复位置 | [patterns-page.md](patterns-page.md) |
| 数字与图表 | 数字滚动、图表首次绘制、数据更新插值、进度环、实时数据新增一行 | [patterns-data.md](patterns-data.md) |
| 卡片 | 叠卡滑走、扇形展开、翻转卡片（带扫光）、环形轮播、滚动叠放、卡片展开成整页、卡片悬停倾斜与光泽、手风琴横向展开卡 | [patterns-card.md](patterns-card.md) |
| 一镜到底 | 搜索：按钮长成输入框再长成结果面板、上传：文件块落成一行，进度条收成对勾、滚动驱动的购物一镜到底、点击驱动的列表到详情再到全屏、跨页的视图过渡一镜到底 | [patterns-one-take.md](patterns-one-take.md) |
| 高光时刻 | 红色满溢晕开（点赞）、水面涟漪（戳破）、液体灌满、挤压与拉伸、果冻落定、纸飞机飞出、吞入（购物袋）、太阳变月亮、扫光、星光一闪 | [patterns-delight.md](patterns-delight.md) |
| AI 与对话 | 流式回复逐字出现、思考中、工具调用卡片展开与收起、代码块出现、引用来源浮出、停止生成、重新生成时旧回答收起 | [patterns-ai.md](patterns-ai.md) |
| 导航与工作区 | 底部标签栏切换、侧栏收起展开、⌘K 命令面板、下拉选择、提示气泡、步骤条推进、分页切换、状态胶囊展开、磁性图标坞 | [patterns-navigation.md](patterns-navigation.md) |
| 手势与触控 | 下拉刷新、列表行左滑露出操作、双指缩放图片、拖拽吸附的底部面板、长按出现上下文菜单、边缘返回手势、二维画布拖拽与缩放 | [patterns-gesture.md](patterns-gesture.md) |
| 文字与排版 | 标题按词浮现、字符乱码换字、无缝跑马灯、数字计数、渐变流光扫过一次、关键词轮换 | [patterns-text.md](patterns-text.md) |
| 氛围与背景 | 克制的流体渐变背景、颗粒质感、极光光带、随陀螺仪轻微倾斜的视差 | [patterns-ambient.md](patterns-ambient.md) |
| 媒体与播放器 | 播放器控件、图片查看器、视频封面到播放 | [patterns-media.md](patterns-media.md) |
| 表单、引导与流程 | 多步表单、引导页、权限请求、提交成功 | [patterns-form.md](patterns-form.md) |
| 游戏化与激励 | 连续打卡、成就解锁、进度里程碑、成功庆祝 | [patterns-game.md](patterns-game.md) |

分段控件、标签和弹出菜单是最常用的两类，示范卡直接放在本文件里。

## 卡片怎么读

每张卡都按同一个顺序写：

- **目的**：反馈、来路、引导、品牌中的哪一个。
- **手感**：用哪个手感变量，见 [feel.md](feel.md)。
- **做法**：关键步骤和具体数值。
- **代码**：能直接改用的最小实现，默认原生 CSS 和 JS；项目已有动效库时换成库的写法，参数不变。
- **常见错法**：AI 最容易写成什么样。
- **减少动态效果**：开了「减少动态效果」时怎么替代。
- **检查**：给 `motion_check.mjs` 传什么操作，逐帧图里该看到什么。

代码里的 `--spring-*`、`--ease-*` 变量都来自 `spring.mjs --tokens`。

## 示范卡：分段控件与标签的滑块

- **目的**：来路。看得出选中项从哪里移到了哪里。
- **手感**：`snap`。
- **做法**：选中背景是一块独立的滑块，切换时滑到新选项下面，宽度一起变；不是旧的熄灭、新的点亮。文字颜色跟着瞬间切换，不另做淡入。首次显示、窗口缩放、字体加载完成时直接放到位，不从 0 宽度长出来。
- **代码**：

```html
<div class="seg" role="tablist">
  <span class="seg-thumb" aria-hidden="true"></span>
  <button role="tab" aria-selected="true">日</button>
  <button role="tab" aria-selected="false">周</button>
  <button role="tab" aria-selected="false">月</button>
</div>
```

```css
.seg { position: relative; display: inline-flex; padding: 3px; border-radius: 10px; background: #eee; }
.seg button { position: relative; z-index: 1; padding: 6px 14px; border: 0; background: none; font: inherit; }
.seg-thumb {
  position: absolute; inset-block: 3px; left: 0; width: var(--w, 0); border-radius: 8px; background: #fff;
  translate: var(--x, 0) 0;
  transition: translate var(--spring-snap-duration) var(--spring-snap), width var(--spring-snap-duration) var(--spring-snap);
}
.seg.no-anim .seg-thumb { transition: none; }
@media (prefers-reduced-motion: reduce) { .seg-thumb { transition: none; } }
```

```js
function place(seg, animate = true) {
  const tab = seg.querySelector('[aria-selected="true"]');
  seg.classList.toggle('no-anim', !animate);
  seg.style.setProperty('--x', tab.offsetLeft + 'px');
  seg.style.setProperty('--w', tab.offsetWidth + 'px');
}
document.querySelectorAll('.seg').forEach((seg) => {
  place(seg, false);
  seg.addEventListener('click', (e) => {
    const tab = e.target.closest('[role="tab"]');
    if (!tab) return;
    seg.querySelectorAll('[role="tab"]').forEach((t) => t.setAttribute('aria-selected', t === tab));
    place(seg);
  });
  new ResizeObserver(() => place(seg, false)).observe(seg);
});
```

- **常见错法**：每个选项各自变背景色，没有来路；滑块用 `left` 做动画；页面打开时滑块从 0 宽度长出来；用关键帧动画，快速连点时从头重播。
- **减少动态效果**：滑块直接到位。
- **检查**：`--action "click:.seg [role=tab]:last-child" --action "spam:.seg [role=tab]:nth-child(3)"`。逐帧图里滑块连续滑过去，没有闪；连点时不从头重播。

## 示范卡：弹出菜单与气泡

- **目的**：来路和反馈。菜单从按钮那里长出来，关上时收回按钮。
- **手感**：打开用 `--ease-out` 200ms；关闭用 `--ease-exit` 130ms。
- **做法**：`transform-origin` 设在靠近按钮的一侧（菜单在按钮下方就是 `top`）。打开时从 0.96 倍、向按钮方向偏 4px、完全透明，到 1 倍、到位、不透明。菜单项一起出现，不逐项飞入，菜单是高频操作。关闭比打开快。
- **代码**：

```css
.menu {
  position: absolute; top: calc(100% + 6px); left: 0; transform-origin: top left;
  opacity: 0; scale: 0.96; translate: 0 -4px; visibility: hidden; pointer-events: none;
  transition: opacity 130ms var(--ease-exit), scale 130ms var(--ease-exit), translate 130ms var(--ease-exit), visibility 0s 130ms;
}
.menu[data-open="true"] {
  opacity: 1; scale: 1; translate: 0 0; visibility: visible; pointer-events: auto;
  transition: opacity 200ms var(--ease-out), scale 200ms var(--ease-out), translate 200ms var(--ease-out), visibility 0s;
}
@media (prefers-reduced-motion: reduce) { .menu { scale: 1; translate: 0 0; } }
```

- **常见错法**：从屏幕中心或 `scale(0)` 长出来；用 `display: none` 切换，关闭时直接消失；菜单项逐个飞入；打开和关闭一样慢。
- **减少动态效果**：只保留透明度变化。
- **检查**：`--action "click:<菜单按钮>" --action "key:Escape"`。逐帧图里菜单从按钮下沿展开，关闭更快，最后一帧干净消失。
