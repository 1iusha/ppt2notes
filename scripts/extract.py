# -*- coding: utf-8 -*-
"""把一个 .pptx 拆成逐页文本 JSON，供后续整理知识点。

用法： py -3.14 extract.py src/xxx.pptx out/xxx.json
输出： {"file":..., "slides":[{"no":1,"title":"...","text":["..."],"table":[[...]], "notes":"..."}]}
"""
import json
import os
import sys

from pptx import Presentation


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


def main(src, dst):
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
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8") as f:
        json.dump({"file": os.path.basename(src), "slides": slides}, f,
                  ensure_ascii=False, indent=1)
    print(f"{os.path.basename(src)}: {len(slides)} slides -> {dst}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
