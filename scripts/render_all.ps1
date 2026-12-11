$ErrorActionPreference = 'Stop'
$SkillRoot = Split-Path -Parent $PSScriptRoot
$BuildDir = Join-Path $SkillRoot "build"
$OutDir = Join-Path $SkillRoot "output"
New-Item -ItemType Directory -Force -Path $BuildDir, $OutDir | Out-Null

if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    $capcutApps = Join-Path $env:LOCALAPPDATA "CapCut\Apps"
    if (Test-Path $capcutApps) {
        $ff = Get-ChildItem -Path $capcutApps -Filter "ffmpeg.exe" -Recurse -Depth 2 -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1
        if ($ff) { $env:PATH = "$($ff.DirectoryName);" + $env:PATH }
    }
}
Set-Location $SkillRoot

if (-not (Test-Path (Join-Path $SkillRoot "node_modules\playwright-core"))) {
    Write-Host "Installing playwright-core locally (first run only)..."
    if (-not (Test-Path (Join-Path $SkillRoot "package.json"))) {
        '{"type":"module"}' | Set-Content (Join-Path $SkillRoot "package.json") -Encoding UTF8
    }
    npm install playwright-core --no-audit --no-fund | Out-Null
}

Write-Host "1/4 Preparing assets & silhouette..."
python (Join-Path $PSScriptRoot "prep_assets.py")

Write-Host "2/4 Rendering 846 frames..."
node (Join-Path $PSScriptRoot "render.mjs")

Write-Host "3/4 Encoding video stream..."
python -c "
import cv2, glob, json
from pathlib import Path
root = Path(r'$SkillRoot')
cfg_p = root / 'config.json'
if not cfg_p.exists(): cfg_p = root / 'config.template.json'
cfg = json.loads(cfg_p.read_text(encoding='utf-8'))
size = (720, 1280) if cfg.get('aspect_ratio') == '9:16' else (1280, 720)
frames = sorted(glob.glob(str(root / 'build' / 'frames' / 'f*.png')))
out = cv2.VideoWriter(str(root / 'build' / 'video_only.mp4'), cv2.VideoWriter_fourcc(*'mp4v'), 30.0, size)
for p in frames:
    out.write(cv2.imread(p))
out.release()
print('Encoded frames:', len(frames), 'at', size)
"

Write-Host "4/4 Encoding H.264 & muxing AAC audio..."
$AudioSrc = python -c "import json; print(json.load(open(r'$BuildDir\assets_manifest.json'))['audio_source'])"
$FinalMp4 = Join-Path $OutDir "final-promo.mp4"
$VideoOnly = Join-Path $BuildDir "video_only.mp4"

if (Test-Path $FinalMp4) {
    try {
        $fs = [System.IO.File]::Open($FinalMp4, 'Open', 'ReadWrite', 'None')
        $fs.Close()
    } catch {
        $stamp = Get-Date -Format "yyyyMMdd-HHmmss"
        $FinalMp4 = Join-Path $OutDir "final-promo-$stamp.mp4"
        Write-Warning "final-promo.mp4 is open/locked in another app; saving to $FinalMp4 instead."
    }
}

ffmpeg -y -i $VideoOnly -i $AudioSrc -map 0:v:0 -map 1:a:0 -c:v h264_mf -b:v 6M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart -shortest $FinalMp4
if ($LASTEXITCODE -ne 0) {
    Write-Warning "h264_mf failed, falling back to mpeg4 stream copy with AAC-LC audio..."
    ffmpeg -y -i $VideoOnly -i $AudioSrc -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -movflags +faststart -shortest $FinalMp4
}

Write-Host "DONE! Saved final video to: $FinalMp4"
