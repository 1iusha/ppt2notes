# ppt2notes · 课件整理工具

从 PPT、PPTX、雨课堂 PDF 或课程笔记出发，按需要选择一个独立入口。作者或模型整理内容，脚本负责排版。两种输出可以单独制作。

| 想得到什么 | 入口 | 默认输出 |
|---|---|---|
| 打印或批注的复习讲义 | [ppt2notes · 课件转讲义](SKILL.md) | 一个 A4 PDF 文件 |
| 手机和电脑上阅读的课程网站 | [ppt2web · 课件转网页](ppt2web/SKILL.md) | 一个含 5 个文件的静态网站目录 |

下方命令都在仓库根目录执行，使用 Python 3.10+ 和随附样例。制作新课程时，先复制对应的内容模板，按原课件替换题目、推导、来源和章节。换模型时让它读取所选入口的 SKILL.md，并使用对应目录里的脚本与资源。

## ① 课件转讲义

[打印模板](templates/notes.html) · [版式参数与制作步骤](references/print.md) · [技术复核](references/technical-review.md)

- **纸张与字体**　A4 纵向，上下留 17 mm，左右留 18 mm。封面标题用 34pt 宋体，章标题 20pt，正文用 10.3pt 无衬线字体，行距 1.65 倍。
- **封面与正文**　白底配深色文字，青绿 `#087462` 标记章节、链接和解题步骤。封面左侧写课名，右侧放占宽 34% 的几何线稿。用细横线分隔资料范围和复习时间。
- **分页**　每个 `.page` 对应一张纸，例题和解答放在同一个 `.qa` 中。先核对公式与出处，再逐页查看图片。过长的推导分步拆页。

```sh
python -m pip install lxml pymupdf playwright
python -m playwright install chromium
python scripts/build_notes.py templates/notes.html --out out/notes.pdf
```

只生成 `out/notes.pdf`。需要页图时加 `--preview out/proof`。已安装 Chromium 或 Edge 可直接传 `--browser 可执行文件路径`。请安装中文黑体和宋体。打印无需网站目录、网页脚本或课程标识。

## ② 课件转在线网页

[网页内容模板](ppt2web/templates/course.html) · [网页布局与制作步骤](ppt2web/references/reader.md) · [交互检查](ppt2web/scripts/check_reader.py)

- **首屏**　内容居中，最大宽度 1120px。封面由 `#e8f7f1` 渐变到 `#d3f0e6`，圆角 22px。左边排短标题、宋体课名、统计和操作按钮，右边放宽度 56% 的网格曲面插图。
- **课程目录**　桌面左列逐行排列章节，右列占 31%，放自测、速查与进度。屏宽不超过 800px 时工具前置，阅读目录改用抽屉。正文最大宽度 790px，宽表在表内横向滚动。
- **阅读与自测**　按知识点分节，长度不受 A4 限制。搜索、深浅色、继续阅读和限时自测由本地脚本实现。按课程标识分别保存进度与作答。

```sh
python -m pip install lxml
python ppt2web/scripts/build_web.py ppt2web/templates/course.html --slug data-structures --out out/site
```

打开 `out/site/index.html` 即可阅读。建站不需要 PDF、打印引擎或在线字体。只有显式传入 `--pdf 已有文件.pdf` 才复制附件并显示预览和下载。确认各节与 PDF 页码完全对应后才加 `--page-links`。

可选的六种屏宽检查需要 Playwright 和 Chromium，截图保存在站点目录外。

```sh
python -m pip install playwright
python -m playwright install chromium
python ppt2web/scripts/check_reader.py out/site --screenshots out/preview
```

发布时只上传站点目录。旧版 `scripts/build.py` 现在只调用网页生成器，不会再自动打印。两种格式都需要时，分别运行两条生成命令。可将已核对的 PDF 作为附件交给网页命令。

---

## 验证两条流程相互独立

装好上述完整测试依赖后，在仓库根目录运行 `python tests/test_outputs.py`。测试会禁止网页生成器加载打印引擎和 PDF 解析器，移除打印样例中的网站属性，再核对两种输出的文件清单与可选附件。使用系统浏览器时可将环境变量 `CHROMIUM` 设为可执行文件路径。

## 附录 · Windows 课件提取与打印工具

| 依赖 | 用途 | 说明 |
|---|---|---|
| Microsoft PowerPoint | `.ppt` → `.pptx`、导出页图 | 走 COM，不依赖 LibreOffice，保真度更高 |
| Python + `python-pptx` | 逐页抽文本/表格/备注 | `pip install python-pptx` |
| Python + `PyMuPDF` | PDF 自检（页数、残页、页图） | `pip install pymupdf` |
| Microsoft Edge | 无头打印 PDF | 系统自带，CJK 字体渲染正常 |

