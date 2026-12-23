# 讲义样张

[返回首页](../README.md)　·　[当前打印模板](../templates/notes.html)　·　[打印规范](../references/print.md)

| 课程 | PDF | HTML 源稿 | 内容 |
| --- | --- | --- | --- |
| 数字逻辑设计 | [18 页](数字逻辑设计/数字逻辑设计-知识点与例题精讲.pdf) | [查看源稿](数字逻辑设计/notes.html) | 7 章、41 道例题、8 道闭卷自测、答案与速查表 |
| 计算机系统基础 | [23 页](计算机系统基础/计算机系统基础-知识点与例题精讲.pdf) | [查看源稿](计算机系统基础/notes.html) | 6 章、38 道例题、跨章综合题 |

## 数字逻辑设计

整理自 7 份课件共 861 页，另有 13 页课程要点和 146 页习题答案。没有独立的第 3 章课件。样张按原章号组织，用章节视频、作业对照、例题来源和自测回链连接复习内容。

## 计算机系统基础

整理自 6 份图片型课件共 538 页，覆盖第 1、3、4、5、6、7 章。先识别主题与作业页号，再核对原图中的公式和表格。此稿沿用较早的连续排版，HTML 的一个章节可跨多张纸。

## 在线阅读页

| 课程 | 在线阅读 | 内容源稿 | 同版 PDF |
| --- | --- | --- | --- |
| 数字逻辑 | [7 章 · 32 道例题](https://1iusha.github.io/) | [course.html](数字逻辑设计/course.html) | [19 页，含 28 节视频](https://1iusha.github.io/notes.pdf) |
| 离散数学 | [8 章 · 41 道例题](https://1iusha.github.io/discrete-math/) | [course.html](离散数学/course.html) | [26 页，含 8 节视频](https://1iusha.github.io/discrete-math/notes.pdf) |

数字逻辑在线版取自 19 页配套视频讲义。上方 18 页的数字逻辑打印样张是独立版本，请勿混用。两门课的网页保留例题和解析，闭卷练习只在 PDF 内。速查对应 PDF 第 19 和第 26 页。

### 重建两门课程

在根目录把上表两个同版 PDF 分别保存为 `out/logic.pdf` 与 `out/discrete.pdf`。两个站点共用一份生成器。下面的输出路径保留课程切换所需的相对位置。

```sh
python ppt2web/scripts/build_web.py examples/数字逻辑设计/course.html --slug logic-design --out out/review --related 离散数学 ./discrete-math/ --pdf out/logic.pdf --page-links
python ppt2web/scripts/build_web.py examples/离散数学/course.html --slug discrete-math --out out/review/discrete-math --related 数字逻辑 ../ --pdf out/discrete.pdf --page-links
```

每条命令追加 `--check` 后再运行一次，检查模板与产物一致。按[网页检查步骤](../ppt2web/SKILL.md)分别测试两个输出目录。只需要网页时，可同时去掉 PDF 参数与页码参数，并使用干净目录。

## 如何复用

在 GitHub 上点 PDF 可直接阅读。查看 HTML 时可下载后用浏览器打开。制作新讲义请从当前打印模板开始，每个正文页对应一张 A4 纸。样张保留生成时的内容和链接，引用视频时请按[当前选课规则](../references/print.md#配套视频)重新核对。

课件及样张中的教学内容归各自权利人所有，复用前请确认授权。
