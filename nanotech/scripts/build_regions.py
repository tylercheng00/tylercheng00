#!/usr/bin/env python3
"""Generate five-region Nanotech pages with locale rules and distinct layouts."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGIONS = [
    ("us", "美國", "美国", "United States", "US"),
    ("hk", "香港", "香港", "Hong Kong", "HK"),
    ("cn", "中國（內地）", "中国（内地）", "Mainland China", "CN"),
    ("au", "澳洲", "澳洲", "Australia", "AU"),
    ("sea", "東南亞", "东南亚", "Southeast Asia", "SEA"),
]
DEFAULT_LANG = {"us": "en", "au": "en", "sea": "en", "hk": "zh-Hant", "cn": "zh-Hans"}
# Locale emission: en-only | hans-only | tri (HK)
LOCALE = {"us": "en", "au": "en", "sea": "en", "cn": "hans", "hk": "tri"}


def T(region: str, hant: str, hans: str, en: str, tag: str = "span") -> str:
    mode = LOCALE.get(region or "hk", "tri")
    if mode == "en":
        return f'<{tag} class="en">{en}</{tag}>'
    if mode == "hans":
        return f'<{tag} class="zh-hans">{hans}</{tag}>'
    return (
        f'<{tag} class="zh-hant">{hant}</{tag}>'
        f'<{tag} class="zh-hans">{hans}</{tag}>'
        f'<{tag} class="en">{en}</{tag}>'
    )


def region_bar(active: str | None, *, location: str) -> str:
    lines = ['<nav class="region-bar" aria-label="Region">']
    for code, hant, hans, en, _ in REGIONS:
        href = f"../{code}/index.html" if location == "region" else f"{code}/index.html"
        cur = ' aria-current="page"' if active == code else ""
        # Region labels: always show appropriate script for the VIEWING region's locale mode
        # Use active region's locale for chrome labels when inside a desk; gateway uses tri
        view = active or "hk"
        label = T(view if location == "region" else "hk", hant, hans, en)
        # On EN desks show English region names; on CN show hans; on HK tri
        if location == "region":
            label = T(active, hant, hans, en)
        lines.append(f'<a href="{href}" data-region-link="{code}"{cur}>{label}</a>')
    lines.append("</nav>")
    return "\n        ".join(lines)


def lang_toggle(region: str | None) -> str:
    mode = LOCALE.get(region or "hk", "tri")
    if mode == "en":
        return """<div class="lang-toggle" role="group" aria-label="Language">
          <button type="button" data-lang="en" aria-pressed="true">EN</button>
        </div>"""
    if mode == "hans":
        return """<div class="lang-toggle" role="group" aria-label="Language">
          <button type="button" data-lang="zh-Hans" aria-pressed="true">简</button>
        </div>"""
    lang = DEFAULT_LANG.get(region or "hk", "zh-Hant")
    return f"""<div class="lang-toggle" role="group" aria-label="Language">
          <button type="button" data-lang="zh-Hant" aria-pressed="{'true' if lang == 'zh-Hant' else 'false'}">繁</button>
          <button type="button" data-lang="zh-Hans" aria-pressed="{'true' if lang == 'zh-Hans' else 'false'}">简</button>
          <button type="button" data-lang="en" aria-pressed="{'true' if lang == 'en' else 'false'}">EN</button>
        </div>"""


def page_shell(*, region: str | None, title: str, description: str, location: str, nav_current: str, main: str) -> str:
    p = "../" if location == "region" else ""
    lang = DEFAULT_LANG.get(region or "hk", "zh-Hant")
    data_region = f' data-region="{region}"' if region else ""
    rb = region_bar(region, location="region" if location == "region" else "shared")
    r = region or "hk"

    def nav_item(href: str, hant: str, hans: str, en: str, key: str) -> str:
        cur = ' aria-current="page"' if nav_current == key else ""
        return f'<a href="{href}"{cur}>{T(r, hant, hans, en)}</a>'

    if location == "region":
        # Primary nav: NO STEM (secondary via footer / services)
        links = "\n        ".join(
            [
                nav_item("about.html", "關於我們", "关于我们", "About", "about"),
                nav_item("founder.html", "創辦人", "创办人", "Founder", "founder"),
                nav_item("services.html", "業務", "业务", "Services", "services"),
                nav_item("../case-study.html", "案例", "案例", "Case study", "case"),
                nav_item("../insights.html", "洞察", "洞察", "Insights", "insights"),
                nav_item("../patents.html", "知識產權", "知识产权", "IP", "ip"),
                nav_item("../monitor.html", "監測", "监测", "Monitor", "monitor"),
            ]
        )
        cta_cur = ' aria-current="page"' if nav_current == "contact" else ""
        links = links + "\n        " + f'<a class="nav-cta" href="contact.html"{cta_cur}>{T(r, "聯絡我們", "联系我们", "Contact")}</a>'
        logo = "index.html"
    else:
        links = "\n        ".join(
            [
                nav_item("index.html", "選地區", "选地区", "Regions", "home"),
                nav_item("founder.html", "創辦人", "创办人", "Founder", "founder"),
                nav_item("services.html", "業務", "业务", "Services", "services"),
                nav_item("case-study.html", "案例", "案例", "Case study", "case"),
                nav_item("insights.html", "洞察", "洞察", "Insights", "insights"),
                nav_item("patents.html", "知識產權", "知识产权", "IP", "ip"),
                nav_item("monitor.html", "監測", "监测", "Monitor", "monitor"),
            ]
        )
        links = links + "\n        " + f'<a class="nav-cta" href="contact.html">{T("hk", "聯絡我們", "联系我们", "Contact")}</a>'
        logo = "index.html"
        r = "hk"

    footer_regions = "\n          ".join(
        f'<a href="{("../" + c + "/index.html") if location == "region" else (c + "/index.html")}" data-region-link="{c}">{T(region or "hk", h, s, e)}</a>'
        for c, h, s, e, _ in REGIONS
    )
    stem_footer = ""
    if location == "region":
        stem_footer = f'<a href="stem.html">{T(region, "教育合作（次要）", "教育合作（次要）", "Education (secondary)")}</a>'

    return f'''<!DOCTYPE html>
<html lang="{lang}"{data_region}>
<head>
  <meta charset="UTF-8" />
  <script>
    (function () {{
      try {{
        var lang = localStorage.getItem("nanotech-lang");
        var region = document.documentElement.getAttribute("data-region");
        var lock = {{ us: "en", au: "en", sea: "en", cn: "zh-Hans" }};
        if (region && lock[region]) document.documentElement.lang = lock[region];
        else if (lang === "en" || lang === "zh-Hant" || lang === "zh-Hans") document.documentElement.lang = lang;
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
        {T(region or "hk", "納米科研技術有限公司", "纳米科研技术有限公司", "Nanotech Innovation Limited")}
      </div>
      <div style="display:flex;align-items:center;gap:0.75rem;flex-wrap:wrap">
        {rb}
        {lang_toggle(region)}
      </div>
    </div>
  </div>
  <header class="site-header">
    <div class="container nav">
      <a class="logo" href="{logo}">
        <img class="logo-mark" src="{p}assets/logo-mark.png" alt="" width="40" height="40" />
        <span class="logo-text">
          <strong>{T(region or "hk", "納米科研技術有限公司", "纳米科研技术有限公司", "Nanotech Innovation Limited")}</strong>
          <small>{T(region or "hk", "香港 · 廣州", "香港 · 广州", "Hong Kong · Guangzhou")}</small>
        </span>
      </a>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-label="Menu"><span></span></button>
      <nav class="nav-links" aria-label="Primary">
        {links}
      </nav>
    </div>
  </header>
{main}
  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div class="footer-brand">
          <strong>{T(region or "hk", "納米科研技術有限公司", "纳米科研技术有限公司", "Nanotech Innovation Limited")}</strong>
          <p>{T(region or "hk", "香港註冊公司；廣州附屬公司支援研發。聯絡：tyler.cheng@alumni.ust.hk", "香港注册公司；广州附属公司支援研发。联络：tyler.cheng@alumni.ust.hk", "Hong Kong company; Guangzhou affiliate for R&amp;D. Contact: tyler.cheng@alumni.ust.hk")}</p>
        </div>
        <div class="footer-col">
          <h4>{T(region or "hk", "地區站", "地区站", "Regional sites")}</h4>
          {footer_regions}
        </div>
        <div class="footer-col">
          <h4>{T(region or "hk", "業務與工具", "业务与工具", "Work &amp; tools")}</h4>
          <a href="{p}insights.html">{T(region or "hk", "生物科技洞察", "生物科技洞察", "Biotech Insights")}</a>
          <a href="{p}gene-testing.html">{T(region or "hk", "基因檢測導讀", "基因检测导读", "Gene testing primer")}</a>
          <a href="{p}monitor.html">{T(region or "hk", "健康監測台", "健康监测台", "Health monitor")}</a>
          <a href="{p}patents.html">{T(region or "hk", "知識產權", "知识产权", "IP")}</a>
          {stem_footer}
        </div>
        <div class="footer-col">
          <h4>{T(region or "hk", "聯絡", "联络", "Contact")}</h4>
          <a href="mailto:tyler.cheng@alumni.ust.hk">tyler.cheng@alumni.ust.hk</a>
          <a href="{'contact.html' if location == 'region' else 'contact.html'}">{T(region or "hk", "聯絡表格", "联络表格", "Enquiry form")}</a>
        </div>
      </div>
      <div class="footer-bottom">
        {T(region or "hk", "© 2026 納米科研技術有限公司 · 康納科研技術（廣州）有限公司", "© 2026 纳米科研技术有限公司 · 康纳科研技术（广州）有限公司", "© 2026 Nanotech Innovation Limited · Nanotech Innovation (Guangzhou) Limited")}
      </div>
      <p class="disclaimer">{T(region or "hk", "本網站僅作公司介紹，不含機密技術細節、臨床數據或已獲批醫療產品聲明。", "本网站仅作公司介绍，不含机密技术细节、临床数据或已获批医疗产品声明。", "Company introduction only — no confidential technical details, clinical data, or approved medical product claims.")}</p>
    </div>
  </footer>
  <script src="{p}js/region.js"></script>
  <script src="{p}js/main.js"></script>
</body>
</html>
'''


def photo(src: str, root: bool = False) -> str:
    path = f"{'' if root else '../'}assets/media/{src}"
    return f'<section class="photo-band reveal" style="background-image:url(\'{path}\')" aria-hidden="true"></section>'


# —— HOME LAYOUTS (structurally different) ——

def home_hk() -> str:
    """Classic pre-redesign Nanotech home: hero + orbs, explore grid, photo, founder split."""
    r = "hk"
    main = f'''  <main class="layout-hk">
    <section class="hero">
      <div class="hero-bg" aria-hidden="true"></div>
      <div class="hero-photo" aria-hidden="true" style="background-image:url('../assets/media/lab-glassware.jpg')"></div>
      <div class="hero-pattern" aria-hidden="true"></div>
      <div class="hero-orb" aria-hidden="true"></div>
      <div class="container hero-content">
        {region_bar("hk", location="region")}
        <h1 class="hero-brand">{T(r, "納米科研技術有限公司", "纳米科研技术有限公司", "Nanotech Innovation Limited")}</h1>
        <p class="hero-headline">{T(r, "以納米科技與知識產權，推動科研成果落地。", "以纳米科技与知识产权，推动科研成果落地。", "Advancing research into real-world technology through nanotech and IP.")}</p>
        <p class="hero-lead">{T(r, "技術轉移 · BTRDCC · 專利佈局 · 共同研發 · 基因檢測——服務香港與大灣區夥伴。", "技术转移 · BTRDCC · 专利布局 · 共同研发 · 基因检测——服务香港与大湾区伙伴。", "Technology transfer, BTRDCC, patent strategy, co-development and gene testing for Hong Kong and Greater Bay Area partners.")}</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="services.html">{T(r, "了解業務", "了解业务", "Our services")}</a>
          <a class="btn btn-ghost" href="../case-study.html">{T(r, "查看案例", "查看案例", "Case study")}</a>
          <a class="btn btn-ghost" href="../monitor.html">{T(r, "健康監測台", "健康监测台", "Health monitor")}</a>
        </div>
      </div>
    </section>
    <section class="section section-dark">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label">{T(r, "探索", "探索", "Explore")}</span>
          <h2 class="section-title">{T(r, "核心方向", "核心方向", "Core directions")}</h2>
        </div>
        <div class="home-grid reveal">
          <a class="home-tile" href="../technology-transfer.html"><div class="tile-num">01</div><h3>{T(r, "技術轉移", "技术转移", "Technology transfer")}</h3><p>{T(r, "從評估到授權的完整轉化流程。", "从评估到授权的完整转化流程。", "From assessment to licensing.")}</p></a>
          <a class="home-tile" href="../btrdcc.html"><div class="tile-num">02</div><h3>BTRDCC</h3><p>{T(r, "AI × 生物科技 · 納米標靶研發諮詢。", "AI × 生物科技 · 纳米靶向研发咨询。", "AI × biotech · nano-targeting consultation.")}</p></a>
          <a class="home-tile" href="../patents.html"><div class="tile-num">03</div><h3>{T(r, "知識產權", "知识产权", "Intellectual property")}</h3><p>{T(r, "專利組合與申請協助。", "专利组合与申请协助。", "Portfolio and filing support.")}</p></a>
          <a class="home-tile" href="../case-study.html"><div class="tile-num">04</div><h3>{T(r, "前沿案例", "前沿案例", "Frontier case")}</h3><p>{T(r, "生物科技與 AI 結合的研究方向。", "生物科技与 AI 结合的研究方向。", "Where biotech meets AI.")}</p></a>
        </div>
      </div>
    </section>
    {photo("lab-microscope.jpg")}
    <section class="section">
      <div class="container split">
        <div class="reveal">
          <span class="section-label">{T(r, "創辦人", "创办人", "Founder")}</span>
          <h2 class="section-title">鄭迪珉 Tyler Tik Man Cheng</h2>
          <p class="section-lead">{T(r, "聯合創辦人兼營運總監。跨生物科技、知識產權與技術商業化，推動科研成果落地。", "联合创办人兼运营总监。跨生物科技、知识产权与技术商业化，推动科研成果落地。", "Co-founder &amp; COO. Working across biotech, IP and technology commercialisation.")}</p>
          <a class="btn btn-dark" href="founder.html">{T(r, "認識創辦人", "认识创办人", "Meet the founder")}</a>
        </div>
        <div class="split-visual has-photo reveal">
          <img src="../assets/media/tyler-portrait.jpg" alt="鄭迪珉 Tyler Tik Man Cheng" style="object-position:center top" />
        </div>
      </div>
    </section>
    {photo("city-skyline.jpg")}
  </main>'''
    return page_shell(region="hk", title="納米科研技術有限公司 · 香港", description="納米科研技術有限公司香港站", location="region", nav_current="home", main=main)


def home_us() -> str:
    """Most polished: tight hero, dark fact strip, numbered workstreams, split contact."""
    r = "us"
    main = f'''  <main class="layout-us">
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/biotech-lab.jpg')"></div>
      <div class="container">
        {region_bar("us", location="region")}
        <p class="section-label" style="color:var(--lilac)">United States desk</p>
        <h1 class="en">Nanotech Innovation Limited</h1>
        <p class="en" style="max-width:42ch;color:var(--purple-200)">Hong Kong company. US desk for technology transfer, IP filing support, and research partnership scopes — written before any visit.</p>
        <div class="hero-actions" style="margin-top:1.5rem">
          <a class="btn btn-primary" href="services.html">Services</a>
          <a class="btn btn-ghost" href="../case-study.html">Case study</a>
          <a class="btn btn-ghost" href="contact.html">Contact</a>
        </div>
      </div>
    </section>
    <section class="section section-dark" style="padding-top:2rem">
      <div class="container">
        <div class="fact-strip reveal">
          <article><strong>Entity</strong><p>Nanotech Innovation Limited (Hong Kong)</p></article>
          <article><strong>R&amp;D affiliate</strong><p>Nanotech Innovation (Guangzhou) Limited</p></article>
          <article><strong>Email</strong><p>tyler.cheng@alumni.ust.hk</p></article>
        </div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label en">Workstreams</span>
          <h2 class="section-title en">What we scope in writing</h2>
        </div>
        <div class="service-blocks">
          <article class="service-block reveal"><div class="service-id">01</div><div><h2 class="en">Technology transfer pack</h2><p class="en">Assessment outline, partner questions, next-step options.</p></div></article>
          <article class="service-block reveal"><div class="service-id">02</div><div><h2 class="en">IP filing support</h2><p class="en">Disclosure organising and jurisdiction checklist — no grant promises.</p></div></article>
          <article class="service-block reveal"><div class="service-id">03</div><div><h2 class="en">Collaborative R&amp;D</h2><p class="en">Prototype and process discussions with clear ownership notes.</p></div></article>
          <article class="service-block reveal"><div class="service-id">04</div><div><h2 class="en">Gene-testing primer</h2><p class="en">Public education page for partners — not a clinical sales pitch.</p></div></article>
        </div>
      </div>
    </section>
    {photo("science-research.jpg")}
    <section class="section section-alt">
      <div class="container split">
        <div class="reveal">
          <span class="section-label en">Next step</span>
          <h2 class="section-title en">Email a one-page scope</h2>
          <p class="section-lead en">Subject line with “US”, organisation name, and the workstream you need.</p>
          <a class="btn btn-dark" href="mailto:tyler.cheng@alumni.ust.hk?subject=%5BNanotech%5D%20US">tyler.cheng@alumni.ust.hk</a>
        </div>
        <div class="split-visual has-photo reveal">
          <img src="../assets/media/collab-research.jpg" alt="" />
        </div>
      </div>
    </section>
  </main>'''
    return page_shell(region="us", title="Nanotech Innovation · United States", description="US desk — tech transfer and IP support", location="region", nav_current="home", main=main)


def home_cn() -> str:
    """Mainland: vertical timeline + stacked blocks, Simplified only, Guangzhou R&D emphasis."""
    r = "cn"
    main = f'''  <main class="layout-cn">
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/lab-workspace.jpg')"></div>
      <div class="container">
        {region_bar("cn", location="region")}
        <h1 class="zh-hans">纳米科研技术有限公司</h1>
        <p class="zh-hans">内地工作台：技术转让、共同研发与广州附属公司协同；课标探究与创客合作见教育页（次要入口）。</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label zh-hans">合作节奏</span>
          <h2 class="section-title zh-hans">从意向到进场</h2>
        </div>
        <div class="timeline reveal" style="max-width:40rem">
          <div class="timeline-item"><strong class="zh-hans">1 · 对齐需求</strong><p class="zh-hans">说明城市、单位、希望的业务线与时间窗口。</p></div>
          <div class="timeline-item"><strong class="zh-hans">2 · 书面范围</strong><p class="zh-hans">回传评估大纲、材料与安全职责分工。</p></div>
          <div class="timeline-item"><strong class="zh-hans">3 · 执行与存档</strong><p class="zh-hans">进场或线上交付后，留下一页回顾供教研或项目组存档。</p></div>
        </div>
      </div>
    </section>
    {photo("lab-microscope.jpg")}
    <section class="section section-alt">
      <div class="container service-blocks">
        <article class="service-block reveal"><div class="service-id">01</div><div><h2 class="zh-hans">技术转让评估</h2><p class="zh-hans">书面范围、合作问题清单与下一步选项。</p></div></article>
        <article class="service-block reveal"><div class="service-id">02</div><div><h2 class="zh-hans">共同研发</h2><p class="zh-hans">与广州附属公司协同的原型与工艺讨论。</p></div></article>
        <article class="service-block reveal"><div class="service-id">03</div><div><h2 class="zh-hans">专利申请协助</h2><p class="zh-hans">交底整理与辖区清单；不作授权结果承诺。</p></div></article>
        <article class="service-block reveal"><div class="service-id">04</div><div><h2 class="zh-hans">基因检测导读</h2><p class="zh-hans">公众科普页面，供合作方了解原理与流程。</p></div></article>
      </div>
    </section>
    {photo("collab-research.jpg")}
    <section class="section section-dark">
      <div class="container reveal">
        <h2 class="section-title zh-hans">联络</h2>
        <p class="section-lead zh-hans">主旨注明「中国内地」与单位名称。tyler.cheng@alumni.ust.hk</p>
        <a class="btn btn-primary" href="contact.html">填写联络表</a>
      </div>
    </section>
  </main>'''
    return page_shell(region="cn", title="纳米科研技术有限公司 · 中国（内地）", description="内地站：技术转让与共同研发", location="region", nav_current="home", main=main)


def home_au() -> str:
    """Australia: programme cards / insight-list rhythm, wider leads, Science Week note."""
    r = "au"
    main = f'''  <main class="layout-au">
    <section class="hero" style="min-height:70vh">
      <div class="hero-bg" aria-hidden="true"></div>
      <div class="hero-photo" aria-hidden="true" style="background-image:url('../assets/media/lab-microscope.jpg')"></div>
      <div class="container hero-content">
        {region_bar("au", location="region")}
        <h1 class="hero-brand en">Nanotech Innovation Limited</h1>
        <p class="hero-headline en">Australian desk — Science and Design and Technologies programmes, transfer packs, and IP support.</p>
        <p class="hero-lead en">We lock a programme outline with success criteria before the term week is fixed.</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="services.html">Services</a>
          <a class="btn btn-ghost" href="contact.html">Contact</a>
        </div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label en">Programmes</span>
          <h2 class="section-title en">How Australian partners usually book</h2>
        </div>
        <ul class="insight-list">
          <li class="insight-item reveal"><div class="insight-meta">Curriculum day</div><h3 class="en">Workshop mapped to outcomes</h3><p class="en">Half- or full-day with Science / Technologies tags where useful.</p></li>
          <li class="insight-item reveal"><div class="insight-meta">Science Week</div><h3 class="en">Station carousel</h3><p class="en">Rotating builds and evidence talks for the national week.</p></li>
          <li class="insight-item reveal"><div class="insight-meta">Transfer / IP</div><h3 class="en">Written packs</h3><p class="en">Assessment outlines and filing checklists before travel.</p></li>
        </ul>
      </div>
    </section>
    {photo("science-research.jpg")}
    <section class="section section-alt">
      <div class="container split">
        <div class="split-visual has-photo reveal"><img src="../assets/media/lab-workspace.jpg" alt="" /></div>
        <div class="reveal">
          <span class="section-label en">Company</span>
          <h2 class="section-title en">Hong Kong entity, Guangzhou R&amp;D</h2>
          <p class="section-lead en">Contracting via Nanotech Innovation Limited. Public email tyler.cheng@alumni.ust.hk.</p>
          <a class="btn btn-dark" href="about.html">About</a>
        </div>
      </div>
    </section>
  </main>'''
    return page_shell(region="au", title="Nanotech Innovation · Australia", description="Australian desk — programmes and transfer", location="region", nav_current="home", main=main)


def home_sea() -> str:
    """SEA: bridge cards to BTRDCC + intensives, ASEAN framing."""
    r = "sea"
    main = f'''  <main class="layout-sea">
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/collab-research.jpg')"></div>
      <div class="container">
        {region_bar("sea", location="region")}
        <h1 class="en">Nanotech Innovation · Southeast Asia</h1>
        <p class="en" style="max-width:44ch;color:var(--purple-200)">ASEAN desk — school and partner intensives in English, with an optional bridge to BTRDCC in Nusantara, Indonesia.</p>
        <div class="hero-actions" style="margin-top:1.25rem">
          <a class="btn btn-primary" href="services.html">Services</a>
          <a class="btn btn-ghost" href="../btrdcc.html">BTRDCC</a>
        </div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="region-grid reveal">
          <a class="region-card" href="../btrdcc.html"><span class="region-code">BRIDGE</span><h3 class="en">BTRDCC · Nusantara</h3><p class="en">AI × biotech consultation link for Indonesia and regional partners.</p><span class="region-cta">Open BTRDCC →</span></a>
          <a class="region-card" href="services.html"><span class="region-code">DESK</span><h3 class="en">SEA workstreams</h3><p class="en">Transfer intros, intensives, IP checklists — travel and materials listed up front.</p><span class="region-cta">See services →</span></a>
        </div>
      </div>
    </section>
    {photo("biotech-lab.jpg")}
    <section class="section section-dark">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label en">Intensives</span>
          <h2 class="section-title en">Typical SEA bookings</h2>
        </div>
        <div class="flow-track reveal">
          <div class="flow-step"><span class="n">01</span><h3 class="en">3–5 day intensive</h3><p class="en">Morning builds, afternoon talks, closing showcase.</p></div>
          <div class="flow-step"><span class="n">02</span><h3 class="en">Partner intro</h3><p class="en">Written scope plus optional BTRDCC note.</p></div>
          <div class="flow-step"><span class="n">03</span><h3 class="en">IP checklist</h3><p class="en">Jurisdiction list — no grant promises.</p></div>
        </div>
      </div>
    </section>
    {photo("lab-glassware.jpg")}
    <section class="section">
      <div class="container reveal">
        <p class="en">Contact: tyler.cheng@alumni.ust.hk — subject “Southeast Asia”.</p>
        <a class="btn btn-dark" href="contact.html">Contact</a>
      </div>
    </section>
  </main>'''
    return page_shell(region="sea", title="Nanotech Innovation · Southeast Asia", description="SEA desk — intensives and BTRDCC bridge", location="region", nav_current="home", main=main)


def build_about(region: str) -> str:
    titles = {
        "us": ("About · US", "About the US desk"),
        "hk": ("關於我們 · 香港", "香港站與集團結構"),
        "cn": ("关于我们 · 中国（内地）", "内地站与集团结构"),
        "au": ("About · Australia", "Australian desk and group"),
        "sea": ("About · Southeast Asia", "SEA desk and BTRDCC bridge"),
    }
    focus = {
        "us": T("us", "", "", "For US partners we document deliverables in English first: outlines, materials lists, and written recaps."),
        "hk": T("hk", "香港是合約與市場窗口；廣州附屬公司負責研發支援。", "香港是合约与市场窗口；广州附属公司负责研发支援。", "Hong Kong is the contracting and market window; Guangzhou supports R&amp;D."),
        "cn": T("cn", "", "内地合作侧重与广州研发能力协同，可按需要以普通话沟通。", ""),
        "au": T("au", "", "", "Australian partners receive English programme notes with curriculum outcome tags where relevant."),
        "sea": T("sea", "", "", "SEA work connects Hong Kong contracting with Indonesia R&amp;D consultation through BTRDCC when useful."),
    }
    img = {"us": "biotech-lab.jpg", "hk": "city-skyline.jpg", "cn": "lab-workspace.jpg", "au": "science-research.jpg", "sea": "collab-research.jpg"}[region]
    main = f'''  <main>
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/{img}')"></div>
      <div class="container">
        {region_bar(region, location="region")}
        <h1>{T(region, "關於我們", "关于我们", "About")}</h1>
        <p>{T(region, "納米科研技術有限公司（香港）與康納科研技術（廣州）有限公司。電郵 tyler.cheng@alumni.ust.hk。", "纳米科研技术有限公司（香港）与康纳科研技术（广州）有限公司。电邮 tyler.cheng@alumni.ust.hk。", "Nanotech Innovation Limited (Hong Kong) and Nanotech Innovation (Guangzhou) Limited. Email tyler.cheng@alumni.ust.hk.")}</p>
      </div>
    </section>
    <section class="section">
      <div class="container split">
        <div class="reveal">
          <span class="section-label">{T(region, "本區", "本区", "This desk")}</span>
          <h2 class="section-title">{T(region, "地區工作台如何運作", "地区工作台如何运作", "How this desk works")}</h2>
          <p class="section-lead">{focus[region]}</p>
        </div>
        <div class="split-visual has-photo reveal"><img src="../assets/media/{img}" alt="" /></div>
      </div>
    </section>
    {photo("lab-glassware.jpg")}
    <section class="section section-alt">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label">{T(region, "集團", "集团", "Group")}</span>
          <h2 class="section-title">{T(region, "Tyler, Inc 概覽", "Tyler, Inc 概览", "Tyler, Inc overview")}</h2>
        </div>
        <div class="org-chart reveal">
          <div class="org-parent"><span class="org-name">Tyler, Inc</span></div>
          <ul class="org-children">
            <li><span class="org-name">Nanotech Innovation Limited</span><span class="org-meta">Hong Kong</span></li>
            <li><span class="org-name">Nanotech Innovation (Guangzhou) Limited</span><span class="org-meta">Guangzhou</span></li>
            <li><span class="org-name">BTRDCC</span><span class="org-meta">Nusantara</span></li>
            <li><span class="org-name">Cosmaire, Inc</span><span class="org-meta">United States</span></li>
          </ul>
        </div>
      </div>
    </section>
  </main>'''
    return page_shell(region=region, title=titles[region][0], description=titles[region][1], location="region", nav_current="about", main=main)


def build_services(region: str) -> str:
    blocks = {
        "us": [
            ("01", "Technology transfer", "Assessment outline and next steps in writing."),
            ("02", "IP filing support", "Disclosure organising; no grant promises."),
            ("03", "Collaborative R&D", "Prototype discussions with ownership notes."),
            ("04", "Gene-testing primer", "Education page for partners."),
        ],
        "hk": [
            ("01", "技術轉移", "評估範圍與下一步選項。"),
            ("02", "專利申請協助", "交底整理與司法管轄區清單。"),
            ("03", "共同研發", "原型與工藝討論，權屬寫清楚。"),
            ("04", "基因檢測導讀", "公眾科普頁，供合作方參考。"),
        ],
        "cn": [
            ("01", "技术转让评估", "书面范围与下一步选项。"),
            ("02", "专利申请协助", "交底整理与辖区清单。"),
            ("03", "共同研发", "与广州附属公司协同讨论。"),
            ("04", "基因检测导读", "公众科普页。"),
        ],
        "au": [
            ("01", "Tech transfer pack", "Written assessment before travel."),
            ("02", "Curriculum / Science Week", "Workshop day or carousel."),
            ("03", "IP support", "Filing checklist support."),
            ("04", "Education primer", "Gene-testing primer for classrooms."),
        ],
        "sea": [
            ("01", "Transfer & partner intro", "Written scope; optional BTRDCC note."),
            ("02", "Intensives", "Holiday or term intensives with materials listed."),
            ("03", "IP support", "Jurisdiction checklist."),
            ("04", "Education primer", "Shared primers for partners."),
        ],
    }[region]
    arts = []
    for num, title, body in blocks:
        if region == "us" or region == "au" or region == "sea":
            arts.append(f'<article class="service-block reveal"><div class="service-id">{num}</div><div><h2 class="en">{title}</h2><p class="en">{body}</p></div></article>')
        elif region == "cn":
            arts.append(f'<article class="service-block reveal"><div class="service-id">{num}</div><div><h2 class="zh-hans">{title}</h2><p class="zh-hans">{body}</p></div></article>')
        else:
            hans = {"技術轉移": "技术转移", "專利申請協助": "专利申请协助", "共同研發": "共同研发", "基因檢測導讀": "基因检测导读"}.get(title, title)
            body_hans = body.replace("評估", "评估").replace("選項", "选项").replace("交底整理與司法管轄區清單", "交底整理与辖区清单").replace("權屬寫清楚", "权属写清楚").replace("公眾科普頁，供合作方參考", "公众科普页，供合作方参考")
            arts.append(f'<article class="service-block reveal"><div class="service-id">{num}</div><div><h2>{T("hk", title, hans, title)}</h2><p>{T("hk", body, body_hans, body)}</p></div></article>')
    # light secondary link to stem at bottom of services only
    stem_note = {
        "us": '<p class="en" style="margin-top:2rem;color:var(--ink-soft)">School education programmes are a secondary offer — see <a href="stem.html">Education</a>.</p>',
        "hk": f'<p style="margin-top:2rem;color:var(--ink-soft)">{T("hk", "學校教育合作為次要業務，詳見", "学校教育合作为次要业务，详见", "School education is secondary — see")} <a href="stem.html">{T("hk", "教育合作", "教育合作", "Education")}</a>。</p>',
        "cn": '<p class="zh-hans" style="margin-top:2rem;color:var(--ink-soft)">学校教育合作为次要业务，详见 <a href="stem.html">教育合作</a>。</p>',
        "au": '<p class="en" style="margin-top:2rem;color:var(--ink-soft)">School programmes are secondary — <a href="stem.html">Education</a>.</p>',
        "sea": '<p class="en" style="margin-top:2rem;color:var(--ink-soft)">School intensives are secondary — <a href="stem.html">Education</a>.</p>',
    }[region]
    main = f'''  <main>
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/science-research.jpg')"></div>
      <div class="container">
        {region_bar(region, location="region")}
        <h1>{T(region, "業務範圍", "业务范围", "Services")}</h1>
      </div>
    </section>
    <section class="section">
      <div class="container service-blocks">
{chr(10).join(arts)}
      </div>
      <div class="container">{stem_note}
        <p style="margin-top:1.5rem"><a class="btn btn-dark" href="contact.html">{T(region, "以電郵確認範圍", "以电邮确认范围", "Confirm scope by email")}</a></p>
      </div>
    </section>
    {photo("lab-workspace.jpg")}
  </main>'''
    return page_shell(region=region, title=f"Services · {region.upper()}", description="Services", location="region", nav_current="services", main=main)


def build_stem(region: str) -> str:
    """Secondary education page — natural Chinese, no disclaimer buzzwords, no school names."""
    events = {
        "us": [
            ("Spring · 1 day", "STEM Night station set", "Four timed stations: scale cards, filter build, materials choice, claim-vs-evidence wall."),
            ("Fall · 6–8 weeks", "After-school club season", "Weekly blocks with a mini-investigation and poster night."),
            ("Pre-fair · 3 weeks", "Science-fair sprint", "Question narrowing, controls, poster readability, Q&A drills."),
            ("Winter · 2 hours", "Career pathway clinic", "Lab support, research communication, undergrad prep, visit etiquette."),
        ],
        "hk": [
            ("科學週", "科普教育站", "草莓 DNA 抽取教學、紙上 PCR 流程、報告解讀角。不採集學生個人遺傳資料。"),
            ("學期 · 6–8 週", "放學後社團", "尺度練習、過濾挑戰、實驗日誌與家長展演。"),
            ("賽前 · 2–3 週", "科學展備賽輔導", "收斂題目、整理對照、海報與口述練習。"),
            ("升學季 · 2 小時", "職涯規劃工作坊", "實驗室支援、科研溝通、大學銜接與參觀禮儀；帶走一頁進路表。"),
        ],
        "cn": [
            ("科技节", "活动站", "任务卡接力、净水材料挑战、证据墙。"),
            ("课后 · 8–12 周", "创客学期", "两次阶段验收与走廊展板。"),
            ("备赛", "选题辅导", "可验证问题、对照设计、三分钟陈述。"),
            ("毕业季", "生涯规划课段", "实验助理方向、科普表达、高校衔接。"),
        ],
        "au": [
            ("Science Week", "Station carousel", "Design briefs and success criteria tagged to Science / Technologies."),
            ("Term day", "Future Materials day", "Material choice, simple tests, short design pitch."),
            ("Contest lead-in", "Pitch practice", "Scope, evidence talk, limits."),
            ("Years 10–12", "Career pathway seminar", "Lab support, communication, university prep checklist."),
        ],
        "sea": [
            ("Holiday", "3–5 day intensive", "Morning builds, afternoon talks, closing showcase."),
            ("Term", "Club season", "Project weeks plus a pathway Friday."),
            ("Outreach", "Campus visit module", "Pre-visit brief, question cards, reflection sheet."),
            ("Clinic", "Career pathway clinic", "From clubs to lab support and further study."),
        ],
    }[region]
    ev = []
    for meta, title, body in events:
        if region in ("us", "au", "sea"):
            ev.append(f'<li class="insight-item reveal"><div class="insight-meta">{meta}</div><h3 class="en">{title}</h3><p class="en">{body}</p></li>')
        elif region == "cn":
            ev.append(f'<li class="insight-item reveal"><div class="insight-meta">{meta}</div><h3 class="zh-hans">{title}</h3><p class="zh-hans">{body}</p></li>')
        else:
            # HK: provide hans variants simply
            ev.append(f'<li class="insight-item reveal"><div class="insight-meta">{meta}</div><h3>{T("hk", title, title.replace("週", "周").replace("餵", "喂"), title)}</h3><p>{T("hk", body, body.replace("教學", "教学").replace("紙上", "纸上").replace("報告", "报告").replace("採集", "采集").replace("個", "个").replace("資料", "资料").replace("學", "学").replace("日誌", "日志").replace("與", "与").replace("家長", "家长").replace("展演", "展演").replace("題目", "题目").replace("對照", "对照").replace("海報", "海报").replace("練", "练").replace("職涯", "生涯").replace("實", "实").replace("驗", "验").replace("溝", "沟").replace("通", "通").replace("銜", "衔").replace("接", "接").replace("參", "参").replace("觀", "观").replace("禮", "礼").replace("儀", "仪").replace("帶", "带").replace("進", "进").replace("路", "路").replace("表", "表"), body)}</p></li>')

    head_hant = "教育合作"
    head_lead_hant = "本頁介紹可預訂的活動、專題與職涯規劃，屬次要業務。不點名學校。"
    head_lead_hans = "本页介绍可预订的活动、专题与生涯规划，属次要业务。不点名学校。"
    head_lead_en = "Secondary offer: bookable events, projects, and career pathways. We do not name schools."
    title_h2_hant = "活動與專題怎麼安排"
    title_h2_hans = "活动与专题怎么安排"
    title_h2_en = "How events and projects are arranged"
    lead_hant = "以下按時長與分工說明可預訂形態，方便對齊校曆。"
    lead_hans = "以下按时长与分工说明可预订形态，方便对齐校历。"
    lead_en = "Formats by duration and roles, so calendars can align."

    main = f'''  <main>
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/lab-glassware.jpg')"></div>
      <div class="container">
        {region_bar(region, location="region")}
        <h1>{T(region, head_hant, "教育合作", "Education")}</h1>
        <p>{T(region, head_lead_hant, head_lead_hans, head_lead_en)}</p>
      </div>
    </section>
    <section class="section" id="events">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label">{T(region, "活動", "活动", "Events")}</span>
          <h2 class="section-title">{T(region, title_h2_hant, title_h2_hans, title_h2_en)}</h2>
          <p class="section-lead">{T(region, lead_hant, lead_hans, lead_en)}</p>
        </div>
        <ul class="insight-list">
{chr(10).join(ev)}
        </ul>
      </div>
    </section>
    {photo("science-research.jpg")}
    <section class="section section-alt" id="careers">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label">{T(region, "職涯規劃", "生涯规划", "Careers")}</span>
          <h2 class="section-title">{T(region, "從專題到下一步", "从专题到下一步", "From projects to next steps")}</h2>
        </div>
        <div class="career-grid reveal">
          <div><h3>{T(region, "實驗室支援", "实验室支援", "Lab support")}</h3><p>{T(region, "核對清單、防護、紀錄與求助時機。", "核对清单、防护、记录与求助时机。", "Checklists, PPE, recording, when to ask for help.")}</p></div>
          <div><h3>{T(region, "科研溝通", "科研沟通", "Science communication")}</h3><p>{T(region, "海報、短講與清楚的方法描述。", "海报、短讲与清楚的方法描述。", "Posters, short talks, clear methods writing.")}</p></div>
          <div><h3>{T(region, "升學銜接", "升学衔接", "Further study")}</h3><p>{T(region, "把專題寫成具體例子。", "把专题写成具体例子。", "Turn club work into concrete examples.")}</p></div>
          <div><h3>{T(region, "參觀禮儀", "参访礼仪", "Visit etiquette")}</h3><p>{T(region, "提問有分寸，不問機密流程。", "提问有分寸，不问机密流程。", "Curious questions without confidential asks.")}</p></div>
        </div>
      </div>
    </section>
    <section class="section section-dark">
      <div class="container reveal">
        <h2 class="section-title">{T(region, "預約教育合作", "预约教育合作", "Book education work")}</h2>
        <p class="section-lead">{T(region, "來信請寫年級、人數、時長與場地。tyler.cheng@alumni.ust.hk", "来信请写年级、人数、时长与场地。tyler.cheng@alumni.ust.hk", "Include year levels, headcount, duration, venue. tyler.cheng@alumni.ust.hk")}</p>
        <a class="btn btn-primary" href="contact.html">{T(region, "聯絡表格", "联络表格", "Contact form")}</a>
      </div>
    </section>
  </main>'''
    return page_shell(region=region, title=f"Education · {region.upper()}", description="Education programmes", location="region", nav_current="stem", main=main)


def build_contact(region: str) -> str:
    label = dict(us="United States", hk="Hong Kong", cn="Mainland China", au="Australia", sea="Southeast Asia")[region]
    main = f'''  <main>
    <section class="page-hero">
      <div class="container">
        {region_bar(region, location="region")}
        <h1>{T(region, "聯絡我們", "联系我们", "Contact")}</h1>
        <p>{T(region, f"地區：{label} · tyler.cheng@alumni.ust.hk", f"地区：{label} · tyler.cheng@alumni.ust.hk", f"Region: {label} · tyler.cheng@alumni.ust.hk")}</p>
      </div>
    </section>
    <section class="section">
      <div class="container contact-grid">
        <div class="reveal">
          <h3>{T(region, "直接電郵", "直接电邮", "Direct email")}</h3>
          <p><a href="mailto:tyler.cheng@alumni.ust.hk?subject=%5BNanotech%5D%20{label}">tyler.cheng@alumni.ust.hk</a></p>
          <p style="color:var(--ink-soft);margin-top:1rem">{T(region, "請註明地區、機構與業務線。", "请注明地区、机构与业务线。", "Include region, organisation, and workstream.")}</p>
        </div>
        <div class="reveal">
          <form id="contact-form" class="contact-form">
            <label>{T(region, "姓名", "姓名", "Name")}<input type="text" name="name" required /></label>
            <label>{T(region, "機構", "机构", "Organisation")}<input type="text" name="org" /></label>
            <label>{T(region, "電郵", "电邮", "Email")}<input type="email" name="email" required /></label>
            <label>{T(region, "主題", "主题", "Topic")}
              <select name="topic" required>
                <option value="Services · {label}" selected>Services · {label}</option>
                <option value="IP · {label}">IP · {label}</option>
                <option value="Education · {label}">Education · {label}</option>
                <option value="Other">Other</option>
              </select>
            </label>
            <label>{T(region, "訊息", "讯息", "Message")}<textarea name="message" required></textarea></label>
            <button class="btn btn-dark" type="submit">{T(region, "以電郵發送", "以电邮发送", "Send via email")}</button>
          </form>
        </div>
      </div>
    </section>
    {photo("city-skyline.jpg")}
  </main>'''
    return page_shell(region=region, title=f"Contact · {label}", description=f"Contact — {label}", location="region", nav_current="contact", main=main)


def build_founder(region: str) -> str:
    main = f'''  <main>
    <section class="page-hero"><div class="container">{region_bar(region, location="region")}<h1>{T(region, "創辦人", "创办人", "Founder")}</h1></div></section>
    <section class="section">
      <div class="container">
        <div class="founder-card reveal">
          <img class="founder-photo" src="../assets/media/tyler-portrait.jpg" alt="鄭迪珉 Tyler Tik Man Cheng" />
          <div>
            <h2>鄭迪珉 Tyler Tik Man Cheng</h2>
            <p class="founder-role">{T(region, "聯合創辦人兼營運總監", "联合创办人兼运营总监", "Co-founder &amp; COO")}</p>
            <p>{T(region, "跨生物科技、知識產權與技術商業化。聯絡 tyler.cheng@alumni.ust.hk。", "跨生物科技、知识产权与技术商业化。联络 tyler.cheng@alumni.ust.hk。", "Biotech, IP and commercialisation. Contact tyler.cheng@alumni.ust.hk.")}</p>
            <p class="founder-links"><a class="btn btn-dark" href="contact.html">{T(region, "聯絡", "联络", "Contact")}</a></p>
          </div>
        </div>
      </div>
    </section>
    {photo("lab-workspace.jpg")}
  </main>'''
    return page_shell(region=region, title="Founder · Nanotech Innovation", description="Founder", location="region", nav_current="founder", main=main)


def build_gateway() -> str:
    cards = []
    blurbs = {
        "us": ("Most polished desk", "版式最嚴謹", "版式最严谨"),
        "hk": ("Classic Nanotech layout", "沿用經典首頁結構", "沿用经典首页结构"),
        "cn": ("Timeline + stacked services", "時間軸＋條列業務", "时间轴＋条列业务"),
        "au": ("Programme card rhythm", "課程卡片節奏", "课程卡片节奏"),
        "sea": ("BTRDCC bridge + intensives", "BTRDCC 銜接＋密集課", "BTRDCC 衔接＋密集课"),
    }
    for code, hant, hans, en, short in REGIONS:
        cards.append(
            f'''<a class="region-card" href="{code}/index.html" data-region-link="{code}">
            <span class="region-code">{short}</span>
            <h3><span class="zh-hant">{hant}</span><span class="zh-hans">{hans}</span><span class="en">{en}</span></h3>
            <p class="zh-hant">{blurbs[code][1]}</p>
            <p class="zh-hans">{blurbs[code][2]}</p>
            <p class="en">{blurbs[code][0]}</p>
            <span class="region-cta"><span class="zh-hant">進入 →</span><span class="zh-hans">进入 →</span><span class="en">Enter →</span></span>
          </a>'''
        )
    main = f'''  <main>
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('assets/media/lab-glassware.jpg')"></div>
      <div class="container">
        <h1><span class="zh-hant">選擇地區站</span><span class="zh-hans">选择地区站</span><span class="en">Choose a regional site</span></h1>
        <p><span class="zh-hant">五個地區各有內容與版式。美國、澳洲、東南亞為英文站；中國（內地）為簡體站；香港為繁／简／英。</span><span class="zh-hans">五个地区各有内容与版式。美国、澳洲、东南亚为英文站；中国（内地）为简体站；香港为繁／简／英。</span><span class="en">Five desks with distinct layouts. US, Australia and Southeast Asia are English-only; mainland China is Simplified Chinese only; Hong Kong is 繁／简／EN.</span></p>
        {region_bar(None, location="shared")}
      </div>
    </section>
    <p class="container" data-region-resume hidden style="padding-top:1.25rem"><span class="zh-hant">繼續上次地區：</span><span class="zh-hans">继续上次地区：</span><span class="en">Continue: </span><a href="us/index.html">Open</a></p>
    <section class="section"><div class="container"><div class="region-grid cols-5 reveal">{chr(10).join(cards)}</div></div></section>
    {photo("city-skyline.jpg", root=True)}
  </main>'''
    return page_shell(region=None, title="Nanotech Innovation · Regions", description="Choose a regional site", location="shared", nav_current="home", main=main)


def redirect_html(target: str) -> str:
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8" /><meta http-equiv="refresh" content="0;url={target}" /><script>location.replace("{target}");</script><title>Redirect</title></head><body><a href="{target}">Continue</a></body></html>'''


def main() -> None:
    builders = {"hk": home_hk, "us": home_us, "cn": home_cn, "au": home_au, "sea": home_sea}
    for code, *_ in REGIONS:
        d = ROOT / code
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(builders[code](), encoding="utf-8")
        (d / "about.html").write_text(build_about(code), encoding="utf-8")
        (d / "services.html").write_text(build_services(code), encoding="utf-8")
        (d / "stem.html").write_text(build_stem(code), encoding="utf-8")
        (d / "contact.html").write_text(build_contact(code), encoding="utf-8")
        (d / "founder.html").write_text(build_founder(code), encoding="utf-8")
        print("wrote", code)
    (ROOT / "index.html").write_text(build_gateway(), encoding="utf-8")
    (ROOT / "stem-education.html").write_text(redirect_html("index.html"), encoding="utf-8")
    for old, new in [
        ("stem-education-us.html", "us/stem.html"),
        ("stem-education-hk.html", "hk/stem.html"),
        ("stem-education-cn.html", "cn/stem.html"),
        ("stem-education-au.html", "au/stem.html"),
    ]:
        (ROOT / old).write_text(redirect_html(new), encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
