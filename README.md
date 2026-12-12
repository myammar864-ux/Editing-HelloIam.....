# Minimal Personal-Brand Intro — Reusable Skill & Template

قالب ومهارة (Skill) متكاملة لإنشاء فيديو إنترو براند شخصي احترافي (`14.2 ثانية` — `1080×1920` رأسي `9:16` — `30 fps`) بنفس ستايل الـ **Minimalist Kinetic Typography / PowerPoint Morph** لأي شخص وفي أي مجال (عربي RTL أو إنجليزي LTR).

## طريقة الاستخدام مع أي AI Agent
1. ارفع فولدر `minimal-brand-intro-skill` كامل للـ Agent (أو افتحه داخل الـ Workspace) واطلب منه:
   > *"اقرأ `SKILL.md` في فولدر `minimal-brand-intro-skill` واعمل لي فيديو إنترو لنفسي."*
2. الـ Agent هيسألك تلقائياً عن:
   - اسمك + صورتك الشخصية
   - لغتك (عربي / عربي + مصطلحات / إنجليزي)
   - مجالك و4 تخصصات رئيسية
   - اللوجو أو شارة النهاية والألوان والصوت
3. الـ Agent هيجهز صورتك (مع الحفاظ التام على ملامحك الحقيقية بدون تعديل)، يولّد السيلويت، يملأ `config.json`، ويرندر الفيديو أو يديك أمر الرندر!

## التشغيل اليدوي المباشر في PowerShell
1. حط صورتك في `assets/portrait_hd.jpg`.
2. انسخ `config.example.json` إلى `config.json` وعدّل بياناتك.
3. شغّل من داخل فولدر `minimal-brand-intro-skill`:
```powershell
python scripts\make_silhouette.py assets\portrait_hd.jpg assets\silhouette.png
.\scripts\render.ps1
```
الفيديو النهائي هيطلع في `output\final_intro_1080p.mp4`.

## المتطلبات
- **Node.js v20+** (لا يحتاج `npm install`)
- **Google Chrome** أو **Microsoft Edge**
- **Python 3.10+** مع: `opencv-python`, `numpy`, `Pillow`, `av` (PyAV)
