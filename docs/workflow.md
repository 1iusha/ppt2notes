# 从原课件到交付文件

[返回首页](../README.md)　·　[讲义入口](../SKILL.md)　·　[网页入口](../ppt2web/SKILL.md)

以下命令均从仓库根目录执行。先确定需要 PDF、网页还是两者。每种输出使用自己的模板和生成器，内容整理与技术复核由作者或模型完成。

## 准备原件

把每门课放在本地 `course/` 下的独立目录。用 `raw/` 保存只读原件，`src/` 放转换后的 PPTX，`slides/` 放可选的页图，`out/` 放提取结果、内容稿和输出文件。不要把原件、个人笔记、作答或预览图放进公开站点。

### PPT 和 PPTX

旧版 PPT 可在安装了 Microsoft PowerPoint 的 Windows 电脑上批量转换。下例假设课件已放入 `course/demo/raw/`。需要页图时在转换命令后加 `-ExportPng`。

```powershell
python -m pip install python-pptx
$dir = "course/demo"
New-Item -ItemType Directory -Force -Path "$dir/out" | Out-Null
./scripts/convert.ps1 -RawDir "$dir/raw" -SrcDir "$dir/src" -SlidesDir "$dir/slides"
Get-ChildItem "$dir/src" -Filter *.pptx | ForEach-Object {
    python scripts/extract.py $_.FullName "$dir/out/$($_.BaseName).json"
}
```

已有 PPTX 可以直接提取，其他系统也可使用下面的命令。

```sh
python -m pip install python-pptx
python scripts/extract.py course/demo/raw/chapter1.pptx course/demo/out/chapter1.json
```

[提取脚本](../scripts/extract.py)输出每页的页号、标题、文字、表格和备注。单独使用网页目录时，使用该目录内的 [转换脚本](../ppt2web/scripts/convert.ps1) 和 [提取脚本](../ppt2web/scripts/extract.py)。同名 PPT 与 PPTX 分开处理，以免覆盖同名转换结果。

### 雨课堂 PDF

```sh
python -m pip install pymupdf
python scripts/extract.py course/demo/raw/chapter1.pdf chapter1.json
```

可以直接输出到当前目录。每一页都有 `no` 和 `text` 字段。未提取到文字的页面保留原页码，标记为 `needs_ocr: true`，不自动识别图片。PDF 不推断标题、表格结构或备注。提取到文字的页面仍可能含图片公式。

先按文件名、章号和页数建索引，标出重复页、缺章和作业页。图片型 PDF 可用 PyMuPDF 渲染页图，再用 OCR 定位文字。对照原图复核取反线、上下标、图表和公式。保留原始页码，补充练习单独标明。

## 整理内容

- **讲义**　复制 [notes.html](../templates/notes.html)，填写封面、索引、正文、例题与速查。按实际阅读量和解题时间估算复习时长，视频另计，重复分集只计一次。
- **网页**　复制 [course.html](../ppt2web/templates/course.html)，按知识点分节。搜索、主题与进度由页面脚本提供。不同课程使用不同标识。将打印稿中的独立自测和答案页从网页内容中移除，保留例题的解题步骤。禁止另写主题或手工修改成品。沿用构建命令加 `--check` 复验。
- **配套课程**　记录视频来源、分集、时长与查询日期，链接放在相关标题下。按[讲义规范](../references/print.md#配套视频)或[网页规范](../ppt2web/references/reader.md#配套视频)检查热度口径和链接。
- **内容复核**　初稿自检后按[打印复核清单](../references/technical-review.md)或[网页复核清单](../ppt2web/references/technical-review.md)独立复算。修正并复验 P0、P1 问题，记录实际复核方式和未核实项。

## 公式与分页

```sh
python scripts/fixmath.py course/demo/out/notes.html --check
python ppt2web/scripts/fixmath.py course/demo/out/course.html --check
```

只执行所需格式的命令。`--check` 仅读取文件，发现残留时返回非零状态。需要自动转换时先备份，再去掉该参数运行，最后对照原题看渲染结果。

| 现象 | 检查方法 |
| --- | --- |
| 公式出现反斜杠 | 查找未转换的 LaTeX，优先使用 Unicode、`sup` 和 `sub` |
| 取反线范围不清 | 单字符用 `.n`，整个表达式用 `.bar`，相邻单项用乘点分隔 |
| 分式挤在一行 | 用 `.fr` 包裹分子 `.nu` 与分母 `.de`，检查上下标换行 |
| 多出一张纸或页尾只有几行 | 检查 `.page` 和标签闭合，按推导步骤拆分，随后更新目录和回链 |
| 页面跳错分集 | 比对原视频选集、直链的 `p` 参数和播放器实际使用的序号 |

Windows 用户也可用 [render.ps1](../scripts/render.ps1) 调用 Edge 打印并检查残页。跨平台生成命令见[首页](../README.md#运行样例)。

## 运行检查

先安装首页列出的讲义依赖和 Chromium。运行网页检查前，先按首页命令构建网页样例。只有交互检查需要浏览器，生成网页本身只依赖 lxml。

```sh
python -m unittest discover -s tests -v
python ppt2web/scripts/check_reader.py out/site --screenshots out/preview
```

输出测试可用 `CHROMIUM` 环境变量指定浏览器。网页检查命令使用 `--browser` 指定浏览器，在 320、390、610、768、980、1350 像素宽度检查页面。截图放在站点目录外。

## 附件与兼容命令

网页命令加 `--pdf 已有文件.pdf` 可附上现成讲义。核实分节位置后才加 `--page-links`。印刷稿有额外练习页时，给对应网页 section 写 `data-pdf-page` 标明实际 PDF 页码。切换课程或移除旧附件时选择干净的输出目录。需要发布时只使用核对过的站点文件。

[旧版建站命令](../scripts/build.py) 和 [旧版检查命令](../scripts/check_reader.py) 保留兼容入口，分别转交 [build_web.py](../ppt2web/scripts/build_web.py) 和 [check_reader.py](../ppt2web/scripts/check_reader.py)。建站命令不会自动生成 PDF。
