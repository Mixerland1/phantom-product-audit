# №30 «Фантом Ультра» — DELTA 20.12.2026

Base fdb7255af77cc170cdbf6abb6a3e66b5244af076; existing QUICK merged #432. Official https://mdis.ru/catalog/product/phantom-ultra/ confirms 2U 16/24/4, 3U 24/36/6, 32 in black-box mode, 2U/3U/220/48 V, up to 3 boards. Owner confirmed 36 versus 32. Source and table unchanged.

Actual baseline shots 1440/375 both themes from #459 inspected. Mobile comparison hides 3U column unless scrolled, without obvious affordance; desktop benefits anchor skipped capacity, unnecessary numbering, repeated lead and spec aside create extra height. Fix: show both columns at all widths using scoped grid (regression assert actual cell geometry and text widths in Chromium); standard H2, anchor on full benefits, independent card groups, centered table; concise hero, no repeated Ethernet wording, unforced headings. Original Ultra photo kept; meaningful alt added. Docs/links/animation unchanged.
Search entry shard 9 regenerated from exact baseline; other entries untouched.
Candidate QA pending, require exact head and review full images 1440/375 in both themes; no owner acceptance.

PC2 #461 merged fdb7255af77cc170cdbf6abb6a3e66b5244af076; head 24bbd92d9404ff1a58f5c3afcff3946e9e5f6bcf, targeted #50549217870 SUCCESS, sync #50549218055, headings/context nav/articles/cookie SUCCESS. Final four rendered screenshots reviewed; general browser #50549217949 FAIL on same unchanged list; PC2 PASS every width/theme. Registry remains in work.
