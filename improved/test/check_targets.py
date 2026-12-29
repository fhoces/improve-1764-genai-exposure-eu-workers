"""Compare the chain's outputs with the paper's printed values. Usage: python3 test/check_targets.py <out folder>

Writes <out>/checks.txt. Match rule (frozen): within 4 percent, same sign, and rounds to the printed two decimals.
"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import targets as T  # noqa: E402


def match(ours, printed, digits=2):
    band = abs(ours - printed) <= 0.04 * abs(printed)
    sign = (ours > 0) == (printed > 0)
    rounds = round(ours, digits) == round(printed, digits)
    return band and sign and rounds


def main(out):
    lines = []
    bs = pd.read_csv(f"{out}/means_by_sex.tsv", sep="\t", index_col=0)
    ok_main = True
    for s in ["F", "M"]:
        o, p = bs.loc[s, "LM"], T.MAIN[s]
        ok = match(o, p)
        ok_main &= ok
        lines.append(f"MAIN LM mean, sex {s}: ours {o:.4f} printed {p:.2f} -> {'passed' if ok else 'FAILED'}")
    lines.append(f"MAIN (both values): {'MATCH' if ok_main else 'MISS'}")
    # S2 directions and rankings
    d = [("women above men, AI", bs.loc["F", "AI"] > bs.loc["M", "AI"]),
         ("women above men, LM", bs.loc["F", "LM"] > bs.loc["M", "LM"]),
         ("women above men, ILO", bs.loc["F", "ILO"] > bs.loc["M", "ILO"]),
         ("men above women, IG", bs.loc["M", "IG"] > bs.loc["F", "IG"]),
         ("women LM > AI > IG", bs.loc["F", "LM"] > bs.loc["F", "AI"] > bs.loc["F", "IG"]),
         ("men IG > AI > LM", bs.loc["M", "IG"] > bs.loc["M", "AI"] > bs.loc["M", "LM"])]
    for name, ok in d:
        lines.append(f"S2 {name}: {'passed' if ok else 'FAILED'}")
    # S3 ILO by eye
    for s in ["M", "F"]:
        o, p = bs.loc[s, "ILO"], T.ILO_BY_EYE[s]
        lines.append(f"S3 ILO sex {s}: ours {o:.4f} figure by eye {p:.2f} -> {'passed' if abs(o - p) <= 0.02 else 'FAILED'}")
    # S1 Table A3
    s3 = pd.read_csv(f"{out}/isco3_scores.tsv", sep="\t", index_col=0, dtype={"isco3": str})
    s3.index = s3.index.astype(str).str.zfill(3)
    for k, top in T.TABLE_A3_TOP15.items():
        ours = list(s3[k].dropna().sort_values(ascending=False).index[:15])
        same = ours == top
        common = len(set(ours) & set(top))
        lines.append(f"S1 Table A3 top 15 {k}: same order {'passed' if same else 'FAILED'}; codes in common {common} of 15;"
                     f" ours {' '.join(ours)}")
    # S4 Table A1 (needs the paper's Table A1 typed into test/table_a1.tsv; the public repository leaves it out)
    a1p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "table_a1.tsv")
    a1 = pd.read_csv(a1p, sep="\t", index_col=0) if os.path.exists(a1p) else None
    cm = pd.read_csv(f"{out}/country_means.tsv", sep="\t", index_col=0)
    tot = 0
    if a1 is None: lines.append("S4 Table A1: skipped, test/table_a1.tsv is not present")
    for k in (["LM", "AI", "IG", "ILO"] if a1 is not None else []):
        j = a1[[k]].join(cm[[k]], rsuffix="_ours")
        n = sum(round(a, 2) == round(b, 2) for a, b in zip(j[k], j[k + "_ours"]))
        tot += n
        rho = j[k].corr(j[k + "_ours"], method="spearman")
        mad = (j[k] - j[k + "_ours"]).abs().max()
        lines.append(f"S4 Table A1 {k}: {n} of 24 round to print; Spearman {rho:.3f}; largest gap {mad:.3f}")
    if a1 is not None: lines.append(f"S4 Table A1 all: {tot} of 96 round to print")
    # S5 correlation
    c = open(f"{out}/corr_ai_ilo.txt").read().split()
    pe, sp = float(c[c.index("pearson") + 1]), float(c[c.index("spearman") + 1])
    for name, o in [("pearson", pe), ("spearman", sp)]:
        p = T.CORR_AI_ILO[name]
        lines.append(f"S5 AI-ILO {name}: ours {o:.4f} printed {p:.2f} -> {'passed' if match(o, p) else 'FAILED'}")
    open(f"{out}/checks.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return ok_main


if __name__ == "__main__":
    main(sys.argv[1])
