# 外部动效站与主流库覆盖对照表

主入口：[SKILL.md](../SKILL.md) · 效果库目录：[patterns.md](patterns.md)。

将 **60fps.design**、**React Bits**、**GSAP 插件能力**、**Motion（motion.dev）** 与 **Codrops 常见交互** 的分类和代表效果与本 Skill 效果库逐项对齐。

## 覆盖统计

- **对照总条目**：63 项
- **原有已覆盖**：46 项
- **原标「缺」并在本轮新补**：13 项（共新增 13 张可运行卡片，含新建 [patterns-scroll-story.md](patterns-scroll-story.md) 的 6 张滚动叙事卡与补入既有分类文件的 7 张交互卡）
- **原标「缺」且明确「不收录」**：4 项（纯视觉猎奇装饰、常驻高耗能 WebGL 背景或破坏可读性的效果，表内逐条写明理由与克制替代方案）

## 一、60fps.design（手势、模式、效果、元素）

| 分类 | 代表效果 | 对照状态 | 本 Skill 对应卡片（文件 + 卡名）或处理说明 |
| --- | --- | --- | --- |
| 手势（Gestures） | 下拉刷新阻尼与回弹（Pull to Refresh） | 已覆盖 | [patterns-gesture.md · 下拉刷新](patterns-gesture.md#下拉刷新) |
| 手势（Gestures） | 列表行左滑露出操作（Swipe Actions） | 已覆盖 | [patterns-gesture.md · 列表行左滑露出操作](patterns-gesture.md#列表行左滑露出操作) |
| 手势（Gestures） | 双指缩放与边界回弹（Pinch to Zoom） | 已覆盖 | [patterns-gesture.md · 双指缩放图片](patterns-gesture.md#双指缩放图片) |
| 手势（Gestures） | 拖拽多档位吸附底部面板（Bottom Sheet Snap） | 已覆盖 | [patterns-gesture.md · 拖拽吸附的底部面板](patterns-gesture.md#拖拽吸附的底部面板) |
| 手势（Gestures） | 长按蓄力呼出上下文菜单（Long Press Menu） | 已覆盖 | [patterns-gesture.md · 长按出现上下文菜单](patterns-gesture.md#长按出现上下文菜单) |
| 手势（Gestures） | 屏幕边缘右滑返回（Edge Swipe Back） | 已覆盖 | [patterns-gesture.md · 边缘返回手势](patterns-gesture.md#边缘返回手势) |
| 模式（Patterns） | 首次引导漫游流（Onboarding Flow） | 已覆盖 | [patterns-form.md · 引导页](patterns-form.md#引导页) |
| 模式（Patterns） | 权限请求前置解释（Permission Primer） | 已覆盖 | [patterns-form.md · 权限请求](patterns-form.md#权限请求) |
| 模式（Patterns） | 多步表单与校验推进（Multi-step Form） | 已覆盖 | [patterns-form.md · 多步表单](patterns-form.md#多步表单) |
| 模式（Patterns） | 空状态与首次激活（Empty State） | 已覆盖 | [patterns-entrance.md · 空状态](patterns-entrance.md#空状态) |
| 模式（Patterns） | 提交/支付完成收据反馈（Success & Receipt） | 已覆盖 | [patterns-form.md · 提交成功](patterns-form.md#提交成功) |
| 模式（Patterns） | 连续打卡与里程碑激励（Streak & Milestone） | 已覆盖 | [patterns-game.md · 连续打卡](patterns-game.md#连续打卡)、[patterns-game.md · 进度里程碑](patterns-game.md#进度里程碑) |
| 模式（Patterns） | AI 流式回复、思考态与工具卡片（AI Streaming） | 已覆盖 | [patterns-ai.md · 流式回复逐字出现](patterns-ai.md#流式回复逐字出现)、[patterns-ai.md · 思考中](patterns-ai.md#思考中)、[patterns-ai.md · 工具调用卡片展开与收起](patterns-ai.md#工具调用卡片展开与收起) |
| 效果（Effects） | 组件内一镜到底连续形变（Shared Surface Morph） | 已覆盖 | [patterns-one-take.md · 搜索：按钮长成输入框再长成结果面板](patterns-one-take.md#搜索按钮长成输入框再长成结果面板)、[patterns-one-take.md · 上传：文件块落成一行，进度条收成对勾](patterns-one-take.md#上传文件块落成一行进度条收成对勾) |
| 效果（Effects） | 弹性挤压拉伸与果冻落定（Squash & Jelly） | 已覆盖 | [patterns-delight.md · 挤压与拉伸](patterns-delight.md#挤压与拉伸)、[patterns-delight.md · 果冻落定](patterns-delight.md#果冻落定) |
| 效果（Effects） | 柔和微模糊渐显（Blur Fade Reveal） | 已覆盖 | [patterns-entrance.md · 首屏编排](patterns-entrance.md#首屏编排)、[patterns-text.md · 标题按词浮现](patterns-text.md#标题按词浮现) |
| 效果（Effects） | 金属光泽与扫光掠过（Shimmer & Glare） | 已覆盖 | [patterns-delight.md · 扫光](patterns-delight.md#扫光)、[patterns-card.md · 翻转卡片（带扫光）](patterns-card.md#翻转卡片带扫光) |
| 效果（Effects） | 水面波纹与液体灌满（Ripple & Liquid Fill） | 已覆盖 | [patterns-delight.md · 水面涟漪（戳破）](patterns-delight.md#水面涟漪戳破)、[patterns-delight.md · 液体灌满](patterns-delight.md#液体灌满) |
| 元素（Elements） | 动态状态胶囊展开（Dynamic Island / Expanding Pill） | 缺 → **本轮新补** | [patterns-navigation.md · 状态胶囊展开](patterns-navigation.md#状态胶囊展开)（基于 `morphClip` 的顶栏胶囊到操作卡双向裁切变形） |
| 元素（Elements） | 分段滑块与底部标签栏（Segmented Control & Tab Bar） | 已覆盖 | [patterns.md · 示范卡：分段控件与标签的滑块](patterns.md#示范卡分段控件与标签的滑块)、[patterns-navigation.md · 底部标签栏切换](patterns-navigation.md#底部标签栏切换) |
| 元素（Elements） | 骨架屏换成真实内容（Skeleton to Content） | 已覆盖 | [patterns-entrance.md · 骨架屏换成内容](patterns-entrance.md#骨架屏换成内容) |
| 元素（Elements） | ⌘K 命令面板与快捷操作（Command Palette） | 已覆盖 | [patterns-navigation.md · ⌘K 命令面板](patterns-navigation.md#k-命令面板) |
| 元素（Elements） | 迷你播放器与封面展开（Mini Player） | 已覆盖 | [patterns-media.md · 播放器控件](patterns-media.md#播放器控件)、[patterns-media.md · 视频封面到播放](patterns-media.md#视频封面到播放) |

## 二、React Bits（文字动画、动画、组件、背景）

| 分类 | 代表效果 | 对照状态 | 本 Skill 对应卡片（文件 + 卡名）或处理说明 |
| --- | --- | --- | --- |
| 文字动画（Text） | 按词/按行拆字浮现（Split Text / Blur Text） | 已覆盖 | [patterns-text.md · 标题按词浮现](patterns-text.md#标题按词浮现)、[patterns-entrance.md · 文字逐行出现](patterns-entrance.md#文字逐行出现) |
| 文字动画（Text） | 字符乱码解码换字（Decrypted / Scramble Text） | 已覆盖 | [patterns-text.md · 字符乱码换字](patterns-text.md#字符乱码换字) |
| 文字动画（Text） | 数字滚动计数（Count Up） | 已覆盖 | [patterns-text.md · 数字计数](patterns-text.md#数字计数)、[patterns-data.md · 数字滚动](patterns-data.md#数字滚动) |
| 文字动画（Text） | 渐变流光文字（Shiny / Gradient Text） | 已覆盖 | [patterns-text.md · 渐变流光扫过一次](patterns-text.md#渐变流光扫过一次) |
| 文字动画（Text） | 随滚动按词点亮（Scroll Reveal Text） | 缺 → **本轮新补** | [patterns-scroll-story.md · 文字按滚动揭示](patterns-scroll-story.md#文字按滚动揭示) |
| 文字动画（Text） | 标题单槽关键词轮换（Rotating Text） | 缺 → **本轮新补** | [patterns-text.md · 关键词轮换](patterns-text.md#关键词轮换) |
| 文字动画（Text） | 3D 挤压旋转花字 / ASCII 字符画 / 掉落文字（ASCIIText / TextPressure / FallingText） | 缺 → **不收录** | **不收录理由**：纯视觉猎奇装饰，破坏正文可读性、无法被读屏软件正常识别，且每帧重算字符网格 CPU 开销极大 |
| 动画（Animations） | 磁吸按钮（Magnet） | 已覆盖 | [patterns-scroll.md · 磁吸按钮](patterns-scroll.md#磁吸按钮) |
| 动画（Animations） | 点击星光火花（Click Spark） | 已覆盖 | [patterns-delight.md · 星光一闪](patterns-delight.md#星光一闪) |
| 动画（Animations） | 内容折叠展开与进出场（Animated Content） | 已覆盖 | [patterns-transition.md · 展开收起](patterns-transition.md#展开收起) |
| 动画（Animations） | 图像像素化与故障噪声过渡（Pixel Transition / Glitch） | 缺 → **不收录** | **不收录理由**：高开销 Canvas 像素读写，在真实业务界面中易被误认为渲染故障；用 [patterns-page.md · 遮罩式转场](patterns-page.md#遮罩式转场) 或 `morphClip` 更清晰克制 |
| 组件（Components） | 聚光灯高光与 3D 倾斜卡片（Spotlight / Tilted Card） | 已覆盖 | [patterns-scroll.md · 光标高光](patterns-scroll.md#光标高光)、[patterns-card.md · 卡片悬停倾斜与光泽](patterns-card.md#卡片悬停倾斜与光泽) |
| 组件（Components） | 叠卡滑走与环形轮播（Stack / Carousel） | 已覆盖 | [patterns-card.md · 叠卡滑走](patterns-card.md#叠卡滑走)、[patterns-card.md · 环形轮播](patterns-card.md#环形轮播) |
| 组件（Components） | 磁性放大图标坞（Dock） | 缺 → **本轮新补** | [patterns-navigation.md · 磁性图标坞](patterns-navigation.md#磁性图标坞) |
| 组件（Components） | 手风琴横向展开画廊（Expanding Panels / Squeeze Carousel） | 缺 → **本轮新补** | [patterns-card.md · 手风琴横向展开卡](patterns-card.md#手风琴横向展开卡) |
| 背景（Backgrounds） | 极光光带与克制流体渐变（Aurora / Gradient Mesh） | 已覆盖 | [patterns-ambient.md · 极光光带](patterns-ambient.md#极光光带)、[patterns-ambient.md · 克制的流体渐变背景](patterns-ambient.md#克制的流体渐变背景) |
| 背景（Backgrounds） | 胶片颗粒质感（Film Grain） | 已覆盖 | [patterns-ambient.md · 颗粒质感](patterns-ambient.md#颗粒质感) |
| 背景（Backgrounds） | 全屏 WebGL 液态金属 / 超速星空 / 矩阵字符雨（LiquidChrome / Hyperspeed / LetterGlitch） | 缺 → **不收录** | **不收录理由**：常驻全屏 WebGL 着色器持续占满 GPU、严重干扰前景文字对比度并导致设备发热掉帧，违反本 Skill「背景安静、最多一处状态循环」原则 |

## 三、GSAP 插件能力

| 插件与能力 | 代表效果 | 对照状态 | 本 Skill 对应卡片（文件 + 卡名）或处理说明 |
| --- | --- | --- | --- |
| ScrollTrigger（固定与擦洗） | 粘性舞台固定（`pin`）+ 滚动进度 1:1 擦洗（`scrub`） | 缺 → **本轮新补** | [patterns-scroll-story.md · 固定分段](patterns-scroll-story.md#固定分段)（配合 [patterns-one-take.md · 滚动驱动的购物一镜到底](patterns-one-take.md#滚动驱动的购物一镜到底)） |
| ScrollTrigger（横向擦洗） | 纵向滚动驱动横向画廊推进 | 缺 → **本轮新补** | [patterns-scroll-story.md · 横向滚动](patterns-scroll-story.md#横向滚动) |
| ScrollTrigger（批量 `batch`） | 首屏或关键章节错峰批量出场 | 已覆盖 | [patterns-entrance.md · 首屏编排](patterns-entrance.md#首屏编排)、[patterns-scroll.md · 滚动驱动章节](patterns-scroll.md#滚动驱动章节) |
| Flip | 跨容器布局测量、共享元素变形与重排补位 | 已覆盖 | [patterns-transition.md · 列表增删与重排](patterns-transition.md#列表增删与重排)、[patterns-one-take.md · 点击驱动的列表到详情再到全屏](patterns-one-take.md#点击驱动的列表到详情再到全屏)、[patterns-scroll-story.md · 网格展开](patterns-scroll-story.md#网格展开) |
| SplitText | 按词/按行遮罩升起与错峰揭示 | 已覆盖 | [patterns-text.md · 标题按词浮现](patterns-text.md#标题按词浮现)、[patterns-entrance.md · 文字逐行出现](patterns-entrance.md#文字逐行出现) |
| MorphSVG | SVG 图标与路径连续变形 | 已覆盖 | [patterns-transition.md · 图标变形](patterns-transition.md#图标变形)、[patterns-delight.md · 太阳变月亮](patterns-delight.md#太阳变月亮) |
| DrawSVG | SVG 折线与圆环描边绘制（`stroke-dashoffset`） | 已覆盖 | [patterns-data.md · 图表首次绘制](patterns-data.md#图表首次绘制)、[patterns-data.md · 进度环](patterns-data.md#进度环) |
| MotionPath | 元素沿弧线轨迹飞入目标槽位 | 已覆盖 | [patterns-delight.md · 吞入（购物袋）](patterns-delight.md#吞入购物袋)、[patterns-delight.md · 纸飞机飞出](patterns-delight.md#纸飞机飞出) |
| Draggable 与惯性 | 跟手拖拽、脱手惯性滑行与多档位停靠 | 已覆盖 | [patterns-scroll.md · 拖拽惯性](patterns-scroll.md#拖拽惯性)、[patterns-gesture.md · 拖拽吸附的底部面板](patterns-gesture.md#拖拽吸附的底部面板) |
| Observer | 滚轮/触控板惯性序列合并「一步一格」分步切换 | 缺 → **本轮新补** | [patterns-scroll.md · 分步滚轮切换](patterns-scroll.md#分步滚轮切换) |

## 四、Motion（motion.dev）示例

| 分类 | 代表效果 | 对照状态 | 本 Skill 对应卡片（文件 + 卡名）或处理说明 |
| --- | --- | --- | --- |
| `layout` 动画 | 列表增删补位、容器尺寸自动过渡 | 已覆盖 | [patterns-transition.md · 列表增删与重排](patterns-transition.md#列表增删与重排)、[patterns-transition.md · 展开收起](patterns-transition.md#展开收起) |
| 共享元素（`layoutId`） | 标签页滑块换位、列表项放大成详情 | 已覆盖 | [patterns.md · 示范卡：分段控件与标签的滑块](patterns.md#示范卡分段控件与标签的滑块)、[patterns-page.md · 列表到详情](patterns-page.md#列表到详情) |
| 手势（Gestures） | 按下缩放（`whileTap`）、悬停微抬（`whileHover`）、拖拽拾起（`drag`） | 已覆盖 | [patterns-feedback.md · 按下](patterns-feedback.md#按下)、[patterns-feedback.md · 拖拽拾起](patterns-feedback.md#拖拽拾起) |
| 滚动联动（序列帧擦洗） | `useScroll` 驱动 Canvas 序列帧与硬件剖面拆解 | 缺 → **本轮新补** | [patterns-scroll-story.md · 图片序列](patterns-scroll-story.md#图片序列) |
| 滚动联动（多层景深） | `useScroll` + `useTransform` 驱动字标收进导航与远中近景深 | 缺 → **本轮新补** | [patterns-scroll-story.md · 视差层次](patterns-scroll-story.md#视差层次)（配合 [patterns-scroll.md · 克制的视差](patterns-scroll.md#克制的视差)） |
| `AnimatePresence` | 条件渲染弹层进场与加速离场（`60–70%` 时长） | 已覆盖 | [patterns-transition.md · 模态弹窗](patterns-transition.md#模态弹窗)、[patterns-transition.md · 底部面板与抽屉](patterns-transition.md#底部面板与抽屉)、[patterns-transition.md · Toast](patterns-transition.md#toast) |

## 五、Codrops 常见交互

| 分类 | 代表效果 | 对照状态 | 本 Skill 对应卡片（文件 + 卡名）或处理说明 |
| --- | --- | --- | --- |
| 图片悬停扭曲 | WebGL 置换贴图液化扭曲与 RGB 色散（Displacement Hover） | 缺 → **不收录** | **不收录理由**：依赖 WebGL 置换贴图与片元着色器，资源体积和显存代价大且极易喧宾夺主；真实产品网站改用 [patterns-entrance.md · 图片揭开](patterns-entrance.md#图片揭开) 或 [patterns-card.md · 卡片悬停倾斜与光泽](patterns-card.md#卡片悬停倾斜与光泽) |
| 文字揭示 | 行高遮罩升起与随滚动按词点亮 | 已覆盖 / **新补** | [patterns-entrance.md · 文字逐行出现](patterns-entrance.md#文字逐行出现)、[patterns-scroll-story.md · 文字按滚动揭示](patterns-scroll-story.md#文字按滚动揭示) |
| 光标跟随 | 紧凑列表悬停链接浮出跟随预览图（Hover Link Preview） | 缺 → **本轮新补** | [patterns-scroll.md · 悬停链接浮动预览](patterns-scroll.md#悬停链接浮动预览)（卡片光标高光见 [patterns-scroll.md · 光标高光](patterns-scroll.md#光标高光)） |
| 页面转场 | 幕布遮罩扫过、同页与跨页 View Transitions | 已覆盖 | [patterns-page.md · 同页视图过渡](patterns-page.md#同页视图过渡)、[patterns-page.md · 跨页视图过渡](patterns-page.md#跨页视图过渡)、[patterns-page.md · 遮罩式转场](patterns-page.md#遮罩式转场) |
| 网格展开 | 画廊网格项通过 FLIP 展开为主舞台详情（Grid Expansion） | 缺 → **本轮新补** | [patterns-scroll-story.md · 网格展开](patterns-scroll-story.md#网格展开) |
| 无限画布 | 二维自由拖拽平移、阻尼滑行与聚焦缩放（Infinite Canvas） | 缺 → **本轮新补** | [patterns-gesture.md · 二维画布拖拽与缩放](patterns-gesture.md#二维画布拖拽与缩放) |
