"""Build a static reader and a page-aligned PDF from trusted, self-contained notes."""
import argparse
import json
import re
import shutil
import tempfile
from html import escape as esc
from pathlib import Path
from string import Template

import fitz
from lxml import html
from fixmath import residue

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'assets' / 'reader'
ICONS = json.loads((ASSETS / 'icons.json').read_text(encoding='utf-8'))
LABELS = {'quiz': '限时自测', 'answers': '自测答案', 'guide': '考前速查', 'index': '资料索引'}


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
    require(len(cover) == 1 and cover[0].get('id') == 'p1', '封面须使用 .cover#p1')
    require(pages and pages[0].get('data-kind') == 'index', '第 2 页须为资料索引')
    ids = doc.xpath('//@id')
    require(len(set(ids)) == len(ids), '存在重复 id')
    require(not doc.xpath('//script|//iframe|//object|//embed|//base|//link|//form|//style[not(parent::head)]'),
            '请使用无脚本的自包含打印模板')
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
    chapters, extra, counts = [], {}, {}
    for n, page in enumerate(pages, 2):
        require(page.get('id') == f'p{n}', f'请按顺序编号，预期 p{n}')
        require(len(page.xpath('./h2[@class="sec"]/span[@class="idx"]')) == 1, f'p{n} 缺少 h2.sec / span.idx')
        kind = page.get('data-kind', 'lesson')
        if kind != 'lesson':
            require(kind in LABELS and kind not in extra, f'p{n} 工具页类型重复或未知')
            extra[kind] = n
            if kind in ('quiz', 'answers'):
                headings = page.xpath('.//h3')
                require(headings and all(h.getnext() is not None and h.getnext().tag == 'p' for h in headings),
                        f'p{n} 每题使用 h3 后跟 p')
                counts[kind] = len(headings)
            continue
        if page.get('data-chapter'):
            no = int(page.get('data-chapter'))
            require(no > 0 and all(c['no'] != no for c in chapters), '章号须为唯一正整数')
            name, desc = page.get('data-name', '').strip(), page.get('data-desc', '').strip()
            require(name and desc, f'p{n} 章首缺少 data-name 或 data-desc')
            chapters.append(dict(no=no, name=esc(name), desc=esc(desc), first=n, end=n-1, count=0))
        require(chapters and chapters[-1]['end'] == n-1, f'p{n} 缺少章首属性')
        ch = chapters[-1]
        ch['end'] = n
        for q in page.find_class('qa'):
            require(q.find_class('q') and q.find_class('ans'), f'p{n} 例题缺少题面或解答')
            ch['count'] += 1
    require(chapters and 'guide' in extra, '至少需要一章和一页考前速查')
    require(counts.get('quiz') == counts.get('answers'), '自测题与解答须成对且数量相同')
    return pages, chapters, extra, counts.get('quiz', 0)


def section(page, n, chapters, extra, minutes):
    kind = page.get('data-kind', 'lesson')
    label = '复习讲义'
    for ch in chapters:
        if ch['first'] <= n <= ch['end']:
            label = f"第 {ch['no']} 章　{ch['name']}"
    heading = page.xpath('./h2[@class="sec"]')[0]
    heading.find_class('idx')[0].drop_tree()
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
        if links and re.match(r'https://(?:www\.)?bilibili\.com/video/(?:BV\w+|av\d+)(?:[/?]|$)', links[0]):
            course.text = (course.text or '').replace('配套视频　', '')
            span = html.Element('span')
            span.text, course.text = course.text, None
            span.extend(list(course))
            course.append(html.fragment_fromstring(f'<button class="watch">{icon("play")}播放</button>'))
            course.append(span)
    if kind == 'quiz':
        for p in page.xpath('.//p'):
            if p.text:
                p.text = p.text.replace('完成后翻页核对。', '完成后可在答案页逐题核对。')
        questions = page.xpath('.//h3')
        questions[0].addprevious(html.fragment_fromstring(
            f'<div class="timer"><time>{minutes:02}:00</time><button id="start" class="primary">开始计时</button>'
            f'<button id="reset">重置</button><a href="#p{extra["answers"]}">查看答案</a></div>'))
        for q in questions:
            q.getnext().addnext(html.fragment_fromstring('<textarea rows="2" placeholder="写下你的答案…"></textarea>'))
    body = ''.join(markup(node) + esc(node.tail or '') for node in page)
    return (f'<section id="p{n}" data-kind="{kind}" hidden><div class="chapterline">{label} '
            f'<a href="notes.pdf#page={n}" target="_blank" rel="noopener">PDF · {n:02} {icon("diag")}</a></div>'
            f'<h1>{title}</h1>{body}</section>\n')


