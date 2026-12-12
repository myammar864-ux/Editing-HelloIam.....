---
name: minimal-brand-intro-skill
description: Use when a user wants to create a 14.2-second minimalist 9:16 personal-brand kinetic typography intro video (dual-polarity dark/cream PowerPoint-Morph style with silhouette, typewriter, geometric eye morph, wavy-underline roles, circular iris portrait reveal, and dark outro badge) for ANY profession or niche in Arabic (RTL) or English (LTR).
---

# Minimal Personal-Brand Intro Skill (1080×1920 @ 30fps)

## Mission
Build a studio-grade, `14.2-second` (`426 frames @ 30fps`, `1080×1920` `9:16`) minimalist personal-brand intro video tailored to **any creator, engineer, founder, coach, doctor, designer, or business owner** in **Arabic (RTL)** or **English (LTR)**, using the data-driven template engine included in this folder.

## Hard Rules (NEVER VIOLATE)
1. **ASK FIRST, BUILD SECOND:** Never invent the user's name, roles, or face. Always run **Phase 1 (Intake)** first and wait for the user's answers before generating assets or editing `config.json`.
2. **STRICT PHOTO & FACE FIDELITY:**
   - Check the uploaded photo's resolution first (`PIL.Image.open`).
   - If the photo is already high resolution (`>= 800px` wide) with a clean background, **use the user's REAL photo directly** — do NOT run it through an AI image generator that could alter their face.
   - If the photo is low resolution (`< 600px`) or has a cluttered background and the user asks you to enhance/upscale it:
     - **Inspect the original photo carefully** (check facial hair vs neck shadow, hairline, glasses, smile, clothing).
     - Prompt the image enhancer with **STRICT IDENTITY PRESERVATION**: explicitly specify whether the user is **clean-shaven** (NO goatee, NO beard, NO mustache) or has exact facial hair, keep their **exact natural hairline** (no invented barber fade), **exact facial structure, eyes, nose, mouth, and outfit**.
     - **ALWAYS visually inspect the enhanced photo side-by-side against the original** before using it. If anything looks altered, re-generate or fall back to clean photographic Lanczos upscaling.
3. **VERIFY THE SILHOUETTE:** After running `scripts/make_silhouette.py`, open `assets/silhouette.png` visually to verify there are **no background artifacts**, **no holes in white collars/shirts**, and **smooth shoulder edges**.
4. **VISUAL QA BEFORE DELIVERY:** Never ship unseen. After rendering, inspect `build/qa_contact_sheet.png` (24 keyframes across all 8 shots & transitions) to verify:
   - Proper Arabic shaping, spacing (watch for flex whitespace collapse — use `&nbsp;` between inline spans), and kashida (`ــــ`).
   - Safe zones (no clipped text or icons on 9:16 edges).
   - Clean portrait framing and high-contrast white text over the bottom vignette.
5. **RESPECT RENDER PREFERENCE:** Ask whether the user wants you to render the final MP4 or just prepare the assets/config and give them the terminal render command.

---

## Phase 1 — Mandatory User Intake (Ask in the user's language, then STOP)

Ask the user for the following numbered items in ONE clean message:

1. **الاسم (Full Name):** Exact spelling of the name to display in the video (e.g., `عمار ياسر` or `Ammar Yasser`), plus whether to add Arabic kashida elongation on the hero display moments (`عمــــار ياســــر`).
2. **الصورة الشخصية (Portrait Photo — MANDATORY):** One front-facing head-and-shoulders or upper-torso photo (good lighting, facing camera). Tell the user: *higher resolution is always better, and we will also auto-generate your matching black silhouette from it.*
3. **اللغة (Language & Direction):**
   - Arabic (`RTL`)
   - Arabic + English tech/industry terms (`RTL` with inline `LTR` terms — e.g., `AI Agents`, `UX/UI`, `SaaS`)
   - English (`LTR`)
4. **المجال والتخصصات (Niche & 4 Roles):**
   - **Umbrella / Anchor Title** (1 short word shown inside the geometric eye, e.g., `مهندس`, `مصمم`, `مطور`, `مؤسس`, `طبيب`, `مدرب`, or `Engineer`, `Designer`, `Founder`).
   - **4 Short Roles / Services** (2–4 words each, shown on-beat in Shot 6). *Fallback: if the user sends a bio/paragraph, distill it into 1 anchor title + 4 crisp roles + 4 matching icons.*
   - **4 Ultra-Short Skill Tags** (1–2 words each, shown under their name on the portrait in Shot 7).
5. **الهوية البصرية (Brand & Outro):**
   - **Outro Badge / Logo:** Transparent PNG/SVG logo, OR a 2-line text badge (Title + Subtitle, e.g., `AI Automation` / `Smart Systems & Agents`) + optional single accent hex color (default `#E05A36`).
   - **Palette:** Keep the signature dual-polarity editorial palette (`#0F090E` deep matte black + `#EFEBE1` warm cream) or use custom brand colors?
6. **الصوت (Audio):**
   - Use the bundled `90.7 BPM` dark-electronic + UI SFX track (`assets/default_audio.wav`), OR provide a custom `WAV/MP3` audio track?
7. **التسليم والرندر (Delivery & Render Mode):**
   - Confirm `1080×1920` (`9:16`, `30 fps`, `H.264 MP4`), and ask if the user wants **you to render it** or **prepare everything and give them the terminal command**.

---

## Phase 2 — Asset Preparation

