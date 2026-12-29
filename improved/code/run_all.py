"""One command: python3 code/run_all.py <inputs folder> [<out folder>]

Builds the exposure means by sex and by country of Nurski and Ruer (2024) from public files, then runs the checks in test/.
"""
import os
import subprocess
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chain  # noqa: E402
import settings as S  # noqa: E402

NEEDED = ["AIOE_DataAppendix.xlsx", "felten_lm_aioe.xlsx", "felten_ig_aioe.xlsx", "isco_soc_crosswalk.xlsx",
          "gmyrek_scores_isco08.xlsx", "eurostat_lfsa_egai2d.json"]


def run(inputs, out, within=S.WITHIN_2D, restd=S.RESTANDARDISE, year=S.YEAR, write=True):
    s4, s3 = chain.build_scores(inputs, restd=restd)
    emp = chain.read_eurostat(f"{inputs}/eurostat_lfsa_egai2d.json", missing=S.MISSING_CELL)
    emp = emp[emp["geo"].isin(S.COUNTRIES) & (emp["time"] == year)]
    pooled = emp.groupby(["sex", "isco2"], as_index=False)["ths"].sum()
    by_sex, by_cty, s3_all = [], [], []
    for k in ["AI", "LM", "IG", "ILO"]:
        s2 = chain.isco2_scores(s3[k], s4[k], within=within)
        bs = chain.weighted_means(s2, pooled, ["sex"])
        bs["score"] = k
        by_sex.append(bs)
        bc = chain.weighted_means(s2, emp[emp["sex"] == "T"], ["geo"])
        bc["score"] = k
        by_cty.append(bc)
        s3_all.append(s3[k].assign(measure=k))
    by_sex = pd.concat(by_sex).pivot(index="sex", columns="score", values="mean")[["AI", "LM", "IG", "ILO"]]
    by_cty = pd.concat(by_cty).pivot(index="geo", columns="score", values="mean")[["AI", "LM", "IG", "ILO"]]
    s3w = pd.concat(s3_all).pivot(index="isco3", columns="measure", values="score")[["AI", "LM", "IG", "ILO"]]
    both = s3w[["AI", "ILO"]].dropna()
    corr = {"pearson": both["AI"].corr(both["ILO"]), "spearman": both["AI"].corr(both["ILO"], method="spearman"),
            "n": len(both)}
    if write:
        os.makedirs(out, exist_ok=True)
        by_sex.round(6).to_csv(f"{out}/means_by_sex.tsv", sep="\t")
        by_cty.round(6).to_csv(f"{out}/country_means.tsv", sep="\t")
        s3w.round(6).to_csv(f"{out}/isco3_scores.tsv", sep="\t")
        with open(f"{out}/corr_ai_ilo.txt", "w") as f:
            f.write(f"three-digit ISCO, unweighted, n={corr['n']}: pearson {corr['pearson']:.6f} "
                    f"spearman {corr['spearman']:.6f}\n")
        n_emp = emp.groupby("sex")["ths"].sum()
        with open(f"{out}/sample.txt", "w") as f:
            f.write(f"year {year}; countries {len(set(emp['geo']))}; employment in two-digit groups, thousands: "
                    + ", ".join(f"{s} {v:.1f}" for s, v in n_emp.items()) + "\n")
            f.write("Eurostat flags used: " + str(emp["flag"].value_counts().to_dict()) + "\n")
    return by_sex, by_cty, s3w, corr


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python3 code/run_all.py <inputs folder> [<out folder>]")
    inputs = sys.argv[1]
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(here, "out")
    miss = [f for f in NEEDED if not os.path.exists(os.path.join(inputs, f))]
    if miss:
        sys.exit("missing input(s): " + ", ".join(miss) + " (see inputs/SOURCES.tsv for where to get them)")
    run(inputs, out)
    print(open(f"{out}/means_by_sex.tsv").read())
    tests = os.path.join(here, "test", "check_targets.py")
    if os.path.exists(tests):
        subprocess.run([sys.executable, tests, out], check=True)
