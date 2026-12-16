# 工具

本目录脚本无需读源码，命令中的 `<skill>` 替换为 Skill 安装目录；完整选项与报错示例见 `--help`。

生成文件前先按 [任务工作区](workdir.md) 确定过程目录（默认 `.oil-ui/<任务名>`，显式输出路径优先）。

截图优先使用任务指定或宿主专用工具，否则用 `shoot.mjs`（独立临时浏览器 + 自动可读性检查）。`--steps` 已走过的交互不再另开浏览器重跑，仅连续复杂交互才补用通用浏览器；缺 Node 22 或本地浏览器时再回退。

## 宿主工具

宿主自带截图、素材、生图或对比页工具时，直接用宿主的，不运行本目录里对应的脚本，例如 DeepSeek Harness 的 `oil_ui_shoot`、`oil_ui_media`、`oil_ui_image`、`oil_ui_explorer`。本 Skill 里写的命令行参数对应工具里的同名字段，连字符改成驼峰：`--stitch` 对应 `stitch`，`--match-width` 对应 `matchWidth`；`--full` 对应 `fullPage`；多组 `--steps` 对应字符串数组 `steps`。宿主有状态工具（如 `oil_ui_skill_status`）时，生图来源和版本以它报告的为准，不另跑 `check_update` 脚本。

## 截图和录屏

### 什么时候截，截多少

截图分两种用途，不要混在一起：

- **看一眼**：改完一批，想看效果。只截当前这一屏，一条命令。把一批改动攒在一起改完再截，不是每改一处截一次；页面没有变，就不重复截。
- **取证**：送评审或交付前保留标准视口图。跨设备响应式任务用 `--size desktop,mobile`（1440×900、390×844）；明确只做手机或桌面时只取那一端。按需带一两个代表交互态，用 `--steps` 走真实操作；页面本来就读查询参数时才用 `--states`，不为截图给页面加 `?state=` 路由。长页才加 `--full`（`fullPage: true`）；页面不适合截整页时工具会提示，照提示改截视口。比较状态加 `--sheet`，遮字加 `--mask`；方向预览每个只截首屏。

动效默认用 `--frames` 生成带时间的序列图，或让评审者打开页面直接操作。只有确实要判断正常速度下的手感、且评审能播放视频时才用 `--record`，不为交付而录屏。确实需要整套证据时用 `--evidence --frames <帧数>`；满足上述录屏条件才加 `--record`。

每一轮评审只重新取这一轮改动影响到的证据。没有动过的状态和动效，沿用上一轮的文件，交接时注明哪些是沿用的；拿不准有没有被影响到，例如改了共享样式，就重取那一项。评审者只提出扩大覆盖、却说不清哪条判断缺少依据时，不补图也不加一轮。

### 常用命令

跨端响应式页面：

```text
node <skill>/scripts/shoot.mjs index.html --size desktop,mobile --out shots
```

需要首屏、整页与评审素材一起看时，只跑这一条：

```text
node <skill>/scripts/shoot.mjs index.html --size desktop,desktop:full,mobile --review-pack --out shots
```

静态截图默认智能快结算（不放宽 `lint`，显式传 `--wait` 时按指定时长等待）；正常截图保持 PNG 原图，视觉评审优先读 `--review-pack` 生成的单边 ≤1600px 轻量 WebP 评审图，体积远小于原图且更利于多模态读图。

| 要什么 | 加上 |
| --- | --- |
| 按任务设备取标准视口 | 跨端用 `index.html --size desktop,mobile --out shots`；单端用 `--size mobile` 或 `--size desktop`（省略尺寸默认手机；只看整体可加 `--thumb`） |
| 验收布局稳定性和键盘操作 | `--size desktop,mobile --audit`，另开弱网无缓存页面，原页按 Tab 走查。配合 `--steps` 只执行一次动作，加载与交互分别取 CLS，较高值及明细见 `report.json` 的 `audit` |
| 同一次页面打开内同时截视口、整页与评审图 | `--size desktop,desktop:full,mobile --review-pack`（原图保持 PNG，另出单边 ≤1600px 的轻量 WebP 评审图） |
| 一次截完多个候选并出并排图 | 直接传候选目录（如 `explore`）或多个 HTML 文件，同一次浏览器会话截完并自动出 `sheet.png` |
| 只看改过的局部组件或区域 | `--selector ".card"`，自动滚入视口并只截该元素区域 |
| 页面本来就用 URL 参数切视图 | `index.html --param tab --states queue,points --out shots`，如 `?tab=points` |
| 一次取多个交互态并命名 | `--steps "open: click .open" --steps "submit: click .open; fill #name 内容; click .submit" --out shots`；各组重新打开页面，组内写全入口步骤 |
| 需要核对长页滚动动效 | `--frames 8 --steps "scroll 600; scroll 600; scroll 600"`，按页面长度多写几步；录屏条件见上文 |
| 给用户指出问题：在元素上画框、标编号 | `--mark "1=.page-head .btn; 2=.toggle-row"` |
| 看清一段过渡 | `--frames 8 --steps "click .open"`，只出带时间的序列图；录屏条件见上文 |
| 把几张图拼成一张对比图，不需要页面 | `--stitch a.png --label 修改前 --stitch b.png --label 修改后` |
| 把页面与参考稿并排比差异 | `--size <与参考图同逻辑尺寸> --compare ref.png`（参考图是整页长图时用 `--size desktop:full` 单独跑；不要拿长图同时比手机与 900px 首屏） |
| 按共有元素统一比例并裁同一区域 | `--stitch a.png --match-width 240 --stitch b.png --match-width 300 --crop "0,0,800,600"`；以首图元素宽为准，裁切坐标在统一比例后；已知倍数时各图改用 `--scale`，完整写法见 `--help` |

