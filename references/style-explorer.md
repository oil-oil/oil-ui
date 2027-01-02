# 对比页

把多个设计方向，或者页面的改前和改后，组装成一个可以离线打开的对照页面。对比页的外壳只负责比较和确认，不带风格倾向，也不作为界面的视觉参考。

## 什么时候用哪种模式

| 场景 | 模式 | 什么时候不用 |
| --- | --- | --- |
| 比较多个设计方向、版式或改动档位 | `explore`（默认） | 用户已经定好方向，直接做单页即可 |
| 存量页面优化后要交付多页对照、多个微调方案，或用户明确要看交互式改前/改后对比 | `compare` | 改动很小、单处局部微调，直接用 `shoot.mjs --stitch` 拼静态图即可 |

**不要为了凑画面额外重画“改前”。** 做改前/改后对照时，改前一律使用已有页面或改前基线截图，只在真正需要对照审阅时组装对比页。

## 国际化

对比页外壳内置中文与英文界面文案，由 `manifest.json` 顶层的 `"lang": "zh"` 或 `"lang": "en"` 指定；省略时自动跟随浏览器语言。外壳只切换自身控件、标签和提示文字，你在 manifest 里填写的项目名、方向名和改动说明会原样保留，按用户当前使用的语言写即可。

## 准备输入

一轮只生成一个对比页。候选能跑就用真实页面：单独写的 HTML 小样直接嵌入，项目里的方案用本机地址，拿不到可运行页面时用截图。

### 1. 多方向探索（`explore`，默认）

把候选 HTML 放进一个目录后传目录，也可以直接传几个 HTML 文件。显示名取 `<title>`，没有标题时取文件名。同目录有 `manifest.json` 时会读取它补充方向信息；没有 manifest 也能生成。

最小的 `manifest.json`：

```json
{
  "candidates": [
    {"source": "a.html"},
    {"source": "b.html"}
  ]
}
```

| 特殊情况 | 在 manifest 里加 |
| --- | --- |
| 固定画布的界面 | 顶层或候选里加 `"nativeViewport": "宽x高"` |
| 自己写的可操作小样 | 候选加 `"interactive": true` |
| 需要启动服务才能看的页面 | 候选加 `"kind": "url"` 和本机 `url`；顶层可加 `serve` 启动说明 |
| 改动已有页面 | 把现状也放进来，并加 `"baseline": true` |
| 只有截图 | 候选加 `"kind": "image"`，`source` 指向截图 |
| 附带完整风格目录入口 | 顶层加 `"catalog"`（本地 HTML 路径或 `https://` 地址；图片候选同级存在 `catalog.html` 时自动识别，设 `false` 关闭） |

HTML 和图片候选只需填写 `source`；本机地址候选按上表填写 `url`。候选来自方向卡时，每个候选再填 `name`、`concept`（北极星那一句）、`typography`、`palette`（色值数组）和 `traits`，对比页把它们和画面一起展示，省略的项不显示。

### 2. 改前 / 改后对照（`compare`）

适合把一页或多页的“原页面”与“优化方案”并排或单张切换查看（单张下按住空格可瞬间闪看改前），右侧附目录与编号改动清单，并支持悬停/点击改动项时在左右画面对应位置标出序号圆点。

最小的 `manifest.json`：

```json
{
  "mode": "compare",
  "project": "项目名",
  "lang": "zh",
  "items": [
    {
      "id": "overview",
      "name": "页面名称",
      "kind": "简化",
      "summary": "一句话概括核心改动",
      "before": "before.png",
      "after": "after.png",
      "points": [
        {
          "title": "改动标题",
          "detail": "问题与改法说明",
          "beforePos": [42, 28],
          "afterPos": [42, 22]
        }
      ]
    }
  ]
}
```

- `before` 和 `after` 可直接写文件路径（按扩展名自动识别图片或 HTML），也可写成对象 `{"kind": "html" | "image" | "url", "source": "...", "interactive": true, "nativeViewport": "1280x900"}`。
- `kind`、`summary`、`points` 均为可选，省略时不显示。
- `points` 中的定位坐标 `beforePos` / `afterPos` 为画面宽高百分比 `[x, y]`（0–100），悬停或点击对应改动条时会在改前与改后画面上标出编号圆点。可结合截图位置准确标注改动区域；无法准确确定位置时可省略坐标字段，只保留文字清单，不靠胡猜凑数。

其他字段写法见生成器的 `--help`。

## 生成和打开

```text
python3 <skill>/scripts/build_explorer.py <候选目录或 manifest.json>
```

没有 `python3` 命令时换成 `python` 或 `py -3`。默认输出在输入旁边：`explore` 模式为 `style-explorer.html`，`compare` 模式为 `before-after.html`，也可用 `--output` 指定路径。修改输入后加 `--force` 重新生成。只要用户要求视觉对比多个方向或设计稿，必须运行本生成器组装标准对比页，不得静默手写自定义对比 HTML（如 `index.html`、`design-review.html`）绕过；交付前核对生成器已运行且交付链接指向其输出文件。生成器会把要改的地方一次列出来；确实无法运行时，直接把独立候选文件留给用户并如实说明失败原因，不临时另写一套工具。

有本机地址候选时，交付时让开发服务器开着。用户之后说“打开对比页”：读 manifest 里的 `serve`，在 `cwd` 里后台运行 `command`，等 `url` 能访问了再打开对比页。

## 记录选择

用户点“选择”或“确认这版”会复制一句话给 Agent。用户粘贴它或直接说出选择后，按轮次和编号对照当前 manifest，确认是这一轮的，把选择和备注更新到设计说明，再回到生成这个对比页的流程接着做。对比页不会写回任何文件，也不会自动给 Agent 发消息。

交付前核对候选：HTML 候选对候选目录跑一次 `node <skill>/scripts/shoot.mjs <manifest 所在目录> --size desktop --thumb --out shots/explore`；纯图（`kind: "image"`）或 URL 候选不走这条命令，改用同顺序原图 `--stitch` 核对，或对 URL 传实际运行地址逐项打开核对。每张画面须与 manifest 里写的页面、状态、视口一致，中文字体真实渲染出来。判断文字大小和细节时看单张实际尺寸。对比页本身的功能由 Skill 自带测试保证，任务里不验证、不读模板源码。候选与条目的 `id` 只用小写字母、数字、连字符和下划线（如 `w01`、`overview`）。
