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
    """Regional Biotech × AI case study — shared canvas, local framing."""
    copy = {
        "us": {
            "title": "Case study · United States",
            "desc": "AI-accelerated nano-targeting for U.S. research programmes",
            "h1": T("us", "", "", "Case study: Biotech × AI"),
            "lead": T(
                "us",
                "",
                "",
                "A U.S. research framing: use AI to narrow nano-targeting designs before wet-lab screens — for university, national-lab and biotech programmes.",
            ),
            "why_label": T("us", "", "", "Why it matters here"),
            "why_h2": T("us", "", "", "From candidate space to testable U.S. lab work"),
            "why_p": T(
                "us",
                "",
                "",
                "U.S. programmes already run high assay cost and long CMC lead times. AI can rank carrier and ligand options against biological signals first — the same logic BTRDCC explores — then hand a shortlist to the bench. Educational / conceptual only; not a product claim.",
            ),
            "ctx_label": T("us", "", "", "Disease context (conceptual)"),
            "ctx_h2": T("us", "", "", "Haematologic malignancies as model systems"),
            "ctx_lead": T(
                "us",
                "",
                "",
                "Leukemia and lymphoma models are common in U.S. immuno-oncology and targeted-delivery literature. Overview only — not diagnosis, treatment advice, or an approved product claim.",
            ),
            "btrdcc": '<p style="margin-top:1.5rem"><a class="btn btn-dark" href="../btrdcc.html">About BTRDCC</a></p>',
        },
        "hk": {
            "title": "案例 · 香港",
            "desc": "生物科技與 AI：香港與大灣區語境",
            "h1": T("hk", "案例：生物科技 × AI", "案例：生物科技 × AI", "Case study: Biotech × AI"),
            "lead": T(
                "hk",
                "以人工智能加速納米標靶設計與實驗篩選——寫成科學園／大灣區夥伴可談的概念路徑。",
                "以人工智能加速纳米靶向设计与实验筛选——写成科学园／大湾区伙伴可谈的概念路径。",
                "AI to accelerate nano-targeting design and screening — framed for Science Park / GBA partner talks.",
            ),
            "why_label": T("hk", "為什麼重要", "为什么重要", "Why it matters"),
            "why_h2": T("hk", "從海量候選到可驗證、可包裝方案", "从海量候选到可验证、可包装方案", "From endless candidates to testable, packageable designs"),
            "why_p": T(
                "hk",
                "實驗成本高、週期長。AI 可先縮小載體設計空間，再交實驗室——並把故事寫成港、深、穗節點可對接的範圍。這正是 BTRDCC 所探索的路徑。",
                "实验成本高、周期长。AI 可先缩小载体设计空间，再交实验室——并把故事写成港、深、穗节点可对接的范围。这正是 BTRDCC 所探索的路径。",
                "Wet-lab work is costly and slow. AI can narrow carrier designs before experiments — and the narrative can be packaged for Hong Kong–Shenzhen–Guangzhou nodes. The path BTRDCC explores.",
            ),
            "ctx_label": T("hk", "疾病語境（概念）", "疾病语境（概念）", "Disease context (conceptual)"),
            "ctx_h2": T("hk", "血液腫瘤：白血病與淋巴瘤", "血液肿瘤：白血病与淋巴瘤", "Haematologic malignancies: leukemia &amp; lymphoma"),
            "ctx_lead": T(
                "hk",
                "在腫瘤免疫與標靶載體研究中，血液系統惡性腫瘤常被用作模型語境。以下僅作科普／概念說明，不構成診斷、治療建議或產品聲稱。",
                "在肿瘤免疫与靶向载体研究中，血液系统恶性肿瘤常被用作模型语境。以下仅作科普／概念说明，不构成诊断、治疗建议或产品声称。",
                "Haematologic cancers are often used as conceptual models in immuno-oncology and targeted-delivery research. Educational overview only — not diagnosis, treatment advice, or product claims.",
            ),
            "btrdcc": f'<p style="margin-top:1.5rem"><a class="btn btn-dark" href="../btrdcc.html">{T("hk", "了解 BTRDCC", "了解 BTRDCC", "About BTRDCC")}</a></p>',
        },
        "cn": {
            "title": "案例 · 中国内地",
            "desc": "生物科技与 AI：研发落地与市场路径",
            "h1": T("cn", "", "案例：生物科技 × AI", ""),
            "lead": T(
                "cn",
                "",
                "以人工智能加速纳米靶向设计与实验筛选——服务内地研发落地与大湾区市场路径讨论。",
                "",
            ),
            "why_label": T("cn", "", "为什么重要", ""),
            "why_h2": T("cn", "", "从海量候选到可验证方案", ""),
            "why_p": T(
                "cn",
                "",
                "传统生物实验成本高、周期长。AI 可先分析生物数据、缩小纳米载体设计空间，再把最有潜力的方案交给实验室——并可与康纳科研技术（广州）有限公司等实体协同书面范围。这正是 BTRDCC 所探索的路径。",
                "",
            ),
            "ctx_label": T("cn", "", "疾病语境（概念）", ""),
            "ctx_h2": T("cn", "", "血液肿瘤：白血病与淋巴瘤", ""),
            "ctx_lead": T(
                "cn",
                "",
                "在肿瘤免疫与靶向载体研究中，血液系统恶性肿瘤常被用作模型语境。以下仅作科普／概念说明，不构成诊断、治疗建议或产品声称。",
                "",
            ),
            "btrdcc": '<p style="margin-top:1.5rem"><a class="btn btn-dark" href="../btrdcc.html">了解 BTRDCC</a></p>',
        },
        "au": {
            "title": "Case study · Australia",
            "desc": "AI-accelerated nano-targeting — TGA-aware framing",
            "h1": T("au", "", "", "Case study: Biotech × AI"),
            "lead": T(
                "au",
                "",
                "",
                "An Australian framing: accelerate nano-targeting design with AI, then keep claim language TGA-aware when the story moves toward market packaging.",
            ),
            "why_label": T("au", "", "", "Why it matters here"),
            "why_h2": T("au", "", "", "Shortlist designs before claims and trials talk"),
            "why_p": T(
                "au",
                "",
                "",
                "Wet-lab cost and regulatory claim boundaries both bite early. AI can shrink the design space; commercial language still needs clear evidence limits. Conceptual path aligned with how BTRDCC thinks about screening — not a TGA approval or product claim.",
            ),
            "ctx_label": T("au", "", "", "Disease context (conceptual)"),
            "ctx_h2": T("au", "", "", "Haematologic malignancies as model systems"),
            "ctx_lead": T(
                "au",
                "",
                "",
                "Leukemia and lymphoma appear often as research models in targeted delivery. Educational overview only — not diagnosis, treatment advice, or a product claim.",
            ),
            "btrdcc": '<p style="margin-top:1.5rem"><a class="btn btn-dark" href="../btrdcc.html">About BTRDCC</a></p>',
        },
        "sea": {
            "title": "Case study · Southeast Asia",
            "desc": "AI-accelerated nano-targeting — ASEAN market context",
            "h1": T("sea", "", "", "Case study: Biotech × AI"),
            "lead": T(
                "sea",
                "",
                "",
                "A Southeast Asia framing: use AI to narrow nano-targeting designs, then discuss country-specific market and partner pathways — with optional BTRDCC bridge when R&amp;D sits beside the commercial brief.",
            ),
            "why_label": T("sea", "", "", "Why it matters here"),
            "why_h2": T("sea", "", "", "Design shortlists that travel with market briefs"),
            "why_p": T(
                "sea",
                "",
                "",
                "ASEAN partners need both a clear technical shortlist and country-aware rules for claims, import and pilots. AI can reduce candidate space; commercial packs still list travel, materials and compliance up front. Same screening logic BTRDCC explores — conceptual only.",
            ),
            "ctx_label": T("sea", "", "", "Disease context (conceptual)"),
            "ctx_h2": T("sea", "", "", "Haematologic malignancies as model systems"),
            "ctx_lead": T(
                "sea",
                "",
                "",
                "Leukemia and lymphoma are common conceptual models in immuno-oncology and targeted delivery. Educational overview only — not diagnosis, treatment advice, or a product claim.",
            ),
            "btrdcc": '<p style="margin-top:1.5rem"><a class="btn btn-dark" href="../btrdcc.html">About BTRDCC</a></p>',
        },
    }[region]
    c = copy
    timeline = f'''
              <div class="timeline-item">
                <strong>{T(region, "數據層", "数据层", "Data layer")}</strong>
                <p>{T(region, "整合與清洗生物／化學相關數據訊號。", "整合与清洗生物／化学相关数据信号。", "Integrate and clean biological / chemical signals.")}</p>
              </div>
              <div class="timeline-item">
                <strong>{T(region, "AI 篩選", "AI 筛选", "AI screening")}</strong>
                <p>{T(region, "縮小載體與標靶設計候選集。", "缩小载体与靶向设计候选集。", "Narrow carrier and targeting design candidates.")}</p>
              </div>
              <div class="timeline-item">
                <strong>{T(region, "實驗驗證", "实验验证", "Lab validation")}</strong>
                <p>{T(region, "集中資源驗證高潛力方案。", "集中资源验证高潜力方案。", "Focus wet-lab effort on high-potential options.")}</p>
              </div>
              <div class="timeline-item">
                <strong>{T(region, "知識產權", "知识产权", "IP")}</strong>
                <p>{T(region, "及時保護可商業化成果。", "及时保护可商业化成果。", "Protect commercialisable outcomes early.")}</p>
              </div>'''
    disease = f'''
          <article>
            <h3>{T(region, "白血病（血癌）· Leukemia", "白血病（血癌）· Leukemia", "Leukemia (blood cancer)")}</h3>
            <p>{T(
                region,
                "白血病是一組起源於造血組織的惡性克隆性疾病，常涉及骨髓與外周血中的異常白血球增殖。研究語境常關注細胞表面標誌、骨髓微環境以及可靶向的分子通路。",
                "白血病是一组起源于造血组织的恶性克隆性疾病，常涉及骨髓与外周血中的异常白细胞增殖。研究语境常关注细胞表面标志、骨髓微环境以及可靶向的分子通路。",
                "Leukemia is a group of clonal malignancies of haematopoietic tissue, often involving abnormal leukocyte proliferation in bone marrow and peripheral blood. Research contexts often focus on surface markers, the bone marrow microenvironment, and targetable pathways.",
            )}</p>
          </article>
          <article>
            <h3>{T(region, "淋巴瘤 · Lymphoma", "淋巴瘤 · Lymphoma", "Lymphoma")}</h3>
            <p>{T(
                region,
                "淋巴瘤主要起源於淋巴系統的淋巴細胞惡性增生。標靶／奈米載體討論常涉及腫瘤相關抗原、組織滲透與脫靶風險等概念。",
                "淋巴瘤主要起源于淋巴系统的淋巴细胞恶性增生。靶向／纳米载体讨论常涉及肿瘤相关抗原、组织渗透与脱靶风险等概念。",
                "Lymphoma arises mainly from malignant lymphoid cells of the lymphatic system. Targeting / nano-carrier discussions often involve tumour-associated antigens, tissue penetration and off-target risk.",
            )}</p>
          </article>'''
    toggle = f'''
          <button type="button" class="btn btn-primary" id="targeting-toggle" aria-pressed="true">
            <span data-mode="on">{T(region, "標靶：開", "靶向：开", "Targeting: ON")}</span>
            <span data-mode="off" hidden>{T(region, "標靶：關", "靶向：关", "Targeting: OFF")}</span>
          </button>
          <div class="case-legend">
            <span class="tumour">{T(region, "腫瘤細胞", "肿瘤细胞", "Tumour")}</span>
            <span class="healthy">{T(region, "健康細胞", "健康细胞", "Healthy")}</span>
            <span class="nano">{T(region, "納米粒子", "纳米粒子", "Nanoparticle")}</span>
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
        <canvas id="targeting-canvas" aria-label="Nano-targeting simulation"></canvas>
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
        <p class="reveal" style="margin-top:1.75rem;font-size:0.85rem;color:var(--ink-soft);max-width:70ch">{T(
            region,
            "AI 輔助設計在此語境的潛在價值，在於先縮小針對特定細胞表型或微環境特徵的載體／配體候選，再交由實驗驗證——與頁首動畫的「標靶開關」同一邏輯。",
            "AI 辅助设计在此语境的潜在价值，在于先缩小针对特定细胞表型或微环境特征的载体／配体候选，再交由实验验证——与页首动画的「靶向开关」同一逻辑。",
            "In this context, AI-assisted design can narrow carrier/ligand candidates for a given cell phenotype or microenvironment before wet-lab validation — the same logic as the targeting toggle above.",
        )}</p>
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