用真实视图或命名动作组合批，生成具名 PNG 和单份 `report.json`（两者合用时每视图跑全套动作）。完整动作见 `--help`，拿不准先加 `--dry-run`。

本地路径和 `file:///` 均保留查询参数与锚点（含 `?`/`&`/`#` 时整体加引号），参数合并顺序为原地址 → `--query` 覆盖 → `--states` 覆盖。

### 检索和下载真实素材

在项目工作目录运行，后续命令也在同一目录，搜索结果的编号才接得上：

```text
node <skill>/scripts/curate-media.mjs search "<关键词>" --kind texture --limit 6 --sheet --dir candidates
node <skill>/scripts/curate-media.mjs search "<一组词> | <另一组词>" --sheet --dir candidates
node <skill>/scripts/curate-media.mjs preview V1,T2 --sheet --dir candidates
node <skill>/scripts/curate-media.mjs fetch C1,T2 --dir assets --sheet
node <skill>/scripts/curate-media.mjs fetch V3 --dir <不上线的参考图目录>
node <skill>/scripts/curate-media.mjs fetch T2 --maps all --resolution 1k --dir assets
```

`--kind` 支持 `all|texture|design|photo|blueprint|map|plate|science|video`。信源包括材质库、欧美与日本的博物馆和图书馆馆藏、NASA，各类别对应哪些信源见 `--help`。`all` 交错取各信源；用 `|` 可一次搜几组词。关键词多用英文，东亚题材可直接用中日文，简体搜不到时换繁体或日文写法。

结果存入 `.curate-cache.json`，编号跨次搜索保留。每项 `use` 说明用途：`page` 可放进页面（CC BY/BY-SA 要署名），`check` 先看来源页，`reference` 不能放进页面；`--use page` 只留第一种。

`search --sheet` 和 `preview` 出带编号、用途和原图尺寸的联系表 PNG，直接读这张图挑选，不要只看标题；同时给每项算 `look`（四边色、是否浅色纸底、哪些区域干净可压字等），并出 HTML 联系表。`fetch --sheet` 出本地联系表并检查真实宽高、完整解码；视频自动截首帧 poster。

贴图默认下载 1k Diffuse，`--maps all` 拉取 Diffuse、Roughness、OpenGL Normal JPG 并校验大小与 MD5；使用与许可见 [配图](media.md#真实贴图与科学工程素材)。下载及 poster 自动写入同目录 `SOURCES.md`，兼容 `fetch "<URL>" --out assets/<文件名> --note "来源说明"`。全部选项见 `node <skill>/scripts/curate-media.mjs --help`。

### 看结果

交给评审前先自查截图：确认已加载完、WebGL 非空、遮字版未误盖图形，有错先重截。序列图与截图终态不一致时以截图为准；序列图可判断状态变化，但不能据此宣称正常速度手感已验证。

确需自写 Puppeteer/Playwright 脚本时，加 `--use-mock-keychain --password-store=basic` 并用临时用户数据目录，避免 macOS 反复弹钥匙串授权。

标准截图（非 `--thumb`）会自动在 `report.json` 的 `issues` 与 `lint` 中检查运行报错、坏图、横向溢出、弹窗按钮越界、可读性（字号、对比度、行高）、数字对齐、键盘可聚焦性、手机端仅悬停可见的操作以及常见 AI 味视觉缺陷，并在输出里直接给出位置与修复建议。写代码前先避开 4 类高频触发项：
- 同屏 ≥3 块各自加框/投影，或 ≥4 张灰底独立填充白卡；
- 同屏/同列表重复同色状态或告警胶囊；
- 正文/列表字重 ≥600 泛滥或大号指标数字全员加粗；
- 装饰性彩底小图标圆壳 ≥3。

先按报告修复再复截；若风格或业务明确需要（如品牌色标签、粗体定价、多系列图表），可在交付说明里写一句理由保留，不必为凑 0 毁掉合理设计。

清零后仍看截图；401/404 等非画面问题记入交付，不改业务代码。

## 写可操作的小样

方向探索阶段的首屏不做交互，用不到这一节；选定方向后做完整页面时再用。存量项目优先沿用已安装的组件库、图标库、样式体系与技术栈。新建项目按用户约束、技术栈和主要交互选择组件基础，原生控件、轻量基础组件或完整组件库均可，不强制引入完整库；已有工程或交付约定优先于下面的独立 HTML 小样做法。

独立小样不额外引入构建链，用原生脚本或轻量库实现真实的筛选、切换与详情交互。正式入口 HTML 的本地依赖放到同目录的 `vendor/` 再引用，过程小样及其依赖才放任务目录。
\n`--compare` 只对每个尺寸的**主截图**比对（不含 `desktop:full` 附带的整页图）；参考图与目标尺寸不匹配时只比重叠部分并在结果里提示高度差。需要整页对照时单独跑 `--size desktop:full --compare <长图>`。
