# 工具

本目录自带的程序不需要读源码，命令里的 `<skill>` 换成本 Skill 的安装目录。这里只写什么时候用和最常用的几条命令；全部选项、动作写法和输出文件见各自的 `--help`，写错时报错会给出照抄就能用的写法。

需要生成文件时，先按 [任务工作区](workdir.md) 确定过程输出和各工具的命令目录。没有项目约定时用 `.oil-ui/<任务名>`；显式输出路径始终优先，截图和正式图片处理还有各自的 cwd 要求。

任务已指定截图工具时照用；宿主提供下节列出的专用工具时用宿主的。其余情况用 `shoot.mjs` 取证：它起一个独立的临时浏览器，不碰用户的浏览器数据，并且带可读性检查，环境里的通用浏览器工具替代不了这一步。点击、填写、提交和刷新读回已经由 `--steps` 走过的，不再开第二个浏览器重跑；只有 `--steps` 表达不了的连续交互才加用通用浏览器。缺 Node 22 或没有可用的 Chrome、Chromium、Edge 时，再退回通用浏览器截图。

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

| 要什么 | 加上 |
| --- | --- |
| 按任务设备取标准视口 | 跨端用 `index.html --size desktop,mobile --out shots`；单端用 `--size mobile` 或 `--size desktop`（省略尺寸默认手机；只看整体可加 `--thumb`） |
| 一次截完多个候选并出并排图 | 直接传候选目录（如 `explore`）或多个 HTML 文件，同一次浏览器会话截完并自动出 `sheet.png` |
| 只看改过的局部组件或区域 | `--selector ".card"`，自动滚入视口并只截该元素区域 |
| 页面本来就用 URL 参数切视图 | `index.html --param tab --states queue,points --out shots`，如 `?tab=points` |
| 一次取多个交互态并命名 | `--steps "open: click .open" --steps "submit: click .open; fill #name 内容; click .submit" --out shots`；各组重新打开页面，组内写全入口步骤 |
| 需要核对长页滚动动效 | `--frames 8 --steps "scroll 600; scroll 600; scroll 600"`，按页面长度多写几步；录屏条件见上文 |
| 给用户指出问题：在元素上画框、标编号 | `--mark "1=.page-head .btn; 2=.toggle-row"` |
| 看清一段过渡 | `--frames 8 --steps "click .open"`，只出带时间的序列图；录屏条件见上文 |
| 把几张图拼成一张对比图，不需要页面 | `--stitch a.png --label 修改前 --stitch b.png --label 修改后` |
| 按共有元素统一比例并裁同一区域 | `--stitch a.png --match-width 240 --stitch b.png --match-width 300 --crop "0,0,800,600"`；以首图元素宽为准，裁切坐标在统一比例后；已知倍数时各图改用 `--scale`，完整写法见 `--help` |

用真实视图或命名动作组合批，生成具名 PNG 和一份 `report.json`，避免分次输出的 `index-2.png` 等编号碰撞，不另写报告合并脚本；两者合用时，每个视图都会执行每组动作。

交互从真实入口走到结果：保存后刷新或重新进入读回，失败后恢复到可重试状态；留对应截图或操作记录，不能执行就写明未验证，浏览器分工沿用开头。完整动作与输出见 `node <skill>/scripts/shoot.mjs --help`；拿不准先加 `--dry-run`，不启动浏览器。超时自动放宽时限重跑一次，仍失败按报错命令重跑。

本地相对路径和 `file:///` 地址都保留查询参数与锚点，例如 `"index.html?season=summer#top" --query "lang=zh" --states idle,done`。文件解析、`--root` 边界检查与输出文件名只使用纯路径。合并时先保留地址参数，再由 `--query` 覆盖同名参数（重复值全部保留），最后由 `--states` 覆盖状态参数；其他参数与锚点保留。地址含 `?`、`&` 或 `#` 时给整个地址加引号。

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

交给评审前先自己看一眼：默认状态是不是已经加载完，遮字版有没有把图形也一起盖掉。证据有错先重截，再交给评审。汇总里提示录屏或序列图和截图不一致时，静止的终态以截图为准，再单独查看那一段操作或补序列图核对过渡。序列图能判断状态与变化，不能据此宣称正常速度下的手感已验证。画面是空的 WebGL 截图不能当证据。

截图和取证优先用这里的截图工具。确实要自己写浏览器脚本（例如 Puppeteer 或 Playwright）时，启动参数加 `--use-mock-keychain --password-store=basic`，并用临时的用户数据目录；否则在 macOS 上会反复弹出钥匙串授权窗口，打断用户。

标准截图写入 `report.json.lint` 的提示（`--thumb` 跳过），先修再看；若风格或业务明确需要（如品牌色标签、粗体定价、多系列图表），可在交付说明里写一句理由保留，不必为凑 0 毁掉合理设计：

