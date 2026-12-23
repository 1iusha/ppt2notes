# -*- coding: utf-8 -*-
"""LaTeX -> 纯 HTML。讲义里任何公式都必须在打印前变成 HTML，不能留给公式引擎。

为什么非做不可：讲义 PDF 是 Edge `--headless=new --print-to-pdf` 打的，无头模式
不执行 JS，所以 MathJax / KaTeX 一律不会渲染，`\\[ \\frac{a}{b} \\]` 会原样印成
一串反斜杠印在纸上。唯一的解法是提前转成 <sup>/<sub>、Unicode 符号和立体上下分式。

用法
  py -3.14 fixmath.py out/notes.html            就地转换（\\(..\\)  \\[..\\]  $$..$$ 全转）
  py -3.14 fixmath.py out/notes.html --check    只体检：有残留退出码 1，不改文件
  py -3.14 fixmath.py out/notes.html --check -q 只报结论（给脚本调）

能转什么
  \\frac{a}{b} \\dfrac \\tfrac        -> 上下分式 .fr/.nu/.de（模板已有样式）
  \\sqrt \\overline \\bar \\underline
  \\text{} \\mathrm{} \\mathbf{} \\mathit{} \\operatorname{}   取花括号里的内容
  ^{..} _{..}                        -> <sup> <sub>，可嵌套
  \\oplus \\otimes \\times \\cdot \\le \\ge \\ne \\to \\Rightarrow \\land \\lor ...
                                     -> Unicode
  \\left( \\right) \\quad \\qquad \\, \\; \\! \\:  排版命令清理
"""
import re
import sys

# ---- 命令 -> Unicode -------------------------------------------------------
SYMBOLS = {
    "times": "×", "cdot": "·", "div": "÷", "pm": "±", "mp": "∓",
    "le": "≤", "leq": "≤", "ge": "≥", "geq": "≥", "ne": "≠", "neq": "≠",
    "approx": "≈", "equiv": "≡", "sim": "∼", "propto": "∝", "cong": "≅",
    "ll": "≪", "gg": "≫",
    "to": "→", "rightarrow": "→", "leftarrow": "←", "Rightarrow": "⇒",
    "Leftarrow": "⇐", "leftrightarrow": "↔", "Leftrightarrow": "⇔",
    "mapsto": "↦", "uparrow": "↑", "downarrow": "↓", "implies": "⇒",
    "oplus": "⊕", "otimes": "⊗", "odot": "⊙", "circ": "∘",
    "land": "∧", "wedge": "∧", "lor": "∨", "vee": "∨", "lnot": "¬", "neg": "¬",
    "cap": "∩", "cup": "∪", "subset": "⊂", "supset": "⊃",
    "in": "∈", "notin": "∉", "emptyset": "∅", "varnothing": "∅",
    "forall": "∀", "exists": "∃", "therefore": "∴", "because": "∵",
    "infty": "∞", "sum": "Σ", "prod": "∏", "int": "∫",
    "partial": "∂", "nabla": "∇", "prime": "′",
    "cdots": "…", "ldots": "…", "dots": "…", "vdots": "⋮", "ddots": "⋱",
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε",
    "zeta": "ζ", "eta": "η", "theta": "θ", "kappa": "κ", "lambda": "λ",
    "mu": "μ", "nu": "ν", "xi": "ξ", "pi": "π", "rho": "ρ", "sigma": "σ",
    "tau": "τ", "phi": "φ", "chi": "χ", "psi": "ψ", "omega": "ω",
    "Gamma": "Γ", "Delta": "Δ", "Theta": "Θ", "Lambda": "Λ", "Xi": "Ξ",
    "Pi": "Π", "Sigma": "Σ", "Phi": "Φ", "Psi": "Ψ", "Omega": "Ω",
    "quad": "　", "qquad": "　　",
    "big": "", "Big": "", "bigg": "", "bigl": "", "bigr": "", "Bigl": "", "Bigr": "",
    "displaystyle": "", "textstyle": "", "limits": "", "nolimits": "",
    "negthinspace": "", "space": " ", "enspace": " ",
}

