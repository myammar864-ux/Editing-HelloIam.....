import json
import os
import shutil
import subprocess
from pathlib import Path

import cv2
import numpy as np

if not shutil.which("ffmpeg"):
    capcut_apps = Path(os.environ.get("LOCALAPPDATA", "")) / "CapCut" / "Apps"
    if capcut_apps.exists():
        for ff in sorted(capcut_apps.glob("*/ffmpeg.exe"), reverse=True):
            os.environ["PATH"] = str(ff.parent) + os.pathsep + os.environ.get("PATH", "")
            break

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
PROJECTS_DIR = ASSETS_DIR / "projects"
BUILD_DIR = ROOT / "build"
PROJ_FRAMES_DIR = BUILD_DIR / "proj_frames"
BUILD_DIR.mkdir(parents=True, exist_ok=True)
PROJ_FRAMES_DIR.mkdir(parents=True, exist_ok=True)

cfg_path = ROOT / "config.json"
if not cfg_path.exists():
    cfg_path = ROOT / "config.template.json"
cfg = json.loads(cfg_path.read_text(encoding="utf-8"))


def find_first(folder: Path, stems):
    if not folder.exists():
        return None
    for stem in stems:
        for ext in [".png", ".jpg", ".jpeg", ".webp", ".svg"]:
            p = folder / f"{stem}{ext}"
            if p.exists():
                return p
    return None


def make_silhouette(src_path: Path, out_path: Path):
    img = cv2.imread(str(src_path))
    if img is None:
        return False
    # Resize to standard 400px width preserving aspect
    h0, w0 = img.shape[:2]
    scale = 400.0 / w0
    img = cv2.resize(img, (400, int(round(h0 * scale))))
    h, w = img.shape[:2]

    mask_gc = np.full((h, w), cv2.GC_PR_BGD, dtype=np.uint8)
    mask_gc[:, 0:int(w * 0.09)] = cv2.GC_BGD
    mask_gc[:, int(w * 0.91):w] = cv2.GC_BGD
    mask_gc[0:3, :] = cv2.GC_BGD

    cx = w // 2
    cv2.ellipse(mask_gc, (cx, int(h * 0.16)), (int(w * 0.12), int(h * 0.15)), 0, 0, 360, int(cv2.GC_PR_FGD), -1)
    cv2.ellipse(mask_gc, (cx, int(h * 0.62)), (int(w * 0.32), int(h * 0.36)), 0, 0, 360, int(cv2.GC_PR_FGD), -1)
    cv2.ellipse(mask_gc, (cx, int(h * 0.15)), (int(w * 0.07), int(h * 0.10)), 0, 0, 360, int(cv2.GC_FGD), -1)
    cv2.rectangle(mask_gc, (int(w * 0.41), int(h * 0.26)), (int(w * 0.59), int(h * 0.90)), int(cv2.GC_FGD), -1)

    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(img, mask_gc, None, bgd, fgd, 8, cv2.GC_INIT_WITH_MASK)
    fg_mask = np.where((mask_gc == cv2.GC_FGD) | (mask_gc == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)

    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg_mask)
    if num_labels > 1:
        largest = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        fg_mask = np.where(labels == largest, 255, 0).astype(np.uint8)

    fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros_like(fg_mask)
    cv2.drawContours(filled, contours, -1, 255, thickness=cv2.FILLED)

    crop_h = int(h * 0.68)
    alpha = cv2.GaussianBlur(filled, (5, 5), 0)[:crop_h, :]
    rgba = np.zeros((crop_h, w, 4), dtype=np.uint8)
    rgba[:, :, 0] = 8
    rgba[:, :, 1] = 8
    rgba[:, :, 2] = 10
    rgba[:, :, 3] = alpha
    cv2.imwrite(str(out_path), rgba)
    return True


def make_silhouette_from_cutout(src_path: Path, out_path: Path):
    """Preserve user's silhouette image at full resolution with clean transparent background."""
    img = cv2.imread(str(src_path), cv2.IMREAD_UNCHANGED)
    if img is None:
        return False
    if img.ndim == 3 and img.shape[2] == 4:
        rgba = img.copy()
    else:
        bgr = img if img.ndim == 3 else cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        alpha = np.clip((248.0 - gray.astype(np.float32)) / 32.0, 0.0, 1.0) * 255.0
        rgba = np.dstack([bgr, alpha.astype(np.uint8)])

    # Trim only empty top whitespace while keeping full resolution & original dark details
    ys = np.where(rgba[:, :, 3] > 10)[0]
    if len(ys) > 0:
        top = max(0, int(ys[0]) - 6)
        rgba = rgba[top:, :, :]

    cv2.imwrite(str(out_path), rgba)
    return True


