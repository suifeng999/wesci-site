#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""将用户提供的《隐私政策与使用条款》V1.0 中英 docx 原样转换为站点双语页面。

要求：一字不改。所有【】方括号标记、空白、标点、表格内容均按原文保留。
仅套用站点现有 CSS 外壳（页眉/导航/页脚/语言切换），并新增少量表格样式。
"""
from pathlib import Path
import html
import sys

from tencent_docx import Document

ROOT = Path(__file__).resolve().parent

SOURCES = {
    "privacy-policy": {
        "en": r"K:\WESCI\A网络数据部\网站\Privacy Policy v2.0.docx",
        "zh": r"K:\WESCI\A网络数据部\网站\世界生态科学院（WESCI）网站隐私政策与使用条款.docx",
    },
}

NAV = [
    ("index", "Home", "首页"),
    ("about", "About WESCI", "关于我们"),
    ("membership", "Membership", "会员"),
    ("work", "Standards & Evaluation", "标准和评价"),
    ("fellows", "Honors & Fellows", "荣誉与会士"),
    ("forum", "World Ecology Forum", "世界生态论坛"),
    ("network", "Partnerships & Liaison Network", "合作与联络"),
    ("news", "News, Views & Articles", "资讯、观点与文章"),
]

META = {
    "privacy-policy": {
        "en": {
            "title": "Privacy Policy and Terms of Use | WESCI",
            "kicker": "Privacy Policy and Terms of Use",
            "hero": "Privacy Policy and Terms of Use",
            "sub": "Version 1.0 · Effective November 19, 2026 · www.wesci.world",
        },
        "zh": {
            "title": "隐私政策与使用条款 | WESCI",
            "kicker": "隐私政策与使用条款",
            "hero": "隐私政策与使用条款",
            "sub": "版本 V1.0 · 生效日期 2026年11月19日 · www.wesci.world",
        },
    },
}

FOOTER = {
    "en": {
        "official": "Official website: www.wesci.world",
        "language": "Official language: English. Chinese is an unofficial translation; in case of discrepancy, the English original prevails.",
        "rights": "World Academy of Ecology Sciences. All rights reserved.",
    },
    "zh": {
        "official": "官方域名：www.wesci.world",
        "language": "英语为官方语言。本译文非官方文件，如与英文原文不一致，以英文原文为准。",
        "rights": "世界生态科学院 版权所有。",
    },
}

COVER_TITLE = {
    "en": {"title": 0, "org": 1, "subtitle": 2, "version": 3},
    "zh": {"title": 0, "org": 1, "subtitle": 2, "version": 3},
}


def esc(text):
    return html.escape(str(text), quote=True)


def doc_to_blocks(path, lang):
    """按文档原始顺序提取：段落（含原样式层级）与表格（含全部单元格原文）。"""
    doc = Document(path)
    items = list(doc.iter_inner_content())
    blocks = []
    for o in items:
        typ = type(o).__name__
        if typ == "Table":
            rows = []
            for r in range(len(o.rows)):
                row = []
                for c in range(len(o.columns)):
                    row.append(o.cell(r, c).text)
                rows.append(row)
            blocks.append({"type": "table", "rows": rows})
        else:
            text = getattr(o, "text", "")
            if not text.strip():
                continue
            style = getattr(getattr(o, "style", None), "name", "Normal") or "Normal"
            blocks.append({"type": "para", "style": style, "text": text})
    return blocks, items


def render_blocks(blocks, lang, idx):
    """全部段落按原顺序、原样式输出；封面 4 行作为文档抬头原样保留。"""
    cover = COVER_TITLE[lang]
    out = []
    paras_seen = 0
    for b in blocks:
        if b["type"] == "table":
            out.append(render_table(b["rows"]))
            continue
        style, text = b["style"], b["text"]
        if paras_seen in cover.values():
            cls = "legal-title" if paras_seen == 0 else "legal-meta"
            out.append(f'<p class="{cls}">{esc(text)}</p>')
            paras_seen += 1
            continue
        paras_seen += 1
        if style == "Title" or style == "Heading 1":
            out.append(f'<h2 class="legal-part">{esc(text)}</h2>')
        elif style == "Heading 2":
            out.append(f'<h3 class="legal-sec">{esc(text)}</h3>')
        else:
            out.append(f'<p class="legal-p">{esc(text)}</p>')
    return "\n".join(out)


def render_table(rows):
    if not rows:
        return ""
    head = rows[0]
    body = rows[1:]
    th = "".join(f"<th>{esc(c)}</th>" for c in head)
    trs = []
    for row in body:
        cells = "".join(f"<td>{esc(c)}</td>" for c in row)
        trs.append(f"<tr>{cells}</tr>")
    return (
        '<div class="legal-table-wrap"><table class="legal-table">'
        f"<thead><tr>{th}</tr></thead><tbody>{''.join(trs)}</tbody></table></div>"
    )


def build_page(slug, lang, blocks):
    is_zh = lang == "zh"
    prefix = "../" if is_zh else ""
    m = META[slug][lang]
    f = FOOTER[lang]
    nav_items = []
    for key, en_label, zh_label in NAV:
        label = zh_label if is_zh else en_label
        nav_items.append(f'<a href="{prefix}{key}.html">{esc(label)}</a>')
    toggle_href = "../privacy-policy.html" if is_zh else "zh/privacy-policy.html"
    toggle_label = "EN" if is_zh else "中文"
    body = render_blocks(blocks, lang, slug)
    pending = (
        "隐私政策与使用条款：V1.0，自 2026年11月19日起施行（详见本页）。"
        if is_zh
        else "Privacy Policy and Terms of Use: Version 1.0, effective November 19, 2026 (see this page)."
    )
    return f'''<!DOCTYPE html>
<html lang="{'zh-CN' if is_zh else 'en'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(m["title"])}</title>
<meta name="description" content="{esc(m["sub"])}">
<meta name="theme-color" content="#123d17">
<link rel="icon" type="image/png" href="{prefix}assets/img/wesci-logo.png">
<link rel="apple-touch-icon" href="{prefix}assets/img/wesci-logo.png">
<link rel="stylesheet" href="{prefix}assets/css/style.css?v=20261209b">
</head>
<body>
<header class="site-header">
  <div class="header-inner">
    <a class="brand" href="{prefix}index.html" aria-label="WESCI">
      <img src="{prefix}assets/img/wesci-logo.png" alt="WESCI" class="brand-logo">
      <span class="brand-text">
        <span class="brand-mark">WESCI</span>
        <span class="brand-sub">{'世界生态科学院' if is_zh else 'World Academy of Ecology Sciences'}</span>
      </span>
    </a>
    <button class="nav-toggle" type="button" aria-label="Menu" aria-expanded="false">Menu</button>
    <nav class="site-nav" aria-label="Main navigation">
      {''.join(nav_items)}
    </nav>
    <a class="lang-toggle" href="{esc(toggle_href)}" hreflang="{'en' if is_zh else 'zh-CN'}">{esc(toggle_label)}</a>
  </div>
</header>
<main>
  <section class="hero">
    <div class="hero-inner">
      <p class="kicker">{esc(m["kicker"])}</p>
      <h1>{esc(m["hero"])}</h1>
      <p class="hero-sub">{esc(m["sub"])}</p>
    </div>
  </section>
  <div class="content-wrap legal-doc">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="{prefix}index.html">{'首页' if is_zh else 'Home'}</a> / {esc(m["kicker"])}</nav>
    <aside class="note legal-note">
      <h2>{'版本说明' if is_zh else 'Version note'}</h2>
      <p>{esc(m["sub"])}. {'本页按提交文本原样发布；如有更新，以本页最新版本为准。' if is_zh else 'Published as submitted. Any updates will be reflected on this page.'}</p>
    </aside>
{body}
  </div>
</main>
<footer class="site-footer">
  <div class="footer-inner">
    <img src="{prefix}assets/img/wesci-logo.png" alt="WESCI" class="footer-logo">
    <p>{esc(f["official"])}</p>
    <p><a href="mailto:secretariat@wesci.world">secretariat@wesci.world</a></p>
    <p>{esc(f["language"])}</p>
    <p>{esc(pending)}</p>
    <p class="footer-rights">© 2026 {esc(f["rights"])}</p>
    <p class="footer-services">{'<a href="https://member.wesci.world">会员</a> · <a href="https://forum.wesci.world">世界生态论坛</a>' if is_zh else '<a href="https://member.wesci.world">Membership</a> · <a href="https://forum.wesci.world">World Ecology Forum</a>'}</p>
  </div>
</footer>
<script src="{prefix}assets/js/main.js" data-email="secretariat@wesci.world"></script>
</body>
</html>
'''


CSS = """
/* === 法律文件正文（隐私政策与使用条款 V1.0）=== */
.legal-doc { max-width: 980px; }
.legal-note { margin-bottom: 26px; }
.legal-title { font-size: 20px; font-weight: 700; color: var(--green-900); margin: 18px 0 4px; }
.legal-meta { font-size: 13.5px; color: var(--muted); margin: 2px 0; }
.legal-head-end { border-bottom: 1px solid var(--line); margin: 12px 0 6px; }
.legal-part {
  margin: 34px 0 14px; padding: 10px 16px;
  background: var(--green-900); color: var(--white);
  border-radius: 8px; font-size: 20px; line-height: 1.5;
}
.legal-sec { margin: 24px 0 8px; font-size: 17px; color: var(--green-900); }
.legal-p { margin: 8px 0; line-height: 1.85; font-size: 15px; }
.legal-table-wrap { overflow-x: auto; margin: 16px 0 22px; }
.legal-table {
  width: 100%; border-collapse: collapse; font-size: 13.5px; line-height: 1.6;
  min-width: 640px;
}
.legal-table th, .legal-table td {
  border: 1px solid var(--line); padding: 9px 11px; text-align: left; vertical-align: top;
}
.legal-table thead th { background: var(--green-100); color: var(--green-900); font-weight: 700; }
.legal-table tbody tr:nth-child(even) { background: var(--green-050); }
@media (max-width: 860px) {
  .legal-part { font-size: 18px; }
  .legal-sec { font-size: 16px; }
  .legal-p { font-size: 14.5px; }
  .legal-table { font-size: 13px; }
}
"""


def main():
    css_path = ROOT / "assets" / "css" / "style.css"
    with css_path.open("r", encoding="utf-8", newline="") as fh:
        css = fh.read()
    if "/* === 法律文件正文" not in css:
        with css_path.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(css.rstrip() + "\n" + CSS)

    for slug, langs in SOURCES.items():
        for lang, src in langs.items():
            blocks, items = doc_to_blocks(src, lang)
            out = ROOT / f"{slug}.html" if lang == "en" else ROOT / "zh" / f"{slug}.html"
            with out.open("w", encoding="utf-8", newline="\n") as fh:
                fh.write(build_page(slug, lang, blocks))
            tables = sum(1 for b in blocks if b["type"] == "table")
            paras = sum(1 for b in blocks if b["type"] == "para")
            print(f"{out.relative_to(ROOT)}: {paras} paragraphs, {tables} tables")


if __name__ == "__main__":
    main()
