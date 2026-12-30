# Agent Handover Guide

This repository contains the **completed & verified** **Deepak Weds Khushi (`#DeepakKiKhushi`)** interactive 3D Royal Sindhi Wedding Story, automated **CV / OCR / `rembg` Pipeline**, **Dynamic Web Audio Engine**, and **Lifetime-Free Permanent Static QR Code Generator**.

## 1. Environment & Tool Check Results (`CP-01`)
- **OS / Runtime:** Linux Ubuntu 24.04, Python `3.12.16`, Node.js `v22.23.5`
- **Git / GitHub:** `git` + `gh` authenticated as `j55884486-hash`
- **Repository:** `https://github.com/j55884486-hash/wedding-story.git`
- **Verified Python packages (`requirements.txt`):** `opencv-python-headless 5.1.0`, `pillow 13.0.0`, `qrcode[pil]`, `pytesseract`, `numpy`, `scikit-learn`, `rembg` (`u2net.onnx`), `onnxruntime`, `mediapipe`, `pymupdf`

## 2. Exact Verified Wedding Data (`CP-04`)
- **Source Card:** `input_media/cards/Deepak_WEDS_Khushi_Wedding_Invitation_compressed-a8z5wc.pdf` (4 pages extracted)
- **Couple:** **Deepak Motwani** & **Khushi Daswani** (`D & K`)
- **Hashtags:** `#DeepakKiKhushi`, `#DKForever2027` (`#Milan2027` explicitly rejected)
- **Date:** **10 January 2027 (Sunday)**
- **Programs:** Haldi `12:00 PM`, Mehndi `12:00 PM` *(Theme: Lavender or Light Purple)*, Baraat `6:00 PM`, Dinner `8:00 PM`
- **Exact Palette (Extracted Page 1):** `#F8EADE`, `#F3E0CF`, `#E8CFB7`, `#9DA68A`, `#B8AC8B`, `#374225`, `#C5A059`, `#D2977E`

## 3. Exact Venue Lock (`CP-03`)
- **Name:** Manglam Palace & Guest House (मंगलम पैलेस एंड गेस्ट हाउस)
- **Address:** Near Kotak Mahindra / ICICI Bank & Hyatt Regency, ISKCON Road, Opp. Vijay Path, Muhana Mandi Road, Mansarovar, Jaipur, Rajasthan - 302020
- **Plus Code:** `RQG3+W7F, Jaipur` (`7JRQRQG3+W7F`)
- **Coordinates (Decoded OLC):** `26.827313, 75.753172`
- **Contacts:** Mukesh Todawat (`9610422787`), Krishan Todawat (`9587264008`)

## 4. Maintenance Commands
```bash
# Re-run CV/OCR audit & regenerate config/media_audit_report.json
python3 scripts/process_media.py --input-dir input_media --config config/wedding_data.json

# Sync config/wedding_data.json inline into index.html (zero-CORS standalone load)
python3 scripts/sync_config_to_html.py

# Regenerate permanent static QR codes (PNG + SVG, ECC-H, D&K monogram)
python3 scripts/generate_qr.py --url "https://YOUR-URL" --monogram "D&K"
```

## 5. Key Files
- `index.html` — Single-screen, mobile-first 5-scene Interactive 3D Wedding Story (90 KB).
- `config/wedding_data.json` — Verified single source of truth.
- `config/media_audit_report.json` — Automated palette, sharpness & face-count audit.
- `assets/cutouts/dk_royal_cutout.png` — Crisp RGBA identity-locked royal couple cutout (`647×886`).
- `assets/cutouts/couple_standing_cutout.png` — Crisp RGBA cutout from real pre-wedding collage (`428×914`).
- `assets/images/dk_card_arch_bg.jpg` — Page-1-matched vertical botanical parchment backdrop.
- `assets/images/dk_royal_portrait.jpg` — Identity-locked royal wedding editorial portrait.
- `assets/images/manglam_palace_preview.jpg` — Jaipur palace courtyard twilight venue preview.
- `assets/qr/wedding_story_qr.png` & `.svg` — Print-ready permanent static QR codes (verified round-trip decode).
- `DEPLOY.md` — 10-second deployment guide (GitHub Pages & Netlify Drop).