def extract_video_frames(vid_path: Path, out_dir: Path, max_frames: int = 30):
    out_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(vid_path))
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 30
    step = max(1, total // max_frames)
    rel_paths = []
    idx = 0
    saved = 0
    while saved < max_frames:
        cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
        ret, frame = cap.read()
        if not ret:
            break
        p = out_dir / f"pf_{saved:03d}.png"
        cv2.imwrite(str(p), frame)
        rel_paths.append(f"../build/proj_frames/{out_dir.name}/{p.name}")
        idx += step
        saved += 1
    cap.release()
    return rel_paths


def prep_audio():
    # Priority: user custom audio.* / music.* -> built-in default-music.m4a -> fallback 125 BPM synth
    for name in [
        "audio.mp3", "audio.wav", "audio.m4a", "audio.aac",
        "music.mp3", "music.wav", "music.m4a",
        "default-music.m4a", "default-music.mp3", "default-music.wav",
    ]:
        p = ASSETS_DIR / name
        if p.exists():
            return str(p)
    # Fallback 125 BPM synth
    import soundfile as sf
    sr = 48000
    dur = 28.24
    n = int(sr * dur)
    audio = np.zeros((n, 2), dtype=np.float32)
    beat_ms = 60000.0 / 125.0
    k_t = np.arange(int(0.18 * sr)) / sr
    kick = np.sin(2 * np.pi * (52 + 110 * np.exp(-k_t * 38)) * k_t) * np.exp(-k_t * 16)
    rng = np.random.default_rng(42)
    h_t = np.arange(int(0.05 * sr)) / sr
    hat = rng.normal(0, 1, len(h_t)) * np.exp(-h_t * 85)
    for b in range(int(dur * 1000 / beat_ms)):
        b_ms = b * beat_ms
        idx = int(round(b_ms / 1000.0 * sr))
        end = min(n, idx + len(kick))
        if idx < n:
            audio[idx:end, 0] += kick[: end - idx] * 0.45
            audio[idx:end, 1] += kick[: end - idx] * 0.45
        idx_h = int(round((b_ms + beat_ms * 0.5) / 1000.0 * sr))
        end_h = min(n, idx_h + len(hat))
        if idx_h < n:
            audio[idx_h:end_h, 0] += hat[: end_h - idx_h] * 0.1
            audio[idx_h:end_h, 1] += hat[: end_h - idx_h] * 0.1
    out_wav = BUILD_DIR / "fallback_125bpm.wav"
    sf.write(str(out_wav), np.tanh(audio), sr)
    return str(out_wav)


def main():
    manifest = {"projects": [], "audio_source": None}

    portrait = find_first(ASSETS_DIR, ["portrait", "myphoto", "avatar"])
    if portrait:
        manifest["avatar"] = f"../assets/{portrait.name}"

    custom_sil = find_first(ASSETS_DIR, ["silhouette"])
    if custom_sil and make_silhouette_from_cutout(custom_sil, BUILD_DIR / "silhouette.png"):
        manifest["silhouette"] = "../build/silhouette.png"
    elif portrait and make_silhouette(portrait, BUILD_DIR / "silhouette.png"):
        manifest["silhouette"] = "../build/silhouette.png"

    profile = find_first(ASSETS_DIR, ["profile", "linkedin", "website"])
    if profile:
        manifest["profile"] = f"../assets/{profile.name}"

    logo = find_first(ASSETS_DIR, ["logo", "brand"])
    if logo:
        manifest["logo"] = f"../assets/{logo.name}"

    # Resolve projects from config.projects or scan assets/projects/
    proj_files = []
    for item in cfg.get("projects", []):
        f = PROJECTS_DIR / item.get("file", "")
        if f.exists():
            proj_files.append(f)
    if not proj_files and PROJECTS_DIR.exists():
        proj_files = sorted([p for p in PROJECTS_DIR.iterdir() if p.is_file()])

    for p in proj_files[:4]:
        ext = p.suffix.lower()
        if ext in [".mp4", ".mov", ".webm", ".mkv"]:
            frames = extract_video_frames(p, PROJ_FRAMES_DIR / p.stem)
            if frames:
                manifest["projects"].append(frames)
        elif ext in [".png", ".jpg", ".jpeg", ".webp"]:
            manifest["projects"].append(f"../assets/projects/{p.name}")

    manifest["audio_source"] = prep_audio()
    (BUILD_DIR / "assets_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print("Prepared assets_manifest.json:", json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
