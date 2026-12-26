"""Build a static course website from trusted course HTML. No print engine required."""
import argparse
import json
import re
import shutil
import tempfile
from html import escape as esc
from pathlib import Path
from string import Template

from lxml import html
from fixmath import residue

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets' / 'reader'
ICONS = json.loads((ASSETS / 'icons.json').read_text(encoding='utf-8'))
LABELS = {'guide': '考前速查', 'index': '资料索引'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def icon(name):
    return f'<svg class="ico i{name}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


def markup(node):
    return html.tostring(node, encoding='unicode', with_tail=False)


def validate(doc):
    cover = doc.find_class('cover')
    pages = doc.find_class('page')
    require(len(cover) == 1 and cover[0].get('id') == 'p1', '课程信息须使用 .cover#p1')
    require(pages and pages[0].get('data-kind') == 'index', 'p2 须为资料索引')
    ids = doc.xpath('//@id')
    require(len(set(ids)) == len(ids), '存在重复 id')
    require(not doc.xpath('//script|//iframe|//object|//embed|//base|//link|//form|//style|//textarea|//button|//input|//dialog|//nav|//header|//footer|//aside|//main'),
            '请使用无脚本的自包含课程内容')
    require(not doc.xpath('//*[@style and not(ancestor-or-self::svg)]'),
            '只填写课程内容。外观由统一模板生成，正文请移除内联样式')
    require(not doc.xpath('//*[@data-minutes or @data-kind="quiz" or @data-kind="answers"]')
            and not re.search(r'限时自测|闭卷自测|开始计时|自测答案', doc.text_content()),
            '请移除网页自测、答案页和相关链接，保留正文例题解析')
    for el in doc.iter():
        for key, value in el.attrib.items():
            require(not key.lower().startswith('on') and key != 'srcdoc', '不允许内联事件')
            if key == 'src':
                require(el.tag == 'img' and value.startswith(('data:image/png;', 'data:image/jpeg;')), '请内嵌 PNG/JPEG 或直接写 SVG')
            if key.endswith('href'):
                require(value.startswith(('https://', 'http://')) or
                        (value.startswith('#') and value[1:] in ids), f'链接不存在或不受支持 {value}')
    for a in doc.xpath('//a[starts-with(@href,"#")]'):
        require(re.fullmatch(r'#p[1-9][0-9]*', a.get('href')), '站内链接请指向 #pN')
    chapters, extra = [], {}
    for n, page in enumerate(pages, 2):
        require(page.get('id') == f'p{n}', f'请按顺序编号，预期 p{n}')
        require(len(page.xpath('./h2')) == 1, f'p{n} 需要唯一 h2')
        kind = page.get('data-kind', 'lesson')
        if kind != 'lesson':
            require(kind in LABELS and kind not in extra, f'p{n} 工具页类型重复或未知')
            extra[kind] = n
            continue
        if page.get('data-chapter'):
            no = int(page.get('data-chapter'))
            require(no > 0 and all(c['no'] != no for c in chapters), '章号须为唯一正整数')
            name, desc = page.get('data-name', '').strip(), page.get('data-desc', '').strip()
            require(name and desc, f'p{n} 章首缺少 data-name 或 data-desc')
            chapters.append(dict(no=no, name=esc(name), desc=esc(desc), first=n, end=n-1, count=0, old=int(page.get('data-previous-start', n))))
        require(chapters and chapters[-1]['end'] == n-1, f'p{n} 缺少章首属性')
        ch = chapters[-1]
        ch['end'] = n
        for q in page.find_class('qa'):
            require(q.find_class('q') and q.find_class('ans'), f'p{n} 例题缺少题面或解答')
            ch['count'] += 1
    require(chapters and 'guide' in extra, '至少需要一章和一页考前速查')
    require(extra['guide'] == len(pages)+1, '速查表应放在最后')
    return pages, chapters, extra


def section(page, n, chapters, page_links, related):
    kind = page.get('data-kind', 'lesson')
    label = '复习工具'
    for ch in chapters:
        if ch['first'] <= n <= ch['end']:
            label = f"第 {ch['no']} 章　{ch['name']}"
    heading = page.find('h2')
    for idx in heading.find_class('idx'):
        idx.drop_tree()
    title = esc(heading.text_content().strip())
    require(title, f'p{n} 标题不能为空')
    heading.drop_tree()
    for node in page.find_class('chapter'):
        node.drop_tree()
    for a in page.xpath('.//a[@href]'):
        if a.get('href') == '#p1':
            a.set('href', '#home')
        elif not a.get('href').startswith('#'):
            a.attrib.update({'target': '_blank', 'rel': 'noopener'})
    # A standalone build keeps readable citations even without a sibling course.
    destinations = dict(related or [])
    for ref in page.xpath('.//span[@data-related]'):
        label = ref.attrib.pop('data-related')
        anchor = ref.attrib.pop('data-section', '')
        require(re.fullmatch(r'p[1-9][0-9]*', anchor), '跨课程引用须指向 pN')
        if label in destinations:
            ref.tag = 'a'
            ref.set('href', destinations[label] + 'index.html#' + anchor)
    for ref in page.xpath('.//span[@data-ref-page]'):
        number = ref.attrib.pop('data-ref-page')
        require(re.fullmatch(r'[1-9][0-9]*', number), '引用页码须为正整数')
        if page_links:
            ref.tag = 'a'
            ref.attrib.update({'href': f'notes.pdf#page={number}', 'target': '_blank', 'rel': 'noopener'})
    for table in page.xpath('.//table'):
        cells = table.xpath('.//td')
        small = (bool(cells) and all(cell.text_content().strip() in ('0', '1') for cell in cells)
                 and all(len(row) <= 7 for row in table.xpath('.//tr'))
                 and all(len(th.text_content().strip()) <= 5 for th in table.xpath('.//th')))
        wrapper = html.Element('div', {'class': 'scroll narrow' if small and 'matrix' in table.classes else 'scroll'})
        table.addprevious(wrapper)
        wrapper.append(table)
    for course in page.find_class('course'):
        links = course.xpath('.//a/@href')
        require(len(links)==1 and links[0].startswith('https://'), '每个 .course 只放一条 HTTPS 分集链接')
        if links and re.match(r'https://(?:www\.)?bilibili\.com/video/(?:BV\w+|av\d+)(?:[/?]|$)', links[0]):
            course.text = (course.text or '').replace('配套视频　', '')
            span = html.Element('span')
            span.text, course.text = course.text, None
            span.extend(list(course))
            course.append(html.fragment_fromstring(f'<button class="watch">{icon("play")}播放</button>'))
            course.append(span)
    body = ''.join(markup(node) + esc(node.tail or '') for node in page)
    pdf_num = int(page.get('data-pdf-page', n))
    require(pdf_num > 0, '无效的 PDF 页码')
    jump = (f'<a href="notes.pdf#page={pdf_num}" target="_blank" rel="noopener">PDF · {pdf_num:02} {icon("diag")}</a>'
            if page_links else '')
    return (f'<section id="p{n}" data-kind="{kind}" hidden><div class="chapterline">{label} {jump}</div>'
            f'<h1>{title}</h1>{body}</section>\n')


def website(doc, slug, parent, attached=False, page_links=False, related=None):
    pages, chapters, extra = validate(doc)
    cover = doc.find_class('cover')[0]
    require(len(cover.xpath('.//h1')) == 1, '封面需要唯一 h1')
    legacy = cover.get('data-legacy-prefix', '')
    require(not legacy or re.fullmatch(r'[a-z0-9.-]+\.', legacy), '旧版进度前缀格式有误')
    name = cover.find('.//h1').text_content().strip()
    require(name, '缺少课程名')
    title = esc(name)
    menu = f'<a href="#home" class="tohome">{icon("back")}课程概览</a>'
    units = ''
    for i, ch in enumerate(chapters):
        color = str((1, 2, 3, 4, 5, 6, 7, 9)[i % 8])
        target = f'href="#p{ch["first"]}" data-end="{ch["end"]}" data-original="{ch["old"]}" data-number="{ch["no"]}"'
        text = f'<em>{ch["no"]:02}</em>{ch["name"]}'
        units += (f'<a class="unit u{color}" {target}><span class="tile">{icon(color)}</span>'
                  f'<span class="ut"><strong>{text}</strong><span>{ch["desc"]}</span></span>'
                  f'<span class="numq">{ch["count"]} 道例题</span>{icon("next")}</a>\n')
        menu += f'<a {target}>{text}</a>'
    menu += '<hr>' + ''.join(f'<a href="#p{extra[k]}">{v}</a>' for k,v in LABELS.items() if k in extra)
    videos = len(doc.find_class('course'))
    tools = ''
    if videos:
        tools = (f'<button class="tool videos" id="openVideos" aria-haspopup="dialog"><span class="art">{icon("play")}</span>'
                 f'<span><strong>配套视频</strong><small>按章选看 · {videos} 节</small></span>{icon("next")}</button>')
    tools += (f'<a class="tool guide" href="#p{extra["guide"]}"><span class="art">{icon("bolt")}</span>'
              f'<span><strong>考前速查</strong><small>公式与易错点</small></span>{icon("next")}</a>')
    lessons = sum(ch['end'] - ch['first'] + 1 for ch in chapters)
    stats = [f'{len(chapters)} 个章节', f'{sum(c["count"] for c in chapters)} 道例题', f'{lessons} 个小节']
    download = fallback = ''
    secondary = f'<button class="outline" id="browse">{icon("list")}章节目录</button>'
    if attached:
        download = (f'<a href="notes.pdf" class="download" download="{title}-复习讲义.pdf" aria-label="下载 PDF">'
                    f'{icon("download")}<span>下载 PDF</span></a>')
        secondary = f'<a class="outline" href="notes.pdf" target="_blank" rel="noopener">{icon("file")}预览 PDF</a>'
        fallback = '，或直接<a href="notes.pdf">打开 PDF</a>'
    back = f'<a href="../">{esc(parent)} {icon("diag")}</a>' if parent else ''
    for label, path in related or []:
        require(not parent and label.strip() and re.fullmatch(r'(?:\.\./|\./)?(?:[a-z0-9-]+/)*', path)
                and path, '请给出同站课程名称和相对目录，勿与 --parent 混用')
        back += f'<a href="{esc(path)}">{esc(label)} {icon("diag")}</a>'
    hint = esc(cover.get('data-hint',''))
    shell = Template((ASSETS / 'shell.html').read_text(encoding='utf-8'))
    return shell.substitute(title=title, slug=slug, legacy=legacy, length=' long' if len(name)>4 else '',
        english=esc(cover.get('data-english','COURSE NOTES').upper()), source=esc(cover.get('data-source','在线复习')),
        download=download, secondary=secondary, fallback=fallback,
        back=back,
        stats=' · '.join(stats), numbers='<i></i>'.join(stats), down=icon('down'), check=icon('check'),
        first=chapters[0]['first'], index=extra['index'], total=len(chapters), units=units, menu=menu,
        hint=f'<p class="hint">{hint}</p>' if hint else '', tools=tools,
        sections=''.join(section(p,n,chapters,page_links,related) for n,p in enumerate(pages,2)))


def build(args):
    raw = args.html.read_text(encoding='utf-8')
    require(re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',args.slug), '课程标识须为小写字母、数字或连字符')
    require('【' not in raw and not residue(raw), '请补全占位符并运行 fixmath.py 清理公式')
    doc = html.fromstring(raw)
    if (args.out / 'index.html').exists():
        previous = html.fromstring((args.out / 'index.html').read_text(encoding='utf-8'))
        require(previous.find('body') is not None and previous.find('body').get('data-course') == args.slug,
                '输出目录已有其他页面，请使用独立的课程目录')
    require(not args.page_links or args.pdf, '--page-links 需要提供已核对页码的 --pdf 附件')
    target = args.out / 'notes.pdf'
    if args.pdf:
        with args.pdf.open('rb') as pdf:
            require(pdf.read(5) == b'%PDF-', '附件缺少有效 PDF 文件头')
    else:
        require(not target.exists(), '目录内有旧的 PDF 附件，请改用干净目录以免意外发布')
    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            expected = Path(tmp)
            build(argparse.Namespace(**{**vars(args), 'out': expected, 'check': False}))
            for file in expected.iterdir():
                actual = args.out / file.name
                require(actual.is_file() and actual.read_bytes() == file.read_bytes(),
                        f'{file.name} 与模板重新生成的文件不同，请用原命令重建')
        print(f'OK  模板和内容一致  {args.out}')
        return
    site = website(doc, args.slug, args.parent, bool(args.pdf), args.page_links, args.related)
    args.out.mkdir(exist_ok=True, parents=True)
    for file in ('mark.svg','surface.svg','style.css','reader.js'):
        shutil.copyfile(ASSETS/file, args.out/file)
    if args.pdf and args.pdf.resolve() != target.resolve():
        shutil.copyfile(args.pdf, target)
    (args.out / 'index.html').write_text(site, encoding='utf-8', newline='\n')
    print(f'OK  {args.out / "index.html"}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('--slug', required=True, help='unique course id')
    parser.add_argument('--out', type=Path, required=True, help='dedicated site directory')
    parser.add_argument('--related', action='append', nargs=2, metavar=('NAME','PATH'), help='sibling course and relative directory (repeatable)')
    parser.add_argument('--check', action='store_true', help='compare against a clean rebuild without editing the site')
    parser.add_argument('--parent', help='label for an optional link to ../')
    parser.add_argument('--pdf', type=Path, help='optional existing PDF for preview and download')
    parser.add_argument('--page-links', action='store_true', help='link to PDF pages only after confirming alignment')
    build(parser.parse_args())
