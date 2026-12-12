$ErrorActionPreference = "Stop"
$SkillRoot = Split-Path -Parent $PSScriptRoot
Push-Location $SkillRoot
try {
    Remove-Item Env:START_FRAME -ErrorAction SilentlyContinue
    Remove-Item Env:END_FRAME -ErrorAction SilentlyContinue
    Write-Host "Step 1/2: Rendering 426 Full HD frames..." -ForegroundColor Cyan
    node scripts\render_frames.mjs
    Write-Host "Step 2/2: Encoding H.264 1080p MP4 + QA contact sheet..." -ForegroundColor Cyan
    python scripts\encode_video.py
    Write-Host "ALL DONE!" -ForegroundColor Green
} finally {
    Pop-Location
}
