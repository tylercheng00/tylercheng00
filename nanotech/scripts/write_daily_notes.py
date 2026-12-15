#!/usr/bin/env python3
"""Write five biotech desk notes for the current Hong Kong date.

Notes follow that day's public wires (the news JSON). They are short and
specific. A fixed desk set is used when one has been written for that date;
otherwise the script drafts from the feed's own sentences plus a short
reaction. It does not invent trial numbers.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POOL = ROOT / "data" / "biotech-pool.json"
NEWS = ROOT / "data" / "biotech-news.json"
OUT = ROOT / "data" / "biotech-notes.json"
HK = timezone(timedelta(hours=8))
NOTES_PER_DAY = 5
# Keep today plus recent days so the commentary section stays fuller.
HISTORY_DAYS = 4

# Hand-checked against the primary sources on 25 Nov 2026 (Hong Kong).
# Later days are drafted by draft_note() from the feed.
DESK: dict[str, list[dict]] = {
    "2026-11-25": [
        {
            "id": "mend-2026-11-24",
            "publishedAt": "2026-11-24",
            "source": "Nature Biotechnology",
            "url": "https://www.nature.com/articles/s41587-026-03351-6",
            "title": {
                "zh-Hant": "DNA 進核這關，小鼠肝臟只認 BAF v3",
                "zh-Hans": "DNA 进核这关，小鼠肝脏只认 BAF v3",
                "en": "In mouse liver, only BAF v3 moved the DNA",
            },
            "body": {
                "zh-Hant": "Nature Biotechnology 11 月 24 日刊出 MEND：同一顆 LNP 裡再放一段 mRNA，讓細胞先做出輔助蛋白，再處理外來 DNA。小鼠肝臟裡，BAF v3 把表達拉到大約 16 倍；體外很亮的 PWWP 和 H3.3 融合蛋白，到了靜止期的肝細胞就沒有同樣倍數。HepG2 的排名不能直接拿去排肝靶配方。下一題是這些外來蛋白會不會讓方案變得不能重複給藥，而不是再堆一個體外倍數。",
                "zh-Hans": "Nature Biotechnology 11 月 24 日刊出 MEND：同一颗 LNP 里再放一段 mRNA，让细胞先做出辅助蛋白，再处理外来 DNA。小鼠肝脏里，BAF v3 把表达拉到大约 16 倍；体外很亮的 PWWP 和 H3.3 融合蛋白，到了静止期的肝细胞就没有同样倍数。HepG2 的排名不能直接拿去排肝靶配方。下一题是这些外来蛋白会不会让方案变得不能重复给药，而不是再堆一个体外倍数。",
                "en": "Nature Biotechnology on 24 November describes MEND: an extra mRNA in the same LNP so the cell makes a helper protein before it deals with the DNA. In mouse liver, BAF v3 reached about 16-fold over a plain DNA-LNP. The PWWP and H3.3 fusions that looked strong in dividing cells did not carry over. A HepG2 rank list is not a liver-formulation rank list. The next argument is whether those foreign proteins wreck redosing, not whether the in-vitro fold can be pushed higher.",
            },
        },
        {
            "id": "krro-121-2026-11-24",
            "publishedAt": "2026-11-24",
            "source": "Korro Bio / FDA orphan designation",
            "url": "https://www.techtimes.com/articles/331430/20261124/rna-editing-drug-krro-121-wins-fda-orphan-status-before-any-patient-ammonia-disorder-dosed.htm",
            "title": {
                "zh-Hant": "KRRO-121 的孤兒藥資格，病人還沒打第一針",
                "zh-Hans": "KRRO-121 的孤儿药资格，病人还没打第一针",
                "en": "KRRO-121 has an orphan label and zero patients dosed",
            },
            "body": {
                "zh-Hant": "11 月 24 日 Korro 說 FDA 給了 KRRO-121 孤兒藥資格，稿件把尿素循環障礙和肝性腦病都寫了進去。藥是 GalNAc 偶聯的寡核苷酸，招募細胞自己的 ADAR，改谷氨醯胺合成酶的 RNA，不是改 DNA，所以效力會掉，要再打。公司同時寫明兩種病人都還沒有人用過，第一批數據放到 2027 年下半年。歐洲先前的指定只覆蓋尿素循環障礙。孤兒藥資格是稅務抵免和獨佔期，不是療效證明。",
                "zh-Hans": "11 月 24 日 Korro 说 FDA 给了 KRRO-121 孤儿药资格，稿件把尿素循环障碍和肝性脑病都写了进去。药是 GalNAc 偶联的寡核苷酸，招募细胞自己的 ADAR，改谷氨酰胺合成酶的 RNA，不是改 DNA，所以效力会掉，要再打。公司同时写明两种病人都还没有人用过，第一批数据放到 2027 年下半年。欧洲先前的指定只覆盖尿素循环障碍。孤儿药资格是税务抵免和独占期，不是疗效证明。",
                "en": "On 24 November Korro said the FDA granted orphan designation to KRRO-121, and the release names both urea-cycle disorders and hepatic encephalopathy. The drug is a GalNAc oligonucleotide that recruits the cell's own ADAR to edit glutamine-synthetase RNA. It is not a DNA edit, so the change fades and has to be redosed. Korro also says no patient in either group has received it, with first data guided to the second half of 2027. The earlier European designation covered urea-cycle disorders only. Orphan status is a tax credit and an exclusivity clock, not evidence the drug works.",
            },
        },
        {
            "id": "mhra-gt-2026-11-24",
            "publishedAt": "2026-11-24",
            "source": "MHRA",
            "url": "https://www.gov.uk/government/news/mhra-sets-out-regulatory-approach-to-next-generation-innovation",
            "title": {
                "zh-Hant": "英國把基因編輯寫進定義，審批門檻沒有一起降下來",
                "zh-Hans": "英国把基因编辑写进定义，审批门槛没有一起降下来",
                "en": "The UK rewrote the gene-therapy definition, not the approval bar",
            },
            "body": {
                "zh-Hant": "MHRA 11 月 24 日公布基因治療監管諮詢的回應。83% 回應者支持改《2012 年人體藥品規例》裡的定義，讓一部分合成基因治療和基因組編輯產品可以放進現有的先進療法框架。已獲批的藥不用重新歸類。稿件寫得很直：安全、質量、療效的標準不變。對做編輯載體的人，有用的是「算不算基因治療藥」這句開始有方向；審評時鐘不會因此變短。修例仍要走國際通報和國會。",
                "zh-Hans": "MHRA 11 月 24 日公布基因治疗监管咨询的回应。83% 回应者支持改《2012 年人体药品规例》里的定义，让一部分合成基因治疗和基因组编辑产品可以放进现有的先进疗法框架。已获批的药不用重新归类。稿件写得很直：安全、质量、疗效的标准不变。对做编辑载体的人，有用的是「算不算基因治疗药」这句开始有方向；审评时钟不会因此变短。修例仍要走国际通报和国会。",
                "en": "On 24 November the MHRA published the response on gene-therapy regulation. Eighty-three percent of respondents backed changing the definition in the Human Medicines Regulations 2012 so some synthetic gene therapies and genome-editing products sit inside the existing advanced-therapy framework. Licensed medicines would not be reclassified. The release is plain that safety, quality and efficacy standards stay put. Useful if you needed to know whether an editing product is a gene therapy at all. Useless if you hoped the review clock got shorter. The amendment still needs international notification and Parliament.",
            },
        },
        {
            "id": "welgemda-2026-11-23",
            "publishedAt": "2026-11-23",
            "source": "FDA",
            "url": "https://www.fda.gov/news-events/press-announcements/fda-approves-first-treatment-limb-girdle-muscular-dystrophy-type-2ir9",
            "title": {
                "zh-Hant": "LGMD2I/R9 第一個藥是口服核糖醇，不是基因治療",
                "zh-Hans": "LGMD2I/R9 第一个药是口服核糖醇，不是基因治疗",
                "en": "The first LGMD2I/R9 drug is oral ribitol, not a gene therapy",
            },
            "body": {
                "zh-Hant": "FDA 11 月 23 日批了 Welgemda（ribitol 口服溶液），給體重至少 30 公斤、FKRP 相關的 LGMD2I/R9。這是肢帶型肌營養不良裡第一個獲批的藥。機制尚未完全講清，方向是補回 α-dystroglycan 上的糖鏈，不是把基因送回去。NCT05775848 收了 112 人，這次批的是 12 個月中期分析，試驗本身寫到 36 個月。BridgeBio 報 100 米步行速度相對安慰劑多 0.27 米/秒。標籤上腹瀉是 39%，甘露醇對照組是 53%，腸胃反應要連對照一起讀。心臟結果這次中期沒有。",
                "zh-Hans": "FDA 11 月 23 日批了 Welgemda（ribitol 口服溶液），给体重至少 30 公斤、FKRP 相关的 LGMD2I/R9。这是肢带型肌营养不良里第一个获批的药。机制尚未完全讲清，方向是补回 α-dystroglycan 上的糖链，不是把基因送回去。NCT05775848 收了 112 人，这次批的是 12 个月中期分析，试验本身写到 36 个月。BridgeBio 报 100 米步行速度相对安慰剂多 0.27 米/秒。标签上腹泻是 39%，甘露醇对照组是 53%，肠胃反应要连对照一起读。心脏结果这次中期没有。",
                "en": "On 23 November the FDA approved Welgemda (ribitol oral solution) for FKRP-related LGMD2I/R9 in people weighing at least 30 kg. It is the first approved drug for a limb-girdle muscular dystrophy. The mechanism is not fully worked out; the idea is to restore the sugar chain on alpha-dystroglycan, not to deliver a gene. NCT05775848 randomised 112 people. Approval rests on a 12-month interim of a study written out to 36 months. BridgeBio reports a 0.27 m/s benefit on the 100-metre timed test versus placebo. On the label, diarrhoea is 39% on drug and 53% on the mannitol control, so the gut signal only makes sense next to that control. Cardiac outcomes were not in this interim.",
            },
        },
        {
            "id": "denv-n8r-2026-11-23",
            "publishedAt": "2026-11-23",
            "source": "Scientific Reports",
            "url": "https://www.nature.com/articles/s41598-026-82004-9",
            "title": {
                "zh-Hant": "四價登革熱 mRNA：先把 DENV2 的份量壓下去",
                "zh-Hans": "四价登革热 mRNA：先把 DENV2 的份量压下去",
                "en": "A tetravalent dengue mRNA, with DENV2 turned down",
            },
            "body": {
                "zh-Hant": "Scientific Reports 11 月 23 日，韓文忠團隊的四價登革熱 mRNA-LNP。信封蛋白第 8 位天冬酰胺改成精氨酸（N8R），脂質用 AS-CL-28，四型 mRNA 配成 4:1:4:4，用來壓 DENV2 的免疫主導。被動保護裡，N8R 對多個血清型多了一層保護。登革熱疫苗的老問題是抗體依賴增強：交叉但中和不足的抗體會幫病毒進細胞。這篇處理的是配比和一個表位，數據停在動物和血清轉移。不能寫成已經平衡好的臨床疫苗。",
                "zh-Hans": "Scientific Reports 11 月 23 日，韩文忠团队的四价登革热 mRNA-LNP。信封蛋白第 8 位天冬酰胺改成精氨酸（N8R），脂质用 AS-CL-28，四型 mRNA 配成 4:1:4:4，用来压 DENV2 的免疫主导。被动保护里，N8R 对多个血清型多了一层保护。登革热疫苗的老问题是抗体依赖增强：交叉但中和不足的抗体会帮病毒进细胞。这篇处理的是配比和一个表位，数据停在动物和血清转移。不能写成已经平衡好的临床疫苗。",
                "en": "Scientific Reports on 23 November, from Han-Chung Wu's group: a tetravalent dengue mRNA-LNP. Asparagine 8 on the envelope protein is switched to arginine (N8R), the ionisable lipid is AS-CL-28, and the four mRNAs are mixed 4:1:4:4 so DENV2 does not dominate the response. In passive-protection tests the N8R change added protection across serotypes. Dengue vaccines fail when cross-reactive, weakly neutralising antibodies help the virus into cells. This paper is about ratio and one epitope. The data stop at animals and transferred serum. That is not a clinically balanced vaccine.",
            },
        },
    ],
    "2026-12-14": [
        {
            "id": "kindosys-pdcd-2026-12-11",
            "publishedAt": "2026-12-11",
            "source": "FDA",
            "url": "https://www.fda.gov/news-events/press-announcements/fda-approves-first-treatment-primary-pyruvate-dehydrogenase-complex-deficiency",
            "title": {
                "zh-Hant": "PDCD 第一個藥是口服二氯乙酸，證據不只來自一項隨機試驗",
                "zh-Hans": "PDCD 第一个药是口服二氯乙酸，证据不只来自一项随机试验",
                "en": "The first PDCD drug is oral dichloroacetate, and the evidence is not one trial alone",
            },
            "body": {
                "zh-Hant": "FDA 12 月 11 日批了 Kindosys（sodium dichloroacetate），給原發性丙酮酸脫氫酶複合體缺乏症，這是該病第一個獲批治療。藥是口服溶液，也可經胃管給。開始前要做基因檢測，因為代謝影響劑量。療效材料包括隨機安慰劑對照試驗 NCT02616484、回顧性自然史，以及擴大使用計畫的數據。FDA 寫：與配對的未治療病人比較，用藥者在 3.5 年期間死亡風險約降低 83%。這是生存分析，不是把整份批准都寫成單一隨機試驗終點。常見不良反應有呼吸道感染、震顫、腹瀉。說明書還寫了周圍神經病變和酮酸中毒，動物研究顯示懷孕期間用藥對胎兒發育有害。指定包括 Fast Track、孤兒藥、罕見兒科疾病和優先審評。獲批方是 Saol Therapeutics。稿件沒有把這次稱為加速批准。",
                "zh-Hans": "FDA 12 月 11 日批了 Kindosys（sodium dichloroacetate），给原发性丙酮酸脱氢酶复合体缺乏症，这是该病第一个获批治疗。药是口服溶液，也可经胃管给。开始前要做基因检测，因为代谢影响剂量。疗效材料包括随机安慰剂对照试验 NCT02616484、回顾性自然史，以及扩大使用计划的数据。FDA 写：与配对的未治疗病人比较，用药者在 3.5 年期间死亡风险约降低 83%。这是生存分析，不是把整份批准都写成单一随机试验终点。常见不良反应有呼吸道感染、震颤、腹泻。说明书还写了周围神经病变和酮酸中毒，动物研究显示怀孕期间用药对胎儿发育有害。指定包括 Fast Track、孤儿药、罕见儿科疾病和优先审评。获批方是 Saol Therapeutics。稿件没有把这次称为加速批准。",
                "en": "On 11 December the FDA approved Kindosys (sodium dichloroacetate) for primary pyruvate dehydrogenase complex deficiency, the first approved treatment for that disease. It is an oral solution and can also go through a feeding tube. A genetic test comes first, because metabolism changes the dose. The evidence package is a randomised placebo-controlled trial, NCT02616484, plus a retrospective natural-history study and Expanded Access data. The FDA says that, against matched untreated patients, treated patients had about an 83% lower risk of death over 3.5 years. That is a survival analysis, not a claim that the whole approval rests on one randomised endpoint. Common adverse reactions include respiratory infection, tremor and diarrhoea. The label also flags peripheral neuropathy and ketoacidosis, and animal studies showed fetal harm in pregnancy. The drug had Fast Track, orphan, rare pediatric disease and priority review designations. The approval went to Saol Therapeutics. The release does not call this an accelerated approval.",
            },
        },
        {
            "id": "cas12a2-ptrdna-2026-12-13",
            "publishedAt": "2026-12-13",
            "source": "Nature Communications",
            "url": "https://www.nature.com/articles/s41467-026-80421-y",
            "title": {
                "zh-Hant": "Cas12a2 先切腫瘤 PDK1 mRNA，再放出 PD-L1 siRNA",
                "zh-Hans": "Cas12a2 先切肿瘤 PDK1 mRNA，再放出 PD-L1 siRNA",
                "en": "Cas12a2 cuts tumour PDK1 mRNA first, then releases PD-L1 siRNA",
            },
            "body": {
                "zh-Hant": "Nature Communications 12 月 13 日刊出上海團隊的 ptrDNA：DNA 納米籠裡同時放 PD-L1 siRNA 和 CRISPR/Cas12a2。腫瘤裡較高的 PDK1 mRNA 被 Cas12a2 認出後，順式切開這段 mRNA，反式再切開納米籠，把裡面的 PD-L1 siRNA 放出來。論文寫的是原位 4T1 乳腺癌生長和晚期 4T1 肺轉移都受到抑制，機制寫成代謝加免疫。數據停在小鼠腫瘤模型。沒有人體劑量，也沒有人體療效。下一題是這種 mRNA 觸發的釋放，在人的腫瘤裡是否同樣只在 PDK1 高的地方打開。",
                "zh-Hans": "Nature Communications 12 月 13 日刊出上海团队的 ptrDNA：DNA 纳米笼里同时放 PD-L1 siRNA 和 CRISPR/Cas12a2。肿瘤里较高的 PDK1 mRNA 被 Cas12a2 认出后，顺式切开这段 mRNA，反式再切开纳米笼，把里面的 PD-L1 siRNA 放出来。论文写的是原位 4T1 乳腺癌生长和晚期 4T1 肺转移都受到抑制，机制写成代谢加免疫。数据停在小鼠肿瘤模型。没有人体剂量，也没有人体疗效。下一题是这种 mRNA 触发的释放，在人的肿瘤里是否同样只在 PDK1 高的地方打开。",
                "en": "Nature Communications on 13 December, from a Shanghai group: ptrDNA, a DNA nanocage loaded with PD-L1 siRNA and CRISPR/Cas12a2. Cas12a2 recognises the higher PDK1 mRNA in tumour cells, cuts that mRNA in cis, then cuts the cage in trans and releases the PD-L1 siRNA. The paper reports suppressed growth of orthotopic 4T1 breast tumours and of late-stage 4T1 lung metastasis, framed as combined metabolic and immune control. The data stop at mouse tumour models. There is no human dose and no human efficacy. The next question is whether an mRNA-triggered release stays that selective in human tumours.",
            },
        },
        {
            "id": "mitpd-pdl1-2026-12-13",
            "publishedAt": "2026-12-13",
            "source": "Nature Communications",
            "url": "https://www.nature.com/articles/s41467-026-80382-2",
            "title": {
                "zh-Hant": "PD-L1 膜上和細胞內一起降解，數字停在小鼠",
                "zh-Hans": "PD-L1 膜上和细胞内一起降解，数字停在小鼠",
                "en": "Membrane and intracellular PD-L1 degraded together, in mice",
            },
            "body": {
                "zh-Hant": "Nature Communications 12 月 13 日，郎饒團隊的 miTPD：把針對 PD-L1 的 PROTAC 裝進 pH 可激活的脂質體，再和表面帶 PD-1 的細胞來源納米囊泡融合。膜上的 PD-L1 被 PD-1 拉進溶酶體先降解；內體和溶酶體的酸再把 PROTAC 放到胞質，繼續降解細胞內 PD-L1。小鼠黑色素瘤裡，膜上和胞內 PD-L1 都下降，抗腫瘤免疫增強，動物存活延長。改成 CAR 版本後，論文寫顱內膠質瘤的 PD-L1 下降，並在小鼠膠質母細胞瘤模型裡有 40% 活過 80 天。這仍是小鼠數據。檢查點抗體失敗，有一部分是胞內蛋白又回到膜上；這篇處理的是那個回流，不是已經可以給人用的降解藥。",
                "zh-Hans": "Nature Communications 12 月 13 日，郎饶团队的 miTPD：把针对 PD-L1 的 PROTAC 装进 pH 可激活的脂质体，再和表面带 PD-1 的细胞来源纳米囊泡融合。膜上的 PD-L1 被 PD-1 拉进溶酶体先降解；内体和溶酶体的酸再把 PROTAC 放到胞质，继续降解细胞内 PD-L1。小鼠黑色素瘤里，膜上和胞内 PD-L1 都下降，抗肿瘤免疫增强，动物存活延长。改成 CAR 版本后，论文写颅内胶质瘤的 PD-L1 下降，并在小鼠胶质母细胞瘤模型里有 40% 活过 80 天。这仍是小鼠数据。检查点抗体失败，有一部分是胞内蛋白又回到膜上；这篇处理的是那个回流，不是已经可以给人用的降解药。",
                "en": "Nature Communications on 13 December, from Lang Rao’s group: miTPD. A PD-L1 PROTAC is loaded into pH-activatable liposomes, which are then fused with cell-derived nanovesicles that display PD-1. PD-1 engagement sends membrane PD-L1 into lysosomes first. Endolysosomal acid then releases the PROTAC into the cytosol to degrade intracellular PD-L1. In mouse melanoma models the paper reports lower membrane and intracellular PD-L1, stronger antitumour immunity and longer survival. A CAR-modified version is reported to lower PD-L1 in intracranial tumours, with 40% survival beyond 80 days in a mouse glioblastoma model. Those figures are still mouse data. Checkpoint antibodies fail in part because intracellular protein returns to the membrane. This paper is aimed at that recycling. It is not a degrader ready for people.",
            },
        },
        {
            "id": "crispr-saureus-2026-12-12",
            "publishedAt": "2026-12-12",
            "source": "npj Antimicrobials and Resistance",
            "url": "https://www.nature.com/articles/s44259-026-00293-6",
            "title": {
                "zh-Hant": "金葡菌的 CRISPR 抗菌，殺傷數字來自體外",
                "zh-Hans": "金葡菌的 CRISPR 抗菌，杀伤数字来自体外",
                "en": "The S. aureus CRISPR kill counts are still in vitro",
            },
            "body": {
                "zh-Hant": "npj Antimicrobials and Resistance 12 月 12 日，田納西大學團隊把 CRISPR-Cas 做成針對金黃色葡萄球菌的序列特異性抗菌劑。他們篩了 20 個必需基因和防禦基因的嚮導 RNA，裝進類噬菌體顆粒遞送。單嚮導設計相對非靶向對照，最多做到約 4-log10 的活菌下降；多重靶向裡最好的設計是 4.7-log10。論文寫必需基因和防禦基因一起打，例如 rpoB 加 lexA，對多株臨床 MRSA 和生物膜都比對照抗生素更有效。作者申報了臨時專利。這些是體外和配方數據。沒有病人，也沒有臨床感染終點。",
                "zh-Hans": "npj Antimicrobials and Resistance 12 月 12 日，田纳西大学团队把 CRISPR-Cas 做成针对金黄色葡萄球菌的序列特异性抗菌剂。他们筛了 20 个必需基因和防御基因的向导 RNA，装进类噬菌体颗粒递送。单向导设计相对非靶向对照，最多做到约 4-log10 的活菌下降；多重靶向里最好的设计是 4.7-log10。论文写必需基因和防御基因一起打，例如 rpoB 加 lexA，对多株临床 MRSA 和生物膜都比对照抗生素更有效。作者申报了临时专利。这些是体外和配方数据。没有病人，也没有临床感染终点。",
                "en": "npj Antimicrobials and Resistance on 12 December, from the University of Tennessee: CRISPR-Cas antimicrobials aimed at Staphylococcus aureus. The group screened guide RNAs for twenty essential and defensive genes and packaged the systems in phage-like particles. Single-guide designs reached up to about a 4-log10 drop in viability versus a non-targeting control. The best multiplexed design reached a 4.7-log10 reduction. Cotargets such as rpoB and lexA are reported to kill diverse clinical MRSA isolates and to work in biofilms better than the comparator antibiotics. The authors disclose a provisional patent. These are laboratory and formulation results. No patients were treated, and there is no clinical infection endpoint.",
            },
        },
        {
            "id": "feptac-vim-2026-12-11",
            "publishedAt": "2026-12-11",
            "source": "Nature Nanotechnology",
            "url": "https://www.nature.com/articles/s41565-026-02355-2",
            "title": {
                "zh-Hant": "氟肽納米粒降解胞外蛋白，腫瘤消退寫在小鼠裡",
                "zh-Hans": "氟肽纳米粒降解胞外蛋白，肿瘤消退写在小鼠里",
                "en": "A fluoropeptide nanoparticle degrades extracellular proteins in mice",
            },
            "body": {
                "zh-Hant": "Nature Nanotechnology 12 月 11 日刊出 FEPTAC：氟肽自組裝成納米粒，靠吸附的抗體抓住胞外蛋白或膜蛋白，再送去降解。氟介導的作用讓顆粒帶上富含波形蛋白的蛋白冠，從而走波形蛋白依賴的自噬溶酶體路徑，並加強溶酶體酸化。雙靶向設計被寫成可以同時降解多個蛋白，在轉移性和免疫原性弱的小鼠腫瘤模型裡恢復 T 細胞殺傷，並出現持久的腫瘤消退。論文自己把轉化潛力寫進去了。現有圖和摘要停在細胞和小鼠，包括 A549、NCI-H1975 和 B16F10。沒有人體給藥。蛋白冠在血清裡會變，小鼠腫瘤消退不能直接寫成臨床遞送平台。",
                "zh-Hans": "Nature Nanotechnology 12 月 11 日刊出 FEPTAC：氟肽自组装成纳米粒，靠吸附的抗体抓住胞外蛋白或膜蛋白，再送去降解。氟介导的作用让颗粒带上富含波形蛋白的蛋白冠，从而走波形蛋白依赖的自噬溶酶体路径，并加强溶酶体酸化。双靶向设计被写成可以同时降解多个蛋白，在转移性和免疫原性弱的小鼠肿瘤模型里恢复 T 细胞杀伤，并出现持久的肿瘤消退。论文自己把转化潜力写进去了。现有图和摘要停在细胞和小鼠，包括 A549、NCI-H1975 和 B16F10。没有人体给药。蛋白冠在血清里会变，小鼠肿瘤消退不能直接写成临床递送平台。",
                "en": "Nature Nanotechnology on 11 December describes FEPTAC: fluoropeptides self-assemble into nanoparticles that capture extracellular or membrane proteins with adsorbed antibodies and send them for degradation. Fluorine-mediated interactions give the particle a vimentin-rich corona, which routes it through vimentin-dependent autolysosomal trafficking and increases lysosomal acidification. Dual-target designs are reported to degrade more than one protein, restore T-cell killing and produce durable tumour regression in metastatic and poorly immunogenic mouse tumour models. The paper itself claims translational potential. The figures and abstract stop at cells and mice, including A549, NCI-H1975 and B16F10. Nobody has been dosed. A serum protein corona can change, so mouse tumour regression is not yet a clinical delivery platform.",
            },
        },
    ],
    "2026-12-15": [
        {
            "id": "zolgensma-tumor-probe-2026-12-09",
            "publishedAt": "2026-12-09",
            "source": "Nature Biotechnology",
            "url": "https://www.nature.com/articles/s41587-026-03413-9",
            "title": {
                "zh-Hant": "Zolgensma 的腫瘤信號，FDA 在查插入致癌",
                "zh-Hans": "Zolgensma 的肿瘤信号，FDA 在查插入致癌",
                "en": "FDA is probing tumour cases after Zolgensma, not recalling it",
            },
            "body": {
                "zh-Hant": "Nature Biotechnology 12 月 9 日簡訊：FDA 正在評估接受過 Novartis 脊髓性肌萎縮症基因治療 Zolgensma（onasemnogene abeparvovec-xioi）的兒童腫瘤個案。公司已向全球回報約 9 例可能惡性腫瘤，分母是約 6,000 名接受過這款 AAV9 療法的病人。藥 2019 年獲批，給兩歲以下 SMA，把功能性 SMN1 送進運動神經元。焦點是插入致癌：病毒載體意外插入宿主基因組後，是否促成惡性病。這是安全性審查，不是撤市。病例數相對用藥人數要一起讀，也還不能直接寫成因果已定。",
                "zh-Hans": "Nature Biotechnology 12 月 9 日简讯：FDA 正在评估接受过 Novartis 脊髓性肌萎缩症基因治疗 Zolgensma（onasemnogene abeparvovec-xioi）的儿童肿瘤个案。公司已向全球回报约 9 例可能恶性肿瘤，分母是约 6,000 名接受过这款 AAV9 疗法的病人。药 2019 年获批，给两岁以下 SMA，把功能性 SMN1 送进运动神经元。焦点是插入致癌：病毒载体意外插入宿主基因组后，是否促成恶性病。这是安全性审查，不是撤市。病例数相对用药人数要一起读，也还不能直接写成因果已定。",
                "en": "Nature Biotechnology on 9 December: the FDA is evaluating tumour cases in children previously treated with Novartis’s SMA gene therapy Zolgensma (onasemnogene abeparvovec-xioi). Novartis has reported about nine potential malignancies globally among roughly 6,000 patients who received the AAV9 therapy. The drug was approved in 2019 for SMA under age two and delivers a functional SMN1 gene via AAV9. The concern named in the brief is insertional oncogenesis. This is a safety probe, not a withdrawal. Nine cases against thousands treated still have to be read as a numerator and a denominator, and causality is not settled in the brief.",
            },
        },
        {
            "id": "youngev-mrna-2026-12-09",
            "publishedAt": "2026-12-09",
            "source": "Nature",
            "url": "https://www.nature.com/articles/s41586-026-11131-0",
            "title": {
                "zh-Hant": "年輕供體巨噬外泌體，把老年小鼠的 mRNA 疫苗反應拉回來",
                "zh-Hans": "年轻供体巨噬外泌体，把老年小鼠的 mRNA 疫苗反应拉回来",
                "en": "Young-donor macrophage EVs lift aged-mouse mRNA vaccine responses",
            },
            "body": {
                "zh-Hant": "Nature 12 月 9 日，Mitchell 團隊：從年輕供體脂多醣激活巨噬細胞分離的小細胞外囊泡（YoungEV），能短暫改善老年樹突狀細胞的抗原呈遞、共刺激、IL-12p70 和遷移，從而增強老年小鼠對 mRNA–LNP 的體液和細胞免疫。AgedEV 做不到同樣效果。論文還寫 YoungEV 提高 SARS-CoV-2 疫苗反應，並改善治療性腫瘤 mRNA 疫苗在老年小鼠裡的效果；人體部分停在老年供體單核來源樹突狀細胞的體外實驗。機制指向囊泡相關 eNAMPT 和 NAD。數據主體是小鼠和體外。還沒有人體接種終點。",
                "zh-Hans": "Nature 12 月 9 日，Mitchell 团队：从年轻供体脂多糖激活巨噬细胞分离的小细胞外囊泡（YoungEV），能短暂改善老年树突状细胞的抗原呈递、共刺激、IL-12p70 和迁移，从而增强老年小鼠对 mRNA–LNP 的体液和细胞免疫。AgedEV 做不到同样效果。论文还写 YoungEV 提高 SARS-CoV-2 疫苗反应，并改善治疗性肿瘤 mRNA 疫苗在老年小鼠里的效果；人体部分停在老年供体单核来源树突状细胞的体外实验。机制指向囊泡相关 eNAMPT 和 NAD。数据主体是小鼠和体外。还没有人体接种终点。",
                "en": "Nature on 9 December, from Michael Mitchell’s group: small extracellular vesicles from LPS-activated young-donor macrophages (YoungEV) transiently improve antigen presentation, co-stimulation, IL-12p70 and migration in aged dendritic cells, and thereby strengthen humoral and cellular responses to mRNA–LNP vaccination in aged mice. Matched aged-donor EVs do not. The paper also reports better SARS-CoV-2 vaccine readouts and stronger therapeutic tumour mRNA vaccination in aged mice. The human piece stops at older-adult monocyte-derived DCs in vitro. EV-associated eNAMPT and NAD support are part of the mechanism claim. The efficacy data are mouse and cell work. There is no human vaccination endpoint.",
            },
        },
        {
            "id": "voyager-vy7523-2026-12-10",
            "publishedAt": "2026-12-10",
            "source": "BioPharma Dive",
            "url": "https://www.biopharmadive.com/news/voyager-discontinue-alzheimers-tau-antibody-gene-therapy/876965/",
            "title": {
                "zh-Hant": "Voyager 停掉 tau 抗體，下一支是剛進人體的基因沉默",
                "zh-Hans": "Voyager 停掉 tau 抗体，下一支是刚进人体的基因沉默",
                "en": "Voyager drops its tau antibody; the next shot is a gene silencer",
            },
            "body": {
                "zh-Hant": "BioPharma Dive 12 月 10 日：Voyager 中止阿爾茨海默病候選藥 VY7523。這是一支針對 tau 的抗體，中期試驗沒有減慢腦內 tau 病變生長。安全性寫成沒有出現類澱粉相關影像異常那種腦腫脹。公司把注意力轉到剛開始人體試驗的基因治療：用自家載體把基因沉默藥物送進腦，一期最多收約 18 名突變驅動病人。Leerink 分析師把抗體失敗讀成「抗體可能不是打 tau 的合適模態」。停掉的是抗體線，不是整個公司的阿茲海默計畫。股價當日大跌是市場反應，不是療效數據本身。",
                "zh-Hans": "BioPharma Dive 12 月 10 日：Voyager 中止阿尔茨海默病候选药 VY7523。这是一支针对 tau 的抗体，中期试验没有减慢脑内 tau 病变生长。安全性写成没有出现类淀粉相关影像异常那种脑肿胀。公司把注意力转到刚开始人体试验的基因治疗：用自家载体把基因沉默药物送进脑，一期最多收约 18 名突变驱动病人。Leerink 分析师把抗体失败读成「抗体可能不是打 tau 的合适模态」。停掉的是抗体线，不是整个公司的阿尔茨海默计划。股价当日大跌是市场反应，不是疗效数据本身。",
                "en": "BioPharma Dive on 10 December: Voyager is ending VY7523, its tau-directed Alzheimer’s antibody, after a mid-stage study failed to slow growth of tau lesions. The drug was described as safe, without the brain-swelling signal linked to amyloid antibodies. Attention shifts to a gene-silencing Alzheimer’s candidate just entering human testing, delivered with Voyager’s own brain-going vector, in a Phase 1 that may enrol up to about 18 people with mutation-driven disease. A Leerink note reads the failure as evidence that antibodies may be the wrong modality against tau. The antibody line is gone; the Alzheimer’s programme is not. The share-price drop is a market reaction, not an efficacy readout of the gene therapy.",
            },
        },
        {
            "id": "taxol-biosynthesis-2026-12-12",
            "publishedAt": "2026-12-12",
            "source": "Nature Chemical Biology",
            "url": "https://www.sciencedaily.com/releases/2026/12/261212075349.htm",
            "title": {
                "zh-Hant": "紫杉醇完整生合成路徑寫出來了，菸草裡做出可比含量",
                "zh-Hans": "紫杉醇完整生合成路径写出来了，烟草里做出可比含量",
                "en": "A full paclitaxel pathway, with taxol titres in engineered tobacco",
            },
            "body": {
                "zh-Hant": "哥本哈根大學團隊在 Nature Chemical Biology 報告完整的紫杉醇（paclitaxel / taxol）生合成路徑，並把二十多個紅豆杉基因轉進 Nicotiana benthamiana，證明菸草裡可以逐步跑完整條路徑，產量寫成接近紅豆杉樹皮的天然水平。ScienceDaily 12 月 12 日轉述這篇。實用意義是之後可用植物或酵母發酵取代冗長半合成。作者自己說下一步是把基因穩定整合進去，才能談溫室規模；現在還要每次導入。這不是臨床新適應症，也不是已經便宜的藥廠工藝。路徑圖有了，規模化還沒有。",
                "zh-Hans": "哥本哈根大学团队在 Nature Chemical Biology 报告完整的紫杉醇（paclitaxel / taxol）生合成路径，并把二十多个红豆杉基因转进 Nicotiana benthamiana，证明烟草里可以逐步跑完整条路径，产量写成接近红豆杉树皮的天然水平。ScienceDaily 12 月 12 日转述这篇。实用意义是之后可用植物或酵母发酵取代冗长半合成。作者自己说下一步是把基因稳定整合进去，才能谈温室规模；现在还要每次导入。这不是临床新适应症，也不是已经便宜的药厂工艺。路径图有了，规模化还没有。",
                "en": "A University of Copenhagen group reports in Nature Chemical Biology the complete biosynthetic pathway to paclitaxel (taxol) and shows that moving more than twenty yew genes into Nicotiana benthamiana can run the pathway step by step, with titres described as comparable to natural yew bark. ScienceDaily summarised the paper on 12 December. The practical claim is a route to plant or yeast production instead of long semi-synthesis. The authors say stable genomic integration is still required before greenhouse-scale work; the current tobacco system needs the genes introduced each time. This is not a new clinical indication and not a cheap commercial process yet. The blueprint exists. Scale does not.",
            },
        },
        {
            "id": "superb-seq-2026-12-09",
            "publishedAt": "2026-12-09",
            "source": "Nature Biotechnology",
            "url": "https://www.nature.com/articles/s41587-026-03421-9",
            "title": {
                "zh-Hant": "Superb-seq 直接量單細胞 Cas9 編輯，不再只靠嚮導推斷",
                "zh-Hans": "Superb-seq 直接量单细胞 Cas9 编辑，不再只靠向导推断",
                "en": "Superb-seq measures single-cell Cas9 edits, not just the guide",
            },
            "body": {
                "zh-Hant": "Nature Biotechnology 12 月 9 日研究亮點介紹 Lorenzini 等人在 Nature Methods 的 Superb-seq：高通量 CRISPR 擾動實驗裡，脫靶編輯會搞亂解釋，但編輯結果過去多半從嚮導 RNA 推斷。方法是用 Cas9 核糖核蛋白編輯細胞，再以無同源插入標上噬菌體 T7 啟動子；固定細胞後做 T7 原位轉錄，並和內源轉錄本一起做組合式單細胞 RNA-seq，軟體再量化每個細胞的 Cas9 編輯及其轉錄組。這是方法學短訊，不是治療論文。它回答的是「這個細胞到底被改到哪」，不是「這個編輯能不能治病」。",
                "zh-Hans": "Nature Biotechnology 12 月 9 日研究亮点介绍 Lorenzini 等人在 Nature Methods 的 Superb-seq：高通量 CRISPR 扰动实验里，脱靶编辑会搞乱解释，但编辑结果过去多半从向导 RNA 推断。方法是用 Cas9 核糖核蛋白编辑细胞，再以无同源插入标上噬菌体 T7 启动子；固定细胞后做 T7 原位转录，并和内源转录本一起做组合式单细胞 RNA-seq，软件再量化每个细胞的 Cas9 编辑及其转录组。这是方法学短讯，不是治疗论文。它回答的是「这个细胞到底被改到哪」，不是「这个编辑能不能治病」。",
                "en": "Nature Biotechnology on 9 December highlights Superb-seq, from Lorenzini and colleagues in Nature Methods. Off-target edits can confound high-throughput CRISPR perturbation studies, but editing outcomes are usually inferred from the guide RNA. Superb-seq edits cells with a Cas9 ribonucleoprotein, labels them by homology-free insertion of a phage T7 promoter, then runs T7 in situ transcription on fixed cells and sequences those transcripts with endogenous RNA by combinatorial single-cell RNA-seq. Software quantifies per-cell Cas9 edits and the linked transcriptome. This is a methods note, not a therapy paper. It answers which edits landed in which cell. It does not answer whether an edit treats disease.",
            },
        },
    ],
}


def hk_today() -> str:
    return datetime.now(HK).date().isoformat()


def load_news() -> list[dict]:
    items: list[dict] = []
    for path in (NEWS, POOL):
        if not path.exists():
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        items.extend(it for it in (data.get("items") or []) if isinstance(it, dict))
    return items


def url_key(url: str) -> str:
    return re.sub(r"[?#].*$", "", url or "").rstrip("/").lower()


def en_text(value) -> str:
    if isinstance(value, dict):
        return (value.get("en") or "").strip()
    return str(value or "").strip()


def first_sentence(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return ""
    parts = re.split(r"(?<=[.!?])\s+", text)
    sentence = parts[0].strip()
    if len(sentence) > 240:
        sentence = sentence[:237].rsplit(" ", 1)[0] + "…"
    return sentence


def hk_date_label(iso: str | None) -> tuple[str, str]:
    raw = (iso or "")[:10]
    try:
        dt = datetime.strptime(raw, "%Y-%m-%d")
    except Exception:
        return ("這幾天", "these past days")
    return (f"{dt.month} 月 {dt.day} 日", f"{dt.day} {dt.strftime('%B')}")


def reaction(blob: str) -> dict[str, str]:
    b = blob.lower()
    if "orphan" in b:
        return {
            "zh-Hant": "孤兒藥資格是稅務和獨佔期，不是有人用過、也不是療效。",
            "zh-Hans": "孤儿药资格是税务和独占期，不是有人用过、也不是疗效。",
            "en": "Orphan designation is a tax credit and an exclusivity clock, not a dosed patient and not efficacy.",
        }
    if any(k in b for k in ("phase 3", "phase iii", "pivotal")):
        return {
            "zh-Hant": "三期標題先看對照組和主要終點有沒有一起公佈，不要只記達標兩個字。",
            "zh-Hans": "三期标题先看对照组和主要终点有没有一起公布，不要只记达标两个字。",
            "en": "On a phase 3 headline, read the control arm and the primary endpoint before repeating the word positive.",
        }
    if any(k in b for k in ("fda approv", "approved")):
        return {
            "zh-Hant": "獲批要分清是完整批准還是加速批准，標籤上的試驗做到第幾個月。",
            "zh-Hans": "获批要分清是完整批准还是加速批准，标签上的试验做到第几个月。",
            "en": "Check whether the approval is traditional or accelerated, and how many months of the trial are actually on the label.",
        }
    if any(k in b for k in ("lnp", "lipid nanoparticle", "mrna", "nanoparticle")):
        return {
            "zh-Hant": "載體論文先分清是體外、小鼠還是人。倍數不能跨這三層直接比較。",
            "zh-Hans": "载体论文先分清是体外、小鼠还是人。倍数不能跨这三层直接比较。",
            "en": "For a delivery paper, separate in vitro, mouse and human. A fold-change does not travel across those three.",
        }
    if any(k in b for k in ("crispr", "gene edit", "base edit", "prime edit")):
        return {
            "zh-Hant": "編輯類消息要看改的是 DNA 還是 RNA，以及脫靶數據有沒有跟療效一起放出來。",
            "zh-Hans": "编辑类消息要看改的是 DNA 还是 RNA，以及脱靶数据有没有跟疗效一起放出来。",
            "en": "For an editing story, check DNA versus RNA, and whether off-target data was published with the efficacy.",
        }
    if any(k in b for k in ("clinical trial", "phase 1", "phase 2", "dosed")):
        return {
            "zh-Hant": "有沒有病人入組，比平台名稱重要。沒有入組就不要寫成臨床結果。",
            "zh-Hans": "有没有病人入组，比平台名称重要。没有入组就不要写成临床结果。",
            "en": "Whether anyone has been dosed matters more than the platform name. No dosing means it is not a clinical result.",
        }
    return {
        "zh-Hant": "先把日期、對象和數字記下來。新聞稿裡的形容詞可以先丟掉。",
        "zh-Hans": "先把日期、对象和数字记下来。新闻稿里的形容词可以先丢掉。",
        "en": "Keep the date, the subject and the number. Drop the adjectives from the release.",
    }


def draft_note(item: dict) -> dict | None:
    title = en_text(item.get("title"))
    summary = en_text(item.get("summary"))
    url = (item.get("url") or "").strip()
    source = (item.get("source") or "來源").split("·")[0].strip()
    if not title or not url:
        return None
    lede = first_sentence(summary if summary and summary.lower() != title.lower() else "")
    if len(lede) < 40:
        return None
    zh_when, en_when = hk_date_label(item.get("publishedAt"))
    react = reaction(f"{title} {summary}")
    note_id = hashlib.sha1(f"{url}|{title}".encode()).hexdigest()[:16]
    return {
        "id": note_id,
        "publishedAt": (item.get("publishedAt") or "")[:10],
        "source": source,
        "url": url,
        "title": {
            "zh-Hant": title,
            "zh-Hans": title,
            "en": title,
        },
        "body": {
            "zh-Hant": f"{source} 在 {zh_when} 的報導，題目是「{title}」。報導寫道：{lede} {react['zh-Hant']}",
            "zh-Hans": f"{source} 在 {zh_when} 的报道，题目是「{title}」。报道写道：{lede} {react['zh-Hans']}",
            "en": f"{source}, {en_when}: {title}. The report says: {lede} {react['en']}",
        },
    }


NOTE_SKIP = re.compile(
    r"STAT\+|webinar|workshop|roundtable|town hall|podcast|newsletter|grand rounds|"
    r"student|license application|device application|approvals$|guidance documents|"
    r"primary care|biologics procedures|SOPPs?|what.?s new for biologics|"
    r"voluntary lot withdrawal|readout loud|patient listening session|"
    r"rare disease innovation hub|rare diseases at fda|"
    r"cber-regulated products|data standards catalog|"
    r"product approval information|biosimilar product information|"
    r"this week in charts|biotech news from around the world|"
    r"-\s*\d{5,}\s*-\s*\d{2}/\d{2}/\d{4}",
    re.I,
)
NOTE_SKIP_URL = re.compile(
    r"podcast|patient-listening-session|rare-disease-innovation-hub|"
    r"/patients/rare-diseases|"
    r"cber-regulated-products|data-standards-catalog|"
    r"inspections-compliance-enforcement|"
    r"/vaccines-blood-biologics/vaccines/|"
    r"biosimilar-product-information|"
    r"whats-new-biologics|voluntary-lot|biologics-procedures|"
    r"/spons/",
    re.I,
)


def note_ok(note: dict) -> bool:
    title = en_text(note.get("title"))
    url = note.get("url") or ""
    if NOTE_SKIP.search(title):
        return False
    if NOTE_SKIP_URL.search(url):
        return False
    return True


def draft_from_feed(day: str, used: set[str] | None = None, allow_future: bool = False) -> list[dict]:
    """Up to NOTES_PER_DAY notes for `day`, freshest first, never reusing a URL
    already placed on a newer day. Items published after `day` are not eligible."""
    used = used or set()
    today = datetime.strptime(day, "%Y-%m-%d").date()
    ranked: list[tuple[int, dict]] = []
    for item in load_news():
        try:
            published = datetime.strptime((item.get("publishedAt") or "")[:10], "%Y-%m-%d").date()
        except Exception:
            continue
        delta = (today - published).days
        if delta < (-1 if allow_future else 0) or delta > 12:
            continue
        if not note_ok(item):
            continue
        penalty = 100 if "sciencedaily" in (item.get("source") or "").lower() else 0
        ranked.append((delta + penalty, item))
    ranked.sort(key=lambda pair: pair[0])
    notes: list[dict] = []
    seen = set(used)
    for _, item in ranked:
        key = url_key(item.get("url") or "")
        if not key or key in seen:
            continue
        note = draft_note(item)
        if not note:
            continue
        seen.add(key)
        notes.append(note)
        if len(notes) >= NOTES_PER_DAY:
            break
    return notes


def load_previous_days() -> dict[str, list[dict]]:
    if not OUT.exists():
        return {}
    try:
        prev = json.loads(OUT.read_text(encoding="utf-8"))
    except Exception:
        return {}
    days: dict[str, list[dict]] = {}
    if isinstance(prev.get("days"), dict):
        for key, value in prev["days"].items():
            if isinstance(value, list) and value:
                days[key] = value
    # Legacy single-day file: fold today's articles under prev["day"].
    if not days and prev.get("day") and isinstance(prev.get("articles"), list):
        days[str(prev["day"])] = prev["articles"]
    return days


def main() -> int:
    today = datetime.strptime(hk_today(), "%Y-%m-%d").date()
    day = today.isoformat()
    previous = load_previous_days()
    used: set[str] = set()
    days: dict[str, list[dict]] = {}
    origin = "desk" if day in DESK else "wire"

    # Newest day first, so today gets the freshest wires and older days only
    # take what is left that was already published by then.
    for offset in range(HISTORY_DAYS):
        d = (today - timedelta(days=offset)).isoformat()
        stored = [n for n in previous.get(d, []) if note_ok(n)]
        if d in DESK:
            notes = DESK[d]
        elif offset > 0 and len(stored) >= NOTES_PER_DAY and not any(url_key(n.get("url", "")) in used for n in stored):
            notes = stored[:NOTES_PER_DAY]
        else:
            notes = draft_from_feed(d, used, allow_future=(offset == 0))
            if len(notes) < len(stored) and not any(url_key(n.get("url", "")) in used for n in stored):
                notes = stored[:NOTES_PER_DAY]
        if notes:
            days[d] = notes
            used.update(url_key(n.get("url", "")) for n in notes)

    if day not in days:
        print(f"no notes for {day}; keeping previous history")
        for d, notes in previous.items():
            if d not in days and d >= (today - timedelta(days=HISTORY_DAYS - 1)).isoformat():
                days[d] = notes

    ordered_days = sorted(days.keys(), reverse=True)
    flat: list[dict] = []
    seen_ids: set[str] = set()
    for d in ordered_days:
        stamped: list[dict] = []
        for note in days[d][:NOTES_PER_DAY]:
            item = dict(note)
            item["day"] = d
            stamped.append(item)
        days[d] = stamped
        for note in stamped:
            nid = note.get("id") or note.get("url") or ""
            if nid and nid in seen_ids:
                continue
            if nid:
                seen_ids.add(nid)
            flat.append(note)

    if not flat:
        return 1

    payload = {
        "day": day,
        "timezone": "Asia/Hong_Kong",
        "updatedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "perDay": NOTES_PER_DAY,
        "historyDays": HISTORY_DAYS,
        "origin": origin,
        "days": {d: days[d][:NOTES_PER_DAY] for d in ordered_days},
        "articles": flat,
        "disclaimer": {
            "zh-Hant": "當日生物科技公開消息的閱讀筆記，不是投資、臨床或法規建議，也不是本公司論文。",
            "zh-Hans": "当日生物科技公开消息的阅读笔记，不是投资、临床或法规建议，也不是本公司论文。",
            "en": "Reading notes on that day's public biotech record. Not investment, clinical or regulatory advice, and not a Nanotech paper.",
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"wrote {OUT} day={day} origin={origin} "
        f"n_today={len(days.get(day, []))} n_total={len(flat)} days={ordered_days}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
