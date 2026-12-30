# Improvement report: Exposure to generative AI in the European labour market

| | |
|---|---|
| Study | Exposure to generative artificial intelligence in the European labour market |
| Authors | Laura Nurski and Nina Ruer, 2024 |
| Version used | Bruegel Working Paper 06/2024, 7 March 2024, https://www.bruegel.org/system/files/2024-03/WP%2006.pdf |
| Census score before | 2 of 6: method described with no materials; the authors published no code or data |
| Census score after | 4 of 6: the chain runs from public files and the main number misses; mark "two-digit public employment weights in place of the EU-LFS micro-data" |
| Date | 29 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 4.69 dollars at API list prices: 2.33 for the searches, the code and its checks and 2.36 for the second check and this repository |

## 1. Summary
The authors published no code and no data, and their worker records (EU labour force survey micro-data) need an application to Eurostat. This improvement rebuilds their chain from public files: the published occupation exposure scores they used, the crosswalk they name, and Eurostat's public employment tables by occupation and sex as weights. It runs, ranks occupations exactly as the paper does, and confirms every direction of the gender result, but the printed mean language-modelling scores (0.35 for women, minus 0.05 for men) are not met: ours are 0.30 and minus 0.10.

## 2. What the authors published
Only the paper. The Bruegel page of the paper links to the PDF alone. Searches made by the census project on 12 and 19 December 2026 (Bruegel datasets page, the authors' Bruegel pages, GitHub, Zenodo, OSF, Harvard Dataverse, a web search) found no code or data. A further search on 29 December 2026 (three GitHub repository searches, one GitHub code search, a DataCite search) found nothing.

## 3. What was improved
Code that runs the paper's chain from public files (folder `code/`). Felten, Raj and Seamans' scores by 2010 SOC occupation (general AI, language modelling, image generation) are moved to ISCO-08 four-digit codes with the BLS crosswalk, averaged to three digits with equal shares as the paper's footnote 4 says, and averaged over occupations with employment weights by sex. The task-based scores of Gmyrek, Berg and Bescond (2023) are averaged the same way. The output is the mean of each score by sex (Figure 2 of the paper), by country (Table A1) and the ranking of three-digit occupations (Table A3).

The weights are the one stand-in. The paper weights three-digit occupations with survey micro-data. Eurostat publishes employment by sex only at two digits (table lfsa_egai2d), so each two-digit group's employment is split equally over its three-digit groups.

## 4. How it was checked
The choices were frozen in a dated note before any mean was computed. Results against the paper:
- Main number, mean language-modelling score: women 0.304 against 0.35 printed, men minus 0.096 against minus 0.05 printed. Both miss the frozen rule (within 4 percent and rounding to the printed digits). Before the fix of the second check (below) men was minus 0.093 and women 0.304.
- Directions stated in the paper (women above men for AI, language modelling and the ILO score; the reverse for image generation; the order of the three Felten scores within each sex): all six hold.
- ILO score by sex, against Figure 2 read by eye (about 0.29 and 0.36): ours 0.295 and 0.356.
- Table A3, the 15 most exposed three-digit occupations: the same 15 in the same order for the general AI, language-modelling and ILO columns; also for image generation after the fix of the second check (before it, 13 of 15, with two armed-forces groups that the paper's list does not hold).
- Table A1, country values: 24 of 96 round to the printed value (23 before the fix; 21 of the 24 ILO values, 1 of 24 for language modelling); the rank correlation with the printed values is 0.97 to 0.99 in every column.
- The typed copy of the paper's Table A1 used for this comparison is not in this repository (it is the authors' table); `test/check_targets.py` skips the comparison when the file is absent.
- Correlation of the general AI and ILO scores across occupations: 0.747 (Pearson) and 0.806 (Spearman) against 0.78 and 0.82 printed. Both miss (unchanged by the fix at three decimals).
- On made-up files shaped like the real ones, the code agrees with an independent hand computation, and four planted errors (wrong weight, wrong merge key, wrong aggregation, wrong filter) each make the test fail.
- A run from a clean copy gives the same files.

Diagnostics after the result, not the result (after the fix): a two-digit score from four-digit codes gives 0.295 and minus 0.091; Felten scores standardised again over three-digit occupations give 0.367 and minus 0.081; the year 2021 gives 0.303 and minus 0.103; three-digit shares within each two-digit group taken from United States employment (May 2022, by the second check) give 0.321 and minus 0.105. None matches. The gap between women and men, 0.400 in the frozen run after the fix, is close to the printed 0.40, but it was not named as a target before the run.

## 5. What it does not do
It does not use the EU labour force survey micro-data, so the weights within each two-digit occupation group are assumed, not observed. This coarser weighting is a likely reason for the miss, though the diagnostics do not show it alone; the release of the Eurostat table (updated December 2026, later than the paper) may add to it. It does not rebuild the breakdowns by age, education, urbanisation or remote work, the t-tests, or the correlations with the female share of an occupation, which need micro-data. 

Second check (29 December 2026, a new agent): its own code, written from the paper and the frozen note before reading ours, gave women 0.3042 and men minus 0.0964. It found one error in ours: two rows of the crosswalk carry a three-digit ISCO code (211 and 315), and the code padded them with a leading zero, so that two civilian SOC occupations were scored as armed-forces groups 021 and 031 and weighted with armed-forces employment. Fixed: the two rows now count in their own groups. Men moved from minus 0.093 to minus 0.096, women stayed at 0.304, and the Table A3 image-generation list now matches in order. The made-up files now include such a row, and the old code fails that test.

## 6. Choices the paper does not state
How several SOC codes on one ISCO code are combined (simple mean), whether the scores are standardised again after the move to ISCO (no), how missing and unreliable Eurostat cells are treated (missing as zero, flagged cells used), the year of Table A1 (2022, as in the body, although Appendix A is headed 2021), which file of the ILO scores (the ILO repository's 2023 occupation means), and the level of the AI and ILO correlation (three digits, unweighted), and the two crosswalk rows with a three-digit ISCO code (kept in their own three-digit group). The list with the place in the paper of each is in `out/choices.tsv`.

## 7. How to get the data
- Felten, Raj and Seamans scores: GitHub repository AIOE-Data/AIOE (public).
- BLS ISCO-08 to 2010 SOC crosswalk: bls.gov (the site refuses scripts; the copy used is the one in a public replication repository of another study, same file).
- Gmyrek, Berg and Bescond scores: ILO GitHub repository pgmyrek/2025_GenAI_scores_ISCO08 (public).
- Eurostat table lfsa_egai2d: public API, no sign-in; the exact query is in `inputs/SOURCES.tsv`.
- EU labour force survey micro-data: by application to Eurostat; not obtained. The repository holds no data.

## 8. How to run it
Python 3 with pandas, numpy and openpyxl. Put the six input files named in `inputs/SOURCES.tsv` in one folder, then `python3 code/run_all.py <inputs folder>`; it writes `out/` and the checks. Tests on made-up files: `python3 test/test_planted.py <scratch folder>`. Diagnostics: `python3 code/diagnostics.py <inputs folder> <out folder>`.

## 9. Files
original/: none (the authors published no materials). improved/: `code/` (chain, settings with every choice, diagnostics), `test/` (printed targets, checks, made-up file tests), `out/` (means by sex and country, three-digit scores, checks, choices), `log/frozen.txt` (the note frozen before the run).

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 4 of 6, does not change.
