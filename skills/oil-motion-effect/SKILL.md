---
name: oil-motion-effect
description: 设计、实现和优化网页与 App 的界面动效：按下与开关反馈、状态切换、弹层与页面转场、一镜到底、首屏出场、列表增删、数字变化、滚动与指针编排；先改掉廉价默认写法，再用脚本体检并逐帧截图看手感。用户要求优化网站或 App 的动画与动效体验、加转场、提升手感、排查动效廉价或卡顿时使用；不用于静态排版（交给 Oil UI）或需 AI 生成视频的动画。
license: MIT
compatibility: Oil UI 的配套动效 Skill，开源版与 Pro 都可用；脚本需 Node.js 22+，动效检查另需本机 Chrome、Chromium 或 Edge；不需要 Key。
metadata:
  version: "0.34.11"
---

# oil-motion-effect

Oil UI（开源版 `oil-ui` 或 `oil-ui-pro`）的配套 Skill，专管界面动效。页面长什么样由 Oil UI 决定；动起来是什么手感、什么节奏、怎么检查，由本 Skill 负责。

动效只做四件事：**反馈**（操作有回应）、**来路**（看得出东西从哪来、到哪去）、**引导**（视线被带到下一步）、**品牌**（这个产品独有的一刻）。说不出属于哪一件的动效，不加。

AI 写动效时，缺的往往不是原理，而是几个固定的默认写法。本 Skill 先改掉这些默认，再用脚本检查结果，并把动画放慢、逐帧截图，让你亲眼看到自己做出来的动作。

```bash
OIL_MOTION_EFFECT="<当前 SKILL.md 所在的绝对目录>"
```

## 和其他 Skill 的分工

- **同时装了 Oil UI（开源版 `oil-ui` 或 `oil-ui-pro`）**：同套 Oil UI 的动效规范讲每个界面先做哪三处动效，本 Skill 讲这三处具体怎么做、做到什么程度算好。两者说法不一致时，手感参数、时长和检查以本 Skill 为准。
- **角色转身、产品拆解、镜头穿越这类必须生成画面才能表现的动作**：不在本 Skill 范围内。有现成的视频或序列帧素材时，本 Skill 只负责它外面的容器、状态和文字怎么配合；能用代码准确做出来的变化（位移、缩放、遮罩、换色），仍用代码做。

## 先改掉这些默认写法

高频参数与曲线默认写法：

| AI 的默认写法 | 改成 | 检查项 |
| --- | --- | --- |
| 每个区块滚动进入时都淡入上浮 | 只留给真正需要引导的一两处；内容页直接显示 | `scroll-reveal-everywhere` |
| `transition: all .3s ease` | 只写会变的属性；位移和缩放用弹簧或明确的 ease-out | `transition-all` `default-ease` |
| 弹窗、菜单从 `scale(0)` 或屏幕中心长出来 | 从触发它的位置展开，缩放从 0.95–0.97 起步，配合透明度 | `scale-from-zero` |
| 悬停上浮 8px 以上、放大超过 1.05 倍 | 上浮 2–4px 或只加深阴影；放大不超过 1.03 | `big-hover` |
| 首屏十几个元素排队出场 | 主角先到，第一层内容跟上，总时长 800ms 以内，只在首次进入时播放 | `slow-entrance` `too-many-entrances` |
| 背景漂浮、脉冲、渐变流动一直循环 | 最多一处，而且表达状态（加载中、录音中、在线） | `idle-loops` |
| 只做悬停，按下没有反应 | 按下立刻缩到 0.97 左右，松开弹回 | `no-press-feedback` |
| 用关键帧动画做开关和标签切换 | 状态切换用过渡，快速连点时从当前位置接着走 | `not-interruptible` |

连续性、方向与无障碍默认写法：

| AI 的默认写法 | 改成 | 检查项 |
| --- | --- | --- |
| 进入和离开一样慢、一样的曲线 | 离开约为进入的 60–70%，用加速曲线 | 看逐帧图 |
| 改宽高或 top、left 来做位移 | 用 transform 和 opacity；很小的指示块例外 | `layout-props` |
| 只是变了形状，却交叉淡化新旧两张画面 | 外框直接变形，内容立即显示新状态 | 看逐帧图 |
| 新面板凭空淡入、状态之间直接替换 | 从已有元素变过来，同一个表面一路变到底 | 看逐帧图 |
| 每个按钮都弹一下、到处撒粒子 | 高光只留给情绪最高的一两处 | 看逐帧图 |
| 切换页面就是硬切或整页淡入淡出 | 让主体贯穿前后两屏（一镜到底） | 看逐帧图 |
| 忽略「减少动态效果」设置 | 位移和缩放直接到位，只保留淡入淡出 | `reduced-motion-ignored` |

## 存量项目：一句话优化

用户只说「优化一下我们网站的动画设计」时，按这五步走：

