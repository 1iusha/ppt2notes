<#
.SYNOPSIS
  把 raw/ 下的 .ppt 批量转成 src/ 下的 .pptx，可选同时导出每页 PNG。

.EXAMPLE
  .\convert.ps1
  .\convert.ps1 -RawDir "D:\course\raw" -SrcDir "D:\course\src" -ExportPng

.NOTES
  需要本机装有 Microsoft PowerPoint（走 COM，不依赖 LibreOffice）。
  转换完成后务必确认没有残留 POWERPNT 进程。
#>
param(
    [string]$RawDir = ".\raw",
    [string]$SrcDir = ".\src",
    [string]$SlidesDir = ".\slides",
    [switch]$ExportPng,
    [int]$PngWidth = 1600,
    [int]$PngHeight = 900
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $RawDir)) { throw "找不到源目录：$RawDir" }
New-Item -ItemType Directory -Force -Path $SrcDir | Out-Null
if ($ExportPng) { New-Item -ItemType Directory -Force -Path $SlidesDir | Out-Null }

$files = @(Get-ChildItem -LiteralPath $RawDir -Filter *.ppt) +
         @(Get-ChildItem -LiteralPath $RawDir -Filter *.pptx)
if ($files.Count -eq 0) { throw "$RawDir 里没有 .ppt/.pptx" }

$app = New-Object -ComObject PowerPoint.Application
try {
    foreach ($f in $files) {
        $dest = Join-Path (Resolve-Path $SrcDir) ($f.BaseName + ".pptx")
        $pres = $app.Presentations.Open($f.FullName, $true, $false, $false)  # ReadOnly, Untitled, WithWindow=false
        try {
            if ($f.Extension -eq ".ppt") {
                $pres.SaveAs($dest, 24)   # 24 = ppSaveAsOpenXMLPresentation
                Write-Host "converted  $($f.Name) -> $([IO.Path]::GetFileName($dest))"
            } else {
                Copy-Item -LiteralPath $f.FullName -Destination $dest -Force
                Write-Host "copied     $($f.Name)"
            }
            if ($ExportPng) {
                $pngDir = Join-Path (Resolve-Path $SlidesDir) $f.BaseName
                New-Item -ItemType Directory -Force -Path $pngDir | Out-Null
                $pres.Export($pngDir, "PNG", $PngWidth, $PngHeight)
                Write-Host "exported   $($pres.Slides.Count) slides -> $pngDir"
            }
        } finally {
            $pres.Close()
        }
    }
} finally {
    $app.Quit()
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($app)
    Get-Process POWERPNT -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -eq 0 } |
        ForEach-Object { Write-Host "warn: 残留 PowerPoint 进程 PID=$($_.Id)" }
}
Write-Host "done."
