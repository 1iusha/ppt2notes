# 讲义与在线阅读

[返回首页](../README.md)　·　[当前打印模板](../templates/notes.html)　·　[打印规范](../references/print.md)

| 课程 | PDF | HTML 源稿 | 内容 |
| --- | --- | --- | --- |
| 数字逻辑设计 | [18 页](数字逻辑设计/数字逻辑设计-知识点与例题精讲.pdf) | [查看源稿](数字逻辑设计/notes.html) | 7 章、41 道例题、8 道闭卷自测、答案与速查表 |
| 计算机系统基础 | [35 页](计算机系统基础/计算机系统基础-课件与题库精讲.pdf) | [讲义源稿](计算机系统基础/lecture.html) | 7 章、32 节、64 道例题与变式、32 节配套视频 |
| 计算机系统基础（配套题库） | [442 页](计算机系统基础/计算机系统基础-期末题库与课件大题详解.pdf) | [题库内容稿](计算机系统基础/bank.html) | 7 章、138 组课件大题、189 道单选、99 道应用题、100 个问答 |
| 计算机系统基础（旧版） | [23 页](计算机系统基础/计算机系统基础-知识点与例题精讲.pdf) | [查看源稿](计算机系统基础/notes.html) | 6 章、38 道例题、跨章综合题 |

## 数字逻辑设计

整理自 7 份课件共 861 页，另有 13 页课程要点和 146 页习题答案。没有独立的第 3 章课件。样张按原章号组织，用章节视频、作业对照、例题来源和自测回链连接复习内容。

## 计算机系统基础

本节的课程网页链接需要先[启动本地服务](../README.md)，PDF 链接可直接打开。

新版精讲按期末知识点组织。共核对 8 份课件的 602 页，扣除标注不讲的第 2 章 27 页后，从其余 575 页中选讲。按复习范围跳过 4.1、4.4.1 至 4.4.4、4.5、5.3.6 和 5.4，不展开补码乘法与重复的布尔运算。课件页从每份文件的封面算起，题库页沿用原 PDF 页码。

