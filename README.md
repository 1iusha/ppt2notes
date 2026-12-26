# ppt2notes

把 PPT、PPTX 和雨课堂 PDF 整理成中文复习资料。按交付形式选择入口，讲义和网页可以分别从原课件开始制作。

| 我要做什么 | 制作说明 | 内容模板 | 生成结果 |
| --- | --- | --- | --- |
| 打印、批注、考前复习 | [ppt2notes](SKILL.md) | [讲义 HTML](templates/notes.html) | A4 PDF，带目录、例题和速查表 |
| 在手机或电脑上阅读 | [ppt2web](ppt2web/SKILL.md) | [网页 HTML](ppt2web/templates/course.html) | 静态网站，支持视频目录、搜索、速查和阅读进度 |

**本地阅读**　[三门课与题库](examples/README.md#在线阅读页)可在本机生成。个人主页已改版，旧课程地址已停用。以下命令在仓库根目录执行，使用 Python 3.10 或更高版本。

```sh
python -m pip install lxml
python scripts/build_examples.py
python -m http.server 8000 --bind 127.0.0.1 --directory out/review
```

打开 [数字逻辑](http://127.0.0.1:8000/)、[离散数学](http://127.0.0.1:8000/discrete-math/)、[计算机系统基础](http://127.0.0.1:8000/computer-systems/) 或 [配套题库](http://127.0.0.1:8000/computer-systems/bank/)。按 Ctrl+C 停止服务。脚本会逐页执行一致性检查，使用 `python scripts/build_examples.py --check` 可单独复查。

**直接阅读 PDF**　[计算机系统基础 · 35 页精讲](examples/计算机系统基础/计算机系统基础-课件与题库精讲.pdf)　·　[配套题库 · 442 页](examples/计算机系统基础/计算机系统基础-期末题库与课件大题详解.pdf)

**打印样张与原课件**　[数字逻辑设计 · 18 页](examples/数字逻辑设计/数字逻辑设计-知识点与例题精讲.pdf)　·　[计算机系统基础旧版 · 23 页](examples/计算机系统基础/计算机系统基础-知识点与例题精讲.pdf)　·　[离散数学 · 26 份课件](雨课堂课件/离散数学/README.md)

## 从自己的课件开始

先运行 `python -m pip install python-pptx pymupdf`，再用 `python scripts/extract.py 课件.pptx 课件.json` 或 `python scripts/extract.py 课件.pdf 课件.json` 导出逐页内容。图片页需核对原件，脚本不会代写例题或识别图片。详见[提取说明](docs/workflow.md)。

把课件交给模型，并指定一个入口。可以直接使用下面的指令。

> 请按 ppt2notes 整理一份 A4 讲义。先核对考试范围和缺章，按考点写解题方法与例题推导，保留课件页码，附自测和答案。

> 请按 ppt2web 做一份在线阅读页。按章节组织内容，保留课件出处，加入配套视频、搜索和速查。只改内容稿，使用随附生成器构建并运行一致性检查。

两条流程默认逐章找视频。先确认分集覆盖考点，再优先选**播放量和点赞数都高**的课程。合集数据与单集数据分开核对，题号吻合的习题可作为补充。具体规则见[讲义选课](references/print.md#配套视频)和[网页选课](ppt2web/references/reader.md#配套视频)。

## 运行样例

在仓库根目录使用 Python 3.10 或更高版本。以下命令渲染随附的 HTML 样例。处理新课件时，先由作者或模型[提取资料、编写内容并核对来源](docs/workflow.md)，再把命令中的模板路径换成填写好的 HTML。

### 生成讲义

```sh
python -m pip install lxml pymupdf playwright
python -m playwright install chromium
python scripts/build_notes.py templates/notes.html --out out/notes.pdf
```

打开 `out/notes.pdf`。需安装中文宋体和黑体。加 `--preview out/proof` 可导出逐页预览，已有 Chromium 或 Edge 时可用 `--browser` 指定可执行文件。

### 生成网页

```sh
python -m pip install lxml
python ppt2web/scripts/build_web.py ppt2web/templates/course.html --slug data-structures --out out/site
python ppt2web/scripts/build_web.py ppt2web/templates/course.html --slug data-structures --out out/site --check
```

打开 `out/site/index.html`。每门课程使用独立的 `--slug` 和输出目录。生成网页无需打印环境，默认不附 PDF，也不自动发布。

## 继续阅读

| 任务 | 文档 |
| --- | --- |
| 转换 PPT、提取文字、检查公式 | [制作与排错](docs/workflow.md) |
| 调整纸张、字号、分页或网页布局 | [打印规范](references/print.md) · [网页规范](ppt2web/references/reader.md) |
| 复核题解、运行测试、检查手机排版 | [讲义复核](references/technical-review.md) · [网页复核](ppt2web/references/technical-review.md) · [测试说明](docs/workflow.md#运行检查) |
| 查找原件和成品 | [雨课堂课件](雨课堂课件/README.md) · [讲义样张与源文件](examples/README.md) |

代码采用 [MIT 许可](LICENSE)。课程原件及样张中的教学内容归各自权利人所有，公开使用前请确认授权。
