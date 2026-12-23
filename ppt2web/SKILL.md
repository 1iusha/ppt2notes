---
name: ppt2web
description: 把 PPT、PPTX、雨课堂课件、现有 PDF 或课程笔记制作成响应式在线阅读页、可搜索的课程网站或 GitHub Pages。用于课件转网页、在线复习、配套视频导航和课程站更新。用户只要可打印 PDF 时使用 ppt2notes。
---

# 课件转在线网页

独立生成静态网站。所有课程共用随附模板，模型只编写内容稿，必须实际运行生成器。禁止手写或仿制站点首页、CSS、导航和交互逻辑。直接从课件整理网页内容，不要求先写打印讲义，不启动打印引擎。只在用户要求网站附带现成 PDF 时加入附件。只在用户要求上线时部署。

1. 盘点资料，保留章号、缺章说明、来源和原件。PPT 可用 Windows 的 `scripts/convert.ps1` 转换，PPTX 用 `python scripts/extract.py input.pptx output.json`。读 PDF 可按需用 PyMuPDF，图片页需看图核对公式与标注。
2. 默认逐章[筛选配套视频](references/reader.md#配套视频)。先确认分集讲到本节考点，再优先选播放量和点赞数都高的视频。核对分集、时长和统计口径。用户要求不配视频或不联网时按其要求执行。
3. 复制 [templates/course.html](templates/course.html)，替换全部示例内容。根据概念分小节，不按纸张分页。每节先讲适用条件和方法，再写易错点、例题、推导与结论。标明课件原页或原创练习。只附核实过的视频和来源。保留正文例题及解析，移除独立自测、答题框、计时器、答案页和相关入口，原 PDF 保持不动。每个视频独占一个 .course。
4. 按 [网页排版与内容约定](references/reader.md) 填写数据属性。直接使用 `assets/reader/` 的静态模板。用 #087462 青绿、白底、薄荷渐变和右侧网格曲面组织首屏。宽屏左目录右工具，窄屏工具置顶，正文用宋体标题、无衬线文本、细分隔线与留白。
5. 执行下面的生成和检查。按 [技术复核要求](references/technical-review.md) 核对正文、题目、搜索命中和回看链接。用原构建命令追加 --check 核对产物与模板逐字节一致，再检查六种屏宽。必须从内容稿修正并重建，不能单独改成品。若环境不能执行脚本，说明未生成或未验收的部分。

## 独立运行

在本文件所在目录运行。使用 Python 3.10+。替换示例路径，选择独立且稳定的课程标识。生成网页仅需 lxml。

```sh
python -m pip install lxml
python scripts/build_web.py templates/course.html --slug data-structures --out out/site
python scripts/build_web.py templates/course.html --slug data-structures --out out/site --check
```

检查交互时另装 Playwright 与 Chromium。系统已有浏览器可传 `--browser 可执行文件路径`。

```sh
python -m pip install playwright
python -m playwright install chromium
python scripts/check_reader.py out/site --screenshots out/preview
```

默认交付 index.html、style.css、reader.js、mark.svg、surface.svg。检查 320、390、610、768、980、1350 像素下的截图。资料或标题改动后重建。网页中不能出现无效的下载按钮或串到其他课程的阅读进度。
