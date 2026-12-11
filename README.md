# ppt2notes · 把课件 PPT 变成可打印的复习讲义

把一门课的全部 `.ppt` / `.pptx` 喂进来，产出一份 A4 讲义 PDF：
**每章配视频课 → 知识点 → 易错点 → 课件同源例题（含答案）→ 作业题号对照 → 速记**。

在真实课件上跑过：87 页课件 → 13 页 PDF；7 个 `.ppt` 共 861 页 → 14 页 PDF。全流程 **25 分钟 ~ 1 小时**（大头是排版修正，不是内容）。

---

## 它解决什么问题

期末复习时，课件页数动辄几百页、公式零散、例题没答案、作业题号还得自己翻书。这套流程把「读课件」换成「读一份 10 多页的讲义」，并且每章开头直接给出配套视频课，缺哪块就去补哪块。

产出物的结构是固定的，换课程只换内容：

```
封面（含学完需要多久）
00 课程地图：章 / 课件页数 / 作业题号 / 本章核心
01…0N 每章：配套课程条 → 知识点 → 易错点 → 课件同源例题
末节：作业清单 + 必背公式 + 「一考就错」清单
```

---

## 环境要求（Windows）

| 依赖 | 用途 | 说明 |
|---|---|---|
| Microsoft PowerPoint | `.ppt` → `.pptx`、导出页图 | 走 COM，不依赖 LibreOffice，保真度更高 |
| Python + `python-pptx` | 逐页抽文本/表格/备注 | `pip install python-pptx` |
| Python + `PyMuPDF` | PDF 自检（页数、残页、页图） | `pip install pymupdf` |
| Microsoft Edge | 无头打印 PDF | 系统自带，CJK 字体渲染正常 |

Python 3.9+ 即可；`render.ps1` 会自动在 `py -3.14 / py -3 / python / python3` 里找一个能 `import fitz` 的解释器。

---

## 快速开始

```powershell
# 0. 建课程目录（raw 放原始课件，其余自动生成）
New-Item -ItemType Directory course\raw -Force
Copy-Item D:\课件\*.ppt course\raw\

# 1. 转换 + 抽文本（需要 python-pptx）
.\scripts\convert.ps1 -RawDir course\raw -SrcDir course\src
Get-ChildItem course\src\*.pptx | ForEach-Object {
    py -3.14 .\scripts\extract.py $_.FullName ("course\out\" + $_.BaseName + ".json")
}

# 2. 复制模板，按 digest 填内容
Copy-Item .\templates\notes.html course\out\notes.html

# 3. 渲染 PDF 并自检（页数 + 残页 + 页图）
.\scripts\render.ps1 -Html course\out\notes.html -Preview
```

`render.ps1` 的输出长这样，`lowest_y` 过小的页就是「只有一两行」的残页，必须修：

```
pages: 14
  p1   lowest_y=575
  ...
  p12  lowest_y=289  <-- 残页?
residual pages: [12]
```

---

## 目录约定

```
course/
├─ raw/      原始课件（只读，不要改动）
├─ src/      转换后的 .pptx
├─ slides/   可选，每页 PNG（需要看原版面时导）
└─ out/      逐页 JSON、讲义 HTML、PDF、预览图
```

脚本与模板与课程分离，所有课程复用同一套。

---

## 脚本说明

| 文件 | 作用 |
|---|---|
| `scripts/convert.ps1` | 批量 `.ppt` → `.pptx`（PowerPoint COM），可同时导出每页 PNG |
| `scripts/extract.py` | 一个 pptx → 逐页 JSON：`no / title / text / tables / notes`，递归展开 group shape |
| `scripts/fixmath.py` | 把 HTML 里的 `\(...\)` 行内 LaTeX 换成纯 HTML（Unicode 符号 + `sup`/`sub`），不依赖 MathJax |
| `scripts/render.ps1` | Edge 无头打印 PDF，并用 PyMuPDF 做页数统计、残页检测、页图导出 |
| `templates/notes.html` | 讲义骨架：A4 版式、章节结构、例题卡、配课条、上划线类，全部样式已调好 |

---

## 排版规范（改模板前先看这张表）

