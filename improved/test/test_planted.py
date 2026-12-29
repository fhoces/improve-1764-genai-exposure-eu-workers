"""Made-up inputs shaped like the real ones, an independent hand computation, and four planted errors that must fail.
Usage: python3 test/test_planted.py <scratch folder>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(here, "code"))
import chain  # noqa: E402
import run_all  # noqa: E402

rng = np.random.default_rng(7)
d = sys.argv[1]
os.makedirs(d, exist_ok=True)

# Crosswalk: ISCO four-digit codes in 3 two-digit groups, uneven numbers of SOC codes per ISCO code, one SOC on two ISCO codes,
# one military SOC with no score (as in the real files).
isco4 = ["2611", "2612", "2619", "2631", "2632", "4110", "4120", "4131", "4132", "9112", "9121", "0110"]
cw_rows, socs = [], []
k = 0
for i in isco4:
    n = 1 + (k % 3)
    for _ in range(n):
        soc = "55-1011" if i == "0110" else f"{11 + k % 40}-{1000 + 7 * k}"
        cw_rows.append([i, f"title {i}", soc, f"soc title {soc}"])
        socs.append(soc)
        k += 1
cw_rows.append(["4132", "title 4132", socs[0], "soc title shared"])
# As in the real file (ISCO 211 and 315): one row with a three-digit ISCO code, a member of its own three-digit group.
cw_rows.append(["263", "title 263", socs[1], "soc title three-digit"])
pd.DataFrame(cw_rows, columns=["ISCO-08 Code", "ISCO-08 Title EN", "occ_code", "2010 SOC Title"]).to_excel(
    f"{d}/isco_soc_crosswalk.xlsx", index=False)
civil = sorted(set(s for s in socs if s != "55-1011"))
for fname, sheet, col in [("AIOE_DataAppendix.xlsx", "Appendix A", "AIOE"), ("felten_lm_aioe.xlsx", "LM AIOE", "Language Modeling AIOE"),
                          ("felten_ig_aioe.xlsx", "IG AIOE", "Image Generation AIOE")]:
    sc = pd.DataFrame({"SOC Code": civil, "Occupation Title": civil, col: rng.normal(0, 1, len(civil))})
    with pd.ExcelWriter(f"{d}/{fname}") as w:
        sc.to_excel(w, sheet_name=sheet, index=False)
g = pd.DataFrame({"ISCO_08": [int(i) for i in isco4 for _ in range(2)], "mean_score_2023": np.repeat(rng.uniform(0, 1, len(isco4)), 2)})
g.to_excel(f"{d}/gmyrek_scores_isco08.xlsx", index=False)

# Eurostat JSON-stat with the real dimension order, TOTAL, one-digit, two-digit and NRP rows, a missing cell and flags.
occ = ["TOTAL", "OC0", "OC01", "OC2", "OC26", "OC4", "OC41", "NRP", "OC9", "OC91"]
geos, sexes, times = ["AT", "BE"], ["F", "M", "T"], ["2021", "2022"]
dims = ["freq", "isco08", "age", "sex", "unit", "geo", "time"]
cats = [["A"], occ, ["Y_GE15"], sexes, ["THS_PER"], geos, times]
size = [len(c) for c in cats]
val, status = {}, {}
pos = 0
for o in occ:
    for s in sexes:
        for ge in geos:
            for t in times:
                v = float(rng.integers(5, 500))
                if s == "T":
                    v = None  # filled below
                val[str(pos)] = v
                pos += 1
# T = F + M, and leave one F cell missing
flat = {}
p = 0
for o in occ:
    for s in sexes:
        for ge in geos:
            for t in times:
                flat[(o, s, ge, t)] = p
                p += 1
for o in occ:
    for ge in geos:
        for t in times:
            val[str(flat[(o, "T", ge, t)])] = val[str(flat[(o, "F", ge, t)])] + val[str(flat[(o, "M", ge, t)])]
del val[str(flat[("OC91", "F", "BE", "2022")])]
status[str(flat[("OC26", "F", "AT", "2022")])] = "u"
js = {"id": dims, "size": size, "value": val, "status": status,
      "dimension": {dm: {"category": {"index": {c: i for i, c in enumerate(cs)}}} for dm, cs in zip(dims, cats)}}
json.dump(js, open(f"{d}/eurostat_lfsa_egai2d.json", "w"))


def hand(measure_file, sheet, col, sex):
    """Independent computation by loops, from the frozen note only."""
    sc = pd.read_excel(f"{d}/{measure_file}", sheet_name=sheet, dtype={"SOC Code": str}).set_index("SOC Code")[col].to_dict()
    cw = pd.read_excel(f"{d}/isco_soc_crosswalk.xlsx", dtype=str)
    s4 = {}
    for i in sorted(set(cw.iloc[:, 0])):
        v = [sc[s] for s in cw[cw.iloc[:, 0] == i].iloc[:, 2] if s in sc]
        if v:
            s4[i] = sum(v) / len(v)
    s3 = {}
    for i3 in sorted(set(k[:3] for k in s4)):
        v = [s4[k] for k in s4 if k[:3] == i3]
        s3[i3] = sum(v) / len(v)
    s2 = {}
    for i2 in sorted(set(k[:2] for k in s3)):
        v = [s3[k] for k in s3 if k[:2] == i2]
        s2[i2] = sum(v) / len(v)
    num = den = 0.0
    for i2, sv in s2.items():
        for ge in geos:
            w = val.get(str(flat[("OC" + i2, sex, ge, "2022")]), 0.0)
            num += w * sv
            den += w
    return num / den


def chain_lm():
    bs, _, _, _ = run_all.run(d, d, write=False)
    return bs.loc["F", "LM"], bs.loc["M", "LM"]


results = []
want = (hand("felten_lm_aioe.xlsx", "LM AIOE", "Language Modeling AIOE", "F"),
        hand("felten_lm_aioe.xlsx", "LM AIOE", "Language Modeling AIOE", "M"))
got = chain_lm()
ok = all(abs(a - b) < 1e-9 for a, b in zip(got, want))
results.append(f"clean chain against hand computation: ours {got[0]:.6f} {got[1]:.6f}, hand {want[0]:.6f} {want[1]:.6f} -> "
               f"{'passed' if ok else 'FAILED'}")

orig = {"read_eurostat": chain.read_eurostat, "isco4_to_isco3": chain.isco4_to_isco3, "soc_to_isco4": chain.soc_to_isco4}


def planted(name, patch):
    for k, f in patch.items():
        setattr(chain, k, f)
    try:
        g2 = chain_lm()
        caught = any(abs(a - b) > 1e-9 for a, b in zip(g2, want))
    except Exception as e:  # an error that stops the chain also counts as caught
        caught, g2 = True, (float("nan"), str(e)[:40])
    for k, f in orig.items():
        setattr(chain, k, f)
    results.append(f"planted {name}: test {'FAILS as it must' if caught else 'DID NOT FAIL (bad test)'}")
    return caught


def p1(path, missing=0.0):  # wrong weight: male employment used for women
    e = orig["read_eurostat"](path, missing)
    m = e[e.sex == "M"].copy()
    m["sex"] = "F"
    return pd.concat([e[e.sex != "F"], m])


def p2(s4, how="mean"):  # wrong merge key: three-digit code taken as the first two digits
    s4 = s4.copy()
    s4["isco3"] = s4["isco4"].str[:2] + "0"
    return s4.groupby("isco3", as_index=False)["score"].mean()


def p3(scores, cw, how="mean"):  # wrong aggregation: ISCO codes weighted by their number of SOC codes downstream
    m = cw.merge(scores, on="soc", how="inner")
    return m[["isco4", "score"]]


def p4(path, missing=0.0):  # wrong filter: NRP and TOTAL counted as occupations (given a score of a real group)
    e = orig["read_eurostat"](path, missing)
    j = json.load(open(path))
    extra = []
    for o in ["TOTAL", "NRP"]:
        for s in sexes:
            for ge in geos:
                extra.append({"geo": ge, "sex": s, "time": 2022, "isco2": "26", "ths": val.get(str(flat[(o, s, ge, "2022")]), 0.0),
                              "flag": ""})
    return pd.concat([e, pd.DataFrame(extra)])


allc = all([planted("P1 wrong weight", {"read_eurostat": p1}), planted("P2 wrong merge key", {"isco4_to_isco3": p2}),
            planted("P3 wrong aggregation", {"soc_to_isco4": p3}), planted("P4 wrong filter", {"read_eurostat": p4})])
results.append("all planted errors caught: " + ("yes" if allc else "NO"))
print("\n".join(results))
open(os.path.join(here, "out", "tests_madeup.txt"), "w").write("\n".join(results) + "\n")