def website(doc, slug, parent):
    pages, chapters, extra, count = validate(doc)
    cover = doc.find_class('cover')[0]
    require(len(cover.xpath('.//h1')) == 1, '封面需要唯一 h1')
    name = cover.find('.//h1').text_content().strip()
    require(name, '缺少课程名')
    minutes = int(pages[extra['quiz']-2].get('data-minutes', '20')) if count else 20
    require(1 <= minutes <= 180, '计时应为 1–180 分钟')
    title = esc(name)
    menu = f'<a href="#home" class="tohome">{icon("back")}课程概览</a>'
    units = ''
    for i, ch in enumerate(chapters):
        color = str((1, 2, 3, 4, 5, 6, 7, 9)[i % 8])
        target = f'href="#p{ch["first"]}" data-end="{ch["end"]}"'
        text = f'<em>{ch["no"]:02}</em>{ch["name"]}'
        units += (f'<a class="unit u{color}" {target}><span class="tile">{icon(color)}</span>'
                  f'<span class="ut"><strong>{text}</strong><span>{ch["desc"]}</span></span>'
                  f'<span class="numq">{ch["count"]} 道例题</span>{icon("next")}</a>\n')
        menu += f'<a {target}>{text}</a>'
    menu += '<hr>' + ''.join(f'<a href="#p{extra[k]}">{v}</a>' for k,v in LABELS.items() if k in extra)
    tools = ''
    for key, style, shape, note in [('quiz','test','clock', f'{count} 道题 · {minutes} 分钟'),
                                     ('guide','guide','bolt','常用公式与易错点')]:
        if key in extra:
            tools += (f'<a class="tool {style}" href="#p{extra[key]}"><span class="art">{icon(shape)}</span>'
                      f'<span><strong>{LABELS[key]}</strong><small>{note}</small></span>{icon("next")}</a>')
    stats = [f'{len(chapters)} 个章节', f'{sum(c["count"] for c in chapters)} 道例题', f'{len(pages)+1} 页讲义']
    hint = esc(cover.get('data-hint',''))
    shell = Template((ASSETS / 'shell.html').read_text(encoding='utf-8'))
    return shell.substitute(title=title, slug=slug, minutes=minutes, length=' long' if len(name)>4 else '',
        english=esc(cover.get('data-english','COURSE NOTES').upper()), source=esc(cover.get('data-source','课程复习讲义')),
        back=f'<a href="../">{esc(parent)} {icon("diag")}</a>' if parent else '',
        stats=' · '.join(stats), numbers='<i></i>'.join(stats), down=icon('down'), check=icon('check'),
        first=chapters[0]['first'], index=extra['index'], total=len(chapters), units=units, menu=menu,
        hint=f'<p class="hint">{hint}</p>' if hint else '', tools=tools,
        sections=''.join(section(p,n,chapters,extra,minutes) for n,p in enumerate(pages,2)))


def build(args):
    raw = args.html.read_text(encoding='utf-8')
    require(re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*',args.slug), '课程标识须为小写字母、数字或连字符')
    require('【' not in raw and not residue(raw), '请补全占位符并运行 fixmath.py 清理公式')
    doc = html.fromstring(raw)
    if (args.out / 'index.html').exists():
        previous = html.fromstring((args.out / 'index.html').read_text(encoding='utf-8'))
        require(previous.find('body') is not None and previous.find('body').get('data-course') == args.slug,
                '输出目录已有其他页面，请使用独立的课程目录')
    total = len(doc.find_class('page')) + 1
    site = website(doc, args.slug, args.parent)
    with tempfile.TemporaryDirectory() as temp:
        pdf = args.pdf or Path(temp) / 'notes.pdf'
        if not args.pdf:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                browser = pw.chromium.launch(executable_path=args.browser)
                page = browser.new_page(java_script_enabled=False)
                page.route('**/*',lambda route: route.abort())
                page.set_content(raw)
                page.evaluate('document.fonts.ready')
                page.pdf(path=str(pdf), prefer_css_page_size=True, print_background=True, format='A4')
                browser.close()
        reader = html.fromstring(site)
        with fitz.open(pdf) as file:
            require(file.is_pdf and len(file)==total, f'期望 {total} 页，实际 {len(file)} 页，请检查分页')
            for n, pg in enumerate(file,1):
                require(abs(pg.rect.width-595)<3 and abs(pg.rect.height-842)<3, f'p{n} 不是 A4')
                text = re.sub(r'\s+', '', pg.get_text())
                heading = reader.get_element_by_id(f'p{n}').find('h1') if n>1 else doc.find('.//h1')
                match = re.sub(r'\s+', '', heading.text_content())
                require(match in text, f'p{n} 未匹配到标题 {match}，请检查 PDF 对应关系与字体')
                if not any(300 <= b[3] < 815 for b in pg.get_text('blocks')):
                    print(f'提示 p{n} 内容较少，请人工复查')
        args.out.mkdir(exist_ok=True, parents=True)
        for file in ('mark.svg','surface.svg','style.css','reader.js'):
            shutil.copyfile(ASSETS/file,args.out/file)
        if pdf.resolve() != (args.out/'notes.pdf').resolve():
            shutil.copyfile(pdf,args.out/'notes.pdf')
        (args.out/'index.html').write_text(site, encoding='utf-8')
    print(f'OK  {total} pages  {args.out}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('--slug', required=True, help='unique course id')
    parser.add_argument('--out', type=Path, required=True, help='dedicated site output directory')
    parser.add_argument('--parent', help='label for optional link to ../')
    parser.add_argument('--pdf', type=Path, help='keep an existing matching PDF')
    parser.add_argument('--browser', help='optional path to Chromium or Edge')
    build(parser.parse_args())
