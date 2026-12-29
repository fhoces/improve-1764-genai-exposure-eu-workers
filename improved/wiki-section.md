## Improvement log (2026-12-29)
- Build by Claude Opus 5.5. Search for new materials (3 GitHub repository searches, 1 code search, DataCite): nothing.
- Route 2 with answer 163: published scores the paper takes as input (Felten and others 2023a LM, IG, AIOE; Gmyrek and others 2023), BLS crosswalk (disk copy, row 431 package), averaged with Eurostat lfsa_egai2d employment by sex (two digits; no public three-digit table) for the 24 countries, 2022. Frozen note before any mean.
- Main: LM women 0.304 against 0.35, men -0.093 against -0.05: MISS. Level 5, mark "two-digit public employment weights in place of the EU-LFS micro-data".
- Side checks: six directions and rankings of section 2.3.2 hold; ILO by sex 0.295 and 0.356 against about 0.29 and 0.36 by eye; Table A3 top 15 same order for AI, LM, ILO, 13 of 15 for IG; Table A1 23 of 96 round to print (Spearman 0.97 to 0.99); AI-ILO correlation 0.75 and 0.81 against 0.78 and 0.82 (miss).
- Diagnostics after the result: four-digit split 0.295/-0.088; re-standardised 0.358/-0.087; year 2021 0.303/-0.099; women minus men 0.397 against printed 0.40 (not a frozen target).
- Made-up files: chain equals a hand computation; four planted errors caught. Clean-copy run identical.
- Not public: test/table_a1.tsv (the paper's Table A1 typed out) and log/pages (paper page images).

## Second check (2026-12-29)
- Checker: Claude Opus 5.5, a new agent. Own code from the paper, the frozen note and inputs/ only, before reading ours (1764-check/mine.txt, clock from date): LM women 0.3042, men -0.0964.
- Error found and fixed: two crosswalk rows carry a three-digit ISCO code (211, 315); the build's zfill(4) made them 0211 and 0315, so SOC 19-2099 and 53-2022 were scored as armed-forces groups 021 and 031 and took armed-forces employment. Now kept in their own group; the made-up files hold such a row and the old code fails it.
- Moved: men -0.0927 to -0.0964, women 0.3041 to 0.3042 (still a MISS); Table A3 IG now 15 of 15 in order (was 13); Table A1 24 of 96 round to print (was 23); AI-ILO 0.747 and 0.806 (unchanged at three decimals). Fixed build equals mine to four decimals; clean-copy run identical.
- Planted error (year filter dropped): caught by the hand-computation test. The builder's four planted errors still fail as they must.
- Standardisation: the paper says only that Felten's scores "are standardised and normalised and thus positive exposure scores suggest above-average values" (section 2.2), a description of the source file, not a step of the authors. Frozen C5 (no re-standardisation) is not against the paper. Re-standardised over three-digit groups: 0.367 / -0.081 (also a miss).
- Weights: no public Eurostat three-digit table (lfsa_egai3d 404); the sex split is already by two-digit group. Diagnostic with US within-group shares (OEWS May 2022, browser copy in the folder of row 10): 0.321 / -0.105, a miss. No better European stand-in found.
- Crosswalk: disk copy from the AIlabour package of row 431, fetched from github.com/nandomp/AIlabour (GitHub zip, not a web archive); hash equal. Year 2022, 24 countries, Table A1 typing (24 rows, 0 differences) and the full match rule confirmed.
- Level 5 holds (answer 163, public scores and fetched weights, miss). Mark: "two-digit public employment weights in place of the EU-LFS micro-data".
- Not public: test/table_a1.tsv, log/pages, inputs/ (third-party files), log/probe; the Table A3 lists in test/targets.py are the paper's ranking typed out (lead decides).
