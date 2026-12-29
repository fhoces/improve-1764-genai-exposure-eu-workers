"""Diagnostics after the frozen result (marked as such in the report). Usage: python3 code/diagnostics.py <inputs> <out>"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_all  # noqa: E402
import settings as S  # noqa: E402

inputs, out = sys.argv[1], sys.argv[2]
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
a1 = pd.read_csv(os.path.join(here, "test", "table_a1.tsv"), sep="\t", index_col=0)
rows = []
variants = [("frozen", {}), ("two-digit score as mean of four-digit codes", {"within": "equal_isco4"}),
            ("Felten scores re-standardised over three-digit ISCO", {"restd": True}), ("year 2021", {"year": 2021})]
for name, kw in variants:
    bs, bc, s3, corr = run_all.run(inputs, out, write=False, **kw)
    gap = (a1["LM"] - bc["LM"].reindex(a1.index)).mean()
    rows.append(f"{name}: LM women {bs.loc['F','LM']:.4f} men {bs.loc['M','LM']:.4f} gap {bs.loc['F','LM']-bs.loc['M','LM']:.4f};"
                f" Table A1 LM mean(printed - ours) {gap:+.4f}")
# armed forces left out of the weights
S.COUNTRIES = S.COUNTRIES
import chain  # noqa: E402
s4, s3 = chain.build_scores(inputs)
emp = chain.read_eurostat(f"{inputs}/eurostat_lfsa_egai2d.json")
emp = emp[emp["geo"].isin(S.COUNTRIES) & (emp["time"] == 2022) & ~emp["isco2"].str.startswith("0")]
pooled = emp.groupby(["sex", "isco2"], as_index=False)["ths"].sum()
m = chain.weighted_means(chain.isco2_scores(s3["LM"]), pooled, ["sex"]).set_index("sex")["mean"]
rows.append(f"armed forces (ISCO 0x) left out: LM women {m['F']:.4f} men {m['M']:.4f}")
open(f"{out}/diagnostics.txt", "w").write("DIAGNOSTICS AFTER THE FROZEN RESULT (not the result)\n" + "\n".join(rows) + "\n")
print("\n".join(rows))
