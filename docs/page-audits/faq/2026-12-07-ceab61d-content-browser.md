# №39 FAQ — содержательный и браузерный проход, 07.12.2026
Baseline main ceab61d73400f4a363fcfb6defb7c06ba12a1c39, faq.html blob 6d779a86abb1710e12e76ff55f9d42e9c1fc3315. Initial preflight and all 29 old question routes: [initial](2026-12-07-ceab61d-initial.md). No code changes. Main remains pinned. Partial evidence, not final 148-ID acceptance.

## Source inventory, access 07.12.2026
G https://mdis.ru/support/obshchie-voprosy/ (all 6 questions, content lines 93–135); I https://mdis.ru/support/ustanovka-sistemy-phantom/ (all 6 questions, 93–117); F https://mdis.ru/support/funktsii-sistemy-fantom/ (all 12 questions, 93–137); C https://mdis.ru/support/kommercheskie-voprosy/ (all 5 questions, 93–109). These public HTML pages read in full; source dates not specified in FAQ. Original older blanket promises and legal assertions not adopted as current.
X https://mdis.ru/support/phantom-cross-5-3-os-astra-linux/ lists three 5.5.2 manuals. 
X1 https://mdis.ru/upload/iblock/26b/ufsw0yer6uaz8jok9f00wn0fwhmlg0ma.pdf, installation 05.08.2026, 99 pages, relevant text and screenshots pp10,34,43 reviewed. p10 Astra Linux 1.8.3 and 1.7.8 and exact tested kernel builds; p34 separate server receives copies of recordings; p43 PCI digital/DECT boards setup. Not a complete all-pages document audit.
X2 https://mdis.ru/upload/iblock/088/2ftg6amvoal6g7xbxv9avi7hqpj0cb2f.pdf, admin 28.07.2026, 94 pages, relevant text and screenshot pp34–35 reviewed. p34 privilege table: NWU/WAV/MP3 audio file export, XLSX list export, dispatcher availability, role filters; p35 user actions and available recordings/stations/channels when configuring roles. No complete reading yet. 
X3 https://mdis.ru/upload/iblock/b1e/es1owdwzumimm0pyyhpau6bobufzrsg0.pdf — live web open failed (not a proven broken PDF); original imported historical local file available per accepted №05 manifest, 19911881 bytes SHA256 ebc676e6833f6c8264fe95bd78c58102d22c2de40e7d9a43dddf0e701b8ba9e7; extract locally on isolated runner. Do not equate historical local bytes to fresh original without fresh download.
N1 https://mdis.ru/news/fantom-5-5-0/ official 5.5.0 release, two Astra versions and kernels; do not extend to unspecified releases. N2 https://mdis.ru/news/sistema-monitoringa-v-mtskrs-fantom/ full relevant content, Linux release and separate module for standalone/third-party monitoring. N3 https://mdis.ru/news/mtskrs-fantom-vashi-peregovory-teper-v-tekste/ located; detailed read pending. N4 https://mdis.ru/news/podtverzhdena-sovmestimost-mtskrs-fantom-s-oborudovaniem-goodwin/ located, detail pending.
Additional official product sources located (not complete scope review): https://mdis.ru/about/ (DECT), https://mdis.ru/catalog/product/phantom-pro/ (mic and line signals), https://mdis.ru/catalog/product/phantom-ultra/ (mic), https://mdis.ru/catalog/ (selective recording and Active), https://mdis.ru/service/kompleksnaya-modernizatsiya/ (upgrade). Follow actual source pages, not snippets for final PASS.

