# -*- coding: utf-8 -*-
"""把 HTML 里的 \\( ... \\) 行内公式换成纯 HTML（sup/sub + 符号），避免依赖 MathJax。

用法： py -3.14 fixmath.py out/ch3_notes.html
"""
import re
import sys

SYM = [
    (r"\\pmod\s*\{([^{}]*)\}", lambda m: "（mod " + m.group(1) + "）"),
    (r"\\mathrm\s*\{([^{}]*)\}", lambda m: m.group(1)),
    (r"\\text\s*\{([^{}]*)\}", lambda m: m.group(1)),
    (r"\\times", "×"), (r"\\cdot", "·"), (r"\\equiv", "≡"),
    (r"\\sim", "∼"), (r"\\approx", "≈"), (r"\\le", "≤"), (r"\\ge", "≥"),
    (r"\\rightarrow", "→"), (r"\\to", "→"), (r"\\leftarrow", "←"),
    (r"\\sum", "Σ"), (r"\\cdots", "…"), (r"\\ldots", "…"),
    (r"\\sqrt", "√"), (r"\\pm", "±"), (r"\\infty", "∞"),
    (r"\\,", " "), (r"\\;", " "), (r"\\ ", " "),
    (r"\\[\[\]()]", ""),
]


def conv(expr: str) -> str:
    s = expr
    for pat, rep in SYM:
        s = re.sub(pat, rep, s) if callable(rep) else re.sub(pat, rep, s)
    # ^{...} / _{...}  -> sup / sub （只处理一层，够用）
    s = re.sub(r"\^\{([^{}]*)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"_\{([^{}]*)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"\^(\w)", r"<sup>\1</sup>", s)
    s = re.sub(r"_(\w)", r"<sub>\1</sub>", s)
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def main(path):
    html = open(path, encoding="utf-8").read()
    n = 0

    def rep(m):
        nonlocal n
        n += 1
        return '<span class="m">' + conv(m.group(1)) + "</span>"

    html = re.sub(r"\\\((.+?)\\\)", rep, html, flags=re.S)
    open(path, "w", encoding="utf-8").write(html)
    print(f"replaced {n} inline formulas")


if __name__ == "__main__":
    main(sys.argv[1])
