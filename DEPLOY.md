# 10-Second 1-Click Deployment Guide

Your **Deepak Weds Khushi (`#DeepakKiKhushi`)** interactive 3D mobile wedding story is 100% static HTML/JS/assets—zero backend, zero database, **lifetime free**, and compatible with your permanent QR code!

## Option A — GitHub Pages (Already Connected — Best Permanent URL)
1. Open **https://github.com/j55884486-hash/wedding-story/settings/pages**
2. Under **Build and deployment → Source**, choose **Deploy from a branch** → Branch: **`main`**, Folder: **`/ (root)`** → click **Save**.
3. Wait ~30 seconds. Your permanent URL goes live at:
   ```
   https://j55884486-hash.github.io/wedding-story/
   ```
4. The included QR codes (`assets/qr/wedding_story_qr.png` & `.svg`) already point directly to this exact URL!

## Option B — Netlify Drop (10 Seconds, Drag & Drop)
1. Go to **https://app.netlify.com/drop**
2. Drag and drop the entire `/home/antigravity/wedding_story` folder onto the page.
3. Netlify instantly gives you a live HTTPS URL (e.g., `https://deepak-ki-khushi.netlify.app`).
4. If using a Netlify URL instead of GitHub Pages, regenerate your permanent QR code once with:
   ```bash
   python3 scripts/generate_qr.py --url "https://YOUR-SITE.netlify.app" --monogram "D&K"
   ```

## Optional: Add Custom MP3 Audio Tracks
Drop any licensed MP3 files into `assets/audio/` with these exact filenames (no code edits needed!):
- `assets/audio/01_sindhi_lada.mp3` — Intro celebration rhythm
- `assets/audio/02_phonk_drop.mp3` — Couple reveal beat drop
- `assets/audio/03_romantic_wedding.mp3` — Romantic wedding underscore

When absent, the built-in **Web Audio API Synthesizer** plays automatically!

## Printing Your QR Code
- Use **`assets/qr/wedding_story_qr.svg`** for wedding card print shops (infinite vector crispness!).
- Or **`assets/qr/wedding_story_qr.png`** (1200×1200 px, 300 DPI, Error Correction Level **`H`**) for WhatsApp invites, standees, and digital screens.
- Minimum recommended print size: **2.5 cm × 2.5 cm** (1 in × 1 in). Never crop the white/ivory outer margin!
