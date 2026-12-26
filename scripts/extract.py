"""Extract PPTX text, notes and tables, or PDF text by page. Never guess OCR text."""
import argparse
import json
from pathlib import Path


def shape_texts(shapes):
    out = []
    for sh in shapes:
        try:
            if sh.shape_type == 6 and sh.shapes:          # group
                out += shape_texts(sh.shapes)
                continue
        except Exception:
            pass
        if sh.has_text_frame:
            for p in sh.text_frame.paragraphs:
                line = "".join(r.text for r in p.runs).strip()
                if line:
                    out.append(line)
        if getattr(sh, "has_table", False):
            rows = []
            for r in sh.table.rows:
                rows.append([c.text.strip() for c in r.cells])
            out.append({"table": rows})
    return out


def from_pptx(src):
    from pptx import Presentation

    prs = Presentation(src)
    slides = []
    for i, s in enumerate(prs.slides, 1):
        items = shape_texts(s.shapes)
        title = ""
        text = []
        for it in items:
            if isinstance(it, str):
                if not title:
                    title = it
                else:
                    text.append(it)
        notes = ""
        if s.has_notes_slide and s.notes_slide.notes_text_frame is not None:
            notes = s.notes_slide.notes_text_frame.text.strip()
        slides.append({"no": i, "title": title, "text": text,
                       "tables": [x["table"] for x in items if not isinstance(x, str)],
                       "notes": notes})
    return slides


def from_pdf(src):
    import pymupdf

    slides = []
    with pymupdf.open(src) as doc:
        if doc.needs_pass:
            raise ValueError('请先提供已解锁的 PDF')
        for number, page in enumerate(doc, 1):
            text = page.get_text('text', sort=True)
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            slides.append({'no': number, 'title': '', 'text': lines, 'tables': [],
                           'notes': '', 'needs_ocr': not lines})
    return slides


def main(src, dst):
    src, dst = Path(src), Path(dst)
    if dst.suffix.lower() != '.json' or (dst.exists() and dst.samefile(src)):
        raise ValueError('输出请使用独立的 .json 文件')
    if src.suffix.lower() == '.pdf':
        slides = from_pdf(src)
    elif src.suffix.lower() == '.pptx':
        slides = from_pptx(src)
    else:
        raise ValueError('仅支持 .pptx 和 .pdf，旧版 PPT 请先转换为 PPTX')
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps({'file': src.name, 'slides': slides},
                              ensure_ascii=False, indent=2), encoding='utf8')
    missing = sum(row.get('needs_ocr', False) for row in slides)
    print(f'{src.name} → {dst}，共 {len(slides)} 页')
    if missing:
        print(f'{missing} 页未提取到文字，请核对空白页或补做 OCR。')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    main(args.source, args.output)
