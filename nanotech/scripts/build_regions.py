#!/usr/bin/env python3
"""Generate five-region Nanotech site pages. Run from repo root or nanotech/."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGIONS = [
    ("us", "美國", "美国", "United States", "US"),
    ("hk", "香港", "香港", "Hong Kong", "HK"),
    ("cn", "中國（內地）", "中国（内地）", "Mainland China", "CN"),
    ("au", "澳洲", "澳洲", "Australia", "AU"),
    ("sea", "東南亞", "東南亞", "Southeast Asia", "SEA"),
]
# fix hans for sea
REGIONS[4] = ("sea", "東南亞", "东南亚", "Southeast Asia", "SEA")

DEFAULT_LANG = {"us": "en", "au": "en", "sea": "en", "hk": "zh-Hant", "cn": "zh-Hans"}


def region_bar(active: str | None, *, location: str) -> str:
    """location: 'region' | 'root' | 'shared'"""
    lines = ['<nav class="region-bar" aria-label="Region">']
    for code, hant, hans, en, _ in REGIONS:
        if location == "region":
            href = f"../{code}/index.html"
        elif location == "shared":
            href = f"{code}/index.html"
        else:
            href = f"{code}/index.html"
        cur = ' aria-current="page"' if active == code else ""
        lines.append(
            f'<a href="{href}" data-region-link="{code}"{cur}>'
            f'<span class="zh-hant">{hant}</span><span class="zh-hans">{hans}</span>'
            f'<span class="en">{en}</span></a>'
        )
    lines.append("</nav>")
    return "\n        ".join(lines)


def page_shell(
    *,
    region: str | None,
    title: str,
    description: str,
    location: str,
    nav_current: str,
    main: str,
) -> str:
    """location: region | root | shared"""
    p = "../" if location == "region" else ""
    lang = DEFAULT_LANG.get(region or "hk", "zh-Hant")
    data_region = f' data-region="{region}"' if region else ""
    rb_loc = "region" if location == "region" else "shared"
    rb = region_bar(region, location=rb_loc)

    def nav_href(name: str) -> str:
        regional = {"index", "about", "services", "stem", "contact", "founder"}
        if location == "region":
            if name in regional:
                return f"{name}.html" if name != "index" else "index.html"
            return f"../{name}.html"
        if location == "shared":
            # Prefer regional counterparts when region known — link to gateway for index
            if name == "index":
                return "index.html"
            if name in regional and region:
                return f"{region}/{name}.html"
            if name in regional:
                return "index.html"
            return f"{name}.html"
        return f"{name}.html"

    def nav_item(name: str, label_hant: str, label_hans: str, label_en: str, key: str) -> str:
        cur = ' aria-current="page"' if nav_current == key else ""
        href = nav_href(name)
        return (
            f'<a href="{href}"{cur}><span class="zh-hant">{label_hant}</span>'
            f'<span class="zh-hans">{label_hans}</span><span class="en">{label_en}</span></a>'
        )

    if location == "region":
        logo = "index.html"
        about = nav_item("about", "關於我們", "关于我们", "About", "about")
        founder = nav_item("founder", "創辦人", "创办人", "Founder", "founder")
        services = nav_item("services", "業務", "业务", "Services", "services")
        case = nav_item("case-study", "案例", "案例", "Case study", "case")
        insights = nav_item("insights", "洞察", "洞察", "Insights", "insights")
        patents = nav_item("patents", "知識產權", "知识产权", "IP", "ip")
        monitor = nav_item("monitor", "監測", "监测", "Monitor", "monitor")
        stem = nav_item("stem", "STEM", "STEM", "STEM", "stem")
        contact = (
            f'<a class="nav-cta" href="contact.html"'
            f'{" aria-current=\"page\"" if nav_current == "contact" else ""}>'
            f'<span class="zh-hant">聯絡我們</span><span class="zh-hans">联系我们</span>'
            f'<span class="en">Contact</span></a>'
        )
    else:
        logo = "index.html"
        # shared/root: stem/services go through region gateway
        about = '<a href="index.html"><span class="zh-hant">選地區</span><span class="zh-hans">选地区</span><span class="en">Regions</span></a>'
        founder = '<a href="founder.html"><span class="zh-hant">創辦人</span><span class="zh-hans">创办人</span><span class="en">Founder</span></a>'
        services = '<a href="services.html"><span class="zh-hant">業務</span><span class="zh-hans">业务</span><span class="en">Services</span></a>'
        case = '<a href="case-study.html"><span class="zh-hant">案例</span><span class="zh-hans">案例</span><span class="en">Case study</span></a>'
        insights = f'<a href="insights.html"{" aria-current=\"page\"" if nav_current=="insights" else ""}><span class="zh-hant">洞察</span><span class="zh-hans">洞察</span><span class="en">Insights</span></a>'
        patents = f'<a href="patents.html"{" aria-current=\"page\"" if nav_current=="ip" else ""}><span class="zh-hant">知識產權</span><span class="zh-hans">知识产权</span><span class="en">IP</span></a>'
        monitor = f'<a href="monitor.html"{" aria-current=\"page\"" if nav_current=="monitor" else ""}><span class="zh-hant">監測</span><span class="zh-hans">监测</span><span class="en">Monitor</span></a>'
        stem = '<a href="stem-education.html"><span class="zh-hant">STEM</span><span class="zh-hans">STEM</span><span class="en">STEM</span></a>'
        contact = '<a class="nav-cta" href="contact.html"><span class="zh-hant">聯絡我們</span><span class="zh-hans">联系我们</span><span class="en">Contact</span></a>'

    footer_regions = "\n          ".join(
        f'<a href="{("../" + c + "/index.html") if location == "region" else (c + "/index.html")}" data-region-link="{c}">'
        f'<span class="zh-hant">{h}</span><span class="zh-hans">{s}</span><span class="en">{e}</span></a>'
        for c, h, s, e, _ in REGIONS
    )

    return f'''<!DOCTYPE html>
<html lang="{lang}"{data_region}>
<head>
  <meta charset="UTF-8" />
  <script>
    (function () {{
      try {{
        var lang = localStorage.getItem("nanotech-lang");
        if (lang === "en" || lang === "zh-Hant" || lang === "zh-Hans") document.documentElement.lang = lang;
      }} catch (e) {{}}
    }})();
  </script>
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{title}</title>
  <meta name="description" content="{description}" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Noto+Sans+SC:wght@400;500;600;700&family=Noto+Sans+TC:wght@400;500;600;700&family=Noto+Serif+TC:wght@500;600;700&family=Sora:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="{p}css/styles.css" />
  <link rel="icon" href="{p}assets/favicon.png" type="image/png" />
</head>
<body>
  <div class="topbar">
    <div class="container" style="display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap;min-height:36px">
      <div class="topbar-entities">
        <span class="zh-hant">納米科研技術有限公司</span>
        <span class="zh-hans">纳米科研技术有限公司</span>
        <span class="en">Nanotech Innovation Limited</span>
      </div>
      <div style="display:flex;align-items:center;gap:0.75rem;flex-wrap:wrap">
        {rb}
        <div class="lang-toggle" role="group" aria-label="Language">
          <button type="button" data-lang="zh-Hant" aria-pressed="{'true' if lang == 'zh-Hant' else 'false'}">繁</button>
          <button type="button" data-lang="zh-Hans" aria-pressed="{'true' if lang == 'zh-Hans' else 'false'}">简</button>
          <button type="button" data-lang="en" aria-pressed="{'true' if lang == 'en' else 'false'}">EN</button>
        </div>
      </div>
    </div>
  </div>
  <header class="site-header">
    <div class="container nav">
      <a class="logo" href="{logo}">
        <img class="logo-mark" src="{p}assets/logo-mark.png" alt="" width="40" height="40" />
        <span class="logo-text">
          <strong class="zh-hant">納米科研技術有限公司</strong>
          <strong class="zh-hans">纳米科研技术有限公司</strong>
          <strong class="en">Nanotech Innovation Limited</strong>
          <small class="zh-hant">香港 · 廣州</small>
          <small class="zh-hans">香港 · 广州</small>
          <small class="en">Hong Kong · Guangzhou</small>
        </span>
      </a>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-label="Menu"><span></span></button>
      <nav class="nav-links" aria-label="Primary">
        {about}
        {founder}
        {services}
        {case}
        {insights}
        {patents}
        {monitor}
        {stem}
        {contact}
      </nav>
    </div>
  </header>
{main}
  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div class="footer-brand">
          <strong class="zh-hant">納米科研技術有限公司</strong>
          <strong class="zh-hans">纳米科研技术有限公司</strong>
          <strong class="en">Nanotech Innovation Limited</strong>
          <p class="zh-hant">香港註冊公司；廣州附屬公司支援研發。公開聯絡：tyler.cheng@alumni.ust.hk</p>
          <p class="zh-hans">香港注册公司；广州附属公司支援研发。公开联络：tyler.cheng@alumni.ust.hk</p>
          <p class="en">Hong Kong company; Guangzhou affiliate for R&amp;D. Public contact: tyler.cheng@alumni.ust.hk</p>
        </div>
        <div class="footer-col">
          <h4><span class="zh-hant">地區站</span><span class="zh-hans">地区站</span><span class="en">Regional sites</span></h4>
          {footer_regions}
        </div>
        <div class="footer-col">
          <h4><span class="zh-hant">共用工具</span><span class="zh-hans">共用工具</span><span class="en">Shared tools</span></h4>
          <a href="{p}insights.html"><span class="zh-hant">生物科技洞察</span><span class="zh-hans">生物科技洞察</span><span class="en">Biotech Insights</span></a>
          <a href="{p}gene-testing.html"><span class="zh-hant">基因檢測導讀</span><span class="zh-hans">基因检测导读</span><span class="en">Gene testing primer</span></a>
          <a href="{p}monitor.html"><span class="zh-hant">健康監測台</span><span class="zh-hans">健康监测台</span><span class="en">Health monitor</span></a>
          <a href="{p}patents.html"><span class="zh-hant">知識產權</span><span class="zh-hans">知识产权</span><span class="en">IP</span></a>
        </div>
        <div class="footer-col">
          <h4><span class="zh-hant">聯絡</span><span class="zh-hans">联络</span><span class="en">Contact</span></h4>
          <a href="mailto:tyler.cheng@alumni.ust.hk">tyler.cheng@alumni.ust.hk</a>
          <a href="{'contact.html' if location == 'region' else 'contact.html'}"><span class="zh-hant">聯絡表格</span><span class="zh-hans">联络表格</span><span class="en">Enquiry form</span></a>
        </div>
      </div>
      <div class="footer-bottom">
        <span class="zh-hant">© 2026 納米科研技術有限公司 · 康納科研技術（廣州）有限公司</span>
        <span class="zh-hans">© 2026 纳米科研技术有限公司 · 康纳科研技术（广州）有限公司</span>
        <span class="en">© 2026 Nanotech Innovation Limited · Nanotech Innovation (Guangzhou) Limited</span>
      </div>
      <p class="disclaimer zh-hant">本網站僅作公司介紹與教育合作說明，不含機密技術細節、臨床數據或已獲批醫療產品聲明。</p>
      <p class="disclaimer zh-hans">本网站仅作公司介绍与教育合作说明，不含机密技术细节、临床数据或已获批医疗产品声明。</p>
      <p class="disclaimer en">Company introduction and education programmes only — no confidential technical details, clinical data, or approved medical product claims.</p>
    </div>
  </footer>
  <script src="{p}js/region.js"></script>
  <script src="{p}js/main.js"></script>
</body>
</html>
'''


# —— Content packs ——
CONTENT = {}

CONTENT["us"] = {
    "home_title": "Nanotech Innovation · United States",
    "home_desc": "US desk of Nanotech Innovation Limited — tech transfer, STEM programmes, IP support",
    "hero_h1_en": "Nanotech Innovation Limited",
    "hero_h1_hant": "納米科研技術有限公司",
    "hero_h1_hans": "纳米科研技术有限公司",
    "hero_line_en": "A Hong Kong company with a clear US desk for school programmes, research partnerships, and IP filing support.",
    "hero_line_hant": "香港註冊公司的美國工作台：學校課程、研究合作與知識產權申請支援。",
    "hero_line_hans": "香港注册公司的美国工作台：学校课程、研究合作与知识产权申请支援。",
    "hero_lead_en": "Concrete scopes: half-day workshops, multi-week STEM clubs, science-fair coaching, technology-transfer assessment packs, and gene-testing education primers — not slogans.",
    "hero_lead_hant": "具體範圍：半日工作坊、多週 STEM 社團、科學展輔導、技術轉移評估包、基因檢測教育導讀——不是口號。",
    "hero_lead_hans": "具体范围：半日工作坊、多周 STEM 社团、科学展辅导、技术转移评估包、基因检测教育导读——不是口号。",
    "facts": [
        ("Hong Kong entity", "Nanotech Innovation Limited — market and contracting desk"),
        ("Guangzhou R&D affiliate", "Nanotech Innovation (Guangzhou) Limited"),
        ("Public email", "tyler.cheng@alumni.ust.hk"),
    ],
    "about_focus_en": "For US partners we document deliverables in English first: session outlines, materials lists, IP filing checklists, and written recaps after each engagement.",
    "services_blurb_en": "Bookable workstreams for US schools and research partners — priced and scoped by email before any visit.",
}

CONTENT["hk"] = {
    "home_title": "納米科研技術有限公司 · 香港",
    "home_desc": "香港站：技術轉移、STEM 教育、知識產權——納米科研技術有限公司",
    "hero_h1_en": "Nanotech Innovation Limited",
    "hero_h1_hant": "納米科研技術有限公司",
    "hero_h1_hans": "纳米科研技术有限公司",
    "hero_line_en": "Hong Kong desk — local and international school programmes, GBA tech transfer, and IP support.",
    "hero_line_hant": "香港工作台：本地與國際學校課程、大灣區技術轉移與知識產權支援。",
    "hero_line_hans": "香港工作台：本地与国际学校课程、大湾区技术转移与知识产权支援。",
    "hero_lead_en": "We schedule around double periods, OLE/club slots, and Science Week — with Traditional Chinese or English delivery.",
    "hero_lead_hant": "按金鐘、OLE／社團時段與科學週排程；可繁中或英語交付。",
    "hero_lead_hans": "按金钟、OLE／社团时段与科学周排程；可繁中或英语交付。",
    "facts": [
        ("香港實體", "納米科研技術有限公司（市場與合約）"),
        ("廣州研發", "康納科研技術（廣州）有限公司"),
        ("公開電郵", "tyler.cheng@alumni.ust.hk"),
    ],
    "about_focus_en": "Hong Kong is our contracting and market window; Guangzhou handles R&D support.",
    "services_blurb_en": "HK scopes list venue type (science room / hall), language, and teacher safety ownership before the visit day.",
}

CONTENT["cn"] = {
    "home_title": "纳米科研技术有限公司 · 中国（内地）",
    "home_desc": "内地站：课标探究、创客社团、技术转移与知识产权——纳米科研技术有限公司",
    "hero_h1_en": "Nanotech Innovation Limited",
    "hero_h1_hant": "納米科研技術有限公司",
    "hero_h1_hans": "纳米科研技术有限公司",
    "hero_line_en": "Mainland desk — curriculum inquiry days, after-school maker clubs, and co-development with the Guangzhou affiliate.",
    "hero_line_hant": "內地工作台：課標探究日、課後創客社團，並與廣州附屬公司協同研發。",
    "hero_line_hans": "内地工作台：课标探究日、课后创客社团，并与广州附属公司协同研发。",
    "hero_lead_en": "Lesson outlines are written for inspection: objectives, materials, safety, and a one-page recap for the research group file.",
    "hero_lead_hant": "教案可檢查：目標、材料、安全與一頁教研存檔回顧。",
    "hero_lead_hans": "教案可检查：目标、材料、安全与一页教研存档回顾。",
    "facts": [
        ("香港签约主体", "纳米科研技术有限公司"),
        ("广州研发", "康纳科研技术（广州）有限公司"),
        ("公开电邮", "tyler.cheng@alumni.ust.hk"),
    ],
    "about_focus_en": "Mainland engagements lean on Guangzhou R&D capacity and Putonghua delivery when requested.",
    "services_blurb_en": "Scopes separate in-timetable open classes from after-school maker terms — different materials and checkpoint calendars.",
}

CONTENT["au"] = {
    "home_title": "Nanotech Innovation · Australia",
    "home_desc": "Australian desk — Science & Technologies workshops, Science Week, contest coaching",
    "hero_h1_en": "Nanotech Innovation Limited",
    "hero_h1_hant": "納米科研技術有限公司",
    "hero_h1_hans": "纳米科研技术有限公司",
    "hero_line_en": "Australian desk — programmes mapped to Science and Design and Technologies outcomes, plus Science Week.",
    "hero_line_hant": "澳洲工作台：對接科學與設計科技學習成果，以及 Science Week。",
    "hero_line_hans": "澳洲工作台：对接科学与设计科技学习成果，以及 Science Week。",
    "hero_lead_en": "We send a programme outline with success criteria before the term week is locked — not a one-page slogan deck.",
    "hero_lead_hant": "鎖定學期週次前先提供附成功標準的課程大綱。",
    "hero_lead_hans": "锁定学期周次前先提供附成功标准的课程大纲。",
    "facts": [
        ("Contracting entity", "Nanotech Innovation Limited (Hong Kong)"),
        ("R&D affiliate", "Nanotech Innovation (Guangzhou) Limited"),
        ("Public email", "tyler.cheng@alumni.ust.hk"),
    ],
    "about_focus_en": "Australian partners get English programme notes with Australian Curriculum outcome tags where relevant.",
    "services_blurb_en": "Science Week carousels, curriculum workshop days, and state-contest pitch coaching are booked as separate line items.",
}

CONTENT["sea"] = {
    "home_title": "Nanotech Innovation · Southeast Asia",
    "home_desc": "SEA desk — ASEAN school programmes, Nusantara R&D bridge via BTRDCC, tech transfer",
    "hero_h1_en": "Nanotech Innovation Limited",
    "hero_h1_hant": "納米科研技術有限公司",
    "hero_h1_hans": "纳米科研技术有限公司",
    "hero_line_en": "Southeast Asia desk — school STEM intensives, university outreach days, and a bridge to BTRDCC in Nusantara, Indonesia.",
    "hero_line_hant": "東南亞工作台：學校 STEM 密集課、大學推廣日，並銜接印尼 Nusantara 的 BTRDCC。",
    "hero_line_hans": "东南亚工作台：学校 STEM 密集课、大学推广日，并衔接印尼 Nusantara 的 BTRDCC。",
    "hero_lead_en": "English is the default working language; schedules respect local term calendars and multi-country travel constraints.",
    "hero_lead_hant": "預設英語工作；排程尊重當地學期與跨國差旅限制。",
    "hero_lead_hans": "预设英语工作；排程尊重当地学期与跨国差旅限制。",
    "facts": [
        ("HK market entity", "Nanotech Innovation Limited"),
        ("SEA R&D bridge", "BTRDCC · Nusantara, Indonesia"),
        ("Public email", "tyler.cheng@alumni.ust.hk"),
    ],
    "about_focus_en": "SEA work connects Hong Kong contracting with Indonesia R&D consultation through BTRDCC when relevant.",
    "services_blurb_en": "Intensives, club seasons, and partner intros to BTRDCC are scoped separately so travel and materials stay explicit.",
}


def facts_html(region: str) -> str:
    items = CONTENT[region]["facts"]
    parts = ['<div class="fact-strip reveal">']
    for title, body in items:
        parts.append(f"<article><strong>{title}</strong><p>{body}</p></article>")
    parts.append("</div>")
    return "\n".join(parts)


def build_home(region: str) -> str:
    c = CONTENT[region]
    photo = {
        "us": "biotech-lab.jpg",
        "hk": "city-skyline.jpg",
        "cn": "lab-workspace.jpg",
        "au": "lab-microscope.jpg",
        "sea": "collab-research.jpg",
    }[region]
    tiles = {
        "us": [
            ("01", "Services", "業務", "业务", "services.html", "Workshops, transfer packs, IP checklists — scoped in writing first."),
            ("02", "STEM programmes", "STEM 課程", "STEM 课程", "stem.html", "Events, multi-week projects, and career pathway clinics."),
            ("03", "Insights", "洞察", "洞察", "../insights.html", "Industry wires and primers shared across regions."),
            ("04", "Contact", "聯絡", "联络", "contact.html", "tyler.cheng@alumni.ust.hk — subject line with region tag."),
        ],
        "hk": [
            ("01", "業務", "業務", "业务", "services.html", "技術轉移評估、專利協助、基因檢測教育導讀。"),
            ("02", "STEM 教育", "STEM 教育", "STEM 教育", "stem.html", "科學週攤位、社團季程、職涯規劃工作坊。"),
            ("03", "洞察", "洞察", "洞察", "../insights.html", "跨地區共用的產業動態與導讀。"),
            ("04", "聯絡", "聯絡", "联络", "contact.html", "tyler.cheng@alumni.ust.hk｜主旨註明香港。"),
        ],
        "cn": [
            ("01", "业务", "業務", "业务", "services.html", "公开课／教研日、创客学期、技术转让评估包。"),
            ("02", "STEM 教育", "STEM 教育", "STEM 教育", "stem.html", "科技节活动、课题辅导、生涯规划课段。"),
            ("03", "洞察", "洞察", "洞察", "../insights.html", "跨地区共用的产业动态与导读。"),
            ("04", "联络", "聯絡", "联络", "contact.html", "tyler.cheng@alumni.ust.hk｜主旨注明中国内地。"),
        ],
        "au": [
            ("01", "Services", "業務", "业务", "services.html", "Curriculum workshop days, IP support, education primers."),
            ("02", "STEM programmes", "STEM 課程", "STEM 课程", "stem.html", "Science Week, design challenges, career pathway talks."),
            ("03", "Insights", "洞察", "洞察", "../insights.html", "Shared biotech wires and primers."),
            ("04", "Contact", "聯絡", "联络", "contact.html", "tyler.cheng@alumni.ust.hk — tag Australia in the subject."),
        ],
        "sea": [
            ("01", "Services", "業務", "业务", "services.html", "Intensives, transfer intros, BTRDCC bridge notes."),
            ("02", "STEM programmes", "STEM 課程", "STEM 课程", "stem.html", "Holiday intensives, club seasons, pathway clinics."),
            ("03", "BTRDCC", "BTRDCC", "BTRDCC", "../btrdcc.html", "Nusantara R&D consultation link."),
            ("04", "Contact", "聯絡", "联络", "contact.html", "tyler.cheng@alumni.ust.hk — tag Southeast Asia."),
        ],
    }[region]

    tile_html = []
    for num, en, hant, hans, href, blurb in tiles:
        tile_html.append(f'''          <a class="home-tile" href="{href}">
            <div class="tile-num">{num}</div>
            <h3><span class="zh-hant">{hant}</span><span class="zh-hans">{hans}</span><span class="en">{en}</span></h3>
            <p class="en">{blurb}</p>
            <p class="zh-hant">{blurb if region in ("hk", "cn") else blurb}</p>
            <p class="zh-hans">{blurb}</p>
          </a>''')

    # Fix zh tiles for EN regions - provide Chinese paraphrases
    if region in ("us", "au", "sea"):
        tile_html = []
        zh_blurbs = {
            "us": [
                "先以書面界定工作坊、轉移評估包與專利清單範圍。",
                "活動、多週專題與職涯規劃診所。",
                "跨地區共用的產業快訊與導讀。",
                "tyler.cheng@alumni.ust.hk——主旨加上地區標記。",
            ],
            "au": [
                "課綱工作坊日、知識產權支援、教育導讀。",
                "Science Week、設計挑戰、職涯進路講座。",
                "共用生物科技快訊與導讀。",
                "tyler.cheng@alumni.ust.hk——主旨註明澳洲。",
            ],
            "sea": [
                "密集課、轉移引介、BTRDCC 銜接說明。",
                "假期密集課、社團季、進路診所。",
                "Nusantara 研發諮詢連結。",
                "tyler.cheng@alumni.ust.hk——主旨註明東南亞。",
            ],
        }[region]
        for i, (num, en, hant, hans, href, blurb) in enumerate(tiles):
            zb = zh_blurbs[i]
            tile_html.append(f'''          <a class="home-tile" href="{href}">
            <div class="tile-num">{num}</div>
            <h3><span class="zh-hant">{hant}</span><span class="zh-hans">{hans}</span><span class="en">{en}</span></h3>
            <p class="zh-hant">{zb}</p>
            <p class="zh-hans">{zb}</p>
            <p class="en">{blurb}</p>
          </a>''')

    main = f'''  <main>
    <section class="hero">
      <div class="hero-bg" aria-hidden="true"></div>
      <div class="hero-photo" aria-hidden="true" style="background-image:url('../assets/media/{photo}')"></div>
      <div class="hero-pattern" aria-hidden="true"></div>
      <div class="container hero-content">
        {region_bar(region, location="region")}
        <h1 class="hero-brand zh-hant">{c["hero_h1_hant"]}</h1>
        <h1 class="hero-brand zh-hans">{c["hero_h1_hans"]}</h1>
        <h1 class="hero-brand en">{c["hero_h1_en"]}</h1>
        <p class="hero-headline zh-hant">{c["hero_line_hant"]}</p>
        <p class="hero-headline zh-hans">{c["hero_line_hans"]}</p>
        <p class="hero-headline en">{c["hero_line_en"]}</p>
        <p class="hero-lead zh-hant">{c["hero_lead_hant"]}</p>
        <p class="hero-lead zh-hans">{c["hero_lead_hans"]}</p>
        <p class="hero-lead en">{c["hero_lead_en"]}</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="services.html"><span class="zh-hant">業務範圍</span><span class="zh-hans">业务范围</span><span class="en">Services</span></a>
          <a class="btn btn-ghost" href="stem.html"><span class="zh-hant">STEM 教育</span><span class="zh-hans">STEM 教育</span><span class="en">STEM education</span></a>
          <a class="btn btn-ghost" href="contact.html"><span class="zh-hant">聯絡</span><span class="zh-hans">联络</span><span class="en">Contact</span></a>
        </div>
        {facts_html(region)}
      </div>
    </section>
    <section class="section section-dark">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label"><span class="zh-hant">本站地圖</span><span class="zh-hans">本站地图</span><span class="en">On this regional site</span></span>
          <h2 class="section-title zh-hant">先選你要辦的事</h2>
          <h2 class="section-title zh-hans">先选你要办的事</h2>
          <h2 class="section-title en">Start with the work you need</h2>
        </div>
        <div class="home-grid reveal">
{chr(10).join(tile_html)}
        </div>
      </div>
    </section>
  </main>'''
    return page_shell(
        region=region,
        title=c["home_title"],
        description=c["home_desc"],
        location="region",
        nav_current="home",
        main=main,
    )


def build_about(region: str) -> str:
    c = CONTENT[region]
    main = f'''  <main>
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/city-skyline.jpg')"></div>
      <div class="container">
        <div class="breadcrumb"><a href="index.html"><span class="zh-hant">首頁</span><span class="zh-hans">首页</span><span class="en">Home</span></a> / <span class="zh-hant">關於</span><span class="zh-hans">关于</span><span class="en">About</span></div>
        {region_bar(region, location="region")}
        <h1 class="zh-hant">關於我們</h1>
        <h1 class="zh-hans">关于我们</h1>
        <h1 class="en">About</h1>
        <p class="zh-hant">納米科研技術有限公司（香港）與康納科研技術（廣州）有限公司；公開電郵 tyler.cheng@alumni.ust.hk。</p>
        <p class="zh-hans">纳米科研技术有限公司（香港）与康纳科研技术（广州）有限公司；公开电邮 tyler.cheng@alumni.ust.hk。</p>
        <p class="en">Nanotech Innovation Limited (Hong Kong) and Nanotech Innovation (Guangzhou) Limited. Public email: tyler.cheng@alumni.ust.hk.</p>
      </div>
    </section>
    <section class="section">
      <div class="container split">
        <div class="reveal">
          <span class="section-label"><span class="zh-hant">本區重點</span><span class="zh-hans">本区重点</span><span class="en">This desk</span></span>
          <h2 class="section-title zh-hant">地區工作台怎麼運作</h2>
          <h2 class="section-title zh-hans">地区工作台怎么运作</h2>
          <h2 class="section-title en">How this regional desk works</h2>
          <p class="section-lead en">{c["about_focus_en"]}</p>
          <p class="section-lead zh-hant">{c.get("about_focus_hant", c["about_focus_en"])}</p>
          <p class="section-lead zh-hans">{c.get("about_focus_hans", c["about_focus_en"])}</p>
        </div>
        <div class="reveal">
          {facts_html(region)}
        </div>
      </div>
    </section>
    <section class="section section-alt">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label"><span class="zh-hant">集團</span><span class="zh-hans">集团</span><span class="en">Group</span></span>
          <h2 class="section-title zh-hant">Tyler, Inc 高層次結構</h2>
          <h2 class="section-title zh-hans">Tyler, Inc 高层次结构</h2>
          <h2 class="section-title en">Tyler, Inc — high-level structure</h2>
        </div>
        <div class="org-chart reveal">
          <div class="org-parent"><span class="org-name">Tyler, Inc</span></div>
          <ul class="org-children">
            <li><span class="org-name">Nanotech Innovation Limited</span><span class="org-meta">Hong Kong · Market</span></li>
            <li><span class="org-name">Nanotech Innovation (Guangzhou) Limited</span><span class="org-meta">Guangzhou · R&amp;D</span></li>
            <li><span class="org-name">BTRDCC</span><span class="org-meta">Indonesia · Nusantara</span></li>
            <li><span class="org-name">Cosmaire, Inc</span><span class="org-meta">United States · Space</span></li>
          </ul>
        </div>
      </div>
    </section>
  </main>'''
    return page_shell(
        region=region,
        title=f"About · {region.upper()} · Nanotech Innovation",
        description=c["home_desc"],
        location="region",
        nav_current="about",
        main=main,
    )


def build_services(region: str) -> str:
    c = CONTENT[region]
    blocks = {
        "us": [
            ("01", "Technology transfer pack", "技術轉移評估包", "Written assessment outline, partner questions, and next-step options — no confidential data on the public site."),
            ("02", "STEM programme delivery", "STEM 課程交付", "Half-day, club season, or fair sprint — materials list and teacher safety role agreed in advance."),
            ("03", "IP filing support", "知識產權申請協助", "Disclosure organising and jurisdiction checklist for Hong Kong / mainland filings; we do not invent patent grants."),
            ("04", "Gene-testing education", "基因檢測教育導讀", "Public primer and classroom models only — not clinical testing sales to students."),
        ],
        "hk": [
            ("01", "技術轉移", "技術轉移", "評估範圍、合作窗口與下一步選項——公開站不含機密數據。"),
            ("02", "STEM 教育", "STEM 教育", "半日／社團／備賽；先確認場地、語言與教師安全職責。"),
            ("03", "專利申請協助", "專利申請協助", "交底整理與司法管轄區清單；不虛構已獲授權專利。"),
            ("04", "基因檢測導讀", "基因檢測導讀", "公眾教育與課堂模型——不向學生推銷臨床檢測。"),
        ],
        "cn": [
            ("01", "技术转让评估", "技术转让评估", "书面范围、合作问题清单与下一步——公开站不含机密数据。"),
            ("02", "STEM／创客交付", "STEM／创客交付", "公开课、课后学期或备赛辅导；材料与安全职责事先确认。"),
            ("03", "专利申请协助", "专利申请协助", "交底整理与辖区清单；不虚构授权专利。"),
            ("04", "基因检测导读", "基因检测导读", "公众教育与课堂模型——不作学生临床检测销售。"),
        ],
        "au": [
            ("01", "Tech transfer pack", "技術轉移評估包", "Assessment outline and partner questions in writing before travel."),
            ("02", "Curriculum & Science Week", "課綱與 Science Week", "Workshop day or carousel — outcome tags where useful."),
            ("03", "IP support", "知識產權支援", "Filing checklist support; no invented grants."),
            ("04", "Education primers", "教育導讀", "Gene-testing primer for classrooms — education only."),
        ],
        "sea": [
            ("01", "Transfer & partner intro", "轉移與夥伴引介", "Written scope; optional BTRDCC bridge note for Nusantara."),
            ("02", "STEM intensives", "STEM 密集課", "Holiday or term intensives with materials and safety roles listed."),
            ("03", "IP support", "知識產權支援", "Jurisdiction checklist; no fake grants."),
            ("04", "Education primers", "教育導讀", "Shared primers — education and demonstration only."),
        ],
    }[region]
    arts = []
    for num, en, zh, body in blocks:
        arts.append(f'''        <article class="service-block reveal">
          <div class="service-id">{num}</div>
          <div>
            <h2><span class="zh-hant">{zh}</span><span class="zh-hans">{zh}</span><span class="en">{en}</span></h2>
            <p class="zh-hant">{body}</p>
            <p class="zh-hans">{body}</p>
            <p class="en">{body}</p>
          </div>
        </article>''')
    main = f'''  <main>
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/science-research.jpg')"></div>
      <div class="container">
        <div class="breadcrumb"><a href="index.html">Home</a> / Services</div>
        {region_bar(region, location="region")}
        <h1 class="zh-hant">業務範圍</h1>
        <h1 class="zh-hans">业务范围</h1>
        <h1 class="en">Services</h1>
        <p class="en">{c["services_blurb_en"]}</p>
        <p class="zh-hant">{c["services_blurb_en"]}</p>
        <p class="zh-hans">{c["services_blurb_en"]}</p>
      </div>
    </section>
    <section class="section">
      <div class="container service-blocks">
{chr(10).join(arts)}
      </div>
      <div class="container" style="margin-top:2rem">
        <a class="btn btn-dark" href="contact.html"><span class="zh-hant">以電郵確認範圍</span><span class="zh-hans">以电邮确认范围</span><span class="en">Confirm scope by email</span></a>
      </div>
    </section>
  </main>'''
    return page_shell(
        region=region,
        title=f"Services · {region.upper()} · Nanotech Innovation",
        description=c["services_blurb_en"],
        location="region",
        nav_current="services",
        main=main,
    )


def build_stem(region: str) -> str:
    """Expanded STEM with events, projects, career pathways — no school names."""
    events = {
        "us": [
            ("Spring · 1 day", "District STEM Night station set", "Four timed stations: scale cards, filter build, materials choice, claim-vs-evidence wall. Families rotate; host teachers own crowd flow."),
            ("Fall · 6–8 weeks", "After-school biotech club season", "Weekly 75-minute blocks: lab notebook habits, one mini-investigation, end-of-season poster night."),
            ("Pre-fair · 3 weeks", "Science-fair sprint clinic", "Four sessions: question narrowing, controls, poster readability, judge Q&A drills. Coaching only — no ghostwriting."),
            ("Winter · 2 hours", "Career pathway clinic (Grades 9–12)", "Roles map: lab support, research communication, undergrad STEM prep, industry tour etiquette. Students leave with a one-page pathway sheet."),
        ],
        "hk": [
            ("科學週 · 攤位日", "城市科學週教育站", "草莓 DNA 教育演示、紙上 PCR、報告解讀角。標示科普；不採集學生遺傳樣本。"),
            ("學期 · 6–8 週", "放學後 STEM 社團季程", "尺度、過濾挑戰、實驗日誌、家長十分鐘展演。"),
            ("賽前 · 2–3 週", "創科／科學展備賽診所", "題目收斂、對照、海報與口述——輔導不代做。"),
            ("升學季 · 2 小時", "職涯規劃工作坊（中三至中六）", "實驗室支援、科研溝通、大學 STEM 銜接、參觀禮儀；帶走一頁進路表。"),
        ],
        "cn": [
            ("科技节 · 半日", "校级科技节活动站", "任务卡接力、净水材料挑战、证据墙。班主任管秩序；科学教师审安全。"),
            ("课后 · 8–12 週", "创客学期专题", "阶段验收两次＋走廊展板；出勤由学校协调。"),
            ("备赛 · 4 次", "青少年科创选题诊所", "可验证问题、对照设计、三分钟陈述——教育辅导，不代写。"),
            ("毕业季 · 2 小时", "生涯规划课段", "实验助理方向、科普表达、高校理工衔接；带走一页路径图。"),
        ],
        "au": [
            ("Science Week", "National Science Week carousel", "Rotating stations with design briefs and success criteria tagged to Science / Technologies outcomes."),
            ("Term workshop day", "Future Materials day", "Material choice, simple tests, three-minute design pitch with Science and Design/Tech teachers."),
            ("Contest lead-in", "State contest pitch practice", "Scope, evidence talk, limits slide — coaching only."),
            ("Senior pathway", "Career pathway seminar (Years 10–12)", "Lab support roles, science communication, university STEM prep checklist."),
        ],
        "sea": [
            ("Holiday · 3–5 days", "Regional STEM intensive", "Morning builds, afternoon evidence talks, final showcase for families. English working language."),
            ("Term · 6 weeks", "Club season with pathway Friday", "Five project weeks + one Friday on careers and further study options."),
            ("University outreach day", "Campus visit companion module", "Pre-visit brief, question cards, post-visit reflection sheet — education framing only."),
            ("Pathway clinic", "Career pathway clinic", "Map from secondary STEM clubs to lab support, communications, and undergrad prep."),
        ],
    }[region]

    careers = {
        "us": [
            ("Lab support pathway", "What entry-level lab support looks like: checklists, PPE, recording, asking for help."),
            ("Research communication", "Posters, three-minute talks, and writing a methods paragraph without hype."),
            ("Undergraduate STEM prep", "How club projects translate into application essays and interview examples."),
            ("Industry tour etiquette", "Questions that show curiosity without asking for confidential process detail."),
        ],
        "hk": [
            ("實驗室支援進路", "核對清單、防護、紀錄、何時求助。"),
            ("科研溝通", "海報、三分鐘短講、不誇大的方法描述。"),
            ("大學 STEM 銜接", "社團專題如何寫進個人陳述與面試例子。"),
            ("參觀禮儀", "展現好奇、不問機密流程細節。"),
        ],
        "cn": [
            ("实验助理方向", "清单、防护、记录、求助时机。"),
            ("科普与表达", "展板、三分钟陈述、克制表述。"),
            ("高校理工衔接", "课题经历如何写进材料。"),
            ("参访礼仪", "提问有分寸，不索取机密工艺。"),
        ],
        "au": [
            ("Lab support pathway", "Checklists, PPE, recording, escalation."),
            ("Science communication", "Evidence talks and claim limits."),
            ("University STEM prep", "Turning club work into concrete examples."),
            ("Workplace visit etiquette", "Curious questions without confidential asks."),
        ],
        "sea": [
            ("Lab support pathway", "Shared English checklist habits across sites."),
            ("Science communication", "Evidence talks for mixed-language audiences."),
            ("Further study prep", "Documenting projects for applications."),
            ("Cross-border visit etiquette", "Schedules, safety briefings, respectful questions."),
        ],
    }[region]

    ev_html = []
    for meta, title, body in events:
        ev_html.append(f'''          <li class="insight-item reveal">
            <div class="insight-meta">{meta}</div>
            <h3>{title}</h3>
            <p>{body}</p>
          </li>''')
    car_html = []
    for title, body in careers:
        car_html.append(f'<div><h3>{title}</h3><p>{body}</p></div>')

    subj = {
        "us": "STEM%20%C2%B7%20United%20States",
        "hk": "STEM%20%C2%B7%20Hong%20Kong",
        "cn": "STEM%20%C2%B7%20Mainland%20China",
        "au": "STEM%20%C2%B7%20Australia",
        "sea": "STEM%20%C2%B7%20Southeast%20Asia",
    }[region]

    main = f'''  <main>
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/lab-glassware.jpg')"></div>
      <div class="container">
        <div class="breadcrumb"><a href="index.html">Home</a> / STEM</div>
        {region_bar(region, location="region")}
        <h1 class="zh-hant">STEM 教育</h1>
        <h1 class="zh-hans">STEM 教育</h1>
        <h1 class="en">STEM education</h1>
        <p class="zh-hant">以活動、專題與職涯規劃為主——不點名學校。內容為課程設計說明；涉及示例處標為計畫敘事。</p>
        <p class="zh-hans">以活动、专题与生涯规划为主——不点名学校。内容为课程设计说明；涉及示例处标为计划叙事。</p>
        <p class="en">Built around events, projects, and career pathways — we do not name schools. Programme design notes; illustrative runs are labelled as plan narratives.</p>
      </div>
    </section>
    <nav class="insights-jump container reveal" aria-label="Sections">
      <a href="#events"><span class="zh-hant">活動</span><span class="zh-hans">活动</span><span class="en">Events</span></a>
      <a href="#projects"><span class="zh-hant">專題</span><span class="zh-hans">专题</span><span class="en">Projects</span></a>
      <a href="#careers"><span class="zh-hant">職涯規劃</span><span class="zh-hans">生涯规划</span><span class="en">Careers</span></a>
      <a href="#engage"><span class="zh-hant">合作</span><span class="zh-hans">合作</span><span class="en">Engage</span></a>
    </nav>
    <section class="section" id="events">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label"><span class="zh-hant">活動與計畫敘事</span><span class="zh-hans">活动与计划叙事</span><span class="en">Events &amp; plan narratives</span></span>
          <h2 class="section-title zh-hant">實際在辦的事長什麼樣</h2>
          <h2 class="section-title zh-hans">实际在办的事长什么样</h2>
          <h2 class="section-title en">What a booked programme looks like</h2>
          <p class="section-lead zh-hant">下列為可預訂形態的計畫敘事，用來說明時長與分工；並非點名某校的公開紀錄。</p>
          <p class="section-lead zh-hans">下列为可预订形态的计划叙事，用来说明时长与分工；并非点名某校的公开纪录。</p>
          <p class="section-lead en">Plan narratives for bookable formats — timing and roles — not public records naming a school.</p>
        </div>
        <ul class="insight-list event-list">
{chr(10).join(ev_html)}
        </ul>
      </div>
    </section>
    <section class="section section-alt" id="projects">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label"><span class="zh-hant">專題模組</span><span class="zh-hans">专题模块</span><span class="en">Project modules</span></span>
          <h2 class="section-title zh-hant">可嵌入活動的動手單元</h2>
          <h2 class="section-title zh-hans">可嵌入活动的动手单元</h2>
          <h2 class="section-title en">Hands-on units that drop into an event</h2>
        </div>
        <div class="flow-track reveal">
          <div class="flow-step"><span class="n">01</span><h3>Nano Detective</h3><p class="en">Card reasoning on scale and claim limits.</p><p class="zh-hant">卡牌推理尺度與宣稱邊界。</p><p class="zh-hans">卡牌推理尺度与宣称边界。</p></div>
          <div class="flow-step"><span class="n">02</span><h3>Build-a-filter</h3><p class="en">Materials, turbidity vs flow, variable control.</p><p class="zh-hant">材料、濁度與流速、變因控制。</p><p class="zh-hans">材料、浊度与流速、变因控制。</p></div>
          <div class="flow-step"><span class="n">03</span><h3>Paper PCR model</h3><p class="en">Education walk-through — no student genetic sampling.</p><p class="zh-hant">教育流程模型——不採集學生遺傳樣本。</p><p class="zh-hans">教育流程模型——不采集学生遗传样本。</p></div>
        </div>
      </div>
    </section>
    <section class="section" id="careers">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label"><span class="zh-hant">職涯規劃</span><span class="zh-hans">生涯规划</span><span class="en">Career pathways</span></span>
          <h2 class="section-title zh-hant">從社團到下一步</h2>
          <h2 class="section-title zh-hans">从社团到下一步</h2>
          <h2 class="section-title en">From club work to next steps</h2>
        </div>
        <div class="career-grid reveal">
{chr(10).join(car_html)}
        </div>
      </div>
    </section>
    <section class="section section-dark" id="engage">
      <div class="container split">
        <div class="reveal">
          <span class="section-label">Contact</span>
          <h2 class="section-title zh-hant">預約本區 STEM</h2>
          <h2 class="section-title zh-hans">预约本区 STEM</h2>
          <h2 class="section-title en">Book STEM in this region</h2>
          <p class="section-lead zh-hant">來信請寫年級／人數／時長／場地。tyler.cheng@alumni.ust.hk · 納米科研技術有限公司。</p>
          <p class="section-lead zh-hans">来信请写年级／人数／时长／场地。tyler.cheng@alumni.ust.hk · 纳米科研技术有限公司。</p>
          <p class="section-lead en">Include year levels, headcount, duration, venue. tyler.cheng@alumni.ust.hk · Nanotech Innovation Limited.</p>
          <p style="margin-top:1.25rem;display:flex;flex-wrap:wrap;gap:0.75rem">
            <a class="btn btn-primary" href="contact.html">Contact form</a>
            <a class="btn btn-ghost" href="mailto:tyler.cheng@alumni.ust.hk?subject=%5BNanotech%5D%20{subj}">Email</a>
          </p>
        </div>
        <div class="reveal">
          <p class="en" style="color:var(--purple-200);max-width:40ch">Education and demonstration only. No school names on this page. No fake patents or medical claims.</p>
          <p class="zh-hant" style="color:var(--purple-200);max-width:40ch">僅教育／演示；本頁不點名學校；無虛假專利或醫療宣稱。</p>
          <p class="zh-hans" style="color:var(--purple-200);max-width:40ch">仅教育／演示；本页不点名学校；无虚假专利或医疗宣称。</p>
        </div>
      </div>
    </section>
  </main>'''
    return page_shell(
        region=region,
        title=f"STEM · {region.upper()} · Nanotech Innovation",
        description="STEM events, projects, and career pathways — Nanotech Innovation Limited",
        location="region",
        nav_current="stem",
        main=main,
    )


def build_contact(region: str) -> str:
    label = dict(us="United States", hk="Hong Kong", cn="Mainland China", au="Australia", sea="Southeast Asia")[region]
    main = f'''  <main>
    <section class="page-hero">
      <div class="container">
        <div class="breadcrumb"><a href="index.html">Home</a> / Contact</div>
        {region_bar(region, location="region")}
        <h1 class="zh-hant">聯絡我們</h1>
        <h1 class="zh-hans">联系我们</h1>
        <h1 class="en">Contact</h1>
        <p class="zh-hant">地區：{label} · 納米科研技術有限公司 · tyler.cheng@alumni.ust.hk</p>
        <p class="zh-hans">地区：{label} · 纳米科研技术有限公司 · tyler.cheng@alumni.ust.hk</p>
        <p class="en">Region: {label} · Nanotech Innovation Limited · tyler.cheng@alumni.ust.hk</p>
      </div>
    </section>
    <section class="section">
      <div class="container contact-grid">
        <div class="reveal">
          <div class="contact-block">
            <h3><span class="zh-hant">直接電郵</span><span class="zh-hans">直接电邮</span><span class="en">Direct email</span></h3>
            <p><a href="mailto:tyler.cheng@alumni.ust.hk?subject=%5BNanotech%5D%20{label}">tyler.cheng@alumni.ust.hk</a></p>
            <p class="zh-hant" style="color:var(--ink-soft);margin-top:1rem">請註明地區、機構與想預訂的軌道（業務／STEM／知識產權）。</p>
            <p class="zh-hans" style="color:var(--ink-soft);margin-top:1rem">请注明地区、机构与想预订的轨道（业务／STEM／知识产权）。</p>
            <p class="en" style="color:var(--ink-soft);margin-top:1rem">Include region, organisation, and track (services / STEM / IP).</p>
          </div>
        </div>
        <div class="reveal">
          <form id="contact-form" class="contact-form">
            <label><span class="zh-hant">姓名</span><span class="zh-hans">姓名</span><span class="en">Name</span><input type="text" name="name" required /></label>
            <label><span class="zh-hant">機構</span><span class="zh-hans">机构</span><span class="en">Organisation</span><input type="text" name="org" /></label>
            <label><span class="zh-hant">電郵</span><span class="zh-hans">电邮</span><span class="en">Email</span><input type="email" name="email" required /></label>
            <label><span class="zh-hant">主題</span><span class="zh-hans">主题</span><span class="en">Topic</span>
              <select name="topic" required>
                <option value="">Select</option>
                <option value="STEM · {label}" selected>STEM · {label}</option>
                <option value="Services · {label}">Services · {label}</option>
                <option value="IP · {label}">IP · {label}</option>
                <option value="Other">Other</option>
              </select>
            </label>
            <label><span class="zh-hant">訊息</span><span class="zh-hans">讯息</span><span class="en">Message</span><textarea name="message" required></textarea></label>
            <button class="btn btn-dark" type="submit"><span class="zh-hant">以電郵發送</span><span class="zh-hans">以电邮发送</span><span class="en">Send via email</span></button>
          </form>
        </div>
      </div>
    </section>
  </main>'''
    return page_shell(
        region=region,
        title=f"Contact · {label} · Nanotech Innovation",
        description=f"Contact Nanotech Innovation Limited — {label}",
        location="region",
        nav_current="contact",
        main=main,
    )


def build_founder(region: str) -> str:
    main = f'''  <main>
    <section class="page-hero">
      <div class="container">
        {region_bar(region, location="region")}
        <h1 class="zh-hant">創辦人</h1>
        <h1 class="zh-hans">创办人</h1>
        <h1 class="en">Founder</h1>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="founder-card reveal">
          <img class="founder-photo" src="../assets/media/tyler-portrait.jpg" alt="鄭迪珉 Tyler Tik Man Cheng" />
          <div>
            <h2>鄭迪珉 Tyler Tik Man Cheng</h2>
            <p class="founder-role"><span class="zh-hant">聯合創辦人兼營運總監</span><span class="zh-hans">联合创办人兼运营总监</span><span class="en">Co-founder &amp; COO</span></p>
            <p class="zh-hant">跨生物科技、知識產權與技術商業化；公開聯絡 tyler.cheng@alumni.ust.hk。</p>
            <p class="zh-hans">跨生物科技、知识产权与技术商业化；公开联络 tyler.cheng@alumni.ust.hk。</p>
            <p class="en">Works across biotech, IP and commercialisation. Public contact: tyler.cheng@alumni.ust.hk.</p>
            <p class="founder-links"><a class="btn btn-dark" href="contact.html">Contact</a></p>
          </div>
        </div>
      </div>
    </section>
  </main>'''
    return page_shell(
        region=region,
        title=f"Founder · Nanotech Innovation",
        description="Founder — Tyler Tik Man Cheng",
        location="region",
        nav_current="founder",
        main=main,
    )


def build_gateway() -> str:
    cards = []
    blurbs = {
        "us": ("Most formal desk layout", "最嚴謹的工作台版式", "学校、研究伙伴与 IP 支援的英文优先工作台。"),
        "hk": ("Local + international schools", "本地與國際學校", "金钟／社团／科学周节奏。"),
        "cn": ("Curriculum + maker clubs", "课标＋创客", "公开课与课后学期。"),
        "au": ("Science Week + curriculum", "Science Week＋课纲", "Science / Technologies outcomes."),
        "sea": ("ASEAN + BTRDCC bridge", "东盟＋BTRDCC", "密集课与 Nusantara 衔接。"),
    }
    for code, hant, hans, en, short in REGIONS:
        be, bh, _ = blurbs[code][0], blurbs[code][1], blurbs[code]
        cards.append(f'''          <a class="region-card" href="{code}/index.html" data-region-link="{code}">
            <span class="region-code">{short}</span>
            <h3><span class="zh-hant">{hant}</span><span class="zh-hans">{hans}</span><span class="en">{en}</span></h3>
            <p class="en">{blurbs[code][0]}</p>
            <p class="zh-hant">{blurbs[code][1]}</p>
            <p class="zh-hans">{blurbs[code][2]}</p>
            <span class="region-cta"><span class="en">Enter →</span><span class="zh-hant">進入 →</span><span class="zh-hans">进入 →</span></span>
          </a>''')
    main = f'''  <main>
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('assets/media/lab-glassware.jpg')"></div>
      <div class="container">
        <h1 class="zh-hant">選擇地區站</h1>
        <h1 class="zh-hans">选择地区站</h1>
        <h1 class="en">Choose a regional site</h1>
        <p class="zh-hant">納米科研技術有限公司官網按五個地區分開內容與版式：美國、香港、中國（內地）、澳洲、東南亞。語言切換不能代替地區站。</p>
        <p class="zh-hans">纳米科研技术有限公司官网按五个地区分开内容与版式：美国、香港、中国（内地）、澳洲、东南亚。语言切换不能代替地区站。</p>
        <p class="en">Nanotech Innovation Limited runs five regional sites with distinct copy and layout. Language toggle is not a region switch.</p>
        {region_bar(None, location="root")}
      </div>
    </section>
    <p class="container" data-region-resume hidden style="padding-top:1.25rem">
      <span class="zh-hant">繼續上次地區：</span><span class="zh-hans">继续上次地区：</span><span class="en">Continue: </span>
      <a href="us/index.html" style="font-weight:600;color:var(--purple-700)">Open</a>
    </p>
    <section class="section">
      <div class="container">
        <div class="region-grid cols-5 reveal">
{chr(10).join(cards)}
        </div>
      </div>
    </section>
    <section class="section section-dark">
      <div class="container">
        <p class="zh-hant">共用工具（洞察、監測、基因檢測導讀）仍在根目錄，可從各地區站頁腳進入。</p>
        <p class="zh-hans">共用工具（洞察、监测、基因检测导读）仍在根目录，可从各地区站页脚进入。</p>
        <p class="en">Shared tools (Insights, Monitor, gene-testing primer) stay at site root — linked from every regional footer.</p>
        <p style="margin-top:1rem"><a class="btn btn-ghost" href="insights.html">Insights</a>
        <a class="btn btn-ghost" href="monitor.html">Monitor</a>
        <a class="btn btn-ghost" href="mailto:tyler.cheng@alumni.ust.hk">tyler.cheng@alumni.ust.hk</a></p>
      </div>
    </section>
  </main>'''
    # gateway uses simplified shell
    return page_shell(
        region=None,
        title="Nanotech Innovation Limited · Regions",
        description="Choose United States, Hong Kong, Mainland China, Australia, or Southeast Asia",
        location="shared",
        nav_current="home",
        main=main,
    )


def redirect_html(target: str) -> str:
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta http-equiv="refresh" content="0; url={target}" />
  <link rel="canonical" href="{target}" />
  <title>Redirecting…</title>
  <script>location.replace("{target}");</script>
</head>
<body>
  <p><a href="{target}">Continue</a></p>
</body>
</html>
'''


def patch_shared_region_bar():
    """Inject region bar into key shared root pages after topbar-entities or lang-toggle area — light touch via rewrite of stem hub."""
    # Replace old STEM hub with redirect-style gateway pointer
    (ROOT / "stem-education.html").write_text(
        redirect_html("index.html") + "\n<!-- STEM hub moved into regional /stem.html; gateway is index.html -->\n",
        encoding="utf-8",
    )
    for old, new in [
        ("stem-education-us.html", "us/stem.html"),
        ("stem-education-hk.html", "hk/stem.html"),
        ("stem-education-cn.html", "cn/stem.html"),
        ("stem-education-au.html", "au/stem.html"),
    ]:
        (ROOT / old).write_text(redirect_html(new), encoding="utf-8")


def main() -> None:
    for code, *_ in REGIONS:
        d = ROOT / code
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(build_home(code), encoding="utf-8")
        (d / "about.html").write_text(build_about(code), encoding="utf-8")
        (d / "services.html").write_text(build_services(code), encoding="utf-8")
        (d / "stem.html").write_text(build_stem(code), encoding="utf-8")
        (d / "contact.html").write_text(build_contact(code), encoding="utf-8")
        (d / "founder.html").write_text(build_founder(code), encoding="utf-8")
        print("wrote", code)

    (ROOT / "index.html").write_text(build_gateway(), encoding="utf-8")
    print("wrote gateway")
    patch_shared_region_bar()
    print("redirects ok")


if __name__ == "__main__":
    main()