1. **挑代表页本地打开**：启动开发服务器或打开构建产物，按页面类型挑 2–5 个代表页面。
2. **桌面与手机各跑一次 `--audit`**：
   ```bash
   node "$OIL_MOTION_EFFECT/scripts/motion_check.mjs" <URL> --audit --out qa/motion-desktop
   node "$OIL_MOTION_EFFECT/scripts/motion_check.mjs" <URL> --audit --viewport 390x844 --out qa/motion-mobile
   ```
   自动找出弹窗、抽屉、菜单、下拉、标签页、折叠面板和首屏按钮，逐个打开、关闭、快速开关，并生成 `motion-plan.draft.json`。

3. **弹层必有动效**：**弹窗、抽屉、底部面板、菜单这类必须有动效的元素是基本要求，必须逐个深度检查并全部修到 ✗ 为 0**；其余按草稿逐条判断。
4. **搜源码补盲区**：找出只在登录后或特定状态出现的弹层、列表增删、数字变化、页面切换，写进 `motion-plan.json`。
5. **实现并验收**：项目已有动效库（Motion、GSAP 等）就沿用它；没有时优先用运行时 [assets/motion-kit.js](assets/motion-kit.js) 实现。最后跑 `--plan` 验收，交付说明附体检前后对比。

## 主流程

### 1. 列动效清单

动手前写一张表，每行一处动效：

| 触发 | 对象 | 目的 | 手感 |
| --- | --- | --- | --- |
| 点「保存」 | 按钮 → 勾号 | 反馈 | snap |

按项目类型先看这些最该做的卡：