## Reverse mapping — 39 current answers (partial atomic claim review)
Status: SUPPORTED = specifically supported for the stated scope; QUALIFIED = cautious editorial or source-based, remaining nuance noted; PARTIAL = only some claims supported; BLOCKED = required exact source passage not yet inspected. Not equal to final check ID PASS.
| Anchor (faq.html#) | Source/claim | Status / next action |
|---|---|---|
| faq-system-purpose | G recording, old scope; configuration criteria G/I | SUPPORTED |
| faq-signal-types | G signal list, I types, X1 p43 DECT | PARTIAL: F39-02 specific DECT, mic, radio absent; add as line-specific, not universal |
| faq-line-impact | G unconditional no, new version/config qualifier | QUALIFIED: no blanket guarantee, confirm connection types against official schemes |
| faq-special-technical-means | G dated legal rationale; prompt36 intentionally avoids current legal advice | QUALIFIED; separate legal gate, no new legal determination |
| faq-eavesdropping-device | G recording function; application qualifier | QUALIFIED; no claim of current mandatory use |
| faq-selection-criteria | G criteria technical and supplier | PARTIAL F39-03 supplier criteria and total turnkey cost lost |
| faq-software-generations | I 2.3 archive, 4.10 Windows, 5.x Astra; X lists Cross 5.5 | SUPPORTED scoped branches; do not call all docs archived |
| faq-operating-systems | I Windows Server 2016/2019, 4.10 up to Win10; X1 p10 Astra 1.7.8/1.8.3 | PARTIAL F39-04 explicit Windows detail omitted; old source alone not universal support, verify installation docs |
| faq-astra-linux | I; X1 p10 | SUPPORTED |
| faq-update-version | I old plate/line/previous version; modern project qualifiers | QUALIFIED; exact modernization source review pending |
| faq-change-channel-settings | F old no-interruption answer | QUALIFIED; version/parameter dependent; seek X3/admin evidence, no blanket promise |
| faq-pbx-compatibility | G/I legacy list and absolute; current scoped criteria | QUALIFIED per prompt36, cross-check specific architecture sources |
| faq-mixed-interface-boards | I yes; model/OS/version qualifiers | QUALIFIED; do not promise every configuration |
| faq-channel-capacity | I slot-dependent historic counts; model-specific routes | QUALIFIED; verify all model links and exact content |
| faq-custom-pbx-connection | G historical free 1–2 weeks; qualified project scope | QUALIFIED; no old promise; confirm service link |
| faq-subscriber-number | F analog AON; digital/E1 signalling condition | PARTIAL F39-05 restore concrete terms in version/interface scope |
| faq-exclude-lines | F special modification; catalog selective/Active | PARTIAL; actual Active source and exact function review pending |
| faq-long-term-storage | F removable media and speed/cost | QUALIFIED; do not revive obsolete media as current; question of removable-media scenario remains |
| faq-storage-format | F archive nonstandard and WAV conversion; X2 p34 WAV/MP3/NWU export | PARTIAL F39-06 answer focuses on export not actual internal archive; X3 needed |
| faq-export-audio | X2 p34 export privilege | SUPPORTED WAV/MP3, F39-06 NWU omitted; privilege condition not explicit |
| faq-export-list | X2 p34 XLSX privilege | SUPPORTED; explicit rights qualifier desirable |
| faq-archive-capacity | F legacy 5.8 MB per hour GSM 13 kbit/s; modern dependence on bitrate/activity | QUALIFIED; do not generalize historical estimate; F39-07 missing compression/quality question |
| faq-duplicate-server | X1 p34 copies of recordings; not automatically HA | SUPPORTED scoped duplicate-server mechanism |
| faq-speech-to-text | N3 official ASR publication located | BLOCKED until exact content read |
| faq-archive-access | X2 p34 roles/filters and actions | SUPPORTED |
| faq-station-channel-access | X2 pp34–35 role filter scope | SUPPORTED |
| faq-network-archive | F remote network use; X1/2 Web interface | PARTIAL, clarify user vs admin access, no Internet promise; exact pages pending |
| faq-user-audit-log | F legacy operator event audit, X2 no exact phrase found | QUALIFIED; modern log scope not yet verified, distinguish user audit from service logs |
| faq-system-channel-status | F live status; X2 p34 dispatcher; N2 separate monitor | SUPPORTED, avoid conflation |
| faq-recorder-monitoring | N2 distinct standalone/integration module | SUPPORTED |
| faq-version-documentation | X/current support six groups verified in №05 | SUPPORTED; own page routing recheck |
| faq-problem-after-update | I support contact and necessary details | QUALIFIED useful editorial procedure |
| faq-retain-equipment | modernization official source located | PARTIAL; exact full source pending |
| faq-training | old menu service training | PARTIAL full training page pending |
| faq-price | C configurability/quote | SUPPORTED |
| faq-price-list | C baseline list historically offered, current contact route | QUALIFIED no promise current price list |
| faq-warranty | C historical warranty and contract variants | QUALIFIED no universal 12 months; retain post-warranty scope if supported |
| faq-regional-delivery | C historic offer and travel costs | QUALIFIED no universal free delivery |
| faq-trial-operation | C historical offer, project-specific current inquiry | QUALIFIED no free/without deposit promise |

## B0/B/C/D1 — initial structure and repetition
FAQ belongs in Support; all seven topic sections serve old/current question tasks. Related links support next step; no generic consultation injection (owner #157). Hero accepted art unchanged. Hero subtitle and lead repeat installation/version/functions/operation; same #versions/#archive/#commercial appear in hero CTA, hero full index and #categories. All seven exact hero index targets repeated in #categories, no new routes. At 375 light #categories H2 y=1272 px, #general H2 y=1768.25 px (height 812). User has to traverse 2+ screen heights for first category if scrolling normally. F39-08 proposal simplify repetitive intro and duplicate category navigation while preserving all seven routes, hero background and approved art; benchmark and real anchor tests pending. D1 candidates in answer text "опубликованы", "отдельно подтверждён", "не следует автоматически переносить на новый" sound like editorial verification notes rather than direct answers; distinguish legitimate version qualifiers, not wholesale remove. Need final all-zone D1. No generic commercial CTA.

## Browser proof — run 47706964425
[Run](https://github.com/Mixerland1/phantom-product-audit/actions/runs/47706964425), exact checkout ceab61d73400f4a363fcfb6defb7c06ba12a1c39, HTML blob 6d779a86abb1710e12e76ff55f9d42e9c1fc3315. Artifact 16012205302 ZIP SHA256 4608ee5c9feebf1f03e72d9340cd1dbc799ab47e75e6e242bc0f24d30a9633e3, report.json SHA256 ddcb9e0787fa6f950a595ba6b330a942189624bba73fe46ec55feec451112e58. All 16 cases (Chromium 143.0.7499.4 at 375/768/1024/1440, Firefox 144.0.2 and WebKit 26.0 at 375/1440; both themes) HTTP200, theme, one H1, unique IDs, no horizontal overflow. All theme reload/menu close/Escape scenarios ok. 320 both themes exact width; 720 viewport and 200% root text surrogate exact width, not actual browser zoom. 66 distinct rendered link records: 59 local exists, 5 non-http, 2 external not checked; 17 inbound records; 99 root HTML unique title/description. 7 requestfailed during theme interaction only, obsolete MDIS logo (6 Chromium +1 WebKit), zero pageerror. Only lazy map not loaded at initial geometry in all 16; do not call broken or all-images PASS; after-scroll decode required on FAQ. 
F39-01 (P2) axe contrast .intro #60758a on #f5f8fc =4.47:1 <4.5:1 (16px normal), repeated all 8 light cases; dark no violations. Other incomplete aria-prohibited-attr and color-contrast need manual checks. 
Keyboard 17/17 +17/17 mobile visits before cycle, 88/88+88/88 desktop focusVisible, centerHit, onscreen, but mobile trace truncated before question summaries; generic details_space None, cannot claim full FAQ keyboard. Targeted scenarios needed. Typography candidates include actual short-word space in "при необходимости" and abbreviations ПО Phantom (decide per context), shared labels (do not duplicate shared task). 
Visual reviewer opened Chromium viewport and full-page contact sheets 8+8, 320 both themes, closed accordion state. Hero accepted art, no visible clipping in reviewed shots. Full page captures initial lazy map blank, independent after-scroll test needed. Mobile 375 full height 7280 light /7288 dark; desktop 1440 6277 both. Actual opened-answer screenshots and motion cycle review pending.
Lighthouse artifact 16011825892 ZIP SHA256 13f1b28ac1d5a37f8c56acb2b924cc275c3e52439578782183708be28d6073b5, performance.json SHA256 9303991829320b3117245dfdd2a815f992861c269b9e5c26874c6a10be711f72. Lighthouse 13.6.0 Chrome 158.0.8127.88, 3 mobile +3 desktop, median 98/100; LCP 1973.65/504.64 ms; CLS .0056398/0, TBT 0/0, 218681 bytes (initial lazy map excluded); local lab not field. 
SEO title and description unique; H1 «Частые вопросы»; robots noindex,nofollow; release canonicals/redirects from all four old URLs and production analytics separate. Historical prompt36, not prompt39; preserve owner naming.
Next: specific FAQ interaction evidence (all questions, direct anchors, sticky navigation, actual search handoff and map decode), benchmark three appropriate sources with visual review, PDF extracts from historical local originals, remaining A–F/D1 and all 148 ID ledger. Findings not yet approved, code untouched.
