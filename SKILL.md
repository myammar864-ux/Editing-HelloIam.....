---
name: promo-video-builder
description: Universal dynamic promo video builder (28.2s @ 30fps, 846 frames, 125 BPM beat-synced with built-in audio track) for ANY field (AI, programming, fullstack, 3D, video editing, motion graphics, photography, SaaS, or local business). Supports Style 1 (SaaS/Brand) and Style 2 (Creator/Freelancer + LinkedIn/Portfolio CTA), Arabic RTL & English LTR, 16:9 & 9:16.
---

# Dynamic Promo Video Builder

Build a high-retention, beat-synced **28.2-second (846 frames @ 30fps)** promo video tailored to **any domain or profession** using the dynamic template in `templates/scene.html` and `config.json`.

## Video Architecture (No Reference Video Needed)
The template already implements this exact 17-shot, 125 BPM beat-synced structure (`0–28,200 ms`):
1. **WhatsApp Hook (`0–12.6s` | `f000–f379`):** Dark WhatsApp doodle chat (`#0B141A`). Camera starts tightly focused on Bubble 1, progressively zooms out per outgoing message + link preview, pulls back to the wide thread with typing dots (`...`), then snaps via whip-zoom + blur directly onto the enthusiastic incoming reply.
2. **Hero Title (`12.6–14.6s` | `f380–f438`):** Warm cream canvas (`#F7F6F2`) with 3-line kinetic headline and 5 floating domain icon badges.
3. **Interactive Search Demo (`14.6–16.9s` | `f439–f506`):** Dark card with animated cursor, typewriter query, button click, and 5 domain tags.
4. **Beat-Synced Project Montage (`16.9–19.3s` | `f507–f578`):** 4 fast alternating dark/cream project cards (500–733 ms each) showcasing the user's images or short video clips + stat pills + floating booking/profile popup.
5. **Service Card & Proof Sequence (`19.3–22.7s` | `f579–f681`):** Isolated featured service/profile card with cursor click -> kinetic pain headline -> animated `4% -> 100%` progress ring -> trust claim.
6. **3D Domain Showcase (`22.7–24.7s` | `f682–f741`):** 3D-tilted dark spotlight scene (`code` typewriter, `timeline` NLE tracks, `camera_exif` photo specs, or `render_3d` pass specs) with progressive zoom and glowing highlight on `highlight_word`.
7. **Creator Silhouette & CTA Endcard (`24.7–28.2s` | `f742–f845`):** Clean black silhouette on white (`"I'm"` -> typed name -> `"Your project next?"`) -> dark crimson-glow endcard with avatar/logo, title, tagline, CTA pill, and URL.

## Built-in Audio Rule (MANDATORY — AUTOMATIC)
- **`assets/default-music.m4a` is ALREADY bundled inside the template** (28.24s, 125 BPM music + UI/transition SFX synced to every cut).
- **ALWAYS use it automatically by default** without asking the user for music (unless the user explicitly provides their own `assets/audio.*` or asks to replace it).
- **NEVER generate synthetic music** or leave the video silent when `assets/default-music.m4a` exists.
- `scripts/prep_assets.py` automatically selects `assets/audio.*` if present, otherwise `assets/default-music.m4a`, and `scripts/render_all.ps1` automatically muxes it into `output/final-promo.mp4`.

## Hard Rules
1. **Never edit `templates/scene.html` unless adding a new feature** — customize everything through `config.json`.
2. **Always support mixed RTL/LTR properly:** when `language` is `"ar"`, set `dir="rtl"` and wrap English terms, brand names, code, and URLs in `<span class="ltr">...</span>`.
3. **Token-saving render rule:** Always prepare `config.json`, run `python scripts/prep_assets.py`, and verify 2–3 preview frames (`node scripts/render.mjs --preview ...`). Then either:
   - Run `powershell -ExecutionPolicy Bypass -File "<SKILL_ROOT>\scripts\render_all.ps1"` if the user asked you to finish/export the full video directly, **OR**
   - Give the user that exact one-line command to run locally if they want to save tokens.

## Step 1 — Intake & Asset Checklist
When the user says "start" / "ابدأ" (or shares their field):
1. First inspect `assets/` (`portrait.*`, `profile.*`, `logo.*`, `projects/*`, `default-music.m4a`).
2. Tell the user clearly **what assets you still need** from them (only what's missing: portrait photo for silhouette, profile/logo screenshot, and 1–4 project images/clips in `assets/projects/` — **do NOT ask for music** since `default-music.m4a` is built in).
3. Ask max 4 short questions in their language:
   - **Domain / Niche:** What field/service is this video for?
   - **Style Choice:** **Style 1** (Product/Brand/SaaS + website CTA) or **Style 2** (Personal/Freelancer + LinkedIn/Portfolio CTA)?
   - **Format & Language:** `16:9` (`1280x720`) or `9:16` (`720x1280`)? Arabic (`ar`) or English (`en`)?
   - **Script & Showcase Mode:** Offer to write the full script automatically and choose `showcase.mode` (`code` | `timeline` | `camera_exif` | `render_3d`).

## Step 2 — Configure & Prepare
1. Copy `config.template.json` -> `config.json` and fill all domain copy, theme accent color, project filenames, `showcase`, `creator`, and `endcard`.
2. Run `python scripts/prep_assets.py` and verify `build/assets_manifest.json` lists `"audio_source": "...default-music.m4a"` (or user's custom audio).
3. Run `node scripts/render.mjs --preview 8,280,512,715,835` and visually check 2–3 frames if needed.

## Step 3 — Finish / Export
Execute or provide the exact command:
```powershell
powershell -ExecutionPolicy Bypass -File "<SKILL_ROOT>\scripts\render_all.ps1"
```
Output file: `<SKILL_ROOT>\output\final-promo.mp4` (complete with synced music & SFX).
