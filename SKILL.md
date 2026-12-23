---
name: ppt2notes
description: 将 PPT、PPTX、雨课堂导出的 PDF 或课程资料整理为中文复习讲义、可编辑的打印稿和 A4 PDF。用于课件转讲义、打印排版、例题精讲、纸质自测和考前速查。只要在线网页时使用 ppt2web。
---

# 课件转复习讲义

独立制作可打印的讲义。只输出用户要求的讲义文件，不生成网站，不需要站点目录、课程标识或网页组件。

1. 盘点资料、章号、重复项和缺章，保留原件。PPT 可用 Windows 的 `scripts/convert.ps1` 转换。PPTX 用 `python scripts/extract.py input.pptx output.json`。PDF 用 PyMuPDF 提取并看页图。图片课件先识别，再对照图表、公式、上下标和原页码。
2. 默认逐章[筛选配套视频](references/print.md#配套视频)。先确认分集讲到本节考点，再优先选播放量和点赞数都高的视频。核对分集、时长和统计口径。用户要求不配视频或不联网时按其要求执行。
3. 复制 [templates/notes.html](templates/notes.html)，完整替换样例。按 [打印版式与内容要求](references/print.md) 写封面、索引、正文、例题与速查。每章先写适用条件与关键方法，再写易错点和推导。区分课件原题和另编练习。资料缺失时保留原章号，明确说明缺口。
4. 保留 A4 纵向、上下 17 mm 左右 18 mm 的页边距。白底、青绿 #087462、左侧宋体标题与右侧几何线稿，正文用 10.3pt 无衬线字体、1.65 倍行距。使用细线分组，控制提示框数量。
5. 按 [技术复核要求](references/technical-review.md) 从题目独立复算，核对来源与作业页码。检查所有页面，修正溢出、截断、残页与公式。记录未核实的内容和实际复核方式。

## 独立运行

在本文件所在目录使用 Python 3.10+、中文黑体和宋体。以下命令演示样例，正式生成时替换路径。已安装 Chromium 或 Edge 时可略过浏览器安装，给最后一条命令加 `--browser 可执行文件路径`。

```sh
python -m pip install lxml pymupdf playwright
python -m playwright install chromium
python scripts/fixmath.py templates/notes.html --check
python scripts/build_notes.py templates/notes.html --out out/notes.pdf --preview out/proof
```

打印脚本只写目标 PDF。可选的 `--preview` 会额外输出逐页 PNG 供检查。需要可编辑稿时保留填写后的 HTML。只改打印稿时不运行任何建站、部署或浏览器交互测试。