| 类名 | 作用 | 注意 |
|---|---|---|
| `@page { size:A4; margin:15mm 13mm }` | 页面尺寸 | 必须写，否则边距失控 |
| `.page` | 强制翻页 | `page-break-before:always`，**给太密会出现半空页** |
| `h2.sec` + `.idx` | 章标题 + 编号 | 一章一页 |
| `.course` | 章首「配套课程」条 | 视频课放章首，别在文末再做汇总表 |
| `.box` / `.box.key` / `.box.warn` | 结论 / 强调 / 易错 | 每章 1~2 个，别超 3 个 |
| `.qa` + `.q` + `.ans` | 例题卡 | 题面加粗，答案绿色加粗 |
| `.n` | 单字符上划线（`A` 的非） | `text-decoration:overline`，只适合**单个变量** |
| `.bar` | 多字符上划线（`A+B` 整段取反） | `inline-block + border-top`，嵌套取反必须用它 |
| `.durrow` / `.durcell` | 封面「学完要多久」四格 | 口径见下 |

**公式一律不写 LaTeX**：Edge 没有 MathJax，`\(...\)` 会原样漏到 PDF 里。手写 `sup`/`sub`，或写完跑一次 `fixmath.py`。

---

## 学习时长怎么估（封面那一块）

| 项 | 口径 | 示例（14 页讲义 / 21 题） |
|---|---|---|
| 通读知识点 | 正文页数 × 5 min | 12 页 → 60 min |
| 做例题 | 题数 × 4 min（含重算） | 21 题 → 85 min |
| 速记 + 对作业 | 固定 30 min | 30 min |
| 配套视频（可选） | 按清单实际时长 | 180 min |

合计给两个数：**不含视频 ≈ 3 h**、**连视频 ≈ 6 h**，再补一条「赶时间的最小路径」。

---

## 踩过的坑

| 坑 | 现象 | 解法 |
|---|---|---|
| LaTeX 不渲染 | PDF 里出现原样 `\(x\)` | 不写 LaTeX，或先跑 `fixmath.py` |
| 上划线只盖住一个字母 | `(AB)·(CD)` 看似只反了 A | 多字符取反用 `.bar`，单变量才用 `.n` |
| 上划线盖到上标 | `JQⁿ` 的 n 被划进横线读成 (JQ)ⁿ | 横线只包 `Q`，`<sup>n</sup>` 放在 span 外 |
| 分页过密 | 出现只剩半页的残页 | 合并相邻小段，或把该处 `.page` 降级成普通 `div` |
| 只剩一两行的残页 | 末页只有一段答案 | 压到一行让它落回上页；或补一节真有用的内容填满 |
| div 不配平 | 版面整体塌掉 | 删一个开标签就补一个；改完立刻渲染看 |
| 上标被折行 | 显示成 `2-1 49` | 加 `sup,sub{white-space:nowrap}` |
| 直接抓分享页 | 只拿到空壳 HTML | 用对应平台的解析工具，别用通用抓取 |
| 课件是图片型 PDF | PyMuPDF 抽全文每页只有几十字，extract 路线失效 | 渲染成 PNG 走 Windows OCR；OCR 只用来认主题和作业页号，正文自己重写 |

---

## 版权

本仓库只放**工具与模板**，不包含任何课件原文、他人讲义成品。转换出的 `raw/`、`src/`、`out/` 已在 `.gitignore` 中排除——课件版权属任课教师，公开前请自行确认授权。

## License

MIT

## 已生成的样张

| 课程 | 成品 | 规模 |
|---|---|---|
| 数字逻辑设计 | `examples/数字逻辑设计/` | 7 个 `.ppt`（861 页）→ **14 页** |
| 计算机系统基础 | `examples/计算机系统基础/` | 6 章图片型 PDF（538 页）→ **19 页** |

**数字逻辑设计**：`数字逻辑设计-知识点与例题精讲.pdf`（14 页 A4，7 章 + 21 道例题）+ 同源 `notes.html`。输入 7 个 `.ppt` + 一份作业汇总，从转换到出 PDF 约 1 小时。

**计算机系统基础**：`计算机系统基础-知识点与例题精讲.pdf`（19 页 A4，6 章 + 38 道例题 + 一道串六章综合题）。输入是 6 个**图片型 PDF**（538 页，无文本层），走了 OCR 分支：PyMuPDF 以 130 dpi 渲染每页 → Windows 自带 OCR（`Windows.Media.Ocr`，须从 PowerShell 5.1 调 WinRT）逐页识别 → 正则清洗（汉字间空格、页脚长标题、`- N/M页 -` 页眉）。OCR 文本只用来判定"这门课讲了哪些主题、作业题在第几页"，技术表述按教材口径重写，不照抄识别结果。

注意：样张里的知识点结构与例题来自课堂讲授的整理与补写，课件原文版权属任课教师，复用内容前请自行确认授权。
