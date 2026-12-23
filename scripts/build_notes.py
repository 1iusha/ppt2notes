"""Render one trusted, self-contained handout to A4, without building a site."""
import argparse
from pathlib import Path
import re
import tempfile

import fitz
from lxml import html
from fixmath import residue


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_source(source):
    raw = source.read_text(encoding='utf-8')
    require(not residue(raw) and '【' not in raw, '请清理 LaTeX 和模板占位符')
    doc = html.fromstring(raw)
    require(not doc.xpath('//script|//iframe|//object|//embed|//base|//link|//form'),
            '请使用自包含的静态讲义')
    ids = doc.xpath('//@id')
    require(len(ids) == len(set(ids)), '存在重复 id')
    for el in doc.iter():
        for key, value in el.attrib.items():
            require(not key.lower().startswith('on'), '不允许内联事件')
            if key == 'src':
                require(el.tag == 'img' and value.startswith(('data:image/png;', 'data:image/jpeg;')),
                        '请内嵌 PNG、JPEG 或 SVG')
            if key.endswith('href'):
                require(value.startswith(('https://','http://')) or
                        (value.startswith('#') and value[1:] in ids), f'无效链接 {value}')
    for q in doc.find_class('qa'):
        require(q.find_class('q') and q.find_class('ans'), '例题缺少题面或解答')
    covers = doc.find_class('cover')
    require(len(covers) == 1 and len(covers[0].xpath('.//h1')) == 1, '封面须有唯一 h1')
    headings = [covers[0].find('.//h1').text_content()]
    for page in doc.find_class('page'):
        heading = page.find('.//h2')
        require(heading is not None, '每个 .page 需要自己的 h2 标题')
        for idx in heading.find_class('idx'):
            idx.drop_tree()
        headings.append(heading.text_content())
    require(len(headings) > 1 and all(h.strip() for h in headings), '请填写讲义标题和正文')
    return raw, headings


def check_pdf(pdf, headings, preview=None):
    def compact(text):
        return re.sub(r'\s+', '', text)
    with fitz.open(pdf) as file:
        require(file.is_pdf and len(file) == len(headings),
                f'预期 {len(headings)} 页，实际 {len(file)} 页，请检查分页')
        for n, pg in enumerate(file, 1):
            require(abs(pg.rect.width-595)<3 and abs(pg.rect.height-842)<3, f'第 {n} 页不是 A4 纵向')
            require(compact(headings[n-1]) in compact(pg.get_text()), f'第 {n} 页标题不匹配，请检查分页与字体')
            if not any(300 <= block[3] < 815 for block in pg.get_text('blocks')):
                print(f'第 {n} 页内容较少，请查看页图')
        if preview:
            preview.mkdir(parents=True, exist_ok=True)
            for n, pg in enumerate(file, 1):
                pg.get_pixmap(dpi=96).save(str(preview / f'page-{n:03}.png'))


def render(source, out, browser=None, preview=None):
    from playwright.sync_api import sync_playwright

    require(out.suffix.lower() == '.pdf' and out.resolve() != source.resolve(), '输出须为独立 PDF 文件')
    raw, headings = read_source(source)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as staging:
        temp = Path(staging) / 'notes.pdf'
        with sync_playwright() as pw:
            engine = pw.chromium.launch(executable_path=browser)
            page = engine.new_page(java_script_enabled=False)
            page.route('**/*', lambda route: route.abort())
            page.set_content(raw)
            page.evaluate('document.fonts.ready')
            page.pdf(path=str(temp), prefer_css_page_size=True, print_background=True, format='A4')
            engine.close()
        check_pdf(temp, headings, preview)
        temp.replace(out)
    print(f'OK  {len(headings)} pages  {out}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('html', type=Path)
    parser.add_argument('--out', type=Path, required=True, help='target PDF file')
    parser.add_argument('--preview', type=Path, help='optional page image directory')
    parser.add_argument('--browser', help='optional path to Chromium or Edge')
    args = parser.parse_args()
    render(args.html, args.out, args.browser, args.preview)
