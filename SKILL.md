---
name: ppt2notes
description: 把 PPT、PPTX、雨课堂导出的图片 PDF 或已有课程讲义整理为中文复习资料、可打印 A4 PDF 与 GitHub Pages 在线阅读页。用户要求做讲义、考前速查、限时自测、课件转网页、更新课程站或沿用离散数学风格时使用。Use for lecture slides, study notes and course websites.
---

# 课件转复习讲义

除非用户另有指定，沿用[离散数学阅读页](https://1iusha.github.io/discrete-math/)的风格。即使无法联网，也使用本目录内的模板和脚本。只交付用户需要的格式。只要求下载课件时保留原件，不额外发布。

## 从资料到讲义

1. 盘点文件、实际页数、章号、缺章与重复项。保留原件。已有课件时直接读取。旧 PPT 可用 Windows 的 `scripts/convert.ps1` 转换，PPTX 用 `scripts/extract.py`。PDF 用 PyMuPDF 抽取并看原图。图片课件先渲染再识别，回看原图核对公式、上下标、图表、题号和页码。
2. 复制 [templates/notes.html](templates/notes.html) 到工作目录。保留样式、封面插图和元素结构，完整替换示例课程、数字、来源与内容。按 [references/reader.md](references/reader.md) 填页码和数据属性。已有匹配的 HTML 时可补齐属性直接复用。
3. 封面给出资料范围、复习顺序和估时。索引说明资料缺口。章内先讲问题、条件与方法，接易错点和逐步推导的例题。逐题标明文件与原页，另编题单独标注。按实际资料加视频、作业和出处链接。末尾安排限时自测、逐题答案与可跳转的速查表。没有依据时不编造页码、课时、外链或缺章内容。
4. 依 [references/technical-review.md](references/technical-review.md) 独立复算，记录未核实之处和实际复核方式。区分排版检查与内容复核。保留原有技术复核要求，不代替用户指定模型。
5. 从同一份 HTML 生成 PDF 和阅读页。内容修改回到源文件再构建。保留青绿主色、浅薄荷封面、几何线稿、宋体标题、清晰留白和细分隔线。直接复用 `assets/reader/` 内的界面、插图和交互，避免按文字重新设计，勿照搬旧站首页、历史样张或示例的统计值。

## 运行和验收

在本文件所在目录运行。把路径和 slug 换成本次课程。用单独输出目录，避免覆盖已有站点。安装 Python 3.10+、中文黑体/宋体、`lxml pymupdf playwright` 和 Chromium，已有 Chromium 或 Edge 可为后两条命令传 `--browser 可执行文件路径`。

```sh
python -m playwright install chromium
python scripts/fixmath.py course/notes.html --check
python scripts/build.py course/notes.html --slug course-name --out course/site
python scripts/check_reader.py course/site --screenshots course/preview
```

- 发现 LaTeX 时，备份后运行 `fixmath.py` 去掉 `--check` 进行转换，逐个核对未知符号。优先使用纯 HTML 公式。
- 用户提供原 PDF 时，核对逐页内容后为构建加 `--pdf 原件.pdf`，保留其原始字节。构建会检查 A4、页数与每页标题。仅有 PDF 时先忠实恢复可编辑正文和图表。若原件无法一一对齐，保留独立原件，说明重排情况。
- 检查 320、390、610、768、980、1350 像素布局、深浅色、搜索、章节跳转、自测与本地进度。查看截图、PDF 页图、公式和提醒的短页，核对每条来源。按 [references/reader.md](references/reader.md) 完成发布前后检查。未执行的验证如实说明。
- 只有用户要求发布时才部署。保留其他课程及原站入口。公开目录只放六个生成文件，不上传源课件、草稿、个人作答或登录资料。
