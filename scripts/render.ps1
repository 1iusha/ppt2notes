<#
.SYNOPSIS
  HTML 讲义 -> PDF（Edge 无头打印），并自动做两项自检：页数、残页。

.EXAMPLE
  .\render.ps1 -Html ".\out\notes.html"
  .\render.ps1 -Html ".\out\notes.html" -Preview -Dpi 100

.NOTES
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
import sys, fitz
pdf, dpi, resid, preview = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4] == "1"
d = fitz.open(pdf)
print("pages:", d.page_count)
bad = []
for i, pg in enumerate(d):
    blocks = pg.get_text("blocks")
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
