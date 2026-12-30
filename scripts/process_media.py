#!/usr/bin/env python3
"""Automated Media, OCR, Collage Unpacking, Face Isolation & Cutout Pipeline.

Usage:
    python3 scripts/process_media.py --input-dir input_media --config config/wedding_data.json
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import List, Dict, Tuple

import cv2
import numpy as np
from PIL import Image
from sklearn.cluster import KMeans

try:
    import pymupdf  # PyMuPDF
except ImportError:
    pymupdf = None

try:
    import pytesseract
except ImportError:
    pytesseract = None

try:
    from rembg import remove, new_session
except ImportError:
    remove = None
    new_session = None


def extract_hex_palette(image_path: Path, n_clusters: int = 8) -> List[Dict[str, str]]:
    """Extract dominant HEX colors from Page 1 of the wedding invitation card."""
    bgr = cv2.imread(str(image_path))
    if bgr is None:
        return []
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    small = cv2.resize(rgb, (320, 240)).reshape(-1, 3)
    km = KMeans(n_clusters=n_clusters, n_init=10, random_state=42).fit(small)
    centers = km.cluster_centers_.astype(int)
    counts = np.bincount(km.labels_)
    order = np.argsort(-counts)
    palette = []
    for idx in order:
        r, g, b = centers[idx]
        pct = float(counts[idx]) / len(small) * 100.0
        palette.append({"hex": f"#{r:02X}{g:02X}{b:02X}", "share_pct": f"{pct:.1f}"})
    return palette


def extract_card_text(cards_dir: Path) -> str:
    """Read text from PDFs (via PyMuPDF) or images (via Tesseract OCR)."""
    chunks: List[str] = []
    for pdf_path in sorted(cards_dir.glob("*.pdf")):
        if pymupdf is None:
            continue
        doc = pymupdf.open(str(pdf_path))
        for i, page in enumerate(doc):
            text = page.get_text().strip()
            if text:
                chunks.append(f"--- {pdf_path.name} p{i+1} ---\n{text}")
    for img_path in sorted(cards_dir.glob("*.png")) + sorted(cards_dir.glob("*.jpg")):
        if pytesseract is None:
            continue
        try:
            text = pytesseract.image_to_string(Image.open(img_path)).strip()
            if text:
                chunks.append(f"--- {img_path.name} (OCR) ---\n{text}")
        except Exception as exc:
            chunks.append(f"[OCR skipped for {img_path.name}: {exc}]")
    return "\n\n".join(chunks)


def generate_couple_hashtags(groom_first: str, bride_first: str, year: str = "2027") -> Dict[str, str]:
    """Generate trending Indian wedding hashtags from real card names (never #Milan2027)."""
    g = re.sub(r"[^A-Za-z]", "", groom_first).capitalize()
    b = re.sub(r"[^A-Za-z]", "", bride_first).capitalize()
    primary = f"#{g}Ki{b}" if g and b else "#ForeverTogether"
    secondary = f"#{g[0]}{b[0]}Forever{year}" if g and b else f"#RoyalWedding{year}"
    return {"primary": primary, "secondary": secondary, "rejected_legacy": "#Milan2027"}


def score_sharpness(bgr_img: np.ndarray) -> float:
    """Laplacian variance sharpness metric."""
    gray = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def detect_faces_haar(bgr_img: np.ndarray) -> List[Tuple[int, int, int, int]]:
    """Detect faces using OpenCV Haar cascade for crowd inspection."""
    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    clf = cv2.CascadeClassifier(cascade_path)
    gray = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2GRAY)
    faces = clf.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40))
    return [(int(x), int(y), int(w), int(h)) for (x, y, w, h) in faces]


def create_clean_cutout(src_path: Path, dst_path: Path, session=None) -> Tuple[int, int] | None:
    """Remove background with rembg, strip stray alpha noise, trim, and save RGBA PNG."""
    if remove is None:
        return None
    sess = session or new_session("u2net")
    data = src_path.read_bytes()
    out = remove(
        data,
        session=sess,
        alpha_matting=True,
        alpha_matting_foreground_threshold=240,
        alpha_matting_background_threshold=12,
        alpha_matting_erode_size=6,
    )
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_bytes(out)
    im = Image.open(dst_path).convert("RGBA")
    arr = np.array(im)
    arr[arr[:, :, 3] < 24, 3] = 0
    ys, xs = np.where(arr[:, :, 3] > 24)
    if len(xs) > 0:
        pad = 10
        y0, y1 = max(0, ys.min() - pad), min(arr.shape[0], ys.max() + pad)
        x0, x1 = max(0, xs.min() - pad), min(arr.shape[1], xs.max() + pad)
        cropped = Image.fromarray(arr[y0:y1, x0:x1], mode="RGBA")
        if cropped.height > 1000:
            ratio = 1000 / cropped.height
            cropped = cropped.resize((int(cropped.width * ratio), 1000), Image.LANCZOS)
        cropped.save(dst_path, optimize=True)
        return cropped.size
    return im.size


def main() -> None:
    parser = argparse.ArgumentParser(description="Royal Sindhi Wedding Media & OCR Pipeline")
    parser.add_argument("--input-dir", type=Path, default=Path("input_media"))
    parser.add_argument("--config", type=Path, default=Path("config/wedding_data.json"))
    parser.add_argument("--report", type=Path, default=Path("config/media_audit_report.json"))
    parser.add_argument("--run-cutouts", action="store_true", help="Re-run rembg cutout generation")
    args = parser.parse_args()

    cards_dir = args.input_dir / "cards"
    photos_dir = args.input_dir / "photos"

    report: Dict = {"palette_top8": [], "photos_analyzed": [], "ocr_preview": ""}

    p1_img = cards_dir / "card_page_1.png"
    if p1_img.exists():
        report["palette_top8"] = extract_hex_palette(p1_img)

    if cards_dir.exists():
        text = extract_card_text(cards_dir)
        report["ocr_preview"] = text[:1600]

    if photos_dir.exists():
        for p in sorted(photos_dir.glob("*")):
            if p.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
                continue
            img = cv2.imread(str(p))
            if img is None:
                continue
            faces = detect_faces_haar(img)
            report["photos_analyzed"].append(
                {
                    "file": p.name,
                    "dimensions": [int(img.shape[1]), int(img.shape[0])],
                    "sharpness_laplacian": round(score_sharpness(img), 1),
                    "faces_detected": len(faces),
                }
            )

    if args.config.exists():
        cfg = json.loads(args.config.read_text(encoding="utf-8"))
        couple = cfg.get("couple", {})
        hashtags = generate_couple_hashtags(
            couple.get("groom_first", "Deepak"),
            couple.get("bride_first", "Khushi"),
            "2027",
        )
        assert hashtags["primary"].lower() != "#milan2027", "Forbidden legacy hashtag!"
        report["hashtags_verified"] = hashtags

    if args.run_cutouts and remove is not None:
        royal_src = Path("assets/images/dk_royal_portrait.jpg")
        if royal_src.exists():
            sz = create_clean_cutout(royal_src, Path("assets/cutouts/dk_royal_cutout.png"))
            report["royal_cutout_size"] = list(sz) if sz else None

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Audit report saved to {args.report}")
    print(f"Photos analyzed: {len(report['photos_analyzed'])}, Palette colors: {len(report['palette_top8'])}")


if __name__ == "__main__":
    main()
