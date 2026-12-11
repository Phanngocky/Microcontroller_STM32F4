"""Automated pre-visual QA validator for technical-diagram-drawer skill.

Usage:
    python verify_diagram.py <draw_script.py> <output_image.png> [more_images.png ...]
"""
import os
import re
import sys
from PIL import Image

FORBIDDEN_WORDS = [
    r"\bchúng ta\b", r"\bbạn\b", r"\bsinh viên\b", r"\bchúng tôi\b",
    r"\bcạm bẫy\b", r"\bbẫy\b", r"\bmẹo\b", r"\bsoi\b",
    r"\bhãy nhớ\b", r"\bhãy hình dung\b", r"\bống nước\b", r"\bvòi cứng\b",
    r"\bbồn chứa\b", r"\bruột\b", r"\bxưởng lắp ráp\b", r"\bkho thanh ghi\b",
    r"\bquy tắc vàng\b", r"\bthen chốt\b", r"\btriệt tiêu hoàn toàn\b",
]

BAD_GLYPHS = ["⇒", "⇐", "⇔"]
MIN_WIDTH = 1560
MIN_FONT_SIZE = 18  # Hard floor; normal body should be >= 20


def check_script(script_path):
    issues = []
    if not os.path.isfile(script_path):
        return [f"Script not found: {script_path}"]
    with open(script_path, encoding="utf-8") as f:
        lines = f.readlines()

    for lineno, line in enumerate(lines, 1):
        for g in BAD_GLYPHS:
            if g in line:
                issues.append(f"{script_path}:{lineno}: Forbidden glyph '{g}' (renders as box in Segoe UI; use -> / →)")
        for pat in FORBIDDEN_WORDS:
            if re.search(pat, line, flags=re.I):
                issues.append(f"{script_path}:{lineno}: Forbidden phrase matched {pat}")
        for m in re.finditer(r'fnt\(\s*"[^"]+"\s*,\s*(\d+(?:\.\d+)?)\s*\)', line):
            sz = float(m.group(1))
            if sz < MIN_FONT_SIZE:
                issues.append(f"{script_path}:{lineno}: Font size {sz}px < {MIN_FONT_SIZE}px (too small for 1560px canvas)")
    return issues


def check_image(img_path):
    issues = []
    if not os.path.isfile(img_path):
        return [f"Image not found: {img_path}"]
    with Image.open(img_path) as im:
        w, h = im.size
        dpi = im.info.get("dpi", (0, 0))
        if w < MIN_WIDTH:
            issues.append(f"{img_path}: Width {w}px < required {MIN_WIDTH}px")
        if h < 400 or h > 1600:
            issues.append(f"{img_path}: Unusual height {h}px (recommended 820-980px)")
        print(f"  [IMG] {os.path.basename(img_path)}: {w}x{h} px, dpi={dpi}, size={os.path.getsize(img_path)//1024} KB")
    return issues


def main():
    if len(sys.argv) < 3:
        print("Usage: python verify_diagram.py <draw_script.py> <output.png> [...]")
        sys.exit(2)

    script_path = sys.argv[1]
    img_paths = sys.argv[2:]

    all_issues = []
    all_issues.extend(check_script(script_path))
    for p in img_paths:
        all_issues.extend(check_image(p))

    if all_issues:
        print("FAILED automated checks:")
        for it in all_issues:
            print("  -", it)
        sys.exit(1)

    print("PASS: Automated script & image checks passed (now perform mandatory visual QA with read_file!).")


if __name__ == "__main__":
    main()
