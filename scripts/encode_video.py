#!/usr/bin/env python3
"""Encode rendered 1080x1920 PNG frames + audio into H.264 High / BT.709 MP4 and build 24-frame QA sheet."""
import json
import os
from fractions import Fraction
import av
import cv2
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "config.json"), "r", encoding="utf-8") as f:
    CFG = json.load(f)

FRAMES_DIR = os.path.join(ROOT, "build", "frames")
AUDIO_PATH = os.path.join(ROOT, CFG.get("assets", {}).get("audio_path", "assets/default_audio.wav"))
OUT_VIDEO = os.path.join(ROOT, CFG.get("output_filename", "output/final_intro_1080p.mp4"))
QA_SHEET = os.path.join(ROOT, "build", "qa_contact_sheet.png")
os.makedirs(os.path.dirname(OUT_VIDEO), exist_ok=True)

TOTAL_FRAMES = 426
FPS = 30
W, H = 1080, 1920

audio_in = av.open(AUDIO_PATH)
a_src = audio_in.streams.audio[0]

out = av.open(OUT_VIDEO, mode="w", options={"movflags": "+faststart"})
v_out = out.add_stream("libx264", rate=FPS)
v_out.width = W
v_out.height = H
v_out.pix_fmt = "yuv420p"
v_out.time_base = Fraction(1, FPS)
v_out.options = {
    "crf": "17",
    "preset": "slow",
    "profile": "high",
    "colorprim": "bt709",
    "transfer": "bt709",
    "colormatrix": "bt709",
}

a_out = out.add_stream("aac", rate=a_src.rate)
a_out.bit_rate = 192000
a_out.layout = "stereo"

qa_indices = [0, 10, 20, 30, 50, 66, 85, 102, 120, 140, 154, 174, 190, 220, 250, 270, 290, 312, 316, 336, 350, 370, 400, 425]
qa_frames = []

print("Encoding 426 frames at 1080x1920 @ 30fps...")
for f in range(TOTAL_FRAMES):
    fpath = os.path.join(FRAMES_DIR, f"f_{f:04d}.png")
    bgr = cv2.imread(fpath)
    if bgr is None:
        raise FileNotFoundError(f"Missing frame {fpath}")
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    if f in qa_indices:
        qa_frames.append((f, rgb))
    vf = av.VideoFrame.from_ndarray(rgb, format="rgb24")
    vf.pts = f
    for pkt in v_out.encode(vf):
        out.mux(pkt)

for pkt in v_out.encode():
    out.mux(pkt)

print(f"Muxing audio from {AUDIO_PATH}...")
resampler = av.AudioResampler(format="fltp", layout="stereo", rate=a_src.rate)
max_audio_s = (TOTAL_FRAMES / FPS) + 0.15
for aframe in audio_in.decode(a_src):
    if aframe.time is not None and aframe.time > max_audio_s:
        break
    for rf in resampler.resample(aframe):
        for pkt in a_out.encode(rf):
            out.mux(pkt)
for pkt in a_out.encode():
    out.mux(pkt)

audio_in.close()
out.close()

# Build 24-frame QA contact sheet
cols, tw, th = 6, 216, 384
rows = (len(qa_frames) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * (th + 24)), (18, 18, 18))
draw = ImageDraw.Draw(sheet)
for k, (fi, rgb) in enumerate(qa_frames):
    r, c = divmod(k, cols)
    im = Image.fromarray(rgb).resize((tw, th), Image.Resampling.LANCZOS)
    x, y = c * tw, r * (th + 24)
    sheet.paste(im, (x, y + 24))
    draw.text((x + 6, y + 5), f"f{fi:03d} | {int(round(fi * 1000 / FPS))}ms", fill=(255, 220, 0))
sheet.save(QA_SHEET)

print(f"DONE! Video: {OUT_VIDEO} ({os.path.getsize(OUT_VIDEO)/1024/1024:.2f} MB)")
print(f"QA Contact Sheet: {QA_SHEET}")
