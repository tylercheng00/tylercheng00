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
          <a href="{p}patents.html">{T(region or "hk", "專利申請協助", "专利申请协助", "Patent support")}</a>
          <a href="{p}chemical-testing.html">{T(region or "hk", "化學檢測", "化学检测", "Chemical testing")}</a>
          <a href="{p}gene-testing.html">{T(region or "hk", "基因檢測服務", "基因检测服务", "Gene testing")}</a>
          <a href="{p}monitor.html">{T(region or "hk", "健康監測台", "健康监测台", "Health monitor")}</a>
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
    """Hong Kong desk: market + product through GBA context (STEM demoted)."""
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
        <p class="hero-headline">{T(r, "在香港把科研成果做成可進入市場的產品路徑。", "在香港把科研成果做成可进入市场的产品路径。", "Turning research into market-ready product pathways from Hong Kong.")}</p>
        <p class="hero-lead">{T(r, "合約、品牌與跨境通路在此對齊；廣州附屬公司支援研發落地。", "合约、品牌与跨境通路在此对齐；广州附属公司支援研发落地。", "Contracts, branding and cross-border routes align here; Guangzhou supports R&amp;D delivery.")}</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="services.html">{T(r, "了解業務", "了解业务", "Our services")}</a>
          <a class="btn btn-ghost" href="../case-study.html">{T(r, "查看案例", "查看案例", "Case study")}</a>
          <a class="btn btn-ghost" href="contact.html">{T(r, "聯絡我們", "联系我们", "Contact")}</a>
        </div>
      </div>
    </section>
    <section class="section section-dark">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label">{T(r, "本地情境", "本地情境", "Local context")}</span>
          <h2 class="section-title">{T(r, "大灣區窗口：市場與產品並重", "大湾区窗口：市场与产品并重", "Greater Bay Area window: market and product")}</h2>
          <p class="section-lead">{T(r, "香港匯聚資金、專業服務與國際合約習慣，同時面對跨境合規、產品定位與通路碎片化。我們協助把技術包裝成可談判、可試銷、可授權的產品敘事。", "香港汇聚资金、专业服务与国际合约习惯，同时面对跨境合规、产品定位与通路碎片化。我们协助把技术包装成可谈判、可试销、可授权的产品叙事。", "Hong Kong concentrates capital, professional services and international contracting — and still faces cross-border compliance, product positioning and fragmented channels. We help package technology into narratives that can be negotiated, piloted and licensed.")}</p>
        </div>
        <div class="home-grid reveal">
          <a class="home-tile" href="about.html"><div class="tile-num">01</div><h3>{T(r, "通路與合規張力", "通路与合规张力", "Access &amp; compliance tension")}</h3><p>{T(r, "同一配方或裝置，在港、內地與海外的標示、聲稱與進場門檻並不相同。", "同一配方或装置，在港、内地与海外的标示、声称与进场门槛并不相同。", "The same formula or device faces different labelling, claims and entry bars in HK, the mainland and overseas.")}</p></a>
          <a class="home-tile" href="services.html"><div class="tile-num">02</div><h3>{T(r, "產品怎麼說清楚", "产品怎么说清楚", "Making the product clear")}</h3><p>{T(r, "把技術優勢收斂成買家與合資方聽得懂的範圍、交付與邊界。", "把技术优势收敛成买家与合资方听得懂的范围、交付与边界。", "Condense technical strength into scope, deliverables and boundaries buyers and JV partners can act on.")}</p></a>
          <a class="home-tile" href="../patents.html"><div class="tile-num">03</div><h3>{T(r, "知識產權護航", "知识产权护航", "IP as market armour")}</h3><p>{T(r, "交底整理與申請節奏，與專利代理人協同——不作授權結果承諾。", "交底整理与申请节奏，与专利代理人协同——不作授权结果承诺。", "Disclosure organising and filing cadence with counsel — no grant promises.")}</p></a>
          <a class="home-tile" href="services.html"><div class="tile-num">04</div><h3>{T(r, "檢測與化學服務", "检测与化学服务", "Testing services")}</h3><p>{T(r, "基因檢測與化學檢測專頁見業務範圍，供合作方對齊適用場景與合規邊界。", "基因检测与化学检测专页见业务范围，供合作方对齐适用场景与合规边界。", "Gene and chemical testing pages are listed under Services — align use-cases and compliance boundaries.")}</p></a>
        </div>
      </div>
    </section>
    {photo("lab-microscope.jpg")}
    <section class="section">
      <div class="container split">
        <div class="reveal">
          <span class="section-label">{T(r, "我們如何幫忙", "我们如何帮忙", "How we help")}</span>
          <h2 class="section-title">{T(r, "市場對接＋產品落地", "市场对接＋产品落地", "Market access + product landing")}</h2>
          <p class="section-lead">{T(r, "技術轉移評估、專利申請協助、共同研發範圍書，以及面向香港與大灣區的產品敘事——先書面確認，再進場。", "技术转移评估、专利申请协助、共同研发范围书，以及面向香港与大湾区的产品叙事——先书面确认，再进场。", "Transfer assessments, patent-filing support, co-development scopes, and product narratives for Hong Kong and the GBA — written first, then on-site.")}</p>
          <a class="btn btn-dark" href="services.html">{T(r, "查看業務範圍", "查看业务范围", "See services")}</a>
        </div>
        <div class="split-visual has-photo reveal">
          <img src="../assets/media/tyler-portrait.jpg" alt="鄭迪珉 Tyler Tik Man Cheng" style="object-position:center top" />
        </div>
      </div>
    </section>
    {photo("city-skyline.jpg")}
  </main>'''
    return page_shell(region="hk", title="納米科研技術有限公司 · 香港", description="香港站：市場與產品落地", location="region", nav_current="home", main=main)


def home_us() -> str:
    """US desk: research, R&D, drugs, genetics, QC — through local pain points."""
    r = "us"
    main = f'''  <main class="layout-us">
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/biotech-lab.jpg')"></div>
      <div class="container">
        {region_bar("us", location="region")}
        <p class="section-label" style="color:var(--lilac)">United States</p>
        <h1 class="en">Nanotech Innovation Limited</h1>
        <p class="en" style="max-width:44ch;color:var(--purple-200)">Where US research intensity meets Asia execution — R&amp;D scopes, genetics partnerships, drug-adjacent programmes, and quality documentation written before travel.</p>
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
          <span class="section-label en">Local pressure</span>
          <h2 class="section-title en">Research strength, access friction</h2>
          <p class="section-lead en">US labs and biotechs lead in discovery, clinical culture and quality systems — yet cross-border data, sample logistics, counsel coordination and Asia manufacturing partners still create delays and ambiguity.</p>
        </div>
        <div class="service-blocks">
          <article class="service-block reveal"><div class="service-id">01</div><div><h2 class="en">R&amp;D and drug programmes</h2><p class="en">Written scopes for collaborative research, process discussions and Asia co-development — ownership and safety duties listed up front.</p></div></article>
          <article class="service-block reveal"><div class="service-id">02</div><div><h2 class="en">Genetics partnerships</h2><p class="en">Gene-testing service framing for education, consumer and partner use — non-diagnostic boundaries stated clearly; not medical advice.</p></div></article>
          <article class="service-block reveal"><div class="service-id">03</div><div><h2 class="en">Quality control discipline</h2><p class="en">Chemical testing and documentation pathways so specs, methods and acceptance criteria travel with the project — not after a failed shipment.</p></div></article>
          <article class="service-block reveal"><div class="service-id">04</div><div><h2 class="en">IP with counsel</h2><p class="en">Disclosure organising and jurisdiction checklists coordinated with patent counsel — no grant promises; global FTO deferred to counsel.</p></div></article>
        </div>
      </div>
    </section>
    {photo("science-research.jpg")}
    <section class="section section-alt">
      <div class="container split">
        <div class="reveal">
          <span class="section-label en">Next step</span>
          <h2 class="section-title en">Send a one-page research brief</h2>
          <p class="section-lead en">Subject “US”, organisation, and whether you need R&amp;D, genetics, QC or patent support.</p>
          <a class="btn btn-dark" href="mailto:tyler.cheng@alumni.ust.hk?subject=%5BNanotech%5D%20US">tyler.cheng@alumni.ust.hk</a>
        </div>
        <div class="split-visual has-photo reveal">
          <img src="../assets/media/collab-research.jpg" alt="" />
        </div>
      </div>
    </section>
  </main>'''
    return page_shell(region="us", title="Nanotech Innovation · United States", description="US desk — R&D, genetics, QC and IP support", location="region", nav_current="home", main=main)


def home_cn() -> str:
    """Mainland: R&D + market via Guangzhou affiliate; Simplified only."""
    r = "cn"
    main = f'''  <main class="layout-cn">
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/lab-workspace.jpg')"></div>
      <div class="container">
        {region_bar("cn", location="region")}
        <h1 class="zh-hans">纳米科研技术有限公司</h1>
        <p class="zh-hans">内地站面向研发落地与市场路径：与康纳科研技术（广州）有限公司协同原型与工艺，同时用香港主体对接跨境合约与产品叙事。</p>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label zh-hans">本地情境</span>
          <h2 class="section-title zh-hans">研发加速，市场与合规仍需对齐</h2>
          <p class="section-lead zh-hans">内地生物医药与材料创新活跃，但实验室成果到可试产、可谈判的产品包之间，常卡在工艺放大、检测证据、知识产权节奏与渠道语言不统一。</p>
        </div>
        <div class="timeline reveal" style="max-width:40rem">
          <div class="timeline-item"><strong class="zh-hans">1 · 痛点：证据链不完整</strong><p class="zh-hans">研发数据、化学检测与质量控制文件若不同步，下游买家与监管沟通成本陡增。</p></div>
          <div class="timeline-item"><strong class="zh-hans">2 · 痛点：研发与市场脱节</strong><p class="zh-hans">技术优势未能写成渠道与合作方可执行的范围、交付与边界。</p></div>
          <div class="timeline-item"><strong class="zh-hans">3 · 我们的做法</strong><p class="zh-hans">广州侧共研与检测协同，香港侧合约与跨境市场包装——先书面范围，再进场。</p></div>
        </div>
      </div>
    </section>
    {photo("lab-microscope.jpg")}
    <section class="section section-alt">
      <div class="container service-blocks">
        <article class="service-block reveal"><div class="service-id">01</div><div><h2 class="zh-hans">共同研发</h2><p class="zh-hans">与广州附属公司对齐原型、工艺与权属笔记，适合高校课题组与产业创新部门。</p></div></article>
        <article class="service-block reveal"><div class="service-id">02</div><div><h2 class="zh-hans">市场路径包装</h2><p class="zh-hans">技术转让评估、产品叙事与合作问题清单，服务内地到大湾区／海外的对接。</p></div></article>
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
    """Australia desk: market focus — Asia pathways, not STEM-first hero."""
    r = "au"
    main = f'''  <main class="layout-au">
    <section class="hero" style="min-height:70vh">
      <div class="hero-bg" aria-hidden="true"></div>
      <div class="hero-photo" aria-hidden="true" style="background-image:url('../assets/media/lab-microscope.jpg')"></div>
      <div class="container hero-content">
        {region_bar("au", location="region")}
        <h1 class="hero-brand en">Nanotech Innovation Limited</h1>
        <p class="hero-headline en">Australian partners bridging into Asian biotech markets — with written scopes before anyone flies.</p>
        <p class="hero-lead en">Strong local research and a careful regulatory culture; the gap is often commercial access into Hong Kong, Greater Bay Area and ASEAN channels.</p>
        <div class="hero-actions">
          <a class="btn btn-primary" href="services.html">Services</a>
          <a class="btn btn-ghost" href="contact.html">Contact</a>
        </div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label en">Local pressure</span>
          <h2 class="section-title en">Distance, diligence, and market translation</h2>
        </div>
        <ul class="insight-list">
          <li class="insight-item reveal"><div class="insight-meta">Access</div><h3 class="en">Asia partners feel far</h3><p class="en">Finding credible counterparties in Hong Kong or the mainland — and knowing what to put in a first pack — slows otherwise ready technologies.</p></li>
          <li class="insight-item reveal"><div class="insight-meta">Healthcare &amp; claims</div><h3 class="en">TGA-aware language</h3><p class="en">Product stories that work at home can trip overseas labelling and claims rules; we help flag boundaries early without inventing clinical claims.</p></li>
          <li class="insight-item reveal"><div class="insight-meta">What we bring</div><h3 class="en">Market packaging + IP cadence</h3><p class="en">Transfer assessments, patent-filing support with counsel, and testing enquiries so evidence travels with the commercial conversation.</p></li>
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
          <p class="section-lead en">Contracting via Nanotech Innovation Limited; Nanotech Innovation (Guangzhou) Limited for R&amp;D support. tyler.cheng@alumni.ust.hk</p>
          <a class="btn btn-dark" href="about.html">About</a>
        </div>
      </div>
    </section>
  </main>'''
    return page_shell(region="au", title="Nanotech Innovation · Australia", description="Australian desk — market pathways into Asia", location="region", nav_current="home", main=main)