| 项目类型 | 先看哪些卡 |
| --- | --- |
| 电商 | [吞入（购物袋）](references/patterns-delight.md#吞入购物袋)、[滚动驱动的购物一镜到底](references/patterns-one-take.md#滚动驱动的购物一镜到底)、[列表到详情](references/patterns-page.md#列表到详情)、[底部面板与抽屉](references/patterns-transition.md#底部面板与抽屉)、[双指缩放图片](references/patterns-gesture.md#双指缩放图片)、[提交成功](references/patterns-form.md#提交成功) |
| 后台与数据 | [搜索：按钮长成输入框再长成结果面板](references/patterns-one-take.md#搜索按钮长成输入框再长成结果面板)、[上传：文件块落成一行，进度条收成对勾](references/patterns-one-take.md#上传文件块落成一行进度条收成对勾)、[侧栏收起展开](references/patterns-navigation.md#侧栏收起展开)、[⌘K 命令面板](references/patterns-navigation.md#k-命令面板)、[数字滚动](references/patterns-data.md#数字滚动)、[图表首次绘制](references/patterns-data.md#图表首次绘制)、[数据更新插值](references/patterns-data.md#数据更新插值)、[列表增删与重排](references/patterns-transition.md#列表增删与重排) |
| AI 对话 | [流式回复逐字出现](references/patterns-ai.md#流式回复逐字出现)、[思考中](references/patterns-ai.md#思考中)、[工具调用卡片展开与收起](references/patterns-ai.md#工具调用卡片展开与收起)、[代码块出现](references/patterns-ai.md#代码块出现)、[引用来源浮出](references/patterns-ai.md#引用来源浮出)、[停止生成](references/patterns-ai.md#停止生成) |
| 内容与阅读 | [跨页的视图过渡一镜到底](references/patterns-one-take.md#跨页的视图过渡一镜到底)、[播放器控件](references/patterns-media.md#播放器控件)、[视频封面到播放](references/patterns-media.md#视频封面到播放)、[太阳变月亮](references/patterns-delight.md#太阳变月亮)、[图片揭开](references/patterns-entrance.md#图片揭开)、[吸顶栏收缩](references/patterns-scroll.md#吸顶栏收缩)、[返回时恢复位置](references/patterns-page.md#返回时恢复位置) |

社交、工具、落地页与游戏化项目：

| 项目类型 | 先看哪些卡 |
| --- | --- |
| 社交 | [红色满溢晕开（点赞）](references/patterns-delight.md#红色满溢晕开点赞)、[水面涟漪（戳破）](references/patterns-delight.md#水面涟漪戳破)、[果冻落定](references/patterns-delight.md#果冻落定)、[纸飞机飞出](references/patterns-delight.md#纸飞机飞出)、[图片查看器](references/patterns-media.md#图片查看器)、[下拉刷新](references/patterns-gesture.md#下拉刷新)、[长按出现上下文菜单](references/patterns-gesture.md#长按出现上下文菜单) |
| 工具类 App | [底部标签栏切换](references/patterns-navigation.md#底部标签栏切换)、[提示气泡](references/patterns-navigation.md#提示气泡)、[多步表单](references/patterns-form.md#多步表单)、[引导页](references/patterns-form.md#引导页)、[权限请求](references/patterns-form.md#权限请求)、[列表行左滑露出操作](references/patterns-gesture.md#列表行左滑露出操作)、[拖拽吸附的底部面板](references/patterns-gesture.md#拖拽吸附的底部面板)、[边缘返回手势](references/patterns-gesture.md#边缘返回手势) |
| 营销落地页 | [首屏编排](references/patterns-entrance.md#首屏编排)、[标题按词浮现](references/patterns-text.md#标题按词浮现)、[滚动驱动章节](references/patterns-scroll.md#滚动驱动章节)、[固定分段](references/patterns-scroll-story.md#固定分段)、[无缝跑马灯](references/patterns-text.md#无缝跑马灯)、[卡片悬停倾斜与光泽](references/patterns-card.md#卡片悬停倾斜与光泽)、[克制的流体渐变背景](references/patterns-ambient.md#克制的流体渐变背景)、[颗粒质感](references/patterns-ambient.md#颗粒质感)、[极光光带](references/patterns-ambient.md#极光光带)、[随陀螺仪轻微倾斜的视差](references/patterns-ambient.md#随陀螺仪轻微倾斜的视差) |
| 游戏化与儿童 | [连续打卡](references/patterns-game.md#连续打卡)、[成就解锁](references/patterns-game.md#成就解锁)、[进度里程碑](references/patterns-game.md#进度里程碑)、[成功庆祝](references/patterns-game.md#成功庆祝)、[挤压与拉伸](references/patterns-delight.md#挤压与拉伸)、[液体灌满](references/patterns-delight.md#液体灌满)、[星光一闪](references/patterns-delight.md#星光一闪)、[叠卡滑走](references/patterns-card.md#叠卡滑走)、[翻转卡片（带扫光）](references/patterns-card.md#翻转卡片带扫光) |

- 新界面先做三处基础动效：主操作的反馈、一处状态切换的来路、首次进入时的一次出场；再为页面挑一两处高光时刻，见 [references/patterns-delight.md](references/patterns-delight.md) 和 [references/feel.md](references/feel.md) 的「巧思」。涉及跨状态的连续转场时读 [references/patterns-one-take.md](references/patterns-one-take.md)；整页转场取舍、滚动叙事分镜、输入映射与分步手势编排见 [references/principles.md](references/principles.md)。
- 越常用的操作，动效越短，甚至不动。不知道哪些操作最常用，就问用户；问不到就把猜测写进交付说明。
- 存量项目先走上面的「存量项目：一句话优化」，沿用已有的动效变量、组件和库，只改有问题和缺动效的地方。

### 2. 定手感

先确认项目的技术栈，用 `spring.mjs --tokens --format <栈>` 生成对应写法，再读 [references/stacks.md](references/stacks.md) 对应一节。

```bash
node "$OIL_MOTION_EFFECT/scripts/spring.mjs" --tokens [--format css|tailwind|motion|react-spring|reanimated|gsap|swiftui|uikit|compose|flutter]
```

把输出的手感变量写进项目，所有动效只从这几种手感里选：`snap`（开关、选中、小控件）、`glide`（面板、抽屉）、`flow`（视图切换、大面积位移）、`pop`（只给徽章、点赞这类小物件）。需要别的手感时，用 `--response` 和 `--bounce` 现算，不手写曲线。手感怎么从产品材质推出来、时长和幅度取多少，见 [references/feel.md](references/feel.md)。

### 3. 按效果库实现

按要做的元素查 [references/patterns.md](references/patterns.md)（按外部动效站、GSAP、Motion、Codrops 的分类查找对应卡片见 [references/coverage.md](references/coverage.md)），只读用得到的那几张卡。每张卡给出目的、手感、参数、代码、常见错法和减少动态效果时的替代。重复出现的进出场、错峰、共享元素、裁切形变、数字滚动、滚动推进、按下反馈、跟手拖拽，优先用 [assets/motion-kit.js](assets/motion-kit.js)，见 [references/kit.md](references/kit.md)。实现时守住几条：

- 只动 transform、opacity 和 clip-path（很小的元素才过渡宽高）；动效从被操作的地方出发（设好 `transform-origin`）。
- 业务状态立刻更新，不等动画播完；动画能被打断，新动画从当前位置接着走。
- 一个动作引起的变化朝同一个方向，主角先动，被带动的晚 40–80ms、幅度更小。

### 4. 检查，并亲眼看

```bash
node "$OIL_MOTION_EFFECT/scripts/motion_check.mjs" <页面路径或 URL> --action "click:<主按钮>" --action "hover:<卡片>" --action "spam:<开关>"
```

- ✗ 必须全部修掉；! 逐条判断，不修的在交付说明里写理由。唯一例外：某条计划确实由脚本逐帧驱动而被报成 `plan-missing`，对着逐帧图确认后在交付说明里写明，见 [references/check.md](references/check.md) 的「局限」。
- **用看图工具打开每一张逐帧图**：主角是否先动、方向是否一致、有没有从奇怪的位置飞来、有没有重影和跳动、结尾是否干净落定。脚本只能抓固定毛病，手感要靠看。
- 手机再用 `--viewport 390x844` 跑一次。参数、每个检查项的含义和局限见 [references/check.md](references/check.md)。

## 交付

说明里附上：动效清单表、用到的手感变量、`motion_check.mjs` 的结果（✗ 为 0）、逐帧图路径，以及没覆盖到的交互和设备。