[复习路线](http://127.0.0.1:8000/computer-systems/#p2)从读位串、还原 C 程序和追踪执行三个问题切入。每节一页，先跟随表格推一遍，再独立做变式，最后用页脚的来源和链接回查题库。[考前速查](http://127.0.0.1:8000/computer-systems/#p35)集中列出易错步骤。

| 原章 | 在线精讲 | 课件页数 | 讲义页码 |
| --- | --- | --- | --- |
| 01 | [计算机系统概论](http://127.0.0.1:8000/computer-systems/#p3) | 66 | [3–5](计算机系统基础/计算机系统基础-课件与题库精讲.pdf#page=3) |
| 03 | [数据的机器级表示](http://127.0.0.1:8000/computer-systems/#p6) | 70 | [6–10](计算机系统基础/计算机系统基础-课件与题库精讲.pdf#page=6) |
| 04 | [数据的基本运算](http://127.0.0.1:8000/computer-systems/#p11) | 96 | [11–14](计算机系统基础/计算机系统基础-课件与题库精讲.pdf#page=11) |
| 05 | [指令集体系结构](http://127.0.0.1:8000/computer-systems/#p15) | 82 | [15–18](计算机系统基础/计算机系统基础-课件与题库精讲.pdf#page=15) |
| 06 | [程序的机器级表示](http://127.0.0.1:8000/computer-systems/#p19) | 112 | [19–25](计算机系统基础/计算机系统基础-课件与题库精讲.pdf#page=19) |
| 07 | [程序的链接](http://127.0.0.1:8000/computer-systems/#p26) | 97 | [26–30](计算机系统基础/计算机系统基础-课件与题库精讲.pdf#page=26) |
| 08 | [程序的加载和执行](http://127.0.0.1:8000/computer-systems/#p31) | 52 | [31–34](计算机系统基础/计算机系统基础-课件与题库精讲.pdf#page=31) |

例如[相对重定位](http://127.0.0.1:8000/computer-systems/#p29)并排计算第 7 章课件第 68 页与[题库第 331 页](计算机系统基础/计算机系统基础-期末题库与课件大题详解.pdf#page=331)的位移。起始地址相差 6 字节，按 4 字节对齐后目标地址只相差 4 字节，因而位移从 9 变为 7。

[配套题库](http://127.0.0.1:8000/computer-systems/bank/#p2)原题名《计算机系统导论》。442 页 PDF 保留原图、题号、书签与页码。题库网页按题型索引，例题数只统计课件大题。新讲义和题库分别保存进度，原有题库进度仍可使用。

视频按考点选自[南京大学袁春风课程](https://www.bilibili.com/video/BV19J411T7rq/)和 [CSAPP 导读](https://www.bilibili.com/video/BV1RK4y1R7Kf/)，分集与时长依据 B 站选集整理，未核实各分集点赞数。

`lecture.html` 是可编辑的打印稿。本次使用 PyMuPDF 按该稿排成 35 页，浏览器打印时换行和页脚可能不同。重建网页时请使用随附的同版 PDF。

旧版 23 页精简稿整理自 6 份图片型课件共 538 页，覆盖第 1、3、4、5、6、7 章。先识别主题与作业页号，再核对原图中的公式和表格。此稿沿用较早的连续排版，HTML 的一个章节可跨多张纸。

## 在线阅读页

在仓库根目录运行 `python scripts/build_examples.py`。该命令使用随附的 HTML 源稿构建四个页面并逐一校验，仅需 lxml。按[首页的本地阅读步骤](../README.md)启动服务后，下表及上文的网页链接才会生效。视频播放需要网络。

| 课程 | 本地阅读 | 内容源稿 | 页面内容 |
| --- | --- | --- | --- |
| 数字逻辑 | [7 章 · 32 道例题](http://127.0.0.1:8000/) | [course.html](数字逻辑设计/course.html) | 28 节视频 |
| 离散数学 | [8 章 · 41 道例题](http://127.0.0.1:8000/discrete-math/) | [course.html](离散数学/course.html) | 8 节视频 |
| 计算机系统基础 | [7 章 · 64 道例题与变式](http://127.0.0.1:8000/computer-systems/) | [course.html](计算机系统基础/course.html) | 32 节视频 |
| 配套题库 | [7 章 · 138 组大题](http://127.0.0.1:8000/computer-systems/bank/) | [bank.html](计算机系统基础/bank.html) | 32 节视频 |

数字逻辑在线版取自 19 页配套视频讲义。上方 18 页的数字逻辑打印样张是独立版本，请勿混用。三门课的网页保留例题和解析，闭卷练习只在 PDF 内。数字逻辑和离散数学的速查分别对应 PDF 第 19 页和第 26 页。

### 可选扩展 · 附加已核对的 PDF

仓库未附数字逻辑 19 页版与离散数学 26 页版。只有已持有这两份附件时才运行下列命令。请使用独立输出目录，在根目录把数字逻辑和离散数学的同版 PDF 分别保存为 `out/logic.pdf` 与 `out/discrete.pdf`。计算机系统基础使用本目录中的 35 页讲义和 442 页题库。四个页面共用仓库内的生成器。下面的输出路径保留课程切换所需的相对位置。

```sh
python ppt2web/scripts/build_web.py examples/计算机系统基础/course.html --slug computer-systems-notes --out out/with-pdf/computer-systems --related 配套题库 ./bank/ --related 数字逻辑 ../ --related 离散数学 ../discrete-math/ --pdf examples/计算机系统基础/计算机系统基础-课件与题库精讲.pdf --page-links
python ppt2web/scripts/build_web.py examples/计算机系统基础/bank.html --slug computer-systems --out out/with-pdf/computer-systems/bank --related 返回精讲 ../ --pdf examples/计算机系统基础/计算机系统基础-期末题库与课件大题详解.pdf --page-links
python ppt2web/scripts/build_web.py examples/数字逻辑设计/course.html --slug logic-design --out out/with-pdf --related 离散数学 ./discrete-math/ --related 计算机系统基础 ./computer-systems/ --pdf out/logic.pdf --page-links
python ppt2web/scripts/build_web.py examples/离散数学/course.html --slug discrete-math --out out/with-pdf/discrete-math --related 数字逻辑 ../ --related 计算机系统基础 ../computer-systems/ --pdf out/discrete.pdf --page-links
```

每条命令追加 `--check` 后再运行一次，检查模板与产物一致。按[网页检查步骤](../ppt2web/SKILL.md)分别测试四个输出目录。只需要网页时，可同时去掉 PDF 参数与页码参数，并使用干净目录。

## 如何复用

在 GitHub 上点 PDF 可直接阅读。查看 HTML 时可下载后用浏览器打开。制作新讲义请从当前打印模板开始，每个正文页对应一张 A4 纸。样张保留生成时的内容和链接，引用视频时请按[当前选课规则](../references/print.md#配套视频)重新核对。

课件及样张中的教学内容归各自权利人所有，复用前请确认授权。
