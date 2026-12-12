#!/usr/bin/env python3
"""Collar-safe silhouette extractor from a clean-background studio portrait.
Usage: python scripts/make_silhouette.py assets/portrait_hd.jpg assets/silhouette.png [--dist 32] [--crop 0.54]
"""
import argparse
import cv2
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input_portrait")
    ap.add_argument("output_silhouette")
    ap.add_argument("--dist", type=float, default=32.0, help="Color distance from top-left wall background (default 32)")
    ap.add_argument("--crop", type=float, default=0.54, help="Fraction of subject height to keep for bust framing (default 0.54)")
    ap.add_argument("--hex", default="#100B0D", help="Silhouette fill hex color (default #100B0D)")
    args = ap.parse_args()

    img = cv2.imread(args.input_portrait)
    if img is None:
        raise FileNotFoundError(f"Cannot open {args.input_portrait}")
    H, W = img.shape[:2]

    bg_color = np.median(img[:40, :40].reshape(-1, 3), axis=0).astype(np.float32)
    dist = np.linalg.norm(img.astype(np.float32) - bg_color, axis=2)
    bg_cand = (dist < args.dist).astype(np.uint8) * 255

    # Flood-fill from outer borders ONLY so white collars/shirts inside body are never eaten
    ff_mask = np.zeros((H + 2, W + 2), np.uint8)
    bg_flood = bg_cand.copy()
    seeds = [
        (5, 5), (W - 6, 5), (W // 2, 5),
        (5, int(H * 0.25)), (W - 6, int(H * 0.25)),
        (5, int(H * 0.50)), (W - 6, int(H * 0.50)),
    ]
    for sx, sy in seeds:
        if bg_flood[sy, sx] == 255:
            cv2.floodFill(bg_flood, ff_mask, (sx, sy), 128)

    fg = (bg_flood != 128).astype(np.uint8) * 255
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    if num_labels > 1:
        largest = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
        fg = (labels == largest).astype(np.uint8) * 255

    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    alpha = cv2.GaussianBlur(fg.astype(np.float32), (5, 5), 1.2)
    alpha = np.clip((alpha - 85) * (255.0 / 100.0), 0, 255).astype(np.uint8)

    hx = args.hex.lstrip("#")
    r, g, b = int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16)
    sil = np.zeros((H, W, 4), dtype=np.uint8)
    sil[:, :, 0] = b
    sil[:, :, 1] = g
    sil[:, :, 2] = r
    sil[:, :, 3] = alpha

    ys = np.where(alpha > 128)[0]
    y0 = max(0, int(ys.min()) - 4)
    y1 = min(H, int(y0 + (H - y0) * args.crop))
    sil_crop = sil[y0:y1, :, :]
    cv2.imwrite(args.output_silhouette, sil_crop)
    print(f"Saved clean silhouette: {args.output_silhouette} ({sil_crop.shape[1]}x{sil_crop.shape[0]})")


if __name__ == "__main__":
    main()
