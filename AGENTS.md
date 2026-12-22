# 课程制作默认规则

处理课件、课程 PDF、在线讲义与 GitHub Pages 时，先读 [SKILL.md](SKILL.md)，再按 [阅读页规范](references/reader.md) 和 [技术复核清单](references/technical-review.md) 执行。此规则也供不支持自动加载技能的模型读取。

- 用户未另行指定时，以[离散数学](https://1iusha.github.io/discrete-math/)为视觉基准。复制 `templates/notes.html`，替换内容，保留结构。直接使用 `scripts/build.py` 和 `assets/reader/`，避免重写网页或复用历史样张外观。
- 从原课件核对章号、公式、图、例题与页码。章节、题数、自测、链接、估时按本门课的材料填写。不得将示例或其他课程的数据带入新课。
- 执行 `scripts/fixmath.py --check`（文件名放在 --check 前），构建后运行 `scripts/check_reader.py`，检查 PDF、手机和电脑截图。修改模板时同时验证不同课程、缺章、长标题与无自测情况。
- 只交付要求的格式。发布需要用户指示，保留既有站点和课程。不得将原件、草稿、答题记录纳入课程页面。