- **文字对比度不达标**：14px 以下的小字和输入框占位文字 <4.5:1，其他文字和有值的文本控件 <3:1，大字 <2.5:1。真实底色含伪元素底板；图片/视频/canvas/背景图/渐变不明则跳过。
- **文字小于 11px**：可见文字 ≥2 字符及启用态文本控件；sup/sub、SVG、transform 缩略容器除外。字号 ≤0px 或普通文字无面积，跳过小字/对比度；隐藏/禁用/非文本输入控件不查。
- **多行正文行高过紧**：正文含中文 ≥30 字，否则 ≥60 字符，且高 ≥1.8 行；行高中文 <1.4 倍字号、英文 <1.3 倍时提示。
- **首屏有内容停在透明状态**：出场动画可能未触发。
- **手机上输入框字号小于 16px**：视口宽不超过 480px 时，启用态文本控件字号 <16px，聚焦时 iOS 会自动放大页面。
- **用边框或静态阴影分组过多**：首屏或同屏有 3 块以上各自加框或带静态阴影/伪边框（`box-shadow`）的区块，或一块加框容器里又有 2 个以上加框的小块（不算输入框与单控件字段壳、表格、图片、按钮、浮层、仅画单/双侧的通栏结构线及单边 `inset` 细线）。
- **弹窗的操作按钮不在视口内**：打开着的弹窗里有表单或输入控件，而它的提交按钮或最后一个按钮在视口外、或被弹窗内部的滚动区裁掉，要滚动才够得着。带 `--steps` 把弹窗打开再截才查得到。
- **圆点/胶囊状态堆砌（`aiStatusSlop`）**：圆点配彩色状态纯文本（无浅底胶囊背景）、同列表/同屏重复出现 ≥2 处带圆点/胶囊或命中状态词表的非红橙常规状态彩色词，或同行副标题与状态列完整重复状态词（豁免红橙告警、普通品牌色分类标签、金融涨跌 `▲▼`、地图、图表图例、品牌 Logo 与主操作按钮）。
- **滑条或进度轨道过粗（`chunkySliders`）**：线性滑条、进度条轨道高度 >6px（`input[type=range]` 仅在 `appearance: none` 且自身有可见底色时按高度判断，豁免圆形进度环、音频频谱与视频多轨时间轴）。
- **大号指标数字字重过重（`heavyDisplayNum`）**：同视口带宽内出现 ≥3 个并列纯指标数字同时 `>=24px` 且 `font-weight >= 600` 时提示拉开数字与标签字重层级（豁免 `h1–h3`、按钮与品牌 Logo）。
- **正文与列表字重过重（`heavyWeightOveruse`）**：全屏按字符数加权 `>=35%` 可见非标题/非按钮文本用 `font-weight >= 600`（或 `>=75%` 用 `>=500`，总节点 `<8` 豁免），提示改用 `400` 正文与 `400–500` 列表，靠字号与墨色深浅拉层级（豁免 `h1–h6`/`dt`/`legend`/`summary`、按钮/主 CTA、品牌 Logo 与表格 `<th>`）。
- **移动端导航或快捷区臃肿（`mobileChromeBloat`）**：仅 `≤480px` 视口检测固定/吸顶底导 >5 项，以及 4 个可点击项组成的 2×2 肥胖快捷卡（豁免普通页脚、大号标题顶栏与商品大图瀑布流）。
- **彩底小图标圆圈过多（`decoIconCircles`）**：同屏出现 ≥3 个 `20–56px` 不含文字且含 `<svg>`/`<i>` 的彩底圆角装饰图标壳（豁免步骤序号圆、首字母头像、品牌 Logo、头像与交互按钮/FAB）。
- **中文页混入英文整句（`bilingualLeakage`）**：`<html lang="zh*">` 且中文词占比 >30% 时，正文/引文/图注中出现 ≥4 个连续英文词且含 ≥2 个常见英文虚词（豁免 `h1–h6`、`nav`、`<code>`/`<pre>`、全大写标语与首字母大写专名串）。

根宽 >视口+2px 且 html/body 均非 `overflow-x:hidden/clip` 时，`issues` 单报“横向溢出：页面宽 Xpx，视口 Ypx”及最多 3 个可见越界元素/超出 px；裁切出血、未撑宽根文档的局部轮播除外。

清零后仍看截图；401/404 等非画面问题记入交付，不改业务代码。

## 写可操作的小样

方向探索阶段的首屏不做交互，用不到这一节；选定方向后做完整页面时再用。存量项目优先沿用已安装的组件库、图标库、样式体系与技术栈。新建项目按用户约束、技术栈和主要交互选择组件基础，原生控件、轻量基础组件或完整组件库均可，不强制引入完整库；已有工程或交付约定优先于下面的独立 HTML 小样做法。

独立小样不额外引入构建链，用原生脚本或轻量库实现真实的筛选、切换与详情交互。正式入口 HTML 的本地依赖放到同目录的 `vendor/` 再引用，过程小样及其依赖才放任务目录。