推荐 Python 3.10+；`render.ps1` 会自动在 `py -3.14 / py -3 / python / python3` 里找一个能 `import fitz` 的解释器。

---

### 从旧版 PPT 提取课件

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

# 3. 公式清洗：写过 LaTeX 就必须跑；--check 只体检不改文件，有残留退出码 1
py -3.14 .\scripts\fixmath.py course\out\notes.html

# 4. Windows 下也可以使用 Edge 单独打印讲义
.\scripts\render.ps1 -Html course\out\notes.html -Preview

# 5. 独立技术复核：普通模型起草后，由高级模型按 references/technical-review.md 从零重算
#    P0/P1 问题修完并复查后才交付；不得只审排版和措辞
```

## 两段式交付：初稿与技术复核分开

- **普通模型做初稿**：解析课件、写知识点和例题、排版、跑公式与残页自检。
- **高级模型做技术复核**：每道例题独立重算、每段汇编排栈、核对概念前提和速记表，输出 P0/P1/P2 问题表。
- **P0（答案/代码/公式错）与 P1（缺关键前提、会误导背诵）必须修完并复查**，再交付和推送。
- 实际模型档位以用户或平台选择为准，不得把同模型复查包装成“高级模型复核”。当前环境无法指定高级模型时应明说；用户接受后才能用同模型独立上下文从零重算替代，并在交付说明里写清实际复核方式。
- 复核清单和输出格式见 [`references/technical-review.md`](references/technical-review.md)。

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

打印命令与网页命令各自维护内容模板。原件与输出目录分开存放。

---

## 脚本说明

| 文件 | 作用 |
|---|---|
| `scripts/convert.ps1` | 批量 `.ppt` → `.pptx`（PowerPoint COM），可同时导出每页 PNG |
| `scripts/extract.py` | 一个 pptx → 逐页 JSON：`no / title / text / tables / notes`，递归展开 group shape |
| `scripts/fixmath.py` | LaTeX → 纯 HTML。行内 `\(..\)` 和整段 `\[..\]`、`$$..$$` 都认：`\frac` 转成真上下分式，`\oplus \times \le \to` 等转 Unicode，`^{}`/`_{}` 转 `sup`/`sub`。`--check` 只体检，有残留退出码 1 |
| `scripts/render.ps1` | 打印前先过 LaTeX 残留闸门（有残留直接拒绝出 PDF），再用 Edge 无头打印，并用 PyMuPDF 做页数统计、残页检测、页图导出 |
| `templates/notes.html` | 讲义骨架：A4 版式、章节结构、例题卡、配课条、上划线类、公式类（`.fml .fr .nu .de .sq`），全部样式已调好 |
| `references/technical-review.md` | 独立技术复核规范：普通模型起草、高级模型复核，含必查清单、P0/P1/P2 分级和修订闭环 |

---

## 讲义版式

新建讲义时复制 `templates/notes.html`，替换所有示例内容、属性和链接。样式与封面图在同一文件内，打印时无需联网。已生成的讲义保留原样。

- 默认保留主题色和插图，长课名先检查标题换行。
- 按物理页码为每页设置唯一的 `id="pN"`，与课程地图的 `href="#pN"` 对应。视频链接用课程名和讲次做链接文字。
- 一道题和它的解答共用一个 `.qa`。真值表可用 `<table class="matrix">`，表头放在 `<thead>` 中。过长的推导应按步骤分段。
- 使用 A4、100% 比例打印，关闭浏览器自带页眉页脚。支持 CSS 页边距框的浏览器会在正文右下角标注页码，封面计入总页数但隐藏页码。残页检查忽略底部 10 mm 内的「页码 / 总页数」。

### 排版规范

| 类名 | 作用 | 注意 |
|---|---|---|
| `@page { size:A4; margin:17mm 18mm }` | 页面尺寸 | 必须写，否则边距失控 |
| `.page` | 强制翻页 | `page-break-before:always`，**给太密会出现半空页** |
| `h2.sec` + `.idx` | 章标题 + 编号 | 用编号代替重复的「第 N 章」 |
| `.course` | 章首「配套课程」条 | 视频课放章首，别在文末再做汇总表 |
| `.box` / `.box.key` / `.box.warn` | 结论 / 强调 / 易错 | 每章 1~2 个，别超 3 个 |
| `.qa` + `.q` + `.ans` | 例题卡 | 题面加粗，解题标记用强调色 |
| `.n` | 单字符上划线（`A` 的非） | `text-decoration:overline`，只适合**单个变量** |
| `.bar` | 多字符上划线（`A+B` 整段取反） | `inline-block + border-top`，嵌套取反必须用它 |
| `.durrow` / `.durcell` | 封面复习时间估算 | 口径见下 |
| `.fml` / `.m.blk` | 独占一段的块公式（`\[...\]` 转出来的落点） | 上下留白一致，别在 `p` 里再套块级 span |
| `.fr` > `.nu` / `.de` | 上下分式（分子 / 横线 / 分母） | `\frac{a}{b}` 的落点；嵌套超过两层就别用分式了 |
| `.sq` | 根号内的上横线 | `\sqrt{a+b}` 的落点 |

**公式优先手写成纯 HTML**：`sup`/`sub` 管上下标，`.n` / `.bar` 管取反，`⊕ × ≤ →` 直接用 Unicode 字符。
图快写 LaTeX 也行，但**必须跑一次 `fixmath.py`**——默认构建关闭了脚本，网页公式也应能离线阅读，
`\[ \frac{a}{b} \]` 会原样印成反斜杠。`render.ps1` 已内置同样一道闸门，有残留会直接拒绝出 PDF。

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
| LaTeX 不渲染 | 纸上出现 `\[ \frac{...}{...} \]`、`\text{}` 原样文字 | 打印不应依赖外部脚本。跑 `fixmath.py`；`render.ps1` 的闸门会拦住 |
| 分式挤成一行 | `指令条数 × CPI / f` 不好读 | 用 `.fr/.nu/.de` 上下分式，`fixmath.py` 会自动生成 |
| 上划线只盖住一个字母 | `(AB)·(CD)` 看似只反了 A | 多字符取反用 `.bar`，单变量才用 `.n` |
| 上划线盖到上标 | `JQⁿ` 的 n 被划进横线读成 (JQ)ⁿ | 横线只包 `Q`，`<sup>n</sup>` 放在 span 外 |
| 分页过密 | 出现只剩半页的残页 | 合并相邻小段，同步调整页码与回链 |
| 只剩一两行的残页 | 末页只有一段答案 | 压到一行让它落回上页；或补一节真有用的内容填满 |
| div 不配平 | 版面整体塌掉 | 删一个开标签就补一个；改完立刻渲染看 |
| 上标被折行 | 显示成 `2-1 49` | 加 `sup,sub{white-space:nowrap}` |
| 直接抓分享页 | 只拿到空壳 HTML | 用对应平台的解析工具，别用通用抓取 |
| 课件是图片型 PDF | PyMuPDF 抽全文每页只有几十字，extract 路线失效 | 渲染成 PNG 走 Windows OCR；OCR 只用来认主题和作业页号，正文自己重写 |

---

## 版权

课程原件与公开讲义分开管理。转换出的 `raw/`、`src/`、`out/` 已在 `.gitignore` 中排除——课件版权属任课教师，公开前请自行确认授权。

## License

MIT

## 已生成的样张

| 课程 | 成品 | 规模 |
|---|---|---|
| 数字逻辑设计（逻辑设计） | `examples/数字逻辑设计/` | 7 个 `.ppt`（861 页）+ 课程要点 13 页 + 习题答案 146 页 → **18 页** |
| 计算机系统基础 | `examples/计算机系统基础/` | 6 章图片型 PDF（538 页）→ **23 页** |

**数字逻辑设计（逻辑设计）**：`数字逻辑设计-知识点与例题精讲.pdf`（18 页 A4，7 章 + 41 道例题 + 8 题闭卷自测，另含资料索引、考前速查表与作业题号对照）+ 同源 `notes.html`。输入 7 个 `.ppt`（861 页）+《逻辑设计-课程要点》13 页 +《数字逻辑课后习题答案》146 页；2026-12-23 按新版 A4 印刷版式重排（`references/print.md`），技术复核为同模型独立上下文从零重算（见工作目录 `复核结论.md`）。

**计算机系统基础**：`计算机系统基础-知识点与例题精讲.pdf`（23 页 A4，6 章 + 38 道例题 + 一道串六章综合题）。输入是 6 个**图片型 PDF**（538 页，无文本层），走了 OCR 分支：PyMuPDF 以 130 dpi 渲染每页 → Windows 自带 OCR（`Windows.Media.Ocr`，须从 PowerShell 5.1 调 WinRT）逐页识别 → 正则清洗（汉字间空格、页脚长标题、`- N/M页 -` 页眉）。OCR 文本只用来判定"这门课讲了哪些主题、作业题在第几页"，技术表述按教材口径重写，不照抄识别结果。

注意：样张里的知识点结构与例题来自课堂讲授的整理与补写，课件原文版权属任课教师，复用内容前请自行确认授权。