def home_sea() -> str:
    """SEA desk: market focus across ASEAN; BTRDCC as optional bridge."""
    r = "sea"
    main = f'''  <main class="layout-sea">
    <section class="page-hero has-photo">
      <div class="page-hero-photo" aria-hidden="true" style="background-image:url('../assets/media/collab-research.jpg')"></div>
      <div class="container">
        {region_bar("sea", location="region")}
        <h1 class="en">Nanotech Innovation · Southeast Asia</h1>
        <p class="en" style="max-width:46ch;color:var(--purple-200)">ASEAN markets grow fast and unevenly — English-first partner intros, written scopes, and an optional bridge to BTRDCC in Nusantara when research consultation helps the commercial path.</p>
        <div class="hero-actions" style="margin-top:1.25rem">
          <a class="btn btn-primary" href="services.html">Services</a>
          <a class="btn btn-ghost" href="../btrdcc.html">BTRDCC</a>
        </div>
      </div>
    </section>
    <section class="section">
      <div class="container">
        <div class="section-head reveal">
          <span class="section-label en">Local pressure</span>
          <h2 class="section-title en">Fragmented access, shared ambition</h2>
          <p class="section-lead en">Healthcare regulation, import pathways and buyer language differ sharply across ASEAN. Teams often need a single commercial narrative that still respects each country’s claims and logistics reality.</p>
        </div>
        <div class="region-grid reveal">
          <a class="region-card" href="services.html"><span class="region-code">MARKET</span><h3 class="en">Partner and channel scoping</h3><p class="en">Who to talk to, what to send first, and what stays out of the first meeting — travel and materials listed up front.</p><span class="region-cta">See services →</span></a>
          <a class="region-card" href="../btrdcc.html"><span class="region-code">BRIDGE</span><h3 class="en">BTRDCC · Nusantara</h3><p class="en">Optional AI × biotech consultation link when Indonesia or regional R&amp;D questions sit beside the market brief.</p><span class="region-cta">Open BTRDCC →</span></a>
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
    return page_shell(region="sea", title="Nanotech Innovation · Southeast Asia", description="SEA desk — ASEAN market pathways", location="region", nav_current="home", main=main)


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
            "h2": T("us", "", "", "Research depth meets cross-border execution"),
            "lead": T(
                "us", "", "",
                "US partners operate in a high-bar research, drug-development and quality culture. The recurring friction is not ideas — it is aligning Asia co-development, genetics partnerships, QC evidence and counsel-ready disclosures without slowing the science.",
            ),
            "pain_h": T("us", "", "", "What slows programmes"),
            "pain": T(
                "us", "", "",
                "Sample and data logistics across jurisdictions; ambiguous ownership in early collaborations; product or assay claims that outrun evidence; and IP steps started without a jurisdiction plan. Global freedom-to-operate stays with counsel.",
            ),
            "help_h": T("us", "", "", "How Nanotech shows up"),
            "help": T(
                "us", "", "",
                "English-first written scopes for collaborative R&amp;D, genetics and chemical-testing enquiries with clear non-diagnostic / non-advice boundaries where needed, QC documentation pathways, and patent-filing support coordinated with counsel — never grant promises.",
            ),
        },
        "hk": {
            "label": T("hk", "香港", "香港", "Hong Kong"),
            "h2": T("hk", "合約與產品敘事的交匯點", "合约与产品叙事的交汇点", "Where contracts meet product narrative"),
            "lead": T(
                "hk",
                "香港連結國際資金、專業服務與大灣區製造／研發節奏。本地夥伴常同時面對：跨境聲稱差異、通路碎片，以及技術故事難以寫成買家可執行的範圍。",
                "香港连结国际资金、专业服务与大湾区制造／研发节奏。本地伙伴常同时面对：跨境声称差异、通路碎片，以及技术故事难以写成买家可执行的范围。",
                "Hong Kong links international capital, professional services and Greater Bay Area manufacturing / R&amp;D tempo. Local partners often face cross-border claims differences, fragmented channels, and technology stories that are hard to turn into buyer-ready scope.",
            ),
            "pain_h": T("hk", "常見風險", "常见风险", "Common risks"),
            "pain": T(
                "hk",
                "過早對外聲稱功效；港、內地與海外進場文件不一致；知識產權節奏落後於商業談判。",
                "过早对外声称功效；港、内地与海外进场文件不一致；知识产权节奏落后于商业谈判。",
                "Claims published too early; entry packs that diverge across HK, mainland and overseas; IP cadence lagging commercial talks.",
            ),
            "help_h": T("hk", "我們如何幫忙", "我们如何帮忙", "How we help"),
            "help": T(
                "hk",
                "以市場與產品為軸：技術轉移評估、產品敘事、專利申請協助（協同代理人），以及檢測服務查詢——廣州附屬公司支援研發落地。",
                "以市场与产品为轴：技术转让评估、产品叙事、专利申请协助（协同代理人），以及检测服务查询——广州附属公司支援研发落地。",
                "Market and product first: transfer assessment, product narrative, patent-filing support with counsel, and testing enquiries — Guangzhou affiliate for R&amp;D delivery.",
            ),
        },
        "cn": {
            "label": T("cn", "", "中国（内地）", ""),
            "h2": T("cn", "", "研发要快，市场路径也要清楚", ""),
            "lead": T(
                "cn", "",
                "内地创新活跃，广州及大湾区具备工艺与供应链优势。合作卡点往往出在：研发证据、检测与质量控制未同步，以及技术优势未能翻译成可谈判的市场包。",
                "",
            ),
            "pain_h": T("cn", "", "痛点与风险", ""),
            "pain": T(
                "cn", "",
                "工艺放大缺少书面验收；化学／基因检测边界不清；专利交底滞后；跨境合约主体与权属表述含糊。",
                "",
            ),
            "help_h": T("cn", "", "我们如何衔接", ""),
            "help": T(
                "cn", "",
                "研发＋市场双线：与康纳科研技术（广州）有限公司协同共研，香港主体对接跨境合约与产品包装；专利申请协助交由代理人出具法律意见。",
                "",
            ),
        },
        "au": {
            "label": T("au", "", "", "Australia"),
            "h2": T("au", "", "", "Strong science, long bridge to Asian markets"),
            "lead": T(
                "au", "", "",
                "Australian teams bring careful regulatory instincts and solid research. The practical gap is often market translation into Hong Kong, Greater Bay Area and ASEAN — who to approach, what evidence to carry, and how to keep claims disciplined.",
            ),
            "pain_h": T("au", "", "", "What gets in the way"),
            "pain": T(
                "au", "", "",
                "Distance and diligence cycles; partners who want Asia access without a first pack; labelling language that does not travel; IP and testing left until after a failed pitch.",
            ),
            "help_h": T("au", "", "", "How we help"),
            "help": T(
                "au", "", "",
                "Market packaging: transfer assessments, counsel-coordinated patent support, and chemical / gene-testing enquiries so evidence sits beside the commercial conversation. Education programmes remain available via the education page — not the hero of this desk.",
            ),
        },
        "sea": {
            "label": T("sea", "", "", "Southeast Asia"),
            "h2": T("sea", "", "", "One region, many market rules"),
            "lead": T(
                "sea", "", "",
                "ASEAN growth is real and uneven. Healthcare access, import pathways and buyer expectations differ by country; a single English brief still needs country-aware boundaries.",
            ),
            "pain_h": T("sea", "", "", "Friction we see"),
            "pain": T(
                "sea", "", "",
                "Fragmented counterparties; over-broad health claims; unclear logistics for samples or finished goods; research conversations that never connect to a market next step.",
            ),
            "help_h": T("sea", "", "", "How we help"),
            "help": T(
                "sea", "", "",
                "Market-first scoping from Hong Kong contracting, optional BTRDCC bridge in Nusantara when R&amp;D consultation helps, plus IP checklists and testing enquiries with compliance boundaries stated.",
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
        <p>{T(region, "納米科研技術有限公司（香港）與康納科研技術（廣州）有限公司。電郵 tyler.cheng@alumni.ust.hk。", "纳米科研技术有限公司（香港）与康纳科研技术（广州）有限公司。电邮 tyler.cheng@alumni.ust.hk。", "Nanotech Innovation Limited (Hong Kong) and Nanotech Innovation (Guangzhou) Limited. Email tyler.cheng@alumni.ust.hk.")}</p>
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
          <p class="section-lead">{T(region, "結構僅供識別合約與研發支援關係，不代表各地「只做某一項職能」的目錄式切分。", "结构仅供识别合约与研发支援关系，不代表各地「只做某一项职能」的目录式切分。", "Structure identifies contracting and R&amp;D support relationships — not a directory of single-function local offices.")}</p>
        </div>
        <div class="org-chart reveal">
          <div class="org-parent"><span class="org-name">Tyler, Inc</span></div>
          <ul class="org-children">
            <li><span class="org-name">Nanotech Innovation Limited</span><span class="org-meta">Hong Kong</span></li>
            <li><span class="org-name">Nanotech Innovation (Guangzhou) Limited</span><span class="org-meta">{T(region, "廣州 · 康納科研技術（廣州）有限公司", "广州 · 康纳科研技术（广州）有限公司", "Guangzhou · Nanotech Innovation (Guangzhou) Limited")}</span></li>
            <li><span class="org-name">BTRDCC</span><span class="org-meta">Nusantara</span></li>
            <li><span class="org-name">Cosmaire, Inc</span><span class="org-meta">United States</span></li>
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
            ("01", "", "", "Collaborative R&D", "", "", "Prototype and process discussions with Asia co-development notes — ownership and safety duties in writing.", None),
            ("02", "", "", "Patent application support", "", "", "Disclosure organising and jurisdiction cadence with counsel — no grant promises; FTO deferred to counsel.", "../patents.html"),
            ("03", "", "", "Chemical testing", "", "", "Method and specification pathways for materials and process QC — scope confirmed before samples move.", "../chemical-testing.html"),
            ("04", "", "", "Gene testing services", "", "", "Educational, consumer and partner framing with non-diagnostic / not-medical-advice boundaries where appropriate.", "../gene-testing.html"),
            ("05", "", "", "Technology transfer pack", "", "", "Assessment outline, partner questions and next-step options before travel.", "../technology-transfer.html"),
        ],
        "hk": [
            ("01", "技術轉移與產品包裝", "技术转让与产品包装", "Transfer &amp; product packaging", "評估範圍、產品敘事與下一步選項，服務香港與大灣區市場對接。", "评估范围、产品叙事与下一步选项，服务香港与大湾区市场对接。", "Assessment, product narrative and next steps for Hong Kong and GBA market talks.", "../technology-transfer.html"),
            ("02", "專利申請協助", "专利申请协助", "Patent application support", "交底整理與司法管轄區節奏，與專利代理人協同；不作授權結果承諾。", "交底整理与辖区节奏，与专利代理人协同；不作授权结果承诺。", "Disclosure organising and filing cadence with counsel — no grant promises.", "../patents.html"),
            ("03", "化學檢測", "化学检测", "Chemical testing", "為研發與品控對齊檢測範圍、方法與交付邊界。", "为研发与品控对齐检测范围、方法与交付边界。", "Align testing scope, methods and deliverable boundaries for R&amp;D and QC.", "../chemical-testing.html"),
            ("04", "基因檢測服務", "基因检测服务", "Gene testing services", "面向教育／消費／合作場景的查詢與流程說明；不作診斷保證，不替代醫護判斷。", "面向教育／消费／合作场景的查询与流程说明；不作诊断保证，不替代医护判断。", "Education, consumer and partner enquiries — no diagnostic guarantees; not a substitute for clinicians.", "../gene-testing.html"),
            ("05", "共同研發", "共同研发", "Collaborative R&amp;D", "原型與工藝討論，權屬與安全職責寫清楚；廣州附屬公司可協同。", "原型与工艺讨论，权属与安全职责写清楚；广州附属公司可协同。", "Prototype and process talks with clear ownership; Guangzhou affiliate can support.", None),
        ],
        "cn": [
            ("01", "", "共同研发", "", "", "与康纳科研技术（广州）有限公司协同原型、工艺与权属笔记。", "", None),
            ("02", "", "市场路径与技术转让", "", "", "书面评估、产品叙事与合作问题清单，服务内地到跨境对接。", "", "../technology-transfer.html"),
            ("03", "", "专利申请协助", "", "", "交底整理与辖区节奏，协同专利代理人；全球自由实施意见交由律师。", "", "../patents.html"),
            ("04", "", "化学检测", "", "", "为研发与质量控制对齐方法、规格与交付物边界。", "", "../chemical-testing.html"),
            ("05", "", "基因检测服务", "", "", "教育／消费／合作场景查询；明确非诊断、非医疗建议边界。", "", "../gene-testing.html"),
        ],
        "au": [
            ("01", "", "", "Asia market packaging", "", "", "Written briefs that translate Australian strength into Hong Kong / GBA / ASEAN conversations.", None),
            ("02", "", "", "Technology transfer pack", "", "", "Assessment outline and partner questions before travel.", "../technology-transfer.html"),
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
        "us": '<p class="en section-lead">US desk emphasis: research collaboration, genetics, quality control and counsel-coordinated IP — packaged for cross-border work.</p>',
        "hk": f'<p class="section-lead">{T("hk", "香港站強調市場與產品落地，並銜接專利、化學檢測與基因檢測服務。", "香港站强调市场与产品落地，并衔接专利、化学检测与基因检测服务。", "Hong Kong desk emphasises market and product landing, with patent, chemical and gene testing services.")}</p>',
        "cn": '<p class="zh-hans section-lead">内地站强调研发落地与市场路径，并提供专利与检测服务专页。</p>',
        "au": '<p class="en section-lead">Australian desk emphasises market pathways into Asia, with transfer, IP and testing support.</p>',
        "sea": '<p class="en section-lead">SEA desk emphasises ASEAN market access, with optional R&amp;D bridge and testing / IP support.</p>',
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
    """Education page — natural Chinese, no disclaimer buzzwords, no school names."""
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
    head_lead_hant = "本頁介紹可預訂的活動、專題與職涯規劃。不點名學校。"
    head_lead_hans = "本页介绍可预订的活动、专题与生涯规划。不点名学校。"
    head_lead_en = "Bookable events, projects, and career pathways. We do not name schools."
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
        "us": ("R&amp;D, genetics, QC &amp; IP", "研發、遺傳、品控與知識產權", "研发、遗传、品控与知识产权"),
        "hk": ("Market &amp; product for the GBA", "大灣區市場與產品落地", "大湾区市场与产品落地"),
        "cn": ("R&amp;D plus market pathways", "研發落地與市場路徑", "研发落地与市场路径"),
        "au": ("Asia market pathways", "對接亞洲市場路徑", "对接亚洲市场路径"),
        "sea": ("ASEAN market access", "東盟市場進入", "东盟市场进入"),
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
