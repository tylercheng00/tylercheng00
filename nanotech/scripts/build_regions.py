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
        # Primary nav: NO STEM (education via footer / services)
        links = "\n        ".join(
            [
                nav_item("about.html", "關於我們", "关于我们", "About", "about"),
                nav_item("founder.html", "創辦人", "创办人", "Founder", "founder"),
                nav_item("services.html", "業務", "业务", "Services", "services"),
                nav_item("case-study.html", "案例", "案例", "Case study", "case"),
                nav_item("../insights.html", "洞察", "洞察", "Insights", "insights"),
                nav_item("../patents.html", "知識產權", "知识产权", "IP", "ip"),
                nav_item("../monitor.html?lang=en", "監測", "监测", "Monitor", "monitor"),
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
                nav_item("monitor.html?lang=en", "監測", "监测", "Monitor", "monitor"),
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
        stem_footer = f'<a href="stem.html">{T(region, "教育合作", "教育合作", "Education")}</a>'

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
          <small>{T(region or "hk", "生物科技 · 知識產權", "生物科技 · 知识产权", "Biotech · Intellectual property")}</small>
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
          <p>{T(region or "hk", "生物科技與知識產權平台。聯絡：tyler.cheng@alumni.ust.hk", "生物科技与知识产权平台。联络：tyler.cheng@alumni.ust.hk", "A biotech and intellectual-property platform. Contact: tyler.cheng@alumni.ust.hk")}</p>
        </div>
        <div class="footer-col">
          <h4>{T(region or "hk", "地區站", "地区站", "Regional sites")}</h4>
          {footer_regions}
        </div>
        <div class="footer-col">
          <h4>{T(region or "hk", "業務與工具", "业务与工具", "Work &amp; tools")}</h4>
          <a href="{p}insights.html">{T(region or "hk", "生物科技洞察", "生物科技洞察", "Biotech Insights")}</a>
          <a href="{p}patents.html">{T(region or "hk", "專利申請協助", "专利申请协助", "Patent support")}</a>
          <a href="{p}chemical-testing.html">{T(region or "hk", "化學檢測", "化学检测", "Chemical testing")}</a>
          <a href="{p}gene-testing.html">{T(region or "hk", "基因檢測服務", "基因检测服务", "Gene testing")}</a>
          <a href="{p}monitor.html?lang=en">{T(region or "hk", "健康監測台", "健康监测台", "Health monitor")}</a>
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
    """Hong Kong desk: market, GBA, Science Park — STEM demoted."""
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
        <p class="hero-headline">{T(r, "在科學園與大灣區節奏裡，把技術做成可談、可試、可進場的市場路徑。", "在科学园与大湾区节奏里，把技术做成可谈、可试、可进场的市场路径。", "Turning technology into negotiable, trialable market pathways — in step with Science Park and the Greater Bay Area.")}</p>
        <p class="hero-lead">{T(r, "對齊香港科技園、InnoHK 與粵港澳合作語境：產品定位、通路與知識產權節奏先行。", "对齐香港科技园、InnoHK 与粤港澳合作语境：产品定位、通路与知识产权节奏先行。", "Aligned with Hong Kong Science Park, InnoHK and GBA partnership language — product positioning, channels and IP cadence first.")}</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="services.html">{T(r, "了解業務", "了解业务", "Our services")}</a>
          <a class="btn btn-ghost" href="case-study.html">{T(r, "查看案例", "查看案例", "Case study")}</a>
          <a class="btn btn-ghost" href="contact.html">{T(r, "聯絡我們", "联系我们", "Contact")}</a>
        </div>
      </div>
    </section>
    <section class="section section-dark">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label">{T(r, "本地情境", "本地情境", "Local context")}</span>
          <h2 class="section-title">{T(r, "市場、科學園與大灣區通道", "市场、科学园与大湾区通道", "Market, Science Park and GBA access")}</h2>
          <p class="section-lead">{T(r, "香港匯聚國際資金、專業服務與科技園／InnoHK 生態，同時面對大灣區合規差異、產品聲稱邊界與通路碎片化。我們協助把科研成果寫成買家、園區夥伴與合資方可執行的範圍。", "香港汇聚国际资金、专业服务与科技园／InnoHK 生态，同时面对大湾区合规差异、产品声称边界与通路碎片化。我们协助把科研成果写成买家、园区伙伴与合资方可执行的范围。", "Hong Kong concentrates international capital, professional services and the Science Park / InnoHK ecosystem — while GBA compliance differences, claim boundaries and fragmented channels remain. We help turn research into scopes buyers, park partners and JV counterparts can execute.")}</p>
        </div>
        <div class="home-grid reveal">
          <a class="home-tile" href="about.html"><div class="tile-num">01</div><h3>{T(r, "科學園與政策語境", "科学园与政策语境", "Science Park &amp; policy context")}</h3><p>{T(r, "對齊園區孵化、試點與合作條款的語言，避免技術故事與進場文件脫節。", "对齐园区孵化、试点与合作条款的语言，避免技术故事与进场文件脱节。", "Match park incubation, pilot and partnership language so the tech story and entry packs stay aligned.")}</p></a>
          <a class="home-tile" href="services.html"><div class="tile-num">02</div><h3>{T(r, "大灣區市場包裝", "大湾区市场包装", "GBA market packaging")}</h3><p>{T(r, "產品敘事、標示與聲稱邊界寫清楚，方便港、深、穗等節點對接。", "产品叙事、标示与声称边界写清楚，方便港、深、穗等节点对接。", "Clear product narrative, labelling and claim boundaries for Hong Kong–Shenzhen–Guangzhou nodes.")}</p></a>
          <a class="home-tile" href="../patents.html"><div class="tile-num">03</div><h3>{T(r, "知識產權節奏", "知识产权节奏", "IP cadence")}</h3><p>{T(r, "交底整理與申請節奏，與專利代理人協同——不作授權結果承諾。", "交底整理与申请节奏，与专利代理人协同——不作授权结果承诺。", "Disclosure organising and filing cadence with counsel — no grant promises.")}</p></a>
          <a class="home-tile" href="services.html"><div class="tile-num">04</div><h3>{T(r, "檢測與化學服務", "检测与化学服务", "Testing services")}</h3><p>{T(r, "基因與化學檢測專頁見業務範圍，對齊適用場景與合規邊界。", "基因与化学检测专页见业务范围，对齐适用场景与合规边界。", "Gene and chemical testing pages under Services — align use-cases and compliance boundaries.")}</p></a>
        </div>
      </div>
    </section>
    {photo("lab-microscope.jpg")}
    <section class="section">
      <div class="container split">
        <div class="reveal">
          <span class="section-label">{T(r, "我們如何幫忙", "我们如何帮忙", "How we help")}</span>
          <h2 class="section-title">{T(r, "市場對接＋產品落地", "市场对接＋产品落地", "Market access + product landing")}</h2>
          <p class="section-lead">{T(r, "技術轉移評估、專利申請協助、共同研發範圍書，以及面向香港市場與大灣區的產品敘事——先書面確認，再進場。", "技术转移评估、专利申请协助、共同研发范围书，以及面向香港市场与大湾区的产品叙事——先书面确认，再进场。", "Transfer assessments, patent-filing support, co-development scopes, and product narratives for the Hong Kong market and GBA — written first, then on-site.")}</p>
          <a class="btn btn-dark" href="services.html">{T(r, "查看業務範圍", "查看业务范围", "See services")}</a>
        </div>
        <div class="split-visual has-photo reveal">
          <img src="../assets/media/tyler-portrait.jpg" alt="鄭迪珉 Tyler Tik Man Cheng" style="object-position:center top" />
        </div>
      </div>
    </section>
    {photo("city-skyline.jpg")}
  </main>'''
    return page_shell(region="hk", title="納米科研技術有限公司 · 香港", description="香港站：市場、科學園與大灣區", location="region", nav_current="home", main=main)


def home_us() -> str:
    """US desk: domestic research, talent, frontier biotech — minimal Asia framing."""
    r = "us"
    main = f'''  <main class="layout-us">
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/biotech-lab.jpg')"></div>
      <div class="container">
        {region_bar("us", location="region")}
        <p class="section-label" style="color:var(--lilac)">United States</p>
        <h1 class="en">Nanotech Innovation Limited</h1>
        <p class="en" style="max-width:48ch;color:var(--purple-200)">Built around U.S. research programmes and talent — cell and gene therapy, AI-enabled discovery, multi-omics and quality systems that labs and biotechs already run.</p>
        <div class="hero-actions" style="margin-top:1.5rem">
          <a class="btn btn-primary" href="services.html">Services</a>
          <a class="btn btn-ghost" href="case-study.html">Case study</a>
          <a class="btn btn-ghost" href="contact.html">Contact</a>
        </div>
      </div>
    </section>
    <section class="section section-dark" style="padding-top:2rem">
      <div class="container">
        <div class="fact-strip reveal">
          <article><strong>Focus</strong><p>U.S. research &amp; talent programmes</p></article>
          <article><strong>Frontier themes</strong><p>Cell/gene · AI discovery · multi-omics</p></article>
          <article><strong>Email</strong><p>tyler.cheng@alumni.ust.hk</p></article>
        </div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label en">U.S. landscape</span>
          <h2 class="section-title en">Frontier biotech, domestic programmes</h2>
          <p class="section-lead en">American universities, national labs and coastal biotech clusters set the pace on modality science and translation talent. We scope collaborative R&amp;D, genetics partnerships, QC documentation and counsel-ready IP in that U.S. context — without framing this desk as a foreign branch network.</p>
        </div>
        <div class="service-blocks">
          <article class="service-block reveal"><div class="service-id">01</div><div><h2 class="en">Cell &amp; gene therapy programmes</h2><p class="en">Written scopes for academic and biotech teams working on vectors, editing, CMC readiness notes and ownership of early data packages.</p></div></article>
          <article class="service-block reveal"><div class="service-id">02</div><div><h2 class="en">AI-enabled discovery &amp; multi-omics</h2><p class="en">Partner briefs that connect computational pipelines, assay readouts and human interpretation — with clear limits on what models do and do not claim.</p></div></article>
          <article class="service-block reveal"><div class="service-id">03</div><div><h2 class="en">U.S. talent &amp; lab collaboration</h2><p class="en">Programme outlines for research staff, postdocs and industry scientists — roles, milestones and safety duties listed before kickoff.</p></div></article>
          <article class="service-block reveal"><div class="service-id">04</div><div><h2 class="en">Genetics, QC &amp; IP with counsel</h2><p class="en">Gene-testing framing (non-diagnostic), chemical/QC documentation pathways, and disclosure cadence coordinated with patent counsel — no grant promises; FTO deferred to counsel.</p></div></article>
        </div>
      </div>
    </section>
    {photo("science-research.jpg")}
    <section class="section section-alt">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label en">Frontier themes</span>
          <h2 class="section-title en">What U.S. partners are advancing</h2>
        </div>
        <ul class="insight-list">
          <li class="insight-item reveal"><div class="insight-meta">Modality</div><h3 class="en">Cell, gene and RNA platforms</h3><p class="en">From editing and delivery chemistry to analytical characterisation — programme language that matches U.S. lab and CMC practice.</p></li>
          <li class="insight-item reveal"><div class="insight-meta">Computation</div><h3 class="en">AI for target and molecule triage</h3><p class="en">Scope notes for model-assisted screening with human review gates — not autonomous clinical decisions.</p></li>
          <li class="insight-item reveal"><div class="insight-meta">Evidence</div><h3 class="en">Multi-omics and liquid biopsy methods</h3><p class="en">Partner education on assay families and report boundaries; suitability still sits with qualified clinicians where health decisions arise.</p></li>
        </ul>
      </div>
    </section>
    <section class="section">
      <div class="container split">
        <div class="reveal">
          <span class="section-label en">Next step</span>
          <h2 class="section-title en">Send a one-page U.S. research brief</h2>
          <p class="section-lead en">Subject “US”, organisation, and whether you need R&amp;D, genetics, QC or patent support.</p>
          <a class="btn btn-dark" href="mailto:tyler.cheng@alumni.ust.hk?subject=%5BNanotech%5D%20US">tyler.cheng@alumni.ust.hk</a>
        </div>
        <div class="split-visual has-photo reveal">
          <img src="../assets/media/collab-research.jpg" alt="" />
        </div>
      </div>
    </section>
  </main>'''
    return page_shell(region="us", title="Nanotech Innovation · United States", description="US desk — domestic research, talent and frontier biotech", location="region", nav_current="home", main=main)


def home_cn() -> str:
    """Mainland: R&D + market; policy color (GBA, NMPA context); Simplified only."""
    r = "cn"
    main = f'''  <main class="layout-cn">
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/lab-workspace.jpg')"></div>
      <div class="container">
        {region_bar("cn", location="region")}
        <h1 class="zh-hans">纳米科研技术有限公司</h1>
        <p class="zh-hans">内地站面向研发落地与市场路径：对齐粤港澳大湾区产业节奏与药械／生物制品进场讨论，与康纳科研技术（广州）有限公司协同原型与工艺。</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label zh-hans">政策与产业语境</span>
          <h2 class="section-title zh-hans">创新要快，注册与市场语言也要齐</h2>
          <p class="section-lead zh-hans">在生物医药与新材料加速的背景下，课题组与企业常同时面对工艺放大、检测证据、知识产权节奏，以及面向监管与渠道的产品表述边界。我们协助把研发结果写成可谈判、可试产的范围书。</p>
        </div>
        <div class="timeline reveal" style="max-width:40rem">
          <div class="timeline-item"><strong class="zh-hans">1 · 大湾区与广州节点</strong><p class="zh-hans">依托广州附属公司推进共研与工艺讨论，服务高校课题组与产业创新部门。</p></div>
          <div class="timeline-item"><strong class="zh-hans">2 · 证据与品控</strong><p class="zh-hans">化学检测与质量控制文件若不同步，下游买家与合规沟通成本陡增——先书面对齐方法与交付边界。</p></div>
          <div class="timeline-item"><strong class="zh-hans">3 · 市场路径</strong><p class="zh-hans">技术转让评估与产品叙事，服务内地市场对接；跨境合约另行书面确认。</p></div>
        </div>
      </div>
    </section>
    {photo("lab-microscope.jpg")}
    <section class="section section-alt">
      <div class="container service-blocks">
        <article class="service-block reveal"><div class="service-id">01</div><div><h2 class="zh-hans">共同研发</h2><p class="zh-hans">与康纳科研技术（广州）有限公司对齐原型、工艺与权属笔记。</p></div></article>
        <article class="service-block reveal"><div class="service-id">02</div><div><h2 class="zh-hans">市场路径包装</h2><p class="zh-hans">技术转让评估、产品叙事与合作问题清单，服务内地与大湾区对接。</p></div></article>
        <article class="service-block reveal"><div class="service-id">03</div><div><h2 class="zh-hans">专利申请协助</h2><p class="zh-hans">交底整理与辖区节奏，协同专利代理人；不作授权承诺，全球自由实施意见交由律师。</p></div></article>
        <article class="service-block reveal"><div class="service-id">04</div><div><h2 class="zh-hans">化学与基因检测</h2><p class="zh-hans">为研发与合作场景对齐检测范围、流程与合规边界——不作未核实临床宣称。</p></div></article>
      </div>
    </section>
    {photo("collab-research.jpg")}
    <section class="section section-dark">
      <div class="container reveal">
        <h2 class="section-title zh-hans">联络</h2>
        <p class="section-lead zh-hans">主旨注明「中国内地」、单位名称与希望的业务线。tyler.cheng@alumni.ust.hk</p>
        <a class="btn btn-primary" href="contact.html">填写联络表</a>
      </div>
    </section>
  </main>'''
    return page_shell(region="cn", title="纳米科研技术有限公司 · 中国（内地）", description="内地站：研发落地与市场路径", location="region", nav_current="home", main=main)


def home_au() -> str:
    """Australia desk: TGA, MRFF/CSIRO-aware market & research packaging."""
    r = "au"
    main = f'''  <main class="layout-au">
    <section class="hero" style="min-height:70vh">
      <div class="hero-bg" aria-hidden="true"></div>
      <div class="hero-photo" aria-hidden="true" style="background-image:url('../assets/media/lab-microscope.jpg')"></div>
      <div class="container hero-content">
        {region_bar("au", location="region")}
        <h1 class="hero-brand en">Nanotech Innovation Limited</h1>
        <p class="hero-headline en">Australian biotech and medtech pathways — TGA-aware product language, research commercialisation packs, and written scopes before kickoff.</p>
        <p class="hero-lead en">Strong university and CSIRO-linked research culture, with careful claims discipline under Australian regulation.</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="services.html">Services</a>
          <a class="btn btn-ghost" href="contact.html">Contact</a>
        </div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label en">Local landscape</span>
          <h2 class="section-title en">Research strength, careful market entry</h2>
        </div>
        <ul class="insight-list">
          <li class="insight-item reveal"><div class="insight-meta">Policy</div><h3 class="en">MRFF and translation programmes</h3><p class="en">Australian medical research and commercialisation funding expects clear milestones, evidence plans and partner roles — we help write those packs.</p></li>
          <li class="insight-item reveal"><div class="insight-meta">Regulation</div><h3 class="en">TGA-aware claims language</h3><p class="en">Product stories need disciplined therapeutic and advertising boundaries; we flag limits early without inventing clinical claims.</p></li>
          <li class="insight-item reveal"><div class="insight-meta">What we bring</div><h3 class="en">Transfer, IP and testing support</h3><p class="en">Assessment outlines, counsel-coordinated patent support, and chemical / gene-testing enquiries so evidence sits beside the commercial conversation.</p></li>
        </ul>
      </div>
    </section>
    {photo("science-research.jpg")}
    <section class="section section-alt">
      <div class="container split">
        <div class="split-visual has-photo reveal"><img src="../assets/media/lab-workspace.jpg" alt="" /></div>
        <div class="reveal">
          <span class="section-label en">Next step</span>
          <h2 class="section-title en">Email an Australian programme brief</h2>
          <p class="section-lead en">Subject “Australia”, organisation, and whether you need transfer, IP or testing support. tyler.cheng@alumni.ust.hk</p>
          <a class="btn btn-dark" href="about.html">About</a>
        </div>
      </div>
    </section>
  </main>'''
    return page_shell(region="au", title="Nanotech Innovation · Australia", description="Australian desk — TGA-aware market and research packaging", location="region", nav_current="home", main=main)


def home_sea() -> str:
    """SEA desk: ASEAN bioeconomy / regulatory fragmentation; BTRDCC optional."""
    r = "sea"
    main = f'''  <main class="layout-sea">
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/collab-research.jpg')"></div>
      <div class="container">
        {region_bar("sea", location="region")}
        <h1 class="en">Nanotech Innovation · Southeast Asia</h1>
        <p class="en" style="max-width:48ch;color:var(--purple-200)">ASEAN bioeconomy and healthcare markets grow under country-specific regulators — English-first partner intros, written scopes, and an optional BTRDCC link in Nusantara when Indonesia R&amp;D consultation helps.</p>
        <div class="hero-actions" style="margin-top:1.25rem">
          <a class="btn btn-primary" href="services.html">Services</a>
          <a class="btn btn-ghost" href="../btrdcc.html">BTRDCC</a>
        </div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label en">Regional landscape</span>
          <h2 class="section-title en">One region, many rulebooks</h2>
          <p class="section-lead en">National medicines agencies, import pathways and digital-health rules differ across ASEAN. Teams need a commercial narrative that still respects each country’s claims, data and logistics reality.</p>
        </div>
        <div class="region-grid reveal">
          <a class="region-card" href="services.html"><span class="region-code">MARKET</span><h3 class="en">Country-aware partner scoping</h3><p class="en">Who to talk to, what to send first, and what stays out of the first meeting — travel and materials listed up front.</p><span class="region-cta">See services →</span></a>
          <a class="region-card" href="../btrdcc.html"><span class="region-code">ID</span><h3 class="en">BTRDCC · Nusantara</h3><p class="en">Optional AI × biotech consultation when Indonesian or regional research questions sit beside the market brief.</p><span class="region-cta">Open BTRDCC →</span></a>
        </div>
      </div>
    </section>
    {photo("biotech-lab.jpg")}
    <section class="section section-dark">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label en">How we help</span>
          <h2 class="section-title en">Market first — evidence when needed</h2>
        </div>
        <div class="flow-track reveal">
          <div class="flow-step"><span class="n">01</span><h3 class="en">Market brief</h3><p class="en">Country focus, buyer type, claims boundaries.</p></div>
          <div class="flow-step"><span class="n">02</span><h3 class="en">Transfer / IP pack</h3><p class="en">Assessment outline and counsel-coordinated filing checklist.</p></div>
          <div class="flow-step"><span class="n">03</span><h3 class="en">Testing enquiries</h3><p class="en">Chemical or gene-testing fit — compliance boundaries stated.</p></div>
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
    return page_shell(region="sea", title="Nanotech Innovation · Southeast Asia", description="SEA desk — ASEAN market and regulatory pathways", location="region", nav_current="home", main=main)


def build_about(region: str) -> str:
    titles = {
        "us": ("About · US", "US context — R&D, genetics, QC"),
        "hk": ("關於我們 · 香港", "香港情境：市場與產品"),
        "cn": ("关于我们 · 中国（内地）", "内地情境：研发与市场"),
        "au": ("About · Australia", "Australian market pathways"),
        "sea": ("About · Southeast Asia", "ASEAN market pathways"),
    }
    # Situation / pain / help — not blunt org-chart capability labels
    desk = {
        "us": {
            "label": T("us", "", "", "United States"),
            "h2": T("us", "", "", "U.S. research programmes and talent first"),
            "lead": T(
                "us", "", "",
                "This desk is written for American universities, national-lab collaborators and biotech teams advancing cell/gene modalities, AI-assisted discovery and multi-omics. We emphasise domestic programme scopes, talent roles and quality systems — not a foreign-branch narrative.",
            ),
            "pain_h": T("us", "", "", "What slows U.S. programmes"),
            "pain": T(
                "us", "", "",
                "Ambiguous ownership in early collaborations; assay or product claims that outrun evidence; IP steps started without a filing plan; QC documentation that arrives after a failed transfer. Global FTO stays with counsel.",
            ),
            "help_h": T("us", "", "", "How Nanotech shows up"),
            "help": T(
                "us", "", "",
                "English written scopes for collaborative R&amp;D and U.S. talent programmes, genetics and chemical-testing enquiries with clear non-diagnostic boundaries, QC documentation pathways, and patent-filing support coordinated with counsel — never grant promises.",
            ),
        },
        "hk": {
            "label": T("hk", "香港", "香港", "Hong Kong"),
            "h2": T("hk", "科學園、市場與大灣區通道", "科学园、市场与大湾区通道", "Science Park, market and GBA access"),
            "lead": T(
                "hk",
                "香港匯聚國際資金、專業服務與科技園／InnoHK 生態，並連接粵港澳大灣區產業節奏。本地夥伴常同時面對：產品聲稱邊界、園區合作條款語言，以及技術故事難以寫成買家可執行的範圍。",
                "香港汇聚国际资金、专业服务与科技园／InnoHK 生态，并连接粤港澳大湾区产业节奏。本地伙伴常同时面对：产品声称边界、园区合作条款语言，以及技术故事难以写成买家可执行的范围。",
                "Hong Kong concentrates international capital, professional services and the Science Park / InnoHK ecosystem, linked to Greater Bay Area industry tempo. Partners often face claim boundaries, park partnership language, and technology stories that are hard to turn into buyer-ready scope.",
            ),
            "pain_h": T("hk", "常見風險", "常见风险", "Common risks"),
            "pain": T(
                "hk",
                "過早對外聲稱功效；進場文件與園區／渠道要求不一致；知識產權節奏落後於商業談判。",
                "过早对外声称功效；进场文件与园区／渠道要求不一致；知识产权节奏落后于商业谈判。",
                "Claims published too early; entry packs that diverge from park or channel requirements; IP cadence lagging commercial talks.",
            ),
            "help_h": T("hk", "我們如何幫忙", "我们如何帮忙", "How we help"),
            "help": T(
                "hk",
                "以市場與產品為軸：技術轉移評估、大灣區產品敘事、專利申請協助（協同代理人），以及檢測服務查詢。",
                "以市场与产品为轴：技术转让评估、大湾区产品叙事、专利申请协助（协同代理人），以及检测服务查询。",
                "Market and product first: transfer assessment, GBA product narrative, patent-filing support with counsel, and testing enquiries.",
            ),
        },
        "cn": {
            "label": T("cn", "", "中国（内地）", ""),
            "h2": T("cn", "", "研发要快，市场与合规语言也要齐", ""),
            "lead": T(
                "cn", "",
                "内地创新活跃，广州及粤港澳大湾区具备工艺与供应链优势。合作卡点往往出在：研发证据、检测与质量控制未同步，以及技术优势未能翻译成可谈判的市场包。",
                "",
            ),
            "pain_h": T("cn", "", "痛点与风险", ""),
            "pain": T(
                "cn", "",
                "工艺放大缺少书面验收；化学／基因检测边界不清；专利交底滞后；合作主体与权属表述含糊。",
                "",
            ),
            "help_h": T("cn", "", "我们如何衔接", ""),
            "help": T(
                "cn", "",
                "研发＋市场双线：与康纳科研技术（广州）有限公司协同共研与工艺；技术转让与产品包装书面确认；专利申请协助交由代理人出具法律意见。",
                "",
            ),
        },
        "au": {
            "label": T("au", "", "", "Australia"),
            "h2": T("au", "", "", "Strong science under careful Australian rules"),
            "lead": T(
                "au", "", "",
                "Australian teams bring university and CSIRO-linked research strength plus TGA-aware instincts. The practical gap is often turning that science into commercialisation packs with clear claims boundaries and milestone language funders expect.",
            ),
            "pain_h": T("au", "", "", "What gets in the way"),
            "pain": T(
                "au", "", "",
                "Diligence cycles; labelling language that outruns evidence; IP and testing left until after a failed pitch; programme briefs without roles and acceptance criteria.",
            ),
            "help_h": T("au", "", "", "How we help"),
            "help": T(
                "au", "", "",
                "Market and research packaging: transfer assessments, counsel-coordinated patent support, and chemical / gene-testing enquiries so evidence sits beside the commercial conversation. Education remains available via the education page — not the hero of this desk.",
            ),
        },
        "sea": {
            "label": T("sea", "", "", "Southeast Asia"),
            "h2": T("sea", "", "", "ASEAN bioeconomy, country by country"),
            "lead": T(
                "sea", "", "",
                "ASEAN growth is real and uneven. National regulators, import pathways and buyer expectations differ; a single English brief still needs country-aware boundaries.",
            ),
            "pain_h": T("sea", "", "", "Friction we see"),
            "pain": T(
                "sea", "", "",
                "Fragmented counterparties; over-broad health claims; unclear logistics for samples or finished goods; research talks that never connect to a market next step.",
            ),
            "help_h": T("sea", "", "", "How we help"),
            "help": T(
                "sea", "", "",
                "Market-first scoping, optional BTRDCC bridge in Nusantara when Indonesia R&amp;D consultation helps, plus IP checklists and testing enquiries with compliance boundaries stated.",
            ),
        },
    }[region]
    img = {"us": "biotech-lab.jpg", "hk": "city-skyline.jpg", "cn": "lab-workspace.jpg", "au": "science-research.jpg", "sea": "collab-research.jpg"}[region]
    main = f'''  <main>
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/{img}')"></div>
      <div class="container">
        {region_bar(region, location="region")}
        <h1>{T(region, "關於我們", "关于我们", "About")}</h1>
        <p>{T(region, "納米科研技術有限公司及相關實體概覽。電郵 tyler.cheng@alumni.ust.hk。", "纳米科研技术有限公司及相关实体概览。电邮 tyler.cheng@alumni.ust.hk。", "Overview of Nanotech Innovation Limited and related entities. Email tyler.cheng@alumni.ust.hk.")}</p>
      </div>
    </section>
    <section class="section">
      <div class="container split">
        <div class="reveal">
          <span class="section-label">{desk["label"]}</span>
          <h2 class="section-title">{desk["h2"]}</h2>
          <p class="section-lead">{desk["lead"]}</p>
        </div>
        <div class="split-visual has-photo reveal"><img src="../assets/media/{img}" alt="" /></div>
      </div>
    </section>
    <section class="section section-alt">
      <div class="container">
        <div class="service-blocks">
          <article class="service-block reveal"><div class="service-id">01</div><div><h2>{desk["pain_h"]}</h2><p>{desk["pain"]}</p></div></article>
          <article class="service-block reveal"><div class="service-id">02</div><div><h2>{desk["help_h"]}</h2><p>{desk["help"]}</p></div></article>
        </div>
      </div>
    </section>
    {photo("lab-glassware.jpg")}
    <section class="section">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label">{T(region, "集團", "集团", "Group")}</span>
          <h2 class="section-title">{T(region, "相關實體", "相关实体", "Related entities")}</h2>
          <p class="section-lead">{T(region, "下列為相關實體名稱與註冊地，不作「總部／分公司職能目錄」。各地內容以該地區站為準。", "下列为相关实体名称与注册地，不作「总部／分公司职能目录」。各地内容以该地区站为准。", "Entity names and registration places only — not a headquarters / branch function directory. Regional site copy is authoritative for each desk.")}</p>
        </div>
        <div class="org-chart reveal">
          <div class="org-parent"><span class="org-name">Tyler, Inc</span></div>
          <ul class="org-children">
            <li><span class="org-name">Nanotech Innovation Limited</span><span class="org-meta">{T(region, "註冊於香港", "注册于香港", "Registered in Hong Kong")}</span></li>
            <li><span class="org-name">Nanotech Innovation (Guangzhou) Limited</span><span class="org-meta">{T(region, "康納科研技術（廣州）有限公司", "康纳科研技术（广州）有限公司", "Nanotech Innovation (Guangzhou) Limited")}</span></li>
            <li><span class="org-name">BTRDCC</span><span class="org-meta">Nusantara</span></li>
            <li><span class="org-name">Cosmaire, Inc</span><span class="org-meta">{T(region, "美國相關實體", "美国相关实体", "Related U.S. entity")}</span></li>
          </ul>
        </div>
      </div>
    </section>
  </main>'''
    return page_shell(region=region, title=titles[region][0], description=titles[region][1], location="region", nav_current="about", main=main)


def build_services(region: str) -> str:
    # (num, title_hant, title_hans, title_en, body_hant, body_hans, body_en, href_or_None)
    blocks = {
        "us": [
            ("01", "", "", "Collaborative R&D", "", "", "Prototype and process discussions for U.S. lab and biotech programmes — ownership and safety duties in writing.", None),
            ("02", "", "", "Patent application support", "", "", "Disclosure organising and filing cadence with counsel — no grant promises; FTO deferred to counsel.", "../patents.html"),
            ("03", "", "", "Chemical testing", "", "", "Method and specification pathways for materials and process QC — scope confirmed before samples move.", "../chemical-testing.html"),
            ("04", "", "", "Gene testing services", "", "", "Educational, consumer and partner framing with non-diagnostic / not-medical-advice boundaries where appropriate.", "../gene-testing.html"),
            ("05", "", "", "Technology transfer pack", "", "", "Assessment outline, partner questions and next-step options for U.S. programmes.", "../technology-transfer.html"),
        ],
        "hk": [
            ("01", "技術轉移與產品包裝", "技术转让与产品包装", "Transfer &amp; product packaging", "評估範圍、產品敘事與下一步選項，服務香港與大灣區市場對接。", "评估范围、产品叙事与下一步选项，服务香港与大湾区市场对接。", "Assessment, product narrative and next steps for Hong Kong and GBA market talks.", "../technology-transfer.html"),
            ("02", "專利申請協助", "专利申请协助", "Patent application support", "交底整理與司法管轄區節奏，與專利代理人協同；不作授權結果承諾。", "交底整理与辖区节奏，与专利代理人协同；不作授权结果承诺。", "Disclosure organising and filing cadence with counsel — no grant promises.", "../patents.html"),
            ("03", "化學檢測", "化学检测", "Chemical testing", "為研發與品控對齊檢測範圍、方法與交付邊界。", "为研发与品控对齐检测范围、方法与交付边界。", "Align testing scope, methods and deliverable boundaries for R&amp;D and QC.", "../chemical-testing.html"),
            ("04", "基因檢測服務", "基因检测服务", "Gene testing services", "面向教育／消費／合作場景的查詢與流程說明；不作診斷保證，不替代醫護判斷。", "面向教育／消费／合作场景的查询与流程说明；不作诊断保证，不替代医护判断。", "Education, consumer and partner enquiries — no diagnostic guarantees; not a substitute for clinicians.", "../gene-testing.html"),
            ("05", "共同研發", "共同研发", "Collaborative R&amp;D", "原型與工藝討論，權屬與安全職責寫清楚。", "原型与工艺讨论，权属与安全职责写清楚。", "Prototype and process talks with clear ownership and safety duties.", None),
        ],
        "cn": [
            ("01", "", "共同研发", "", "", "与康纳科研技术（广州）有限公司协同原型、工艺与权属笔记。", "", None),
            ("02", "", "市场路径与技术转让", "", "", "书面评估、产品叙事与合作问题清单，服务内地与大湾区对接。", "", "../technology-transfer.html"),
            ("03", "", "专利申请协助", "", "", "交底整理与辖区节奏，协同专利代理人；全球自由实施意见交由律师。", "", "../patents.html"),
            ("04", "", "化学检测", "", "", "为研发与质量控制对齐方法、规格与交付物边界。", "", "../chemical-testing.html"),
            ("05", "", "基因检测服务", "", "", "教育／消费／合作场景查询；明确非诊断、非医疗建议边界。", "", "../gene-testing.html"),
        ],
        "au": [
            ("01", "", "", "Australian market packaging", "", "", "TGA-aware briefs that turn research strength into commercialisation language with clear claim boundaries.", None),
            ("02", "", "", "Technology transfer pack", "", "", "Assessment outline and partner questions before kickoff.", "../technology-transfer.html"),
            ("03", "", "", "Patent application support", "", "", "Filing checklist support coordinated with counsel — no grant promises.", "../patents.html"),
            ("04", "", "", "Chemical testing", "", "", "Enquiry pathways so evidence can sit beside market talks; compliance boundaries stated.", "../chemical-testing.html"),
            ("05", "", "", "Gene testing services", "", "", "Education, consumer and partner framing — non-diagnostic / not medical advice where appropriate.", "../gene-testing.html"),
        ],
        "sea": [
            ("01", "", "", "Market &amp; partner intro", "", "", "Country-aware commercial brief; travel and materials listed up front.", None),
            ("02", "", "", "Optional BTRDCC bridge", "", "", "Nusantara consultation link when R&amp;D questions sit beside the market path.", "../btrdcc.html"),
            ("03", "", "", "Patent application support", "", "", "Jurisdiction checklist with counsel coordination — no grant promises.", "../patents.html"),
            ("04", "", "", "Chemical testing", "", "", "Fit assessment for chemical testing with clear compliance boundaries.", "../chemical-testing.html"),
            ("05", "", "", "Gene testing services", "", "", "Fit assessment for gene testing — non-diagnostic / not medical advice where appropriate.", "../gene-testing.html"),
        ],
    }[region]
    arts = []
    for row in blocks:
        num, th, ts, te, bh, bs, be, href = row
        if region in ("us", "au", "sea"):
            link = f'<p style="margin-top:1rem"><a class="btn btn-dark" href="{href}">Open</a></p>' if href else ""
            arts.append(f'<article class="service-block reveal"><div class="service-id">{num}</div><div><h2 class="en">{te}</h2><p class="en">{be}</p>{link}</div></article>')
        elif region == "cn":
            link = f'<p style="margin-top:1rem"><a class="btn btn-dark" href="{href}">查看专页</a></p>' if href else ""
            arts.append(f'<article class="service-block reveal"><div class="service-id">{num}</div><div><h2 class="zh-hans">{ts}</h2><p class="zh-hans">{bs}</p>{link}</div></article>')
        else:
            link = f'<p style="margin-top:1rem"><a class="btn btn-dark" href="{href}">{T("hk", "查看專頁", "查看专页", "Open page")}</a></p>' if href else ""
            arts.append(f'<article class="service-block reveal"><div class="service-id">{num}</div><div><h2>{T("hk", th, ts, te)}</h2><p>{T("hk", bh, bs, be)}</p>{link}</div></article>')
    stem_note = {
        "us": '<p class="en" style="margin-top:2rem;color:var(--ink-soft)">School education programmes remain available — see <a href="stem.html">Education</a> (not featured on the home page).</p>',
        "hk": f'<p style="margin-top:2rem;color:var(--ink-soft)">{T("hk", "學校教育合作詳見", "学校教育合作详见", "School education — see")} <a href="stem.html">{T("hk", "教育合作", "教育合作", "Education")}</a>{T("hk", "（首頁不作主推）。", "（首页不作主推）。", " (demoted on the home page).")}</p>',
        "cn": '<p class="zh-hans" style="margin-top:2rem;color:var(--ink-soft)">学校教育合作详见 <a href="stem.html">教育合作</a>（首页不作主推）。</p>',
        "au": '<p class="en" style="margin-top:2rem;color:var(--ink-soft)">School programmes — <a href="stem.html">Education</a> (available, not the desk focus).</p>',
        "sea": '<p class="en" style="margin-top:2rem;color:var(--ink-soft)">School intensives — <a href="stem.html">Education</a> (available on request).</p>',
    }[region]
    lead = {
        "us": '<p class="en section-lead">U.S. desk emphasis: domestic research programmes, talent collaboration, frontier modalities, genetics, QC and counsel-coordinated IP.</p>',
        "hk": f'<p class="section-lead">{T("hk", "香港站強調科學園／大灣區市場與產品落地，並銜接專利、化學檢測與基因檢測服務。", "香港站强调科学园／大湾区市场与产品落地，并衔接专利、化学检测与基因检测服务。", "Hong Kong desk emphasises Science Park / GBA market and product landing, with patent, chemical and gene testing services.")}</p>',
        "cn": '<p class="zh-hans section-lead">内地站强调研发落地与市场路径，并提供专利与检测服务专页。</p>',
        "au": '<p class="en section-lead">Australian desk emphasises TGA-aware market packaging, with transfer, IP and testing support.</p>',
        "sea": '<p class="en section-lead">SEA desk emphasises ASEAN market access under country-specific rules, with optional BTRDCC bridge and testing / IP support.</p>',
    }[region]
    main = f'''  <main>
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/science-research.jpg')"></div>
      <div class="container">
        {region_bar(region, location="region")}
        <h1>{T(region, "業務範圍", "业务范围", "Services")}</h1>
        {lead}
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
    """Education page — curriculum-aware per region; no school names."""
    # Per-region hero + curriculum framing
    frames = {
        "us": {
            "lead_hant": "", "lead_hans": "",
            "lead_en": "Aligned with U.S. high-school science pathways: AP science, college-application (Common App / CAS-style) profiles, research clubs and science-fair preparation. We do not name schools.",
            "sys_label": "Curriculum",
            "sys_h2": "How we map to U.S. pathways",
            "sys_lead": "Programmes are written for AP Biology / Chemistry / Physics readiness, extracurricular research portfolios, and college-application storytelling — not a one-size overseas template.",
            "sys_blocks": [
                ("AP &amp; lab skills", "Evidence, controls and lab notebooks that support AP-style investigations without inventing clinical claims."),
                ("College apps / CAS", "Help students turn projects into concrete examples for Common App activities, counselor notes and interview talking points."),
                ("Science fair &amp; clubs", "Question narrowing, poster readability and Q&amp;A drills for fair season and after-school clubs."),
            ],
            "events": [
                ("Spring · 1 day", "STEM Night station set", "Four timed stations mapped to NGSS-style practices: scale, filter build, materials choice, claim-vs-evidence."),
                ("Fall · 6–8 weeks", "After-school research club", "Weekly blocks with a mini-investigation aimed at AP / club portfolios."),
                ("Pre-fair · 3 weeks", "Science-fair sprint", "Hypothesis narrowing, controls, poster layout, judge Q&amp;A drills."),
                ("Admissions season · 2 hours", "College pathway clinic", "Lab support roles, research communication, undergrad prep and visit etiquette."),
            ],
            "career_h2": "From project to college pathway",
            "careers": [
                ("Lab support", "Checklists, PPE, recording, when to ask for help."),
                ("Science communication", "Posters, short talks, methods writing for AP and fair judges."),
                ("College applications", "Turn club work into concrete Common App / activity-list examples."),
                ("Visit etiquette", "Curious questions without confidential asks."),
            ],
            "book": "Include grade band (e.g. 9–12), AP subject if any, headcount, duration, venue. tyler.cheng@alumni.ust.hk",
        },
        "hk": {
            "lead_hant": "按香港學制設計：本地 DSE（中學文憑試）與國際課程（IB／A-level）分開說明。介紹可預訂活動與職涯規劃，不點名學校。",
            "lead_hans": "按香港学制设计：本地 DSE（中学文凭试）与国际课程（IB／A-level）分开说明。介绍可预订活动与生涯规划，不点名学校。",
            "lead_en": "Written for Hong Kong pathways: local DSE and international tracks (IB / A-level), described separately. Bookable events and career planning — we do not name schools.",
            "sys_label": "學制",
            "sys_h2": "本地 DSE 與國際課程（IB／A-level）",
            "sys_lead": "同一科學主題可按校本課時改寫：DSE 側重校本實驗與答題結構；IB／A-level 側重探究、IA／實驗報告與 CAS／課外延伸。",
            "sys_blocks": [
                (
                    "DSE · 本地課程", "DSE · 本地课程", "DSE · local curriculum",
                    "對齊科學／生物／化學實驗技能、數據處理與短答結構；可用於科學週與校本專題。",
                    "对齐科学／生物／化学实验技能、数据处理与短答结构；可用于科学周与校本专题。",
                    "Lab skills, data handling and short-answer structure for DSE science — usable in Science Week and school-based projects.",
                ),
                (
                    "IB", "IB", "IB",
                    "支援探究問題、IA 實驗設計與反思寫作；CAS 可把專題寫成服務／活動證據（不作學校代填）。",
                    "支援探究问题、IA 实验设计与反思写作；CAS 可把专题写成服务／活动证据（不作学校代填）。",
                    "Inquiry questions, IA experimental design and reflection writing; CAS can cite projects as activity evidence (we do not complete school forms).",
                ),
                (
                    "A-level", "A-level", "A-level",
                    "強化實驗規劃、不確定度與口試／展示練習，方便與大學預科銜接。",
                    "强化实验规划、不确定度与口试／展示练习，方便与大学预科衔接。",
                    "Stronger experiment planning, uncertainty talk and viva / showcase practice for pre-university pathways.",
                ),
            ],
            "events": [
                (
                    "科學週 · DSE", "校本科普站", "Science Week · DSE", "School-based science stations",
                    "DNA 抽取教學、紙上 PCR 流程、報告解讀角。不採集學生個人遺傳資料。",
                    "DNA 抽取教学、纸上 PCR 流程、报告解读角。不采集学生个人遗传资料。",
                    "DNA extraction teaching, paper PCR flow, report-reading corner. No collection of students’ personal genetic data.",
                ),
                (
                    "IB／A-level · 半天", "探究工作坊", "IB / A-level · half day", "Inquiry workshop",
                    "研究問題收斂、對照設計、IA／實驗報告大綱練習。",
                    "研究问题收敛、对照设计、IA／实验报告大纲练习。",
                    "Narrow the research question, design controls, outline IA / lab reports.",
                ),
                (
                    "學期 · 6–8 週", "放學後社團", "Term · 6–8 weeks", "After-school club",
                    "尺度練習、過濾挑戰、實驗日誌；可標註 DSE 或 IB 產出格式。",
                    "尺度练习、过滤挑战、实验日志；可标注 DSE 或 IB 产出格式。",
                    "Scale drills, filter challenges, lab journals — outputs tagged for DSE or IB formats.",
                ),
                (
                    "升學季 · 2 小時", "職涯與選科工作坊", "Admissions season · 2 hours", "Subject &amp; career workshop",
                    "實驗室支援、科研溝通、DSE 選科／IB 大學申請例子與參觀禮儀。",
                    "实验室支援、科研沟通、DSE 选科／IB 大学申请例子与参观礼仪。",
                    "Lab support, science communication, DSE subject choice / IB university-application examples, visit etiquette.",
                ),
            ],
            "career_h2": "從專題到 DSE／IB／A-level 下一步",
            "careers": [
                ("實驗室支援", "实验室支援", "Lab support", "核對清單、防護、紀錄與求助時機。", "核对清单、防护、记录与求助时机。", "Checklists, PPE, recording, when to ask for help."),
                ("科研溝通", "科研沟通", "Science communication", "海報、短講與清楚的方法描述。", "海报、短讲与清楚的方法描述。", "Posters, short talks, clear methods writing."),
                ("升學銜接", "升学衔接", "Further study", "把專題寫成 DSE 校本／IB CAS 或申請可用的具體例子。", "把专题写成 DSE 校本／IB CAS 或申请可用的具体例子。", "Turn projects into concrete DSE school-based / IB CAS or application examples."),
                ("參觀禮儀", "参观礼仪", "Visit etiquette", "提問有分寸，不問機密流程。", "提问有分寸，不问机密流程。", "Curious questions without confidential asks."),
            ],
            "book": "來信請寫課程（DSE／IB／A-level）、年級、人數、時長與場地。tyler.cheng@alumni.ust.hk",
        },
        "cn": {
            "lead_hant": "",
            "lead_hans": "按内地基础教育与高考升学语境设计：课标探究、创客与生涯规划可预订；不点名学校。",
            "lead_en": "",
            "sys_label": "学制",
            "sys_h2": "课标探究与高考衔接",
            "sys_lead": "活动可按初中／高中课标主题改写，并在毕业季对接高考志愿与高校实验相关表达——不作应试包过承诺。",
            "sys_blocks": [
                ("课标探究", "任务卡、证据墙与实验记录，对齐科学探究过程与表达。"),
                ("创客／课后", "阶段验收与展板，方便教研组存档。"),
                ("高考与升学季", "把专题写成可验证的学习经历例子，服务志愿与面试表达。"),
            ],
            "events": [
                ("科技节", "课标活动站", "任务卡接力、净水材料挑战、证据墙。"),
                ("课后 · 8–12 周", "创客学期", "两次阶段验收与走廊展板。"),
                ("备赛", "选题辅导", "可验证问题、对照设计、三分钟陈述。"),
                ("高考季／毕业季", "生涯与志愿课段", "实验助理方向、科普表达、高校衔接清单。"),
            ],
            "career_h2": "从专题到高考与高校衔接",
            "careers": [
                ("实验室支援", "核对清单、防护、记录与求助时机。"),
                ("科研沟通", "海报、短讲与清楚的方法描述。"),
                ("升学衔接", "把专题写成高考／面试可用的具体例子。"),
                ("参访礼仪", "提问有分寸，不问机密流程。"),
            ],
            "book": "来信请写学段（初中／高中）、人数、时长与场地。tyler.cheng@alumni.ust.hk",
        },
        "au": {
            "lead_hant": "", "lead_hans": "",
            "lead_en": "Mapped to the Australian Curriculum and senior secondary pathways (Years 7–12 / F–10 plus Years 11–12). Science Week and ATAR-aware project language — we do not name schools.",
            "sys_label": "Curriculum",
            "sys_h2": "Australian Curriculum &amp; senior years",
            "sys_lead": "Workshops cite Science / Design and Technologies outcomes where useful; Years 11–12 sessions can emphasise evidence talks and ATAR-adjacent study skills without coaching exam answers.",
            "sys_blocks": [
                ("Years 7–10", "Inquiry skills, materials tests and design briefs tagged to Australian Curriculum codes when partners request them."),
                ("Years 11–12", "Deeper method writing, uncertainty talk and pathway seminars for senior secondary."),
                ("Science Week", "Station carousels sized for national Science Week timetables."),
            ],
            "events": [
                ("Science Week", "Station carousel", "Design briefs and success criteria tagged to Science / Technologies."),
                ("Term day · Y7–10", "Future Materials day", "Material choice, simple tests, short design pitch."),
                ("Years 11–12", "Evidence &amp; pitch practice", "Scope, controls, limits — senior-ready talk structure."),
                ("Pathway seminar", "Career &amp; uni checklist", "Lab support roles, communication, university prep."),
            ],
            "career_h2": "From project to senior pathway",
            "careers": [
                ("Lab support", "Checklists, PPE, recording, when to ask for help."),
                ("Science communication", "Posters, short talks, clear methods writing."),
                ("Further study", "Turn club work into Year 11–12 examples."),
                ("Visit etiquette", "Curious questions without confidential asks."),
            ],
            "book": "Include year levels (e.g. Y8–10 or Y11–12), headcount, duration, venue. tyler.cheng@alumni.ust.hk",
        },
        "sea": {
            "lead_hant": "", "lead_hans": "",
            "lead_en": "English-first intensives for ASEAN schools on national curricula or international tracks (often Cambridge / IB). Country calendars and exam seasons differ — we lock the outline before travel.",
            "sys_label": "Curriculum",
            "sys_h2": "National and international tracks across ASEAN",
            "sys_lead": "Partners tell us whether the cohort follows a national syllabus or IB / Cambridge; we adjust investigation depth, report format and showcase timing accordingly.",
            "sys_blocks": [
                ("National syllabus cohorts", "Align builds and evidence talks to local science topics and term dates."),
                ("IB / Cambridge", "Inquiry framing, lab-report structure and optional CAS / enrichment evidence."),
                ("Holiday intensives", "3–5 day blocks with morning builds and afternoon talks."),
            ],
            "events": [
                ("Holiday", "3–5 day intensive", "Morning builds, afternoon talks, closing showcase."),
                ("Term", "Club season", "Project weeks plus a pathway Friday."),
                ("Outreach", "Campus visit module", "Pre-visit brief, question cards, reflection sheet."),
                ("Clinic", "Career pathway clinic", "From clubs to lab support and further study."),
            ],
            "career_h2": "From project to next steps",
            "careers": [
                ("Lab support", "Checklists, PPE, recording, when to ask for help."),
                ("Science communication", "Posters, short talks, clear methods writing."),
                ("Further study", "Turn club work into concrete examples."),
                ("Visit etiquette", "Curious questions without confidential asks."),
            ],
            "book": "Include country, curriculum track (national / IB / Cambridge), year levels, headcount, duration, venue. tyler.cheng@alumni.ust.hk",
        },
    }[region]
    f = frames

    if region in ("us", "au", "sea"):
        ev = [
            f'<li class="insight-item reveal"><div class="insight-meta">{meta}</div><h3 class="en">{title}</h3><p class="en">{body}</p></li>'
            for meta, title, body in f["events"]
        ]
        sys_blocks = "".join(f'<div><h3 class="en">{t}</h3><p class="en">{b}</p></div>' for t, b in f["sys_blocks"])
        careers = "".join(f'<div><h3 class="en">{t}</h3><p class="en">{b}</p></div>' for t, b in f["careers"])
        sys_section = f'''
        <div class="section-head reveal">
          <span class="section-label en">{f["sys_label"]}</span>
          <h2 class="section-title en">{f["sys_h2"]}</h2>
          <p class="section-lead en">{f["sys_lead"]}</p>
        </div>
        <div class="career-grid reveal">{sys_blocks}</div>'''
        career_section = f'''
        <div class="section-head reveal">
          <span class="section-label en">Careers</span>
          <h2 class="section-title en">{f["career_h2"]}</h2>
        </div>
        <div class="career-grid reveal">{careers}</div>'''
        hero_p = f'<p class="en">{f["lead_en"]}</p>'
        book_p = f'<p class="section-lead en">{f["book"]}</p>'
        events_label, events_h2, events_lead = "Events", "Bookable formats", "Formats by duration and roles, aligned to local calendars."
    elif region == "cn":
        ev = [
            f'<li class="insight-item reveal"><div class="insight-meta">{meta}</div><h3 class="zh-hans">{title}</h3><p class="zh-hans">{body}</p></li>'
            for meta, title, body in f["events"]
        ]
        sys_blocks = "".join(f'<div><h3 class="zh-hans">{t}</h3><p class="zh-hans">{b}</p></div>' for t, b in f["sys_blocks"])
        careers = "".join(f'<div><h3 class="zh-hans">{t}</h3><p class="zh-hans">{b}</p></div>' for t, b in f["careers"])
        sys_section = f'''
        <div class="section-head reveal">
          <span class="section-label zh-hans">{f["sys_label"]}</span>
          <h2 class="section-title zh-hans">{f["sys_h2"]}</h2>
          <p class="section-lead zh-hans">{f["sys_lead"]}</p>
        </div>
        <div class="career-grid reveal">{sys_blocks}</div>'''
        career_section = f'''
        <div class="section-head reveal">
          <span class="section-label zh-hans">生涯规划</span>
          <h2 class="section-title zh-hans">{f["career_h2"]}</h2>
        </div>
        <div class="career-grid reveal">{careers}</div>'''
        hero_p = f'<p class="zh-hans">{f["lead_hans"]}</p>'
        book_p = f'<p class="section-lead zh-hans">{f["book"]}</p>'
        events_label, events_h2, events_lead = "活动", "活动与专题怎么安排", "以下按时长与分工说明可预订形态，方便对齐校历与高考季。"
    else:
        # HK events: (meta, title_hant, en_meta_unused, title_en, body_hant, body_hans, body_en)
        title_hans_map = {
            "校本科普站": "校本科普站",
            "探究工作坊": "探究工作坊",
            "放學後社團": "放学后社团",
            "職涯與選科工作坊": "生涯与选科工作坊",
        }
        ev = []
        for meta, th, _en_meta, te, bh, bs, be in f["events"]:
            ev.append(
                f'<li class="insight-item reveal"><div class="insight-meta">{meta}</div>'
                f'<h3>{T("hk", th, title_hans_map.get(th, th), te)}</h3>'
                f'<p>{T("hk", bh, bs, be)}</p></li>'
            )
        sys_blocks = "".join(
            f'<div><h3>{T("hk", th, ts, te)}</h3><p>{T("hk", bh, bs, be)}</p></div>'
            for th, ts, te, bh, bs, be in f["sys_blocks"]
        )
        careers = "".join(
            f'<div><h3>{T("hk", th, ts, te)}</h3><p>{T("hk", bh, bs, be)}</p></div>'
            for th, ts, te, bh, bs, be in f["careers"]
        )
        sys_section = f'''
        <div class="section-head reveal">
          <span class="section-label">{T("hk", f["sys_label"], "学制", "Curriculum")}</span>
          <h2 class="section-title">{T("hk", f["sys_h2"], "本地 DSE 与国际课程（IB／A-level）", "Local DSE and international tracks (IB / A-level)")}</h2>
          <p class="section-lead">{T("hk", f["sys_lead"], "同一科学主题可按校本课时改写：DSE 侧重校本实验与答题结构；IB／A-level 侧重探究、IA／实验报告与 CAS／课外延伸。", "Same science themes, rewritten for local periods: DSE for school-based labs and answer structure; IB / A-level for inquiry, IA / lab reports and CAS / enrichment.")}</p>
        </div>
        <div class="career-grid reveal">{sys_blocks}</div>'''
        career_section = f'''
        <div class="section-head reveal">
          <span class="section-label">{T("hk", "職涯規劃", "生涯规划", "Careers")}</span>
          <h2 class="section-title">{T("hk", f["career_h2"], "从专题到 DSE／IB／A-level 下一步", "From projects to DSE / IB / A-level next steps")}</h2>
        </div>
        <div class="career-grid reveal">{careers}</div>'''
        hero_p = f'<p>{T("hk", f["lead_hant"], f["lead_hans"], f["lead_en"])}</p>'
        book_p = f'<p class="section-lead">{T("hk", f["book"], "来信请写课程（DSE／IB／A-level）、年级、人数、时长与场地。tyler.cheng@alumni.ust.hk", "Include track (DSE / IB / A-level), year level, headcount, duration, venue. tyler.cheng@alumni.ust.hk")}</p>'
        events_label = T("hk", "活動", "活动", "Events")
        events_h2 = T("hk", "活動與專題怎麼安排", "活动与专题怎么安排", "How events and projects are arranged")
        events_lead = T("hk", "以下按時長與學制軌道說明可預訂形態，方便對齊校曆。", "以下按时长与学制轨道说明可预订形态，方便对齐校历。", "Formats by duration and curriculum track, so calendars can align.")

    if region in ("us", "au", "sea"):
        events_head = f'''
          <span class="section-label en">{events_label}</span>
          <h2 class="section-title en">{events_h2}</h2>
          <p class="section-lead en">{events_lead}</p>'''
        book_title = '<h2 class="section-title en">Book education work</h2>'
    elif region == "cn":
        events_head = f'''
          <span class="section-label zh-hans">{events_label}</span>
          <h2 class="section-title zh-hans">{events_h2}</h2>
          <p class="section-lead zh-hans">{events_lead}</p>'''
        book_title = '<h2 class="section-title zh-hans">预约教育合作</h2>'
    else:
        events_head = f'''
          <span class="section-label">{events_label}</span>
          <h2 class="section-title">{events_h2}</h2>
          <p class="section-lead">{events_lead}</p>'''
        book_title = f'<h2 class="section-title">{T("hk", "預約教育合作", "预约教育合作", "Book education work")}</h2>'

    main = f'''  <main>
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/lab-glassware.jpg')"></div>
      <div class="container">
        {region_bar(region, location="region")}
        <h1>{T(region, "教育合作", "教育合作", "Education")}</h1>
        {hero_p}
      </div>
    </section>
    <section class="section section-alt" id="curriculum">
      <div class="container">
        {sys_section}
      </div>
    </section>
    <section class="section" id="events">
      <div class="container">
        <div class="section-head reveal">
{events_head}
        </div>
        <ul class="insight-list">
{chr(10).join(ev)}
        </ul>
      </div>
    </section>
    {photo("science-research.jpg")}
    <section class="section section-alt" id="careers">
      <div class="container">
        {career_section}
      </div>
    </section>
    <section class="section section-dark">
      <div class="container reveal">
        {book_title}
        {book_p}
        <a class="btn btn-primary" href="contact.html">{T(region, "聯絡表格", "联络表格", "Contact form")}</a>
      </div>
    </section>
  </main>'''
    return page_shell(region=region, title=f"Education · {region.upper()}", description="Education programmes", location="region", nav_current="stem", main=main)


def build_case_study(region: str) -> str:
    """Regional Biotech × AI case study — distinct disease / research focus per desk."""
    # Each desk: local burden + active research modalities (conceptual only).
    desks = {
        "us": {
            "title": "Case study · United States",
            "desc": "AI screening for U.S. immuno-oncology and neurodegeneration programmes",
            "h1": T("us", "", "", "Case study: AI × U.S. disease research"),
            "lead": T(
                "us",
                "",
                "",
                "Built around two U.S. priorities: solid-tumour immuno-oncology / ADCs, and Alzheimer’s neurodegeneration — AI narrows designs before expensive wet-lab and CMC work.",
            ),
            "why_label": T("us", "", "", "Why it matters in the U.S."),
            "why_h2": T("us", "", "", "Rank targets before clinic-facing spend"),
            "why_p": T(
                "us",
                "",
                "",
                "U.S. cancer and Alzheimer’s programmes burn assay budget and CMC lead time early. AI can score antigens, ligands and delivery motifs against multi-omics first — then a shortlist goes to the bench. Conceptual only; not a product or FDA claim.",
            ),
            "ctx_label": T("us", "", "", "U.S. disease &amp; research focus"),
            "ctx_h2": T("us", "", "", "Solid tumours and neurodegeneration"),
            "ctx_lead": T(
                "us",
                "",
                "",
                "Cancer remains a leading cause of death; Alzheimer’s is a major ageing and R&amp;D priority. Below: conceptual notes on where U.S. labs and biotechs concentrate — not diagnosis or treatment advice.",
            ),
            "canvas_aria": "Nano-targeting simulation for tumour cells",
            "legend_target": T("us", "", "", "Tumour"),
            "legend_other": T("us", "", "", "Healthy"),
            "legend_nano": T("us", "", "", "Nanoparticle"),
            "toggle_on": T("us", "", "", "Targeting: ON"),
            "toggle_off": T("us", "", "", "Targeting: OFF"),
            "timeline": [
                ("Multi-omics intake", "Pull expression, spatial and circulating signals from U.S. programme datasets."),
                ("AI shortlist", "Rank ADC / ligand / carrier options for tumour antigens or CNS delivery constraints."),
                ("Bench validation", "Confirm binding, payload release and off-target risk in written assay scopes."),
                ("IP with counsel", "File cadence on constructs and methods — no grant promises; FTO deferred to counsel."),
            ],
            "diseases": [
                (
                    "NSCLC &amp; solid-tumour immuno-oncology",
                    "Non-small cell lung cancer and other solid tumours drive much of U.S. immuno-oncology, checkpoint, bispecific and antibody–drug conjugate (ADC) work. Research talks often centre on antigen choice, tumour microenvironment penetration and combination sequencing — not a claim that any Nanotech product treats cancer.",
                ),
                (
                    "Alzheimer’s disease &amp; neurodegeneration",
                    "Alzheimer’s and related dementias are a top U.S. ageing and federal research theme (amyloid / tau pathways, biomarkers, delivery across the blood–brain barrier). AI can help triage ligand and carrier ideas before costly CNS assays. Educational framing only — not a diagnostic or therapeutic claim.",
                ),
            ],
            "closing": T(
                "us",
                "",
                "",
                "Here, AI-assisted design means shrinking the option set for a U.S. tumour or neurodegeneration phenotype before wet-lab spend — the same logic as the targeting toggle above.",
            ),
            "btrdcc": '<p style="margin-top:1.5rem"><a class="btn btn-dark" href="../btrdcc.html">About BTRDCC</a></p>',
        },
        "hk": {
            "title": "案例 · 香港",
            "desc": "肝癌與鼻咽癌研究語境下的 AI 標靶篩選",
            "h1": T("hk", "案例：AI × 香港高負擔腫瘤", "案例：AI × 香港高负担肿瘤", "Case study: AI × Hong Kong high-burden cancers"),
            "lead": T(
                "hk",
                "對齊華南／香港疾病譜：肝細胞癌（HBV 相關）與鼻咽癌——以 AI 縮小標靶／載體候選，再寫成科學園與大灣區可談的概念路徑。",
                "对齐华南／香港疾病谱：肝细胞癌（HBV 相关）与鼻咽癌——以 AI 缩小靶向／载体候选，再写成科学园与大湾区可谈的概念路径。",
                "Aligned with the South China / Hong Kong spectrum: hepatocellular carcinoma (HBV-related) and nasopharyngeal carcinoma — AI narrows targeting candidates for Science Park / GBA talks.",
            ),
            "why_label": T("hk", "為什麼在香港談", "为什么在香港谈", "Why it matters in Hong Kong"),
            "why_h2": T("hk", "把本地高負擔癌種寫進可驗證範圍", "把本地高负担癌种写进可验证范围", "Turn local high-burden cancers into testable scopes"),
            "why_p": T(
                "hk",
                "華南肝癌與鼻咽癌研究網絡強，但實驗與多中心協作成本高。AI 可先對齊病毒相關抗原、組織微環境與載體候選，再交實驗室——並把敘事寫成港、深、穗節點可對接的書面範圍。概念說明，非產品聲稱。",
                "华南肝癌与鼻咽癌研究网络强，但实验与多中心协作成本高。AI 可先对齐病毒相关抗原、组织微环境与载体候选，再交实验室——并把叙事写成港、深、穗节点可对接的书面范围。概念说明，非产品声称。",
                "South China HCC and NPC research networks are strong, but multi-centre wet-lab work is costly. AI can align virus-linked antigens, tissue microenvironment and carrier options first — then package a written scope for Hong Kong–Shenzhen–Guangzhou nodes. Conceptual only.",
            ),
            "ctx_label": T("hk", "香港／華南疾病與研究焦點", "香港／华南疾病与研究焦点", "Hong Kong / South China focus"),
            "ctx_h2": T("hk", "肝細胞癌與鼻咽癌", "肝细胞癌与鼻咽癌", "Hepatocellular carcinoma and nasopharyngeal carcinoma"),
            "ctx_lead": T(
                "hk",
                "相對歐美血癌模型，香港與華南更常面對 HBV 相關肝癌與 EBV 相關鼻咽癌。以下僅作科普／概念，不構成診斷、治療建議或產品聲稱。",
                "相对欧美血癌模型，香港与华南更常面对 HBV 相关肝癌与 EBV 相关鼻咽癌。以下仅作科普／概念，不构成诊断、治疗建议或产品声称。",
                "Versus Western haematologic models, Hong Kong and South China more often face HBV-linked liver cancer and EBV-linked nasopharyngeal carcinoma. Educational only — not diagnosis, treatment advice, or product claims.",
            ),
            "canvas_aria": "Nano-targeting simulation for tumour cells",
            "legend_target": T("hk", "腫瘤細胞", "肿瘤细胞", "Tumour"),
            "legend_other": T("hk", "健康細胞", "健康细胞", "Healthy"),
            "legend_nano": T("hk", "納米粒子", "纳米粒子", "Nanoparticle"),
            "toggle_on": T("hk", "標靶：開", "靶向：开", "Targeting: ON"),
            "toggle_off": T("hk", "標靶：關", "靶向：关", "Targeting: OFF"),
            "timeline": [
                (
                    T("hk", "本地數據層", "本地数据层", "Local data layer"),
                    T("hk", "整理與 HBV／EBV、肝與鼻咽組織相關的公開或合作訊號（書面授權範圍內）。", "整理与 HBV／EBV、肝与鼻咽组织相关的公开或合作信号（书面授权范围内）。", "Organise HBV/EBV-, liver- and NPC-linked signals within written data scopes."),
                ),
                (
                    T("hk", "AI 篩選", "AI 筛选", "AI screening"),
                    T("hk", "縮小針對肝腫瘤微環境或鼻咽上皮標誌的載體／配體候選。", "缩小针对肝肿瘤微环境或鼻咽上皮标志的载体／配体候选。", "Narrow carriers/ligands for liver TME or NPC epithelial markers."),
                ),
                (
                    T("hk", "實驗與園區對接", "实验与园区对接", "Lab &amp; park alignment"),
                    T("hk", "把短名單寫進科學園／大灣區可執行的驗證步驟與合規邊界。", "把短名单写进科学园／大湾区可执行的验证步骤与合规边界。", "Turn the shortlist into Science Park / GBA validation steps and claim boundaries."),
                ),
                (
                    T("hk", "知識產權節奏", "知识产权节奏", "IP cadence"),
                    T("hk", "交底與申請節奏與代理人協同——不作授權結果承諾。", "交底与申请节奏与代理人协同——不作授权结果承诺。", "Disclosure and filing cadence with counsel — no grant promises."),
                ),
            ],
            "diseases": [
                (
                    T("hk", "肝細胞癌（HCC）· 常與慢性乙肝相關", "肝细胞癌（HCC）· 常与慢性乙肝相关", "Hepatocellular carcinoma (HCC) · often HBV-linked"),
                    T(
                        "hk",
                        "在香港與華南，慢性乙型肝炎相關的肝細胞癌長期是重大負擔；研究關注肝硬化微環境、病毒抗原、介入／系統治療銜接與標靶遞送可行性。此處僅作概念語境，不構成治療或篩查建議。",
                        "在香港与华南，慢性乙型肝炎相关的肝细胞癌长期是重大负担；研究关注肝硬化微环境、病毒抗原、介入／系统治疗衔接与靶向递送可行性。此处仅作概念语境，不构成治疗或筛查建议。",
                        "In Hong Kong and South China, HBV-related HCC remains a major burden. Research often examines cirrhotic microenvironment, viral antigens, loco-regional / systemic sequencing and delivery feasibility. Conceptual only — not treatment or screening advice.",
                    ),
                ),
                (
                    T("hk", "鼻咽癌（NPC）· 華南高發、與 EBV 相關", "鼻咽癌（NPC）· 华南高发、与 EBV 相关", "Nasopharyngeal carcinoma (NPC) · South China, EBV-linked"),
                    T(
                        "hk",
                        "鼻咽癌在粵語人群與華南顯著高發，與 Epstein–Barr 病毒密切相關；香港學界在 EBV、免疫與放射／系統治療銜接上累積深厚。標靶／奈米討論常涉及黏膜組織滲透與脫靶風險——僅作科普。",
                        "鼻咽癌在粤语人群与华南显著高发，与 Epstein–Barr 病毒密切相关；香港学界在 EBV、免疫与放射／系统治疗衔接上累积深厚。靶向／纳米讨论常涉及黏膜组织渗透与脱靶风险——仅作科普。",
                        "NPC is markedly more common in South China and Cantonese populations and is closely linked to Epstein–Barr virus. Hong Kong groups have deep EBV, immuno-oncology and radio/systemic sequencing expertise. Targeting talks often involve mucosal penetration and off-target risk — educational only.",
                    ),
                ),
            ],
            "closing": T(
                "hk",
                "在此語境，AI 的價值是先縮小針對肝癌或鼻咽癌表型的載體／配體候選，再交實驗與園區對接——與頁首「標靶開關」同一邏輯。",
                "在此语境，AI 的价值是先缩小针对肝癌或鼻咽癌表型的载体／配体候选，再交实验与园区对接——与页首「靶向开关」同一逻辑。",
                "Here AI means narrowing carrier/ligand options for an HCC or NPC phenotype before lab and park talks — the same logic as the targeting toggle above.",
            ),
            "btrdcc": f'<p style="margin-top:1.5rem"><a class="btn btn-dark" href="../btrdcc.html">{T("hk", "了解 BTRDCC", "了解 BTRDCC", "About BTRDCC")}</a></p>',
        },
        "cn": {
            "title": "案例 · 中国内地",
            "desc": "肺癌与代谢慢病语境下的 AI 筛选与研发落地",
            "h1": T("cn", "", "案例：AI × 内地高负担疾病", ""),
            "lead": T(
                "cn",
                "",
                "对齐内地重大负担：肺癌（发病与死亡居前）与2型糖尿病／代谢慢病——以 AI 缩小靶向与检测相关候选，服务研发落地与市场路径讨论。",
                "",
            ),
            "why_label": T("cn", "", "为什么在内地谈", ""),
            "why_h2": T("cn", "", "把高发病种写进可验证、可合规的范围书", ""),
            "why_p": T(
                "cn",
                "",
                "内地肺癌与糖尿病患病人群规模大，国产免疫、双抗、代谢药物与数字健康管线密集，但实验与多中心成本高。AI 可先压缩抗原／标志物／载体选项，再交给实验室，并可与康纳科研技术（广州）有限公司等实体协同书面范围。概念说明，非产品或诊疗声称。",
                "",
            ),
            "ctx_label": T("cn", "", "内地疾病与研究焦点", ""),
            "ctx_h2": T("cn", "", "肺癌与2型糖尿病", ""),
            "ctx_lead": T(
                "cn",
                "",
                "相对单一血液肿瘤模型，内地公共健康与产业更常同时面对肺癌与代谢慢病。以下仅作科普／概念，不构成诊断、治疗建议或产品声称。",
                "",
            ),
            "canvas_aria": "纳米靶向示意",
            "legend_target": T("cn", "", "肿瘤细胞", ""),
            "legend_other": T("cn", "", "健康细胞", ""),
            "legend_nano": T("cn", "", "纳米粒子", ""),
            "toggle_on": T("cn", "", "靶向：开", ""),
            "toggle_off": T("cn", "", "靶向：关", ""),
            "timeline": [
                (T("cn", "", "数据与适应症对齐", ""), T("cn", "", "在书面授权内整理肺癌或代谢相关公开／合作数据信号。", "")),
                (T("cn", "", "AI 筛选", ""), T("cn", "", "缩小针对驱动突变、免疫微环境或代谢通路的候选设计。", "")),
                (T("cn", "", "实验与落地", ""), T("cn", "", "把短名单写成可执行验证步骤与合规边界，对接研发与市场路径。", "")),
                (T("cn", "", "知识产权", ""), T("cn", "", "交底与辖区节奏协同专利代理人——不作授权结果承诺。", "")),
            ],
            "diseases": [
                (
                    T("cn", "", "肺癌 · 发病与死亡负担居前", ""),
                    T(
                        "cn",
                        "",
                        "肺癌长期是中国癌症发病与死亡的主要构成；研究与产业密集于驱动基因检测、免疫检查点、双特异性抗体与抗体偶联药物（ADC），以及可及的本土管线。靶向／纳米讨论关注组织渗透与脱靶——仅作概念语境。",
                        "",
                    ),
                ),
                (
                    T("cn", "", "2型糖尿病与代谢慢病", ""),
                    T(
                        "cn",
                        "",
                        "2型糖尿病与肥胖相关代谢病患病人数巨大，推动降糖、减重、心血管获益与数字化管理研究。AI 可用于整理标志物与递送／制剂选项的优先级，再交实验验证。不作诊疗或产品功效声称。",
                        "",
                    ),
                ),
            ],
            "closing": T(
                "cn",
                "",
                "在此语境，AI 的价值是先缩小针对肺癌表型或代谢标志的候选，再交实验与合规包装——与页首「靶向开关」同一逻辑。",
                "",
            ),
            "btrdcc": '<p style="margin-top:1.5rem"><a class="btn btn-dark" href="../btrdcc.html">了解 BTRDCC</a></p>',
        },
        "au": {
            "title": "Case study · Australia",
            "desc": "AI screening framed around melanoma and AMR — TGA-aware",
            "h1": T("au", "", "", "Case study: AI × Australian disease priorities"),
            "lead": T(
                "au",
                "",
                "",
                "Two Australian realities: world-high melanoma / skin-cancer burden with deep immuno-oncology research, and rising antimicrobial resistance — AI shortlists designs before TGA-aware packaging talks.",
            ),
            "why_label": T("au", "", "", "Why it matters in Australia"),
            "why_h2": T("au", "", "", "Shortlist for sun-belt oncology and AMR — then mind claims"),
            "why_p": T(
                "au",
                "",
                "",
                "Melanoma programmes and hospital AMR stewardship both face costly assays and strict claim language. AI can shrink antigen, ligand or antimicrobial-delivery options first; commercial briefs stay TGA-aware. Conceptual path only — not a TGA approval or product claim.",
            ),
            "ctx_label": T("au", "", "", "Australian disease &amp; research focus"),
            "ctx_h2": T("au", "", "", "Melanoma and antimicrobial resistance"),
            "ctx_lead": T(
                "au",
                "",
                "",
                "Australia has among the world’s highest skin-cancer rates and strong melanoma trial networks; AMR is a national health-security theme. Educational overview — not diagnosis, treatment advice, or a product claim.",
            ),
            "canvas_aria": "Nano-targeting simulation for melanoma cells",
            "legend_target": T("au", "", "", "Melanoma"),
            "legend_other": T("au", "", "", "Healthy"),
            "legend_nano": T("au", "", "", "Nanoparticle"),
            "toggle_on": T("au", "", "", "Targeting: ON"),
            "toggle_off": T("au", "", "", "Targeting: OFF"),
            "timeline": [
                ("Incidence &amp; omics intake", "Align UV-linked melanoma or pathogen susceptibility signals inside written data scopes."),
                ("AI shortlist", "Rank checkpoint / ADC / delivery motifs for cutaneous tumours — or carrier ideas that support AMR research tools."),
                ("Lab + TGA-aware brief", "Validate shortlists with clear evidence limits before any market language."),
                ("IP with counsel", "Filing checklist support — no grant promises."),
            ],
            "diseases": [
                (
                    "Melanoma &amp; cutaneous oncology",
                    "High UV exposure makes melanoma a signature Australian burden; local groups are strong in immuno-oncology, neoadjuvant trials and biomarker work. Targeting / nano talks often involve cutaneous penetration and off-target risk. Conceptual only.",
                ),
                (
                    "Antimicrobial resistance (AMR)",
                    "AMR is a national priority across hospitals and One Health programmes. Research spans stewardship, rapid diagnostics and novel delivery of antimicrobials. AI can prioritise formulation or probe designs before wet-lab spend — not a claim of clinical efficacy.",
                ),
            ],
            "closing": T(
                "au",
                "",
                "",
                "Here AI means narrowing options for a melanoma phenotype or an AMR research tool before wet-lab and TGA-aware briefs — same logic as the targeting toggle above.",
            ),
            "btrdcc": '<p style="margin-top:1.5rem"><a class="btn btn-dark" href="../btrdcc.html">About BTRDCC</a></p>',
        },
        "sea": {
            "title": "Case study · Southeast Asia",
            "desc": "AI screening for dengue and TB — ASEAN country-aware",
            "h1": T("sea", "", "", "Case study: AI × ASEAN infectious-disease priorities"),
            "lead": T(
                "sea",
                "",
                "",
                "Built around dengue (and other arboviruses) plus tuberculosis — still among ASEAN’s heaviest infectious burdens — with AI narrowing candidates before country-specific market and partner packs.",
            ),
            "why_label": T("sea", "", "", "Why it matters in Southeast Asia"),
            "why_h2": T("sea", "", "", "Shortlists that travel with country rules"),
            "why_p": T(
                "sea",
                "",
                "",
                "Dengue outbreaks and TB programmes cut across ASEAN, but import, claim and pilot rules differ by country. AI can reduce antigen, diagnostic-probe or delivery candidates; commercial packs still list travel, materials and compliance up front. Optional BTRDCC bridge when R&amp;D sits beside the brief. Conceptual only.",
            ),
            "ctx_label": T("sea", "", "", "ASEAN disease &amp; research focus"),
            "ctx_h2": T("sea", "", "", "Dengue and tuberculosis"),
            "ctx_lead": T(
                "sea",
                "",
                "",
                "Vector-borne disease and TB remain high-visibility public-health and research themes across Southeast Asia. Educational overview only — not diagnosis, treatment advice, or a product claim.",
            ),
            "canvas_aria": "Targeting simulation for infected vs healthy cells",
            "legend_target": T("sea", "", "", "Infected"),
            "legend_other": T("sea", "", "", "Healthy"),
            "legend_nano": T("sea", "", "", "Nanoparticle"),
            "toggle_on": T("sea", "", "", "Targeting: ON"),
            "toggle_off": T("sea", "", "", "Targeting: OFF"),
            "timeline": [
                ("Surveillance &amp; assay signals", "Organise serotype, strain or sputum-linked signals inside written data scopes."),
                ("AI shortlist", "Rank vaccine-antigen, diagnostic-probe or delivery motifs for dengue or TB research tools."),
                ("Country-aware validation", "List which ASEAN markets the pilot can enter and what claims are off-limits."),
                ("IP &amp; partner intro", "Jurisdiction checklist with counsel; optional BTRDCC when R&amp;D questions sit beside market talks."),
            ],
            "diseases": [
                (
                    "Dengue &amp; arboviral disease",
                    "Dengue remains a major ASEAN outbreak disease with active vaccine, antiviral and vector-control research. AI can help prioritise antigen or diagnostic designs before wet-lab cycles. Conceptual only — not a vaccine or drug claim.",
                ),
                (
                    "Tuberculosis (TB)",
                    "TB still drives substantial morbidity in parts of Southeast Asia; research spans diagnostics, shorter regimens and drug-resistant disease. Targeting / nano discussions may involve granuloma delivery concepts — educational framing, not clinical advice.",
                ),
            ],
            "closing": T(
                "sea",
                "",
                "",
                "Here AI means narrowing candidates for a dengue or TB research phenotype before country-aware packs — the same logic as the targeting toggle above.",
            ),
            "btrdcc": '<p style="margin-top:1.5rem"><a class="btn btn-dark" href="../btrdcc.html">About BTRDCC</a></p>',
        },
    }
    c = desks[region]

    def tl_item(title, body: str) -> str:
        # timeline titles/bodies may already be T() HTML or plain EN strings
        if title.startswith("<"):
            t_html, b_html = title, body
        else:
            t_html, b_html = f'<span class="en">{title}</span>', f'<span class="en">{body}</span>'
        return f'''
              <div class="timeline-item">
                <strong>{t_html}</strong>
                <p>{b_html}</p>
              </div>'''

    timeline = "".join(tl_item(a, b) for a, b in c["timeline"])

    def disease_article(title, body) -> str:
        if isinstance(title, str) and title.startswith("<"):
            t_html, b_html = title, body
        else:
            t_html, b_html = f'<span class="en">{title}</span>', f'<span class="en">{body}</span>'
        return f'''
          <article>
            <h3>{t_html}</h3>
            <p>{b_html}</p>
          </article>'''

    disease = "".join(disease_article(a, b) for a, b in c["diseases"])
    toggle = f'''
          <button type="button" class="btn btn-primary" id="targeting-toggle" aria-pressed="true">
            <span data-mode="on">{c["toggle_on"]}</span>
            <span data-mode="off" hidden>{c["toggle_off"]}</span>
          </button>
          <div class="case-legend">
            <span class="tumour">{c["legend_target"]}</span>
            <span class="healthy">{c["legend_other"]}</span>
            <span class="nano">{c["legend_nano"]}</span>
          </div>'''
    main = f'''  <main>
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/biotech-lab.jpg')"></div>
      <div class="container">
        {region_bar(region, location="region")}
        <div class="breadcrumb"><a href="index.html">{T(region, "首頁", "首页", "Home")}</a> / {T(region, "案例", "案例", "Case study")}</div>
        <h1>{c["h1"]}</h1>
        <p>{c["lead"]}</p>
      </div>
    </section>
    <section class="section section-dark" style="padding-top:0;padding-bottom:0">
      <div class="case-stage">
        <canvas id="targeting-canvas" aria-label="{c["canvas_aria"]}"></canvas>
        <div class="case-stage-controls">
{toggle}
        </div>
      </div>
    </section>
    {photo("lab-glassware.jpg")}
    <section class="section">
      <div class="container">
        <div class="split">
          <div class="reveal">
            <span class="section-label">{c["why_label"]}</span>
            <h2 class="section-title">{c["why_h2"]}</h2>
            <p class="section-lead">{c["why_p"]}</p>
          </div>
          <div class="reveal">
            <div class="timeline">{timeline}
            </div>
            {c["btrdcc"]}
          </div>
        </div>
      </div>
    </section>
    <section class="section section-muted">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label">{c["ctx_label"]}</span>
          <h2 class="section-title">{c["ctx_h2"]}</h2>
          <p class="section-lead">{c["ctx_lead"]}</p>
        </div>
        <div class="patent-summary reveal">{disease}
        </div>
        <p class="reveal" style="margin-top:1.75rem;font-size:0.85rem;color:var(--ink-soft);max-width:70ch">{c["closing"]}</p>
      </div>
    </section>
  </main>'''
    return page_shell(
        region=region,
        title=c["title"],
        description=c["desc"],
        location="region",
        nav_current="case",
        main=main,
    )


def case_study_gateway_redirect() -> str:
    """Root case-study.html → last desk (or Hong Kong). No hardcoded HK meta-refresh."""
    return '''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Case study · Nanotech Innovation</title>
  <script>
    (function () {
      var ok = { us: 1, hk: 1, cn: 1, au: 1, sea: 1 };
      var r = null;
      try { r = localStorage.getItem("nanotech-region"); } catch (e) {}
      if (!ok[r]) r = "hk";
      var target = r + "/case-study.html";
      var meta = document.createElement("meta");
      meta.httpEquiv = "refresh";
      meta.content = "0;url=" + target;
      document.head.appendChild(meta);
      location.replace(target);
    })();
  </script>
</head>
<body>
  <p>Continue to case study:
    <a href="us/case-study.html">US</a> ·
    <a href="hk/case-study.html">HK</a> ·
    <a href="cn/case-study.html">CN</a> ·
    <a href="au/case-study.html">AU</a> ·
    <a href="sea/case-study.html">SEA</a>
  </p>
</body>
</html>
'''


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
        "us": ("U.S. research &amp; frontier biotech", "美國科研與前沿生物科技", "美国科研与前沿生物科技"),
        "hk": ("Science Park &amp; GBA market", "科學園與大灣區市場", "科学园与大湾区市场"),
        "cn": ("R&amp;D plus market pathways", "研發落地與市場路徑", "研发落地与市场路径"),
        "au": ("TGA-aware market packaging", "對齊 TGA 的市場包裝", "对齐 TGA 的市场包装"),
        "sea": ("ASEAN country-aware market", "東盟分國市場進入", "东盟分国市场进入"),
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
        (d / "case-study.html").write_text(build_case_study(code), encoding="utf-8")
        (d / "contact.html").write_text(build_contact(code), encoding="utf-8")
        (d / "founder.html").write_text(build_founder(code), encoding="utf-8")
        print("wrote", code)
    (ROOT / "index.html").write_text(build_gateway(), encoding="utf-8")
    (ROOT / "case-study.html").write_text(case_study_gateway_redirect(), encoding="utf-8")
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
