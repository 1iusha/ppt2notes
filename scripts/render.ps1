<#
.SYNOPSIS
  HTML 讲义 -> PDF（Edge 无头打印），并自动做两项自检：页数、残页。

.EXAMPLE
  .\render.ps1 -Html ".\out\notes.html"
  .\render.ps1 -Html ".\out\notes.html" -Preview -Dpi 100

.NOTES
  渲染前先过一道 LaTeX 残留闸门：HTML 里还有 \frac、\[ \] 这类命令就直接报错退出，
  因为 Edge 无头不执行 JS，公式引擎不会生效，打出来就是反斜杠乱码。
  遇到闸门报错就去跑 scripts\fixmath.py。

  残页判定：某页文字块的最低 y 值小于 -ResidualY（默认 300pt）即视为"只有一两行"的残页，
  说明上一章内容被挤出去了，需要压缩上一页或把该处 .page 降级。
#>
param(
    [Parameter(Mandatory = $true)][string]$Html,
    [string]$Pdf,
    [switch]$Preview,
    [int]$Dpi = 80,
    [int]$ResidualY = 300,
    [string]$EdgePath = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    [string]$Python = ""      # 留空则自动找带 PyMuPDF 的解释器
)

$ErrorActionPreference = "Stop"
$html = (Resolve-Path -LiteralPath $Html).Path
if (-not $Pdf) { $Pdf = [IO.Path]::ChangeExtension($html, ".pdf") }
$Pdf = [IO.Path]::GetFullPath($Pdf)
$dir = Split-Path -Parent $Pdf

if (-not (Test-Path -LiteralPath $EdgePath)) { throw "找不到 Edge：$EdgePath" }

# 0) LaTeX 残留闸门（必过）
#    Edge 无头打印不执行 JS，MathJax/KaTeX 一律不生效，\[ \frac{a}{b} \] 会原样印成反斜杠。
#    这里先拦住，逼着回头跑 fixmath.py，而不是打出一份带乱码的 PDF 再返工。
$raw = Get-Content -LiteralPath $html -Raw
$gate = [regex]::Matches($raw, '\\\b(?:frac|dfrac|tfrac|text|textrm|textbf|mathrm|mathbf|mathit|mathsf|mathtt|operatorname|sqrt|overline|underline|bar|pmod|begin|end|left|right|quad|qquad|oplus|otimes|odot|times|cdot|div|pm|mp|le|leq|ge|geq|ne|neq|approx|equiv|sim|propto|to|rightarrow|leftarrow|Rightarrow|Leftrightarrow|land|wedge|lor|vee|lnot|neg|cap|cup|subset|supset|notin|in|emptyset|forall|exists|sum|prod|int|partial|nabla|infty|cdots|ldots|dots|alpha|beta|gamma|delta|theta|lambda|mu|pi|rho|sigma|omega|Delta|Sigma|Omega|Phi|Lambda)\b|\\[\[\]\(\)]|\^\{|_\{')
if ($gate.Count -gt 0) {
    $names = ($gate | ForEach-Object { $_.Value } | Sort-Object -Unique) -join ' '
    throw "拒绝出 PDF：讲义里有 $($gate.Count) 处未渲染的 LaTeX（$names）。Edge 无头不跑 JS，这些会原样印进纸面。先跑： py -3.14 `"$PSScriptRoot\fixmath.py`" `"$html`""
}

# 找一个能 import fitz 的 Python
if (-not $Python) {
    $cands = @(
        @{ exe = "py"; args = @("-3.14") },
        @{ exe = "py"; args = @("-3") },
        @{ exe = "python"; args = @() },
        @{ exe = "python3"; args = @() }
    )
    foreach ($c in $cands) {
        $exe = Get-Command $c.exe -ErrorAction SilentlyContinue
        if (-not $exe) { continue }
        $ok = & $c.exe @($c.args + @("-c", "import fitz")) 2>$null
        if ($LASTEXITCODE -eq 0) {
            $Python = $c.exe
            $pyArgs = $c.args
            break
        }
    }
    if (-not $Python) { throw "没找到装了 PyMuPDF 的 Python，请 pip install pymupdf 后重试，或指定 -Python" }
} else { $pyArgs = @() }

# 1) 渲染
& $EdgePath --headless=new --disable-gpu --no-pdf-header-footer `
    "--print-to-pdf=$Pdf" ("file:///" + $html.Replace('\', '/')) 2>$null
Start-Sleep -Seconds 2
if (-not (Test-Path -LiteralPath $Pdf)) { throw "渲染失败，未生成 PDF" }

# 2) 自检：页数 + 残页 + 可选页图
$py = @'
import sys, re, fitz
pdf, dpi, resid, preview = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4] == "1"
d = fitz.open(pdf)
print("pages:", d.page_count)
bad = []
for i, pg in enumerate(d):
    # 忽略底部 10 mm 的页码，避免只有页码的页面通过残页检测。
    footer_y = pg.rect.height - 10 * 72 / 25.4
    blocks = [b for b in pg.get_text("blocks")
              if not (b[3] >= footer_y and re.fullmatch(r"\s*\d+\s*/\s*\d+\s*", b[4]))]
    low = round(max(b[3] for b in blocks)) if blocks else 0
    flag = "  <-- 残页?" if low < resid else ""
    print(f"  p{i+1:<3} lowest_y={low}{flag}")
    if low < resid:
        bad.append(i + 1)
    if preview:
        pg.get_pixmap(dpi=dpi).save(f"{pdf[:-4]}-p{i+1}.png")
print("residual pages:", bad if bad else "none")
'@
$tmp = Join-Path $dir "_render_check.py"
Set-Content -LiteralPath $tmp -Value $py -Encoding UTF8
$flag = if ($Preview) { "1" } else { "0" }
& $Python @($pyArgs + @($tmp, $Pdf, "$Dpi", "$ResidualY", $flag))
Remove-Item -LiteralPath $tmp -Force
Write-Host "pdf: $Pdf"
