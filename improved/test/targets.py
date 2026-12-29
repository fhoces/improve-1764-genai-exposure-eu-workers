"""Printed targets of Nurski and Ruer (2024). Kept in test/ only; the chain in code/ never reads them."""
# Section 2.3.2, page 5: mean LM exposure by sex, EU-LFS 2022, 24 countries.
MAIN = {"F": 0.35, "M": -0.05}
# Figure 2 (page 6), ILO panel, read by eye (a figure read, not printed digits).
ILO_BY_EYE = {"M": 0.29, "F": 0.36}
# Table A3 (page 23): top 15 three-digit ISCO-08 occupations, in printed order.
TABLE_A3_TOP15 = {
    "AI":  ["212", "241", "261", "263", "231", "431", "411", "122", "242", "251", "332", "233", "214", "243", "121"],
    "LM":  ["261", "231", "952", "263", "241", "264", "412", "411", "233", "243", "242", "212", "332", "122", "422"],
    "IG":  ["214", "216", "251", "212", "252", "211", "122", "215", "133", "241", "262", "132", "242", "111", "264"],
    "ILO": ["413", "411", "422", "431", "412", "264", "441", "421", "334", "262", "332", "241", "331", "212", "432"],
}
# Page 4: correlation of general AIOE and ILO across occupations.
CORR_AI_ILO = {"pearson": 0.78, "spearman": 0.82}
# Table A1 (page 22) is in table_a1.tsv next to this file.