1. **Check Tools:** Verify `node` (`v20+`, native `WebSocket`/`fetch`), Google Chrome or Edge installed, and Python with `cv2`, `numpy`, `PIL`, `av` (PyAV).
2. **Prepare Portrait (`assets/portrait_hd.jpg`):**
   - Inspect resolution and aspect ratio of the user's uploaded photo.
   - If high-res & clean: crop/pad cleanly to `9:16` (`~10%` headroom, uncluttered bottom third for white text) and save to `assets/portrait_hd.jpg`.
   - If low-res or cluttered: enhance/restore strictly following **Hard Rule #2** (clean-shaven / exact likeness check!) and visually inspect before saving to `assets/portrait_hd.jpg`.
3. **Generate Silhouette (`assets/silhouette.png`):**
   - Run: `python scripts/make_silhouette.py assets/portrait_hd.jpg assets/silhouette.png`
   - Visually inspect `assets/silhouette.png`. If background wall shading or a white collar causes edge bumps, adjust `--dist` (default `32`) and re-run until razor-sharp.

---

## Phase 3 — Configure `config.json`

Copy `config.example.json` to `config.json` in the skill root and fill every field with the user's approved content:
- `dir`: `"rtl"` (Arabic) or `"ltr"` (English)
- `greeting` / `greeting_kashida`: e.g., `"مرحباً"` / `"مرحبـــــاً"` (or `"Hello"` / `"Hello."`)
- `iam_word`: `"أنا"` (or `"I'm"`)
- `first_name` / `last_name`: used in Shot 4 typewriter (`first_name` → `first_name last_name|` → delete `first_name` → `last_name|` → delete all → `with_you_word`)
- `with_you_word`: `"معك"` (or `"with you"`)
- `display_name_kashida`: `"عمــــار ياســــر"` (or `"Ammar Yasser"`)
- `anchor_title`: `"مهندس"` (or `"Builder"`)
- `roles`: array of 4 objects:
  - Roles 0–2 keep `anchor_title` + wavy underline on the right (RTL) or left (LTR) and swap `specialty_html` + `icon` (`sparkle`, `code`, `play`, `rec`, `briefcase`, `bolt`, `globe`, `pen`, `chart`).
  - Role 3 replaces the whole line (`full_line_html`) + `icon`.
- `portrait_tags`: array of 4 short strings (HTML allowed for `<span class="latin">...</span>` inline English terms in RTL mode).
- `outro_badge`: `{ "logo_path": "", "title": "...", "accent_char_index": -1, "subtitle": "...", "accent_color": "#E05A36" }`
- `palette`: `{ "dark_bg": "#0F090E", "cream_bg": "#EFEBE1", "ink": "#100B0D", "highlight_box": "#C4C0B8", "tag_text": "#DCD7D3" }`
- `audio_path`: `"assets/default_audio.wav"` (or user's custom audio path)
- `output_filename`: `"output/final_intro_1080p.mp4"`

---

## Phase 4 — Render (or Hand Off Command)

- **If the user wants the agent to render:**
  Run `.\scripts\render.ps1` (or `node scripts/render_frames.mjs && python scripts/encode_video.py`).
- **If the user wants to render themselves:**
  Stop before rendering and give them the exact command:
  ```powershell
  node scripts/render_frames.mjs; python scripts/encode_video.py
  ```

---

## Phase 5 — Visual QA Gate (MANDATORY when agent renders)

1. Open `build/qa_contact_sheet.png` and check all 24 keyframes:
   - `f000–f030`: Grid polarity flip, highlight box, kashida stretch, waving hand icon.
   - `f050–f066`: Silhouette framing & motion-blurred zoom-out.
   - `f085–f140`: Typewriter spacing between first & last name, cursor, collapse to `◉`.
   - `f154–f190`: Geometric eye pill open, anchor word inside pupil, exponential pill zoom.
   - `f220–f290`: All 4 roles centered, wavy underline aligned, micro-icons crisp, zero edge clipping.
   - `f312–f350`: Circular iris over user's real face, smooth vignette, legible white name + 4 tags.
   - `f370–f425`: Feathered wipe reveal + clean outro badge.
2. If any defect appears, fix `config.json` or `templates/scene.html`, re-render only the affected frame range (`START_FRAME=... END_FRAME=... node scripts/render_frames.mjs`), re-encode, and re-verify before delivering.

---

## Architecture & Timing Reference (Fixed Choreography @ 30fps)
| Shot | Frames | Time (ms) | Choreography |
|---|---:|---:|---|
| S01 | `f000–f017` | `0–567` | Dark architectural grid + greeting blur-in |
| S02 | `f018–f038` | `600–1267` | Cream grid + highlight box → kashida stretch + waving hand |
| S03 | `f039–f065` | `1300–2167` | Giant silhouette + `"أنا"` blur in/out |
| S04 | `f066–f145` | `2200–4833` | Motion-blurred silhouette scale-down + typewriter + collapse to `◉` |
| S05 | `f146–f194` | `4867–6467` | Dark bg + geometric eye/pill eyelid open + orbiting dot + exponential Morph zoom |
| S06 | `f195–f314` | `6500–10467` | Cream canvas + 4 on-beat kinetic roles (wavy underline + micro-icons) + iris dot |
| S07 | `f315–f354` | `10500–11800` | Circular iris portrait reveal + name morph down/white + 4 sequential tags + dip to black |
| S08 | `f355–f425` | `11833–14167` | Dark outro + feathered wipe name reveal + brand badge lockup |
