"""Every open choice of the chain, one switch each, with its place in the paper (Nurski and Ruer 2024)."""
YEAR = 2022            # C8: "from the 2022 wave of the EU-LFS" (section 2.2, page 3); figure sources say EU-LFS (2022)
COUNTRIES = ["AT", "BE", "CY", "CZ", "DE", "DK", "EE", "EL", "ES", "FI", "FR", "HR", "HU", "IE", "IT", "LT",
             "LU", "LV", "NL", "PL", "PT", "RO", "SE", "SK"]   # C9: EU27 less Bulgaria, Slovenia, Malta (page 3)
SOC_TO_ISCO4 = "mean"  # C1: several SOC codes on one ISCO-08 four-digit code: "mean" of their scores (not stated)
ISCO4_TO_ISCO3 = "mean"  # C4: equal shares of four-digit codes within three digits (footnote 4, page 3)
RESTANDARDISE = False  # C5: Felten scores used as in their file (page 4: "standardised and normalised")
WITHIN_2D = "equal_isco3"  # C6: stand-in weights: two-digit employment split equally over scored three-digit groups;
                           # "equal_isco4" = diagnostic (two-digit score as the mean of its four-digit codes)
MISSING_CELL = 0.0     # C7: Eurostat cells shown as ":" count as zero; "u" flagged cells used as published
