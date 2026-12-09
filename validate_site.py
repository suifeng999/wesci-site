#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一期 MVP 静态站点自检：链接、语言声明、内容红线。"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent
PAGES = ["index", "about", "membership", "work", "fellows", "forum",
         "network", "news", "disclosure", "contact", "privacy-policy"]

errors = []
checked_links = 0

for lang_dir, prefix in [(".", ""), ("zh", "../")]:
    base = ROOT if lang_dir == "." else ROOT / lang_dir
    for slug in PAGES:
        path = base / f"{slug}.html"
        text = path.read_text(encoding="utf-8")
        for href in re.findall(r'href="([^"#]+)"', text):
            if href.startswith(("http", "mailto:", "tel:")):
                continue
            target = (base / href.split("?")[0]).resolve()
            checked_links += 1
            if not target.exists():
                errors.append(f"{path.relative_to(ROOT)}: broken link {href}")
        for src in re.findall(r'<script src="([^"]+)"', text) + re.findall(r'<link rel="stylesheet" href="([^"]+)"', text):
            target = (base / src.split("?")[0]).resolve()
            if not target.exists():
                errors.append(f"{path.relative_to(ROOT)}: missing asset {src}")
        if lang_dir == "zh":
            if "本译文非官方文件" not in text:
                errors.append(f"{path.relative_to(ROOT)}: missing unofficial translation notice")
            if "以英文原文为准" not in text:
                errors.append(f"{path.relative_to(ROOT)}: missing English-prevails notice")
        else:
            if "Official language: English" not in text:
                errors.append(f"{path.relative_to(ROOT)}: missing official language notice")
        if slug == "disclosure":
            marker = "Documents are not published" if lang_dir == "." else "本期网站不发布具体文件"
            if marker not in text:
                errors.append(f"{path.relative_to(ROOT)}: disclosure status marker missing")
        if lang_dir == "zh" and slug == "fellows":
            forbidden = ["是院士", "等同于院士", "相当于院士", "国家院士体系成员", "属于中国科学院院士"]
            if any(word in text for word in forbidden):
                errors.append(f"{path.relative_to(ROOT)}: forbidden academician equivalence wording")

for slug in ("membership", "work", "fellows", "forum", "network", "news", "disclosure"):
    for lang_dir in (".", "zh"):
        base = ROOT if lang_dir == "." else ROOT / lang_dir
        text = (base / f"{slug}.html").read_text(encoding="utf-8")
        if 'id="inquiry-form"' in text:
            errors.append(f"{base / (slug + '.html')}: form should only be on contact page")

# 本次上线配置的专项校验
EMAIL = "secretariat@wesci.world"
for lang_dir in (".", "zh"):
    base = ROOT if lang_dir == "." else ROOT / lang_dir
    for slug in PAGES:
        text = (base / f"{slug}.html").read_text(encoding="utf-8")
        if "assets/img/wesci-logo.png" not in text:
            errors.append(f"{base / (slug + '.html')}: missing logo reference")
        if EMAIL not in text:
            errors.append(f"{base / (slug + '.html')}: missing official email")
        if slug == "index" and "hero-banner" not in text:
            errors.append(f"{base / (slug + '.html')}: missing home banner")
        if slug == "contact" and "info@wesci.world" in text:
            errors.append(f"{base / (slug + '.html')}: stale placeholder email remains")

js = (ROOT / "assets" / "js" / "main.js").read_text(encoding="utf-8")
if "secretariat@wesci.world" not in js and "data-email" not in (ROOT / "index.html").read_text(encoding="utf-8"):
    errors.append("main.js: official email not configured")

print(f"pages checked: {len(PAGES) * 2}, internal links checked: {checked_links}")
if errors:
    print("FAILED:")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("PASSED: links, assets, language notices, disclosure marker, form placement")