# 取内容的命令（保留花括号里的东西）
UNWRAP = {"text", "textrm", "textbf", "textit", "mathrm", "mathbf", "mathit",
          "mathsf", "mathtt", "operatorname", "mbox", "hbox", "ce"}

# 单字符命令
ESCAPES = {"\\{": "{", "\\}": "}", "\\%": "%", "\\#": "#", "\\&": "&",
           "\\_": "_", "\\$": "$", "\\|": "‖", "\\ ": " ", "\\\\": "　"}

_SPACES = {"\\,", "\\;", "\\:", "\\!", "\\~"}


class Unknown:
    def __init__(self):
        self.cmds = []

    def add(self, c):
        if c not in self.cmds:
            self.cmds.append(c)


def _skip(s, i):
    while i < len(s) and s[i] in " \t\r\n":
        i += 1
    return i


def _read_group(s, i):
    """从 i 处读一个参数：优先 {...}，花括号缺失时退化成一个 token。"""
    i = _skip(s, i)
    if i >= len(s):
        return "", i
    if s[i] != "{":
        if s[i] == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", s[i:])
            if m:
                return s[i:i + m.end()], i + m.end()
        return s[i], i + 1
    depth, start = 0, i + 1
    while i < len(s):
        ch = s[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return s[start:i], i + 1
        i += 1
    return s[start:], len(s)


def convert(expr, unknown):
    out, i = [], 0
    while i < len(expr):
        ch = expr[i]

        if ch == "\\":
            m = re.match(r"\\([A-Za-z]+)", expr[i:])
            if m:                                   # 多字符命令
                cmd = m.group(1)
                i += m.end()
                had_ws = i < len(expr) and expr[i] in " \t"
                i = _skip(expr, i)
                if cmd in ("frac", "dfrac", "tfrac"):
                    num, i = _read_group(expr, i)
                    den, i = _read_group(expr, i)
                    out.append(
                        '<span class="fr"><span class="nu">%s</span>'
                        '<span class="de">%s</span></span>'
                        % (convert(num, unknown), convert(den, unknown)))
                elif cmd == "sqrt":
                    arg, i = _read_group(expr, i)
                    out.append('√<span class="sq">%s</span>' % convert(arg, unknown))
                elif cmd in UNWRAP:
                    arg, i = _read_group(expr, i)
                    out.append(convert(arg, unknown))
                elif cmd in ("overline", "bar"):
                    arg, i = _read_group(expr, i)
                    out.append('<span class="bar">%s</span>' % convert(arg, unknown))
                elif cmd == "underline":
                    arg, i = _read_group(expr, i)
                    out.append("<u>%s</u>" % convert(arg, unknown))
                elif cmd == "pmod":
                    arg, i = _read_group(expr, i)
                    out.append("（mod %s）" % convert(arg, unknown))
                elif cmd in ("left", "right"):
                    if i < len(expr):
                        d = expr[i]
                        if d == ".":
                            i += 1
                        elif d == "\\":
                            two = expr[i:i + 2]
                            i += 2
                            out.append(ESCAPES.get(two, two[1:]))
                        else:
                            i += 1
                            out.append("" if d == "." else d)
                elif cmd == "not":
                    pass
                elif cmd in SYMBOLS:
                    # 二元运算符后面留一个空格，否则 "× CPI" 会挤成 "×CPI"
                    sp = " " if had_ws and cmd not in (
                        "quad", "qquad", "left", "right", "big", "Big",
                        "bigl", "bigr", "displaystyle", "limits", "nolimits") else ""
                    out.append(SYMBOLS[cmd] + sp)
                else:
                    unknown.add(cmd)
                continue

            two = expr[i:i + 2]                     # 单字符命令
            if two in _SPACES:
                i += 2
                continue
            if two in ESCAPES:
                out.append(ESCAPES[two])
                i += 2
                continue
            i += 2
            continue

        if ch in "^_":                              # 上下标
            tag = "sup" if ch == "^" else "sub"
            i += 1
            arg, i = _read_group(expr, i)
            out.append("<%s>%s</%s>" % (tag, convert(arg, unknown), tag))
            continue

        if ch in "{}":                              # 残留花括号丢弃
            i += 1
            continue

        if ch == "&":                               # 对齐符
            i += 1
            continue

        out.append(ch)
        i += 1

    txt = "".join(out)
    return re.sub(r"[ \t]{2,}", "　", txt).strip()


# ---- 残留体检 --------------------------------------------------------------
HINT = re.compile(
    r"\\(?:frac|dfrac|tfrac|text|textrm|textbf|mathrm|mathbf|mathit|mathsf|mathtt"
    r"|operatorname|sqrt|overline|underline|bar|pmod|begin|end|left|right"
    r"|quad|qquad|oplus|otimes|odot|times|cdot|div|pm|mp|le|leq|ge|geq|ne|neq"
    r"|approx|equiv|sim|propto|to|rightarrow|leftarrow|Rightarrow|Leftrightarrow"
    r"|land|wedge|lor|vee|lnot|neg|cap|cup|subset|supset|in|notin|emptyset"
    r"|forall|exists|sum|prod|int|partial|nabla|infty|cdots|ldots|dots"
    r"|alpha|beta|gamma|delta|theta|lambda|mu|pi|sigma|omega"
    r"|Delta|Sigma|Omega|Phi|Lambda)"
    r"|\\[\[\]\(\)]|\^\{|_\{"
)

BLOCK = re.compile(r"\\\[(.+?)\\\]", re.S)
INLINE = re.compile(r"\\\((.+?)\\\)", re.S)
DOLLAR = re.compile(r"\$\$(.+?)\$\$", re.S)
# 整段只有一个块公式时，直接变成 <p class="fml">，避免块级 span 套在 p 里多出一层间距
P_ONLY = re.compile(r"<p[^>]*>\s*\\\[(.+?)\\\]\s*</p>", re.S)


def residue(html):
    """返回 [(行号, 片段)]：还有这些就说明 PDF 里会出现反斜杠乱码。"""
    hits = []
    for m in HINT.finditer(html):
        ln = html.count("\n", 0, m.start()) + 1
        hits.append((ln, m.group(0)))
    return hits


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    path = argv[1]
    check_only = "--check" in argv
    quiet = "-q" in argv
    html = open(path, encoding="utf-8").read()

    unknown = Unknown()
    n = [0]

    def rep(cls):
        def f(m):
            n[0] += 1
            return '<span class="%s">%s</span>' % (cls, convert(m.group(1), unknown))
        return f

    def rep_p(m):
        n[0] += 1
        return '<p class="fml">%s</p>' % convert(m.group(1), unknown)

    if not check_only:
        new = P_ONLY.sub(rep_p, html)
        new = BLOCK.sub(rep("m blk"), new)
        new = INLINE.sub(rep("m"), new)
        new = DOLLAR.sub(rep("m blk"), new)
        if new != html:
            open(path, "w", encoding="utf-8").write(new)
            html = new

    hits = residue(html)
    if not quiet:
        if not check_only:
            print("converted %d formulas" % n[0])
        if unknown.cmds:
            print("未识别的命令（已丢弃，请手工确认）: " +
                  ", ".join("\\" + c for c in unknown.cmds))
        if hits:
            print("!! 残留 %d 处 LaTeX，PDF 里会印成反斜杠：" % len(hits))
            for ln, frag in hits[:20]:
                print("   line %-5d %s" % (ln, frag))
            if len(hits) > 20:
                print("   …… 还有 %d 处" % (len(hits) - 20))
        else:
            print("OK: 无 LaTeX 残留")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))