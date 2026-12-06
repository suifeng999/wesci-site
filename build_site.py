#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WESCI 一期 MVP 双语静态站点生成器。修改 CONTENT 后重新运行即可全站更新。"""
from pathlib import Path
import html
import json

ROOT = Path(__file__).resolve().parent

# 站点级配置：上线前在此集中维护
SITE_CONFIG = {
    "email": "secretariat@wesci.world",          # 唯一官方联系邮箱（三类咨询统一收件）
    "legal_status": "under_review",               # 法律文件状态：待审核
}

BANNER = {
    "en": {
        "badge": "World Academy of Ecology Sciences",
        "title": "Community of Common Ecology",
        "lead": "An international academy registered in the United States, advancing ecology without borders through research, information, standards, evaluation and exchange.",
        "buttons": [
            ("Become a Member", "membership.html"),
            ("Explore Our Work", "work.html"),
            ("Contact WESCI", "contact.html"),
        ],
        "stat_1": ("Five", "long-term work areas"),
        "stat_2": ("One", "shared ecology community"),
    },
    "zh": {
        "badge": "世界生态科学院",
        "title": "生态共同体",
        "lead": "一家在美国注册的国际生态科学组织，通过调查与研究、信息与咨询、标准与规范、评估与评价、科技交流，推动没有国界的生态合作。",
        "buttons": [
            ("成为会员", "membership.html"),
            ("了解我们的工作", "work.html"),
            ("联系 WESCI", "contact.html"),
        ],
        "stat_1": ("五类", "长期工作领域"),
        "stat_2": ("一个", "共同的生态家园"),
    },
}

NAV = [
    ("index", "Home", "首页"),
    ("about", "About WESCI", "关于 WESCI"),
    ("membership", "Membership", "会员"),
    ("work", "Science & Work", "科学与工作"),
    ("fellows", "Honors & Fellows", "荣誉与 Fellow"),
    ("forum", "World Ecology Forum", "世界生态论坛"),
    ("network", "Network & Partners", "网络与合作"),
    ("news", "News & Publications", "新闻与出版"),
    ("disclosure", "Information Disclosure", "信息公开"),
    ("contact", "Contact", "联系"),
]

# 二期子站入口：与会员站、论坛站双向互通
EXTERNAL_NAV = [
    ("Member Portal", "https://member.wesci.world", "会员中心"),
    ("Community Forum", "https://forum.wesci.world", "社区论坛"),
]

def S(h, *paras):
    return {"type": "section", "heading": h, "paras": list(paras)}

def C(h, items):
    return {"type": "cards", "heading": h, "items": items}

def L(h, items):
    return {"type": "list", "heading": h, "items": items}

def P(h, items):
    return {"type": "steps", "heading": h, "items": items}

def N(h, text):
    return {"type": "note", "heading": h, "text": text}

def A(h, text, links):
    return {"type": "cta", "heading": h, "text": text, "links": links}

CONTENT = {}
for _lang in ("en", "zh"):
    _dir = ROOT / "content" / _lang
    for _p in sorted(_dir.glob("*.json")):
        CONTENT.setdefault(_p.stem, {})[_lang] = json.loads(_p.read_text(encoding="utf-8"))

FOOTER = {
    "en": {
        "official": "Official website: www.wesci.world",
        "language": "Official language: English. Chinese is an unofficial translation; in case of discrepancy, the English original prevails.",
        "pending": "Privacy Policy and Terms of Use: under review (not yet published).",
        "rights": "World Academy of Ecology Sciences. All rights reserved.",
    },
    "zh": {
        "official": "官方域名：www.wesci.world",
        "language": "英语为官方语言。本译文非官方文件，如与英文原文不一致，以英文原文为准。",
        "pending": "隐私政策与使用条款：审核中（暂未发布）。",
        "rights": "世界生态科学院 版权所有。",
    },
}

FORM = {
    "en": {
        "heading": "Send an inquiry",
        "name": "Name", "email": "Email", "org": "Organization",
        "type": "Inquiry type", "message": "Message",
        "general": "General inquiry", "member": "Membership inquiry", "partner": "Partnership inquiry",
        "submit": "Open email draft", "success": "Your email client will open with a prepared message. Please send it from there.",
        "error": "Please complete all required fields with a valid email address.",
    },
    "zh": {
        "heading": "提交咨询",
        "name": "姓名", "email": "邮箱", "org": "机构",
        "type": "咨询类型", "message": "咨询内容",
        "general": "一般咨询", "member": "会员咨询", "partner": "合作咨询",
        "submit": "生成邮件草稿", "success": "已生成邮件草稿，请在邮件客户端中发送。",
        "error": "请填写完整信息并提供有效邮箱地址。",
    },
}

def esc(text):
    return html.escape(str(text), quote=True)

def _title_text(item):
    """兼容旧二元数组 [title, text] 与 CMS 对象 {title, text}。"""
    if isinstance(item, dict):
        return item.get("title", ""), item.get("text", "")
    return item[0], item[1]

def _label_href(item):
    """兼容旧二元数组 [label, href] 与 CMS 对象 {label, href}。"""
    if isinstance(item, dict):
        return item.get("label", ""), item.get("href", "")
    return item[0], item[1]

def render_block(block, lang, prefix):
    t = block["type"]
    if t == "section":
        paras = "".join(f"<p>{esc(p)}</p>" for p in block["paras"])
        return f'<section class="block"><h2>{esc(block["heading"])}</h2>{paras}</section>'
    if t == "cards":
        cards = "".join(
            f'<article class="card"><h3>{esc(title)}</h3><p>{esc(text)}</p></article>'
            for title, text in (_title_text(it) for it in block["items"])
        )
        return f'<section class="block"><h2>{esc(block["heading"])}</h2><div class="grid">{cards}</div></section>'
    if t == "list":
        items = "".join(f"<li>{esc(i)}</li>" for i in block["items"])
        return f'<section class="block"><h2>{esc(block["heading"])}</h2><ul class="clean-list">{items}</ul></section>'
    if t == "steps":
        items = "".join(
            f'<li class="step"><h3>{esc(title)}</h3><p>{esc(text)}</p></li>'
            for title, text in (_title_text(it) for it in block["items"])
        )
        return f'<section class="block"><h2>{esc(block["heading"])}</h2><ol class="steps">{items}</ol></section>'
    if t == "note":
        return f'<section class="block"><aside class="note"><h2>{esc(block["heading"])}</h2><p>{esc(block["text"])}</p></aside></section>'
    if t == "cta":
        links = "".join(
            f'<a class="btn" href="{esc(href)}">{esc(label)}</a>'
            for label, href in (_label_href(it) for it in block["links"])
        )
        return f'<section class="block cta"><h2>{esc(block["heading"])}</h2><p>{esc(block["text"])}</p><div class="btn-row">{links}</div></section>'
    return ""

def render_form(lang, prefix, slug):
    f = FORM[lang]
    if slug != "contact":
        return ""
    options = "".join(
        f'<option value="{key}">{esc(label)}</option>'
        for key, label in [("general", f["general"]), ("member", f["member"]), ("partner", f["partner"])]
    )
    return f'''
<section class="block form-block">
  <h2>{esc(f["heading"])}</h2>
  <form id="inquiry-form" novalidate>
    <div class="form-grid">
      <label>{esc(f["name"])}<input name="name" type="text" required></label>
      <label>{esc(f["email"])}<input name="email" type="email" required></label>
      <label>{esc(f["org"])}<input name="org" type="text"></label>
      <label>{esc(f["type"])}<select name="type" required>{options}</select></label>
    </div>
    <label>{esc(f["message"])}<textarea name="message" rows="6" required></textarea></label>
    <button class="btn btn-solid" type="submit">{esc(f["submit"])}</button>
    <p class="form-status" id="form-status" role="status"></p>
  </form>
</section>'''

def render_banner(lang, prefix):
    """仅首页使用的大幅视觉 Banner。"""
    b = BANNER[lang]
    buttons = "".join(
        f'<a class="btn btn-hero" href="{esc(href)}">{esc(label)}</a>'
        for label, href in b["buttons"]
    )
    return f'''
  <section class="hero hero-banner">
    <div class="banner-bg" aria-hidden="true"></div>
    <div class="hero-inner banner-inner">
      <div class="banner-copy">
        <p class="banner-badge">{esc(b["badge"])}</p>
        <h1>{esc(b["title"])}</h1>
        <p class="banner-lead">{esc(b["lead"])}</p>
        <div class="btn-row banner-actions">{buttons}</div>
      </div>
      <div class="banner-emblem">
        <img src="{prefix}assets/img/wesci-logo.png" alt="WESCI emblem" class="emblem-img">
      </div>
    </div>
    <div class="banner-stats">
      <div class="stat"><strong>{esc(b["stat_1"][0])}</strong><span>{esc(b["stat_1"][1])}</span></div>
      <div class="stat"><strong>{esc(b["stat_2"][0])}</strong><span>{esc(b["stat_2"][1])}</span></div>
    </div>
  </section>'''

PORTAL = {
    "en": {
        "title": "WESCI Online Services",
        "sub": "One account, three connected sites. Sign in once and move between them freely.",
        "member": ("Member Portal", "Self-service membership application, application status and the member directory."),
        "forum": ("Community Forum", "Academic discussions, announcements and the conference platform."),
        "account": ("Account Center", "Sign in, register and change your password for all WESCI services."),
        "go": "Go to site",
    },
    "zh": {
        "title": "WESCI 在线服务",
        "sub": "一个账号，三个互通的网站。登录一次，即可在各站之间自由跳转。",
        "member": ("会员中心", "自助申请入会、查询申请进度、浏览会员名录。"),
        "forum": ("社区论坛", "学术交流、公告发布与会议平台。"),
        "account": ("账号中心", "统一登录、注册与修改密码，通行所有 WESCI 服务。"),
        "go": "进入网站",
    },
}

def render_portal(lang):
    """首页在线服务入口：一眼可见的三张直达卡片。"""
    p = PORTAL[lang]
    cards = ""
    for href, (name, desc) in [
        ("https://member.wesci.world", p["member"]),
        ("https://forum.wesci.world", p["forum"]),
        ("https://auth.wesci.world", p["account"]),
    ]:
        cards += f'''<a class="portal-card" href="{href}">
      <span class="portal-name">{esc(name)}</span>
      <span class="portal-desc">{esc(desc)}</span>
      <span class="portal-go">{esc(p["go"])} →</span>
    </a>'''
    return f'''
  <section class="portal-band">
    <div class="portal-inner">
      <div class="portal-head"><h2>{esc(p["title"])}</h2><p>{esc(p["sub"])}</p></div>
      <div class="portal-grid">{cards}</div>
    </div>
  </section>'''

def render_page(slug, lang):
    data = CONTENT[slug][lang]
    is_zh = lang == "zh"
    prefix = "../" if is_zh else ""
    nav_items = []
    for key, en_label, zh_label in NAV:
        label = zh_label if is_zh else en_label
        active = ' class="active" aria-current="page"' if key == slug else ""
        nav_items.append(f'<a href="{esc(key)}.html"{active}>{esc(label)}</a>')
    for en_label, href, zh_label in EXTERNAL_NAV:
        nav_items.append(f'<a class="nav-portal" href="{href}">{esc(zh_label if is_zh else en_label)}</a>')
    toggle_href = f"../{slug}.html" if is_zh else f"zh/{slug}.html"
    toggle_label = "EN" if is_zh else "中文"
    blocks = "".join(render_block(b, lang, prefix) for b in data["blocks"])
    form = render_form(lang, prefix, slug)
    f = FOOTER[lang]
    home_label = "首页" if is_zh else "Home"
    hero = render_banner(lang, prefix) if slug == "index" else f'''
  <section class="hero">
    <div class="hero-inner">
      <p class="kicker">{esc(data["kicker"])}</p>
      <h1>{esc(data["hero"])}</h1>
      <p class="hero-sub">{esc(data["sub"])}</p>
    </div>
  </section>'''
    return f'''<!DOCTYPE html>
<html lang="{'zh-CN' if is_zh else 'en'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(data["title"])}</title>
<meta name="description" content="{esc(data["sub"])}">
<meta name="theme-color" content="#123d17">
<link rel="icon" type="image/png" href="{prefix}assets/img/wesci-logo.png">
<link rel="apple-touch-icon" href="{prefix}assets/img/wesci-logo.png">
<link rel="stylesheet" href="{prefix}assets/css/style.css">
</head>
<body>
<header class="site-header">
  <div class="header-inner">
    <a class="brand" href="index.html" aria-label="WESCI">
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
{hero}
    {render_portal(lang) if slug == "index" else ""}
  <div class="content-wrap">
    <nav class="breadcrumb" aria-label="Breadcrumb"><a href="index.html">{esc(home_label)}</a> / {esc(data["kicker"])}</nav>
    {blocks}
    {form}
  </div>
</main>
<footer class="site-footer">
  <div class="footer-inner">
    <img src="{prefix}assets/img/wesci-logo.png" alt="WESCI" class="footer-logo">
    <p>{esc(f["official"])}</p>
    <p><a href="mailto:{esc(SITE_CONFIG['email'])}">{esc(SITE_CONFIG['email'])}</a></p>
    <p>{esc(f["language"])}</p>
    <p>{esc(f["pending"])}</p>
    <p class="footer-rights">© 2026 {esc(f["rights"])}</p>
    <p class="footer-services">{'<a href="https://member.wesci.world">会员中心</a> · <a href="https://forum.wesci.world">社区论坛</a>' if is_zh else '<a href="https://member.wesci.world">Member Portal</a> · <a href="https://forum.wesci.world">Community Forum</a>'}</p>
  </div>
</footer>
<script src="{prefix}assets/js/main.js" data-form-status="{esc(FORM[lang]['success'])}" data-form-error="{esc(FORM[lang]['error'])}" data-email="{esc(SITE_CONFIG['email'])}"></script>
</body>
</html>
'''

def main():
    site = ROOT
    (site / "assets" / "css").mkdir(parents=True, exist_ok=True)
    (site / "assets" / "js").mkdir(parents=True, exist_ok=True)
    (site / "zh").mkdir(parents=True, exist_ok=True)
    for slug in CONTENT:
        (site / f"{slug}.html").write_text(render_page(slug, "en"), encoding="utf-8")
        (site / "zh" / f"{slug}.html").write_text(render_page(slug, "zh"), encoding="utf-8")
    print(f"generated {len(CONTENT) * 2} pages in {site}")

if __name__ == "__main__":
    main()
