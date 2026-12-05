# News candidate audit – 05.12.2026

Verdict: NOT READY FOR ACCEPTANCE. Candidate findings inventory and static/editorial source pass completed; mandatory visual, exhaustive manual and runtime gates still open. This is a staged candidate audit, not a fully passed 148-criterion audit or production authorization.

## 1. Passport and scope
PR [#144](https://github.com/Mixerland1/phantom-product-audit/pull/144), draft. Main base `83b9f250be44373553af884a8b208810872a9ab2`; candidate `304b25397287b74d6d89581d3213b37854735e1b`. Old hub https://mdis.ru/news/; new hub news.html; stand https://relay.mixerland.ru:8443/mdis-preview/news.html (not accessed or published in this audit). Legacy source count 34 URLs / 33 unique articles; 4 additional broadcasts = 37. All 37 local HTML read, publication bodies reviewed, 37 card routes, order, matching date and alt, unique image masters and git blob SHA, 37 nav sequences, H1 and robots checked. All 36 existing SEO passports match page title/description/H1 and neighbor hrefs; ASR lacks a standalone passport. Titles and descriptions distinct within 37. 23 article blobs identical to PR base; 14 changed/new. 33 old images match base blobs, 4 imported images match manifest. Prior reports: 2026-12-03-67db4c2.md, NEWS_STAGE1_QA_FOLLOWUP_2026-12-05.md, NEWS_STAGE1_QA_REVIEW_2026-12-05.md, NEWS_STAGE1_OWNER_FEEDBACK_2026-12-05.md, NEWS_EDITORIAL_TEMPLATE_V5_2026-12-05.md, NEWS_ROLLOUT_COMPLETE_2026-12-05.md, NEWS_NTV_EXTENSION_HANDOFF_CURRENT.md. Owner-approved chronology (not independent Bitrix timestamps), single stretched card link, single sticky navigation, no extra CTA/related panel, exact ASR and VoIP language, 37 images immutable. No content/asset/shared writes, Codex, merge or deployment in this stage. Related original local Windows rules only accessible via excerpts. All 34 legacy text URL bodies reopened 05.12.2026, 2 Rosneft routes identical; not all linked PDF/media/document contents opened. Four extra broadcasts use dated owner/description evidence, not old publication dates. No claims of fully verified new facts based on a general source comparison.

## 2. Article-level two-way source coverage (material fact groups, not exhaustive atomic matrix)
Each source below opened 05.12.2026 for legacy textual body; for extra broadcasts see registry and playback run. Scope: source→article key facts and article→source added claims/limitations. Historical prior evidence for some supplementary official documents not independently reopened. No blanket PASS for unreviewed sources.

| Local article / blob | Old URL or broadcast source | Comparison and limits |
| --- | --- | --- |
| news-asr.html / `7dc389c4f35ca77c4d90309f0aa96e4b82045a9f` | https://mdis.ru/news/mtskrs-fantom-vashi-peregovory-teper-v-tekste/ | OLD_OFFICIAL: expansion of capabilities, ASR in dispatch recorder, audio→text, read/listen; source supports scanning transcript. Reports use case owner-approved, not automated reporting. Preserve approved wording. NEWS-06. |
| news-minprom.html / `cd45819d65705d4a9ddaf820887dab1bfc50c38f` | https://mdis.ru/news/mtskrs-fantom-v-reestre-rossiyskoy-promyshlennoy-produktsii-minpromtorga/ | OLD_OFFICIAL: registration, number 10838442, 21.05.2026 and 20.05.2029 preserved. GISP current entry independently not confirmed; historical attribution retained. |
| news-aviaton.html / `5ec9be3d0f9f0a37c3e9825008e60273d11628d7` | https://mdis.ru/news/razrabotkoy-novoy-versii-sistemy-registratsii-dispetcherskikh-peregovorov-srdp-aviaton-/ | OLD_OFFICIAL: aviation purpose, four users and decree 166/date, development not completion retained; source has product catalog link; added channel description requires supporting official catalog evidence; NEWS-07. |
| news-cross.html / `f2e7b3208313ce55b143370162e68b68c1f000a4` | https://mdis.ru/news/fantom-5-5-0/ | OLD_OFFICIAL: 5.5.0, OS 1.8.3/1.7.8, both exact kernel versions, trial preserved; old support target now 5.5 with 5.5.2 PDFs; useful link missing NEWS-07. |
| news-goodwin-eltex.html / `e5c20fda92a0314a96b95c3a0d8119822dc792f2` | https://mdis.ru/news/podtverzhdena-sovmestimost-mtskrs-fantom-s-oborudovaniem-goodwin/ | OLD_OFFICIAL: Goodwin DECT, controller/base/handsets, Eltex IP-PBX, both call scenarios, industry context retained. Do not claim all configurations. |
| news-siprec-protei.html / `0d1692bdda1e0341b06c60a7e5f6361acb0de339` | https://mdis.ru/news/mtskrs-fantom-uspeshno-vnedrena-podderzhka-protokola-siprec-dlya-zapisi-peregovorov/ | OLD_OFFICIAL: SIPREC/Protei TL, implementation and centralization preserved. Protocol definition external RFC in passport, not new MDIS claim; marketing absolutes deliberately not replicated. |
| news-monitoring.html / `21d976923f36b0c5eb57d0dfe599754fa0f54ed5` | https://mdis.ru/news/sistema-monitoringa-v-mtskrs-fantom/ | OLD_OFFICIAL: release on Astra Linux, monitoring >15 parameters, customer system or standalone retained. |
| news-eltex-phones.html / `4ba6fd87acc513d058c6832cb9c3ffe20d413d0d` | https://mdis.ru/news/mtskrs-fantom-i-ip-telefony-elteks-vp-17p-vp-30p/ | OLD_OFFICIAL: VP-17P (2), VP-30P (6) SIP accounts, successful test preserved. Historical configuration only. |
| news-voip-trial.html / `903b4be97a4b2c42d861db7e82ba4b8e7e75b1b3` | https://mdis.ru/news/zapis-ip-telefonii-besplatno/ | OLD_OFFICIAL: 2025, six months, max three, legal persons, free, Astra Linux not provided, phone/callback preserved; owner-approved Astra sentence protected. |
| news-rosseti-northwest.html / `ec5c1b79dd28e80e5e851e1c740bbd7d28406bf9` | https://mdis.ru/news/filial-pao-rosseti-mes-severo-zapada/ | OLD_OFFICIAL: 64, Astra Linux, PostgreSQL from repo, historical 10342235 preserved. Registry hyperlink not carried as live record; current validity not claimed. |
| news-ntv-ai-ban-2024.html / `ad1f0db7026c8d178a50bbda4208e8ccb289a9c3` | NTV extension registry | RUTUBE description corroborates date, role and topic; channel name matches show, authorization not independently established. Broadcast date, not MDIS archive date. NEWS-11. |
| news-rosseti-inspection.html / `093b9fa0272af7be3b9dc160faf0330646c89b1f` | https://mdis.ru/news/mtskrs-fantom-proshel-proverku-na-sootvetstvie-trebovaniyam-pao-rosseti-/ | OLD_OFFICIAL: attestation № IIЗ-17/20 27.02.2020, extension № IIП-53/21 15.07.2021, recommendation preserved as historical. |
| news-novovoronezh-npp.html / `998832cf6ecfd7c3145ba701cffdfd228c262770` | https://mdis.ru/news/filial-ao-kontsern-rosenergoatom-novovoronezhskoy-atomnaya-stantsiya-/ | OLD_OFFICIAL: project modernization, station, registry, class 3 preserved; scope equipment not station. |
| news-rostov-npp-supply.html / `9e5a6bfcf7c3784c9006fcd2626ae8bb204d2672` | https://mdis.ru/news/filial-ao-kontsern-rosenergoatom-rostovskaya-atomnaya-stantsiya/ | OLD_OFFICIAL: additional shipment, decree 166, domestic platform, Astra Linux, PostgreSQL preserved. No unsupported Cross version claim for 2024. |
| news-rosneft-vankor.html / `f942b6e78b94b08882e67485533f823853b6d41a` | https://mdis.ru/news/pao-nk-rosneft/ ; https://mdis.ru/news/pao-nk-rosneft./ | OLD_OFFICIAL: duplicate URL identical 45 sites/project text, one local route. Added general regional context not evidenced by legacy text; NEWS-08. |
| news-phantom-52.html / `f8e9b31333121dfbbd3fca7839d1e7f27f7ee83e` | https://mdis.ru/news/fantom-5/ | OLD_OFFICIAL: 5.2/1.7.5/kernel 5.15.0-83 and trial preserved. 2023 context independently from neighboring official news. |
| news-ntv-microchips-2024.html / `146df6023efb77bee329f2d8c3626958a3ee978f` | NTV extension registry | OWNER confirmation of title/date/participation; embed startup confirmed, independent episode identity evidence still limited; NEWS-11. |
| news-rostov-cross-2023.html / `a45685c14ccc87561e5a5615550d902b36cf9383` | https://mdis.ru/news/rostovskaya-atomnaya-stantsiya/ | OLD_OFFICIAL: 29.09.2023, Rostov/Volgodonsk, Cross on Astra Linux preserved; date separate from approved publication 27.10.2023. |
| news-kursk-npp2.html / `878c67a6ef8ded706a842d4130487f91e850395b` | https://mdis.ru/news/kurskaya-aes-2-energoblok-1-i-2-/ | OLD_OFFICIAL: 23.05.2023 supply, admin building, units 1/2, Rosenergoatom preserved. Replacement station detail not present in legacy text; NEWS-08. |
| news-phantom-cross-astra.html / `68e1052a64114765a9b430eb813367b04b9cb2a7` | https://mdis.ru/news/po-fantom-cross-pod-astra-linux/ | OLD_OFFICIAL: release of Cross/Astra Linux/PostgreSQL and trial preserved; no invented version. |
| news-ntv-ai-free-will-2023.html / `2e4cb7e2ab80119f8f7f83e8b8053ca7b9845d0d` | NTV extension registry | RUTUBE third-party description corroborates date, Shurunov skeptic, theme and guests; authorization BLOCKED. NEWS-11. |
| news-radioelectronic-registry.html / `bf24d3f402fc2c922d619c6e64c4a6b99010db7c` | https://mdis.ru/news/reestr-radioelektronnoy-produktsii/ | OLD_OFFICIAL: inclusion retained; old GISP product link historical, prior passport says inaccessible, not restored without verification. |
| news-production-confirmation.html / `5119f7dfaa103c78004e5181e0b66c6ee9c92228` | https://mdis.ru/news/minpromtorg-zaklyucheni/ | OLD_OFFICIAL: production confirmation, PP719 retained. Source has erroneous June date, prior passport records correction to 17 July 2015 from legal source; retain recorded exception, do not silently revert. |
| news-ntv-infosec-2022.html / `bc7c3acd4f28bd95066a7f670af7e1c727120008` | NTV extension registry | RUTUBE third-party description corroborates date/topic/role; authorization BLOCKED. NEWS-11. |
| news-phantom-astra-development.html / `807e30d4198528912d16d8deed2e005b73479c0e` | https://mdis.ru/news/po-fantom-pod-astra-linux/ | OLD_OFFICIAL: work started, planned Astra Linux/PostgreSQL retained, no premature launch claim. |
| news-selective-upgrade.html / `bb3cf771acdb54097e9904a14942dbb80eda8fbf` | https://mdis.ru/news/kompleksnoe-obnovlenie-selektivnoy-sistemy-registratsii-dispetcherskikh-peregovorov/ | OLD_OFFICIAL: SST, SO EES, 67 sites, existing Phantom Active, expanded functionality/reliability retained. |
| news-rosseti-east-training.html / `7ded34b9ec0c7dba3fab79ba23f1248351320e1a` | https://mdis.ru/news/kompaniey-mdis-bylo-provedeno-obuchenie-dlya-sotrudnikov-sluzhby-ekspluatatsii/ | OLD_OFFICIAL: 15–19.11.2021, service staff, regions, MS SQL, OS update and IP migration retained. |
| news-dgk-training.html / `bff4b0e1e5740411e9613a5df34970ef8e2f2e5a` | https://mdis.ru/news/vyezdnoy-praktikum-dlya-ao-dalnevostochnoy-generiruyushchey-kompanii/ | OLD_OFFICIAL: 21–22.09.2021, theory, practice, installation/commissioning and training certificates retained. |
| news-rosseti-recommendation.html / `638b071c71052358a590590b208d2cb31b6ae891` | https://mdis.ru/news/oborudovanie-fantom-rekomendovano-k-ustanovke-na-obektakh-pao-rosseti/ | OLD_OFFICIAL: positive assessment, functional tests, recommendation, operation/feedback retained; external Rosseti original reference not verified as current, historical scope. |
| news-rzd-project.html / `63e10ea42796a00c2ba2591209e3e7f2e72182f8` | https://mdis.ru/news/kompaniya-mdis-realizovala-krupnyy-proekt-v-oao-rzhd/ | OLD_OFFICIAL: DRS(P), continuous automatic record, instruction, analog/digital/E1/DECT, local/central storage retained; historical not current universal compliance. |
| news-ntv-digital-freedom.html / `28be503f20c8e24e341b367602dfb01eb478bb64` | https://mdis.ru/news/tsifrovoy-mir-lishit-nas-svobody-i-voli/ | OLD_OFFICIAL: 21.10.2020, Shurunov and six topics; old editorial date 10.11.2020 retained. Direct clip links not individually migrated; NEWS-09. |
| news-ntv-internet-future.html / `05f2caa52eaf4f933b504de2d6ad40ed40733ccb` | https://mdis.ru/news/nash-sotrudnik-vystupil-ekspertom-na-kanale-ntv/ | OLD_OFFICIAL: 03.09.2020, Shurunov and eight topics; old editorial date 20.10.2020 retained. Direct clip links not individually migrated; NEWS-09. |
| news-yarovaya-2018.html / `be176aafdbfc6ac215bca01ac5ab95f034ded617` | https://mdis.ru/news/zakon-yarovoy-vstupaet-v-silu/ | OLD_OFFICIAL: 01.07.2018 context, large channel/storage needs, autonomous industrial reliability preserved; original all line types and strategic use generalized, legal correction/omission of unsupported compliance deliberate. Check historical completeness without SORM claim. |
| news-software-registry.html / `96634f99490b0088557e76e9508c7c982380858e` | https://mdis.ru/news/fantom-vklyuchyen-v-edinyy-reestr-rossiyskogo-po/ | OLD_OFFICIAL: PHANTOM register and statutory purpose retained; number/date/rightsholder from prior official register evidence, not in legacy story. Registry link present. Check current direct record before release. |
| news-leningrad-npp2.html / `88d4e6dfaa7f30cb484a855953742597cdfc236e` | https://mdis.ru/news/postavka-na-leningradskuyu-aes-2/ | OLD_OFFICIAL: station for fire unit, class 4 and shipment retained. Generic archive filler NEWS-08. |
| news-kudankulam-spares.html / `75fd3fb66b833760f9529c979b621a9c489fb000` | https://mdis.ru/news/postavka-zip-na-aes-kudankulam/ | OLD_OFFICIAL: third spares set, system, India retained. Generic spares filler NEWS-08. |
| news-mosenergo-history.html / `4ee6f69e4e41dc4974736ee1c73d87acd6daa4f2` | https://mdis.ru/news/bolee-5-let-na-predpriyatiyakh-mosenergo-ekspluatiruetsya-oborudovanie-zao-mdis-/ | OLD_OFFICIAL: >5 years, CHP/other sites, operating requirements retained in historical context. Generic final paragraph NEWS-08. |

Extra source candidate found independently: 22.09.2022 "Наука сделает коррупцию невозможной" https://rutube.ru/video/b0707b8b4742a2110f15e4bd7fd03787/ description mentions Shurunov. Outside current 37; do not add or generate image without owner decision. Not a defect in the approved scope.

## 3. Evidence and findings
CI: [general browser](https://github.com/Mixerland1/phantom-product-audit/actions/runs/47550753791) 440/456, static migration step PASS, two unrelated failing pages; [news candidate](https://github.com/Mixerland1/phantom-product-audit/actions/runs/47550753807) scroll 37/37 x8 then fails first click, reference evidence 16/16 collected (not all checks pass), reference Lighthouse 3x2 score medians 95/100, LCP 2631/583ms, CLS median .0376/0 but desktop individual 1.024; [live playback](https://github.com/Mixerland1/phantom-product-audit/actions/runs/47556727620) startup 6/6 at checkout 6c7bfa844407b00a8dfeb8d980b0f7d388753b5e; subsequent change only handoff. [Playback artifact](https://github.com/Mixerland1/phantom-product-audit/actions/runs/47556727620/artifacts/15947498179). Prior baseline evidence not automatically current. Current screenshots not visually inspected; VISUAL_NOT_CHECKED. Previous benchmark ASC, Motorola, Verint documented in QA_FOLLOWUP, not new visual comparison. Shared claims from earlier report require selector verification before edit. No fake PASS due green evidence job.

| ID | Priority | Status | Locator | Action / acceptance |
| --- | --- | --- | --- | --- |
| NEWS-01 | P1 | FAIL | assets/news-editorial.css; news-publication-switcher | At 768px article scrollWidth 839; 720px surrogate 815. Shared injected nowrap neighbor labels lack bounded width on long news titles. Fix locally to news publication (min-width:0, max-width:100%, sensible wrapping or stacked neighbor row); prove 320/375/720/768/1024/1440 both themes, all 37, no hidden labels or global overflow masking. |
| NEWS-02 | P1 | FAIL QA | tools/news_candidate_scroll_qa.py | All eight cases time out on .news-media img; heading anchor ::after intentionally overlays whole card. Preserve owner-approved single link. Test a real pointer click at image centre via page.mouse.click after hit-test, verify URL and return anchor; test keyboard Enter on native heading link; do not force click or remove stretched link. Run all 37 x 8, collect each failure rather than abort whole audit at first card. |
| NEWS-03 | P1 | FAIL / cause pending | news-asr.html; shared components | Reference collector reports CLS near 1 in several Chromium cases, Lighthouse desktop run 2 CLS 1.024 despite median 0. Determine actual shift sources, distinguish initial load from interaction and runner artifacts, repeat controlled Lighthouse; do not promise causal fix before tracing. Mobile median LCP 2.631s. Preserve owner layout. |
| NEWS-04 | P1 | FAIL / shared | shared .sc-eyebrow | axe contrast finding in dark theme on reference. Earlier review attributes to shared component; locate exact node in current evidence, shared remediation through Integrator only or separate explicit scope. |
| NEWS-05 | P2 | FAIL / shared | shared footer support/privacy links | Reference mobile axe target-size two nodes; confirm current selectors and actual hit areas; separate shared scope. |
| NEWS-06 | P2 | FAIL | NEWS_SEO_PASSPORTS_BATCH_01/02/03.json | 36 unique passports for 37 articles; missing news-asr. Add full passport from approved source, current exact title/description/H1, route and current three nav destinations. No metadata changes necessary solely for this. |
| NEWS-07 | P2 | FAIL | news-cross.html; news-aviaton.html; selected historical reference links | Cross last sentence refers to support but lacks anchor. Original support URL opens Phantom Cross 5.5 with 5.5.2 instructions. Verify local support-phantom-cross.html and add descriptive in-text link; consider original Aviaton catalog link and registry evidence similarly where useful. No separate related-links panel, no change to owner-approved ASR text or removal of owner choices. |
| NEWS-08 | P2 | FAIL editorial | news-kudankulam-spares.html, news-leningrad-npp2.html, news-mosenergo-history.html, news-rosneft-vankor.html, news-kursk-npp2.html and analogous generic prose | Examples: generic explanations of spare parts, archives and maintenance not specific to shipment; Kursk replacement-station detail and Vankor regional context not in their legacy news text. Remove unsupported incidental context or ground in appropriate official material, shorten empty generalities; keep source claims, actual numbers/date and owner-approved ASR/VoIP language. No blanket rewriting. |
| NEWS-09 | P1 | BLOCKED release | news-ntv-digital-freedom.html; news-ntv-internet-future.html | Original pages have 6 and 8 linked thematic clips, currently accessible only by links to legacy articles. Future 301 to local same article risks self-reference and loss of direct clip access. Record original targets/timecodes, preserve meaningful access where authorized and verified; no invented timestamps, no removal of working full RUTUBE embeds. Confirm rights and source identity, actual clip playback remains unverified. |
| NEWS-10 | P2 | optimization / shared | assets/map2.0b139232.png | Lighthouse reference 5.7435MB total, map 5.4511MB (~94.9%). Diagnose lazy loading/optimization without touching 37 approved news assets; map asset protected by AGENTS; do not modify in page-owned scope. |
| NEWS-11 | P1 | BLOCKED release | NTV registry; external embed rights and deployment | Startup playback 6/6 in isolated Chromium, not verification of audio/full duration, Russia networks, deployed CSP, consent, authorized uploader or all episode metadata. 2022 and 2023 third-party channels, May 2024 owner evidence only for title/date/participation. Preserve preview, no production approval. |
| NEWS-12 | P1 | BLOCKED acceptance | all 37 articles; current screenshots | Current candidate full screenshot visual inspection not performed, dedicated runtime aborts before article loop, not all 296 article-width-theme scenarios verified. Need full evidence after NEWS-01/02, representative cross-browser/keyboard/touch and visual review of actual screenshots; 320px shared header overflow known. |
| NEWS-13 | P2 | documentation | NTV registry; SEO passports notes | Historical status still says playback not checked; dated handoff supersedes. Synchronize active registry and passport notes with evidence SHA/run, preserve history and rights caveats. |
| NEWS-14 | P1 | BLOCKED integration | contacts.html and migration-progress.html | Global browser 440/456, 16 failures limited to verified Yandex route link and missing footer. Not changed in PR 144. Compare against current main before classifying pre-existing, route to Integrator, do not fix unrelated pages in this PR. |

## 4. Mandatory checklist ledger (148 IDs)
Checklist blob `d2b4990a6b3be65f3f56a59ad2d1c042bad14084`, template blob `66cb683698bfaaf17fea915322a524621072d136`. PASS confined to described scope; NOT_RUN/BLOCKED are not PASS. Each of 148 IDs is represented; the report expressly does not assert that every direction is fully executed. Additional owner rules recorded in section 1. Production/analytics outside this PR. No user-facing uncertainty labels added to approved layout.

| Check | Scope | Status | Evidence / limitation |
| --- | --- | --- | --- |
| PRE-01 | preflight partial | BLOCKED | Pinned candidate/main, manifest, historical report and named core rules read, tree dependency inventory included. Not all referenced local originals, current migration registry and ancillary rules rechecked. |
| PRE-02 | preflight partial | BLOCKED | Pinned candidate/main, manifest, historical report and named core rules read, tree dependency inventory included. Not all referenced local originals, current migration registry and ancillary rules rechecked. |
| PRE-03 | preflight partial | BLOCKED | Pinned candidate/main, manifest, historical report and named core rules read, tree dependency inventory included. Not all referenced local originals, current migration registry and ancillary rules rechecked. |
| PRE-04 | preflight partial | BLOCKED | Pinned candidate/main, manifest, historical report and named core rules read, tree dependency inventory included. Not all referenced local originals, current migration registry and ancillary rules rechecked. |
| PRE-05 | preflight partial | BLOCKED | Pinned candidate/main, manifest, historical report and named core rules read, tree dependency inventory included. Not all referenced local originals, current migration registry and ancillary rules rechecked. |
| SRC-01 | source/fact evidence | BLOCKED | Per-article comparison in section 2; not complete atomic bidirectional proof for all ancillary claims, documents, source rights and cross-page dependencies. See NEWS-08/09/11. |
| SRC-02 | source coverage | BLOCKED | All 34 legacy news textual bodies opened 05.12; related documents/media/rights not exhaustively examined. Four extra broadcast records separate. |
| SRC-03 | source/fact evidence | BLOCKED | Per-article comparison in section 2; not complete atomic bidirectional proof for all ancillary claims, documents, source rights and cross-page dependencies. See NEWS-08/09/11. |
| SRC-04 | source/fact evidence | BLOCKED | Per-article comparison in section 2; not complete atomic bidirectional proof for all ancillary claims, documents, source rights and cross-page dependencies. See NEWS-08/09/11. |
| MIG-01 | source/fact evidence | BLOCKED | Per-article comparison in section 2; not complete atomic bidirectional proof for all ancillary claims, documents, source rights and cross-page dependencies. See NEWS-08/09/11. |
| MIG-02 | source/fact evidence | BLOCKED | Per-article comparison in section 2; not complete atomic bidirectional proof for all ancillary claims, documents, source rights and cross-page dependencies. See NEWS-08/09/11. |
| MIG-03 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| MIG-04 | candidate/release | FAIL | 34 legacy URLs reopened (including duplicate); 33 archive articles + 4 extra episodes, owner dates; old NTV clips and routing unresolved NEWS-09. |
| MIG-05 | source/fact evidence | BLOCKED | Per-article comparison in section 2; not complete atomic bidirectional proof for all ancillary claims, documents, source rights and cross-page dependencies. See NEWS-08/09/11. |
| FACT-01 | source/fact evidence | BLOCKED | Per-article comparison in section 2; not complete atomic bidirectional proof for all ancillary claims, documents, source rights and cross-page dependencies. See NEWS-08/09/11. |
| FACT-02 | source/fact evidence | BLOCKED | Per-article comparison in section 2; not complete atomic bidirectional proof for all ancillary claims, documents, source rights and cross-page dependencies. See NEWS-08/09/11. |
| FACT-03 | editorial candidate | PASS | Historic trial, dates, registers and development stages explicitly historical in reviewed articles; independent exact publication timestamps not asserted. |
| FACT-04 | source/fact evidence | BLOCKED | Per-article comparison in section 2; not complete atomic bidirectional proof for all ancillary claims, documents, source rights and cross-page dependencies. See NEWS-08/09/11. |
| FACT-05 | news template | N/A | Product Pro/Ultra specifics, catalog/support page design, home, hero right panel and key-fact strips not in approved news template. News content still checked under FACT-01. |
| FACT-06 | news template | N/A | Product Pro/Ultra specifics, catalog/support page design, home, hero right panel and key-fact strips not in approved news template. News content still checked under FACT-01. |
| EDIT-01 | editorial candidate | FAIL | Generic filler/examples NEWS-08; no wholesale rewriting, preserve owner decisions. |
| EDIT-02 | editorial candidate | FAIL | Generic filler/examples NEWS-08; no wholesale rewriting, preserve owner decisions. |
| EDIT-03 | editorial candidate | FAIL | Generic filler/examples NEWS-08; no wholesale rewriting, preserve owner decisions. |
| EDIT-04 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| EDIT-05 | editorial candidate | FAIL | Generic filler/examples NEWS-08; no wholesale rewriting, preserve owner decisions. |
| TXT-01 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| TXT-02 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| TXT-03 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| TXT-04 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| TXT-05 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| TXT-06 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| TXT-07 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| TXT-08 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| TXT-09 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| TXT-10 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| TXT-11 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| TXT-12 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| TXT-13 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| TXT-14 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| TXT-15 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| IA-01 | static candidate | PASS | Approved one chronological feed; 37 article routes and cards; one H1, noindex,nofollow, actual static text and links; same 37 unique image blobs, 33 base originals unchanged. Scope of specific check only; deployment and visual not implied. |
| IA-02 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| IA-03 | runtime candidate | BLOCKED | All 37 previous/all/next static hrefs match; actual complete route/anchor scenario blocked by NEWS-02/12. |
| IA-04 | static candidate | PASS | Approved one chronological feed; 37 article routes and cards; one H1, noindex,nofollow, actual static text and links; same 37 unique image blobs, 33 base originals unchanged. Scope of specific check only; deployment and visual not implied. |
| IA-05 | news template | N/A | Product Pro/Ultra specifics, catalog/support page design, home, hero right panel and key-fact strips not in approved news template. News content still checked under FACT-01. |
| UX-01 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| UX-02 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| UX-03 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| UX-04 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| CTA-01 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| CTA-02 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| CTA-03 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| CTA-04 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| RULE-01 | preflight partial | BLOCKED | Pinned candidate/main, manifest, historical report and named core rules read, tree dependency inventory included. Not all referenced local originals, current migration registry and ancillary rules rechecked. |
| RULE-02 | static candidate | PASS | Approved one chronological feed; 37 article routes and cards; one H1, noindex,nofollow, actual static text and links; same 37 unique image blobs, 33 base originals unchanged. Scope of specific check only; deployment and visual not implied. |
| RULE-03 | audit scope | PASS | No shared/site/image/main/production edits during audit; report only in working PR; prior decisions retained. User explicitly requests this PR and no Codex. |
| RULE-04 | audit scope | PASS | No shared/site/image/main/production edits during audit; report only in working PR; prior decisions retained. User explicitly requests this PR and no Codex. |
| RULE-05 | audit scope | PASS | No shared/site/image/main/production edits during audit; report only in working PR; prior decisions retained. User explicitly requests this PR and no Codex. |
| DESIGN-01 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| DESIGN-02 | design/current visual | BLOCKED | News-specific compact hero and article template owner-approved; current full visual evidence not inspected. |
| DESIGN-03 | design/current visual | BLOCKED | News-specific compact hero and article template owner-approved; current full visual evidence not inspected. |
| DESIGN-04 | design/current visual | BLOCKED | News-specific compact hero and article template owner-approved; current full visual evidence not inspected. |
| DESIGN-05 | design/current visual | BLOCKED | News-specific compact hero and article template owner-approved; current full visual evidence not inspected. |
| DESIGN-06 | design/current visual | BLOCKED | News-specific compact hero and article template owner-approved; current full visual evidence not inspected. |
| DESIGN-07 | news template | N/A | Product Pro/Ultra specifics, catalog/support page design, home, hero right panel and key-fact strips not in approved news template. News content still checked under FACT-01. |
| DESIGN-08 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| DESIGN-09 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| DESIGN-10 | news template | N/A | Product Pro/Ultra specifics, catalog/support page design, home, hero right panel and key-fact strips not in approved news template. News content still checked under FACT-01. |
| DESIGN-11 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| DESIGN-12 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| DESIGN-13 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| DESIGN-14 | runtime reference | FAIL | 768px document 839px, 720px surrogate 815px, 320px 346px; NEWS-01/12. 37 article nav hrefs match statically. |
| DESIGN-15 | news template | N/A | Product Pro/Ultra specifics, catalog/support page design, home, hero right panel and key-fact strips not in approved news template. News content still checked under FACT-01. |
| DESIGN-16 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| DESIGN-17 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| DESIGN-18 | runtime reference/shared | FAIL | Dark axe contrast finding NEWS-04; theme switching itself works in reference report. |
| DESIGN-19 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| DESIGN-20 | news template | N/A | Product Pro/Ultra specifics, catalog/support page design, home, hero right panel and key-fact strips not in approved news template. News content still checked under FACT-01. |
| VIS-01 | visual current | BLOCKED | Prior stage1 report reviewed ASC/Motorola/Verint and earlier screenshots; current 37 article screenshots not inspected. No visual PASS. |
| VIS-02 | visual current | BLOCKED | Prior stage1 report reviewed ASC/Motorola/Verint and earlier screenshots; current 37 article screenshots not inspected. No visual PASS. |
| VIS-03 | visual current | BLOCKED | Prior stage1 report reviewed ASC/Motorola/Verint and earlier screenshots; current 37 article screenshots not inspected. No visual PASS. |
| VIS-04 | visual current | BLOCKED | Prior stage1 report reviewed ASC/Motorola/Verint and earlier screenshots; current 37 article screenshots not inspected. No visual PASS. |
| VIS-05 | visual current | BLOCKED | Prior stage1 report reviewed ASC/Motorola/Verint and earlier screenshots; current 37 article screenshots not inspected. No visual PASS. |
| VIS-06 | visual current | BLOCKED | Prior stage1 report reviewed ASC/Motorola/Verint and earlier screenshots; current 37 article screenshots not inspected. No visual PASS. |
| BENCH-01 | visual current | BLOCKED | Prior stage1 report reviewed ASC/Motorola/Verint and earlier screenshots; current 37 article screenshots not inspected. No visual PASS. |
| BENCH-02 | visual current | BLOCKED | Prior stage1 report reviewed ASC/Motorola/Verint and earlier screenshots; current 37 article screenshots not inspected. No visual PASS. |
| BENCH-03 | visual current | BLOCKED | Prior stage1 report reviewed ASC/Motorola/Verint and earlier screenshots; current 37 article screenshots not inspected. No visual PASS. |
| BENCH-04 | visual current | BLOCKED | Prior stage1 report reviewed ASC/Motorola/Verint and earlier screenshots; current 37 article screenshots not inspected. No visual PASS. |
| BENCH-05 | audit | PASS | Historical benchmark is UX only; no external competitor facts/assets used. |
| MEDIA-01 | media/runtime | BLOCKED | 37 hub image decode/hash via CI; fixed dimensions, lazy hub and contain; full article loop and crop review incomplete NEWS-12. |
| MEDIA-02 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| MEDIA-03 | static candidate | PASS | Approved one chronological feed; 37 article routes and cards; one H1, noindex,nofollow, actual static text and links; same 37 unique image blobs, 33 base originals unchanged. Scope of specific check only; deployment and visual not implied. |
| MEDIA-04 | media/runtime | BLOCKED | 37 hub image decode/hash via CI; fixed dimensions, lazy hub and contain; full article loop and crop review incomplete NEWS-12. |
| MEDIA-05 | static news images | PASS | 37/37 card and article alt strings match and nonempty. Full image semantic/visual fit not independently inspected. |
| MEDIA-06 | media/runtime | BLOCKED | 37 hub image decode/hash via CI; fixed dimensions, lazy hub and contain; full article loop and crop review incomplete NEWS-12. |
| MEDIA-07 | release | BLOCKED | External rights, consent, source links/clips, deployment CSP and full playback unverified NEWS-09/11. |
| MEDIA-08 | release | BLOCKED | External rights, consent, source links/clips, deployment CSP and full playback unverified NEWS-09/11. |
| SEO-01 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| SEO-02 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| SEO-03 | news subset | PASS | 37 distinct titles and descriptions observed; 36 matching passports; prior reference report no root duplicate titles/descriptions; current full-site comparison not independently rerun. |
| SEO-04 | news subset | PASS | 37 distinct titles and descriptions observed; 36 matching passports; prior reference report no root duplicate titles/descriptions; current full-site comparison not independently rerun. |
| SEO-05 | static candidate | PASS | Approved one chronological feed; 37 article routes and cards; one H1, noindex,nofollow, actual static text and links; same 37 unique image blobs, 33 base originals unchanged. Scope of specific check only; deployment and visual not implied. |
| SEO-06 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| SEO-07 | static candidate | FAIL | Missing ASR passport; 36 matching passports; useful support link missing NEWS-06/07; owner rejects separate link panels. |
| SEO-08 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| SEO-09 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| SEO-10 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| SEO-11 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| SEO-12 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| SEO-13 | release | BLOCKED | 34 old URLs mapped but production redirect/canonical and indexability not tested/authorized. No production changes. |
| SEO-14 | static candidate | PASS | Approved one chronological feed; 37 article routes and cards; one H1, noindex,nofollow, actual static text and links; same 37 unique image blobs, 33 base originals unchanged. Scope of specific check only; deployment and visual not implied. |
| SEO-15 | static candidate | PASS | Approved one chronological feed; 37 article routes and cards; one H1, noindex,nofollow, actual static text and links; same 37 unique image blobs, 33 base originals unchanged. Scope of specific check only; deployment and visual not implied. |
| SEO-16 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| SEO-17 | analytics | BLOCKED | No GSC/Yandex/production AI visibility access or live release. |
| SEO-18 | analytics | BLOCKED | No GSC/Yandex/production AI visibility access or live release. |
| SEO-19 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| SEO-20 | release | BLOCKED | 34 old URLs mapped but production redirect/canonical and indexability not tested/authorized. No production changes. |
| SEO-21 | static candidate | FAIL | Missing ASR passport; 36 matching passports; useful support link missing NEWS-06/07; owner rejects separate link panels. |
| AISEO-01 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| AISEO-02 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| AISEO-03 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| AISEO-04 | analytics | BLOCKED | No GSC/Yandex/production AI visibility access or live release. |
| A11Y-01 | runtime reference | FAIL | 768px document 839px, 720px surrogate 815px, 320px 346px; NEWS-01/12. 37 article nav hrefs match statically. |
| A11Y-02 | runtime reference | FAIL | 768px document 839px, 720px surrogate 815px, 320px 346px; NEWS-01/12. 37 article nav hrefs match statically. |
| A11Y-03 | runtime reference/shared | FAIL | Dark axe contrast finding NEWS-04; theme switching itself works in reference report. |
| A11Y-04 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| A11Y-05 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| A11Y-06 | runtime reference/shared | FAIL | Two mobile target-size axe findings NEWS-05; manual touch pending. |
| A11Y-07 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| A11Y-08 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| PERF-01 | lab reference only | BLOCKED | Reference Lighthouse 3 mobile +3 desktop run completed; all other 36 article pages/current hub not measured. |
| PERF-02 | lab reference | FAIL | CLS excursions >1, mobile median LCP 2.631s; NEWS-03; field CWV unavailable. |
| PERF-03 | lab reference/shared | FAIL | 5.45MB shared map, 95% transfer NEWS-10; owner asset protected. |
| PERF-04 | lab reference | FAIL | CLS excursions >1, mobile median LCP 2.631s; NEWS-03; field CWV unavailable. |
| PERF-05 | candidate/manual | NOT_RUN | No independent complete evidence in this audit pass; do not infer PASS. Recheck where applicable. |
| TECH-01 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| TECH-02 | runtime/manual scope | BLOCKED | Partial reference/CI evidence; current all-page rendered/keyboard/zoom/geometry/manual checks incomplete NEWS-12; no blanket PASS. |
| TECH-03 | runtime candidate | FAIL | Hub eight cases stop at click; global 440/456; NEWS-02/12/14. |
| TECH-04 | runtime reference only | BLOCKED | Firefox/WebKit key scenarios collected for ASR only; full candidate scope not verified. |
| TECH-05 | release | BLOCKED | External rights, consent, source links/clips, deployment CSP and full playback unverified NEWS-09/11. |
| TECH-06 | release | BLOCKED | External rights, consent, source links/clips, deployment CSP and full playback unverified NEWS-09/11. |
| TECH-07 | static integration prior candidate | PASS | Run 47550753791 passed static migration audit at earlier head; only diagnostic and handoff changed thereafter before audit; general browser distinct FAIL. |
| TECH-08 | static candidate | PASS | Approved one chronological feed; 37 article routes and cards; one H1, noindex,nofollow, actual static text and links; same 37 unique image blobs, 33 base originals unchanged. Scope of specific check only; deployment and visual not implied. |
| REG-01 | report completeness only | PASS | 148 distinct IDs present, explicit non-PASS for unverified; this is not complete execution of all checks. |
| REG-02 | next stages | NOT_RUN | Correction/retest and final stop gate not reached. |
| REG-03 | next stages | NOT_RUN | Correction/retest and final stop gate not reached. |
| REG-04 | acceptance | FAIL | Mandatory visual/runtime and release gates unresolved; no merge recommendation. |
| REG-05 | next stages | NOT_RUN | Correction/retest and final stop gate not reached. |

## 5. Dependencies at candidate
| Path | Git blob SHA |
| --- | --- |
| AGENTS.md | `b89d07b7faba2749883863bfbb40009cc42ef463` |
| .agents/skills/phantom-page-audit/SKILL.md | `f6c5f3bf852005fc36c8a0bc08e1787d13ec5819` |
| docs/PHANTOM_PAGE_AUDIT_CHECKLIST.md | `d2b4990a6b3be65f3f56a59ad2d1c042bad14084` |
| docs/PHANTOM_PAGE_AUDIT_EVIDENCE_TEMPLATE.md | `66cb683698bfaaf17fea915322a524621072d136` |
| docs/PHANTOM_LOCAL_NORMATIVE_EXCERPTS_2026-12-03.md | `649d516561c0c4407014689ed4cd68ab6bf9500a` |
| news.html | `bf0d6694f8885caf536a759b88bcbd156a3f3d9a` |
| assets/news-editorial.css | `7506ae514ac20755b918d083cfb188a4e99d7ca1` |
| assets/news-video.css | `8ed2117c0224c3d8cb4b383142099bc49bd62499` |
| assets/news-hero-signals.js | `2aa87beb8be8ba86ff4f919fd56536a3c107f2a5` |
| assets/hero-rhythm.css | `c0f96bcdcc7135a5ebae1287e8848500abf67c64` |
| assets/footer-next.css | `254dfafa2f4445f9eee90f86dfc6f5b173fe2c03` |
| assets/footer-layout-v2.css | `2e7895d18b0c81691b8cbcdccff350d24ebc06a6` |
| assets/footer-next.js | `3ce86f7330c36b2e2d643edf159d1de46c6814c9` |
| assets/site-header.js | `363f90750a81407b98bf1de6feb151f7f7e1972c` |
| assets/site-consultation.js | `c8e95198c1f29cbc994f8019d1883fb49e6a1880` |
| assets/site-consultation.css | `ea9084a466cd98214f8dbcdc4f7e03ef2e31b25f` |
| assets/map2.0b139232.png | `a259c325c0fb724132344e5856fb852c41597477` |
| tools/news_candidate_scroll_qa.py | `c4ef1fda4080681f79910c1f939700f467b1ef06` |
| docs/page-audits/news/news-redesign-manifest.json | `e311c615446125eb18eb25ac3dc5cc068d4dd190` |
| docs/page-audits/news/news-image-integration-map.json | `6d39904fe497bd0cb132ea3f8b5df61c956ceda3` |

## 6. Next stage / integration manifest
Page-owned scope: news-editorial.css (cache-bust all including hub and 37 article files if changed), tools/news_candidate_scroll_qa.py (real pointer + keyboard, per-page report), affected article texts and SEO passports, registry/handoff notes. Preserve 37 approved image SHA, chronological order, current approved heading/prose/hero/nav architecture, six embed IDs, noindex, no extra CTA. Shared header/footer/consultation map issues NEWS-03/04/05/10/14 require separate Integrator scope or explicit approval; do not change unrelated files. Validate targeted fixes, rerun browser all 37 x8, report actual screenshot visual inspection, source and rights limits; never force-click or hide overflow to satisfy QA. Final release rights/CSP/redirect checks separate. No Codex per owner. Do not merge until candidate evidence and owner visual acceptance path established.
