# 课程制作

根据用户要交付的格式选择入口。两条流程可以分别从原课件开始。只有两种格式都明确需要时才分别执行。下载课件、制作网页和公开部署是独立操作。

| 交付物 | 先读 | 使用的模板和命令 |
|---|---|---|
| 打印讲义、A4 PDF | [ppt2notes](SKILL.md) 与 [打印规范](references/print.md) | 复制 templates/notes.html，执行 scripts/build_notes.py。保留白底、青绿色章号、34pt 宋体封面标题与 10.3pt 正文。 |
| 在线网页、课程网站 | [ppt2web](ppt2web/SKILL.md) 与 [网页规范](ppt2web/references/reader.md) | 复制 ppt2web/templates/course.html，执行 ppt2web/scripts/build_web.py，使用 ppt2web/assets/reader 内的薄荷渐变、几何插图与响应式布局。 |

- 只制作讲义时不要生成站点。只制作网页时不要打印或要求用户先提供 PDF。网页可附加用户明确要求的现有文件。
- 保留原章号，核对公式、例题、图表和页码。先替换样例课程数据，再按对应入口的技术复核清单验收。生成脚本负责排版，作者或模型负责提取、撰写与核实。
- 按考点筛选配套视频，优先选择播放量和点赞数都高的课程。按[讲义选课](references/print.md#配套视频)或[网页选课](ppt2web/references/reader.md#配套视频)核实数据及分集。
- 变更课件或样张后更新相应目录与页数，按[测试说明](docs/workflow.md#运行检查)检查站内链接、资料索引和两种输出。
- 保留课程资料与已有站点。只在用户要求时发布，检查实际部署结果。不要上传草稿、作答记录、登录信息或未授权的原件。
