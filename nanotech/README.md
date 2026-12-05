# Nanotech Innovation Limited · 納米科研技術有限公司

Official site (繁 / 简 / EN) with **five regional desks**:

| Code | Region | Entry |
| --- | --- | --- |
| `us` | United States | [us/index.html](us/index.html) |
| `hk` | Hong Kong | [hk/index.html](hk/index.html) |
| `cn` | Mainland China | [cn/index.html](cn/index.html) |
| `au` | Australia | [au/index.html](au/index.html) |
| `sea` | Southeast Asia | [sea/index.html](sea/index.html) |

Root [index.html](index.html) is the region gateway. Language toggle is separate from region.

## Page map

**Per region (`us/` `hk/` `cn/` `au/` `sea/`):**

- `index.html` — regional home  
- `about.html` — desk focus + group structure  
- `services.html` — concrete workstreams  
- `stem.html` — events, projects, career pathways (no school names)  
- `contact.html` — region-tagged enquiry  
- `founder.html` — founder  

**Shared (site root):**

- `insights.html`, `patents.html` (patent application support), `chemical-testing.html`, `gene-testing.html`, `monitor.html`, `case-study.html`, `technology-transfer.html`, `btrdcc.html`  
- Legacy `stem-education*.html` redirect into the gateway / regional STEM pages  

Regional desks emphasise local situation → pain points → how Nanotech helps (HK market+product; US R&amp;D/genetics/QC; CN R&amp;D+market; SEA/AU market). STEM stays demoted on regional homes.

Live app (when published): https://nanotech-innovation.apps.grok.bot  

## Local preview

```bash
cd nanotech
python3 -m http.server 8080 --bind 127.0.0.1
```

Open http://127.0.0.1:8080/

## Regenerate regional HTML

```bash
python3 nanotech/scripts/build_regions.py
```
