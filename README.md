# Improvement of "Exposure to generative AI in the European labour market: distributional implications" (Nurski and Ruer)

Bruegel Working Paper 06/2024, March 2024, https://www.bruegel.org/system/files/2024-03/WP%2006.pdf

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the
paper by the census project, that goes from published exposure scores by occupation, a public crosswalk and Eurostat employment by occupation
and sex to the mean exposure of women and men in the EU (Figures 2 to 4 of the paper) and the country means of Table A1. It runs on public
data, with public employment by two-digit occupation in place of the survey microdata, and misses: 0.30 and minus 0.10 against the printed
0.35 and minus 0.05. Everything is in `improved/`. It holds none of the authors' materials and no data.

## Where to get the original materials

- **The paper**: the address above. The authors published no code and no data.
- **Inputs**: every file, its public address and its hash are in `improved/inputs/SOURCES.tsv` (the exposure scores of Felten, Raj and
  Seamans and of Gmyrek, Berg and Bescond, the ISCO to SOC crosswalk, and Eurostat table lfsa_egai2d).
- **The EU labour force survey microdata** the authors used: Eurostat, on application by a recognised research body.

## Running

Python 3 with pandas and openpyxl. Put the inputs named in `improved/inputs/SOURCES.tsv` in one folder, then from `improved/`:

    python3 code/run_all.py <inputs folder> out          # the chain, then test/check_targets.py
    python3 test/test_planted.py <scratch folder>        # writes made-up files there, then planted errors

The comparison with the paper's Table A1 needs that table typed into `test/table_a1.tsv`; without it that check is skipped.
