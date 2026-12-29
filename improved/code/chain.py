"""The chain of Nurski and Ruer (2024), section 2.2, with public employment weights in place of EU-LFS micro-data.

Steps: occupation scores by 2010 SOC -> ISCO-08 four digits (BLS crosswalk) -> three digits (equal shares)
-> mean over occupations weighted by employment of each sex (Eurostat lfsa_egai2d, two digits).
"""
import json

import numpy as np
import pandas as pd


def read_felten(path, sheet, col):
    df = pd.read_excel(path, sheet_name=sheet, dtype={"SOC Code": str})
    df = df.rename(columns={"SOC Code": "soc", col: "score"})[["soc", "score"]]
    df["soc"] = df["soc"].str.strip()
    return df.dropna(subset=["score"])


def read_crosswalk(path):
    cw = pd.read_excel(path, dtype=str)
    cw.columns = ["isco4", "isco_title", "soc", "soc_title"]
    # Codes are text in the file ("0110" for armed forces). Two rows carry a three-digit code (211, 315): they stay
    # three-digit codes, members of that group. A zfill(4) here turned them into armed forces codes 0211 and 0315
    # (fixed by the second check, 29 December 2026).
    cw["isco4"] = cw["isco4"].str.strip()
    bad = cw["isco4"].dropna()[~cw["isco4"].dropna().str.fullmatch(r"\d{3,4}")]
    if len(bad):
        raise ValueError(f"unexpected ISCO codes in the crosswalk: {sorted(set(bad))[:5]}")
    cw["soc"] = cw["soc"].str.strip()
    return cw[["isco4", "soc"]].dropna().drop_duplicates()


def read_gmyrek(path):
    g = pd.read_excel(path)
    g["isco4"] = g["ISCO_08"].astype(int).astype(str).str.zfill(4)
    # C10: their occupation score, first value per code
    return g.groupby("isco4", as_index=False)["mean_score_2023"].first().rename(columns={"mean_score_2023": "score"})


def soc_to_isco4(scores, cw, how="mean"):
    m = cw.merge(scores, on="soc", how="inner")  # C2: a SOC code on several ISCO codes gives its score to each; C3
    if how != "mean":
        raise ValueError(how)
    return m.groupby("isco4", as_index=False)["score"].mean()  # C1


def isco4_to_isco3(s4, how="mean"):
    s4 = s4.copy()
    s4["isco3"] = s4["isco4"].str[:3]
    if how != "mean":
        raise ValueError(how)
    return s4.groupby("isco3", as_index=False)["score"].mean()  # C4, footnote 4


def restandardise(s3):
    s3 = s3.copy()
    s3["score"] = (s3["score"] - s3["score"].mean()) / s3["score"].std(ddof=1)
    return s3


def isco2_scores(s3, s4=None, within="equal_isco3"):
    """Two-digit score = equal-share mean of its scored three-digit groups (C6), or of its four-digit codes (diagnostic)."""
    if within == "equal_isco3":
        t = s3.assign(isco2=s3["isco3"].str[:2])
    elif within == "equal_isco4":
        t = s4.assign(isco2=s4["isco4"].str[:2])
    else:
        raise ValueError(within)
    return t.groupby("isco2", as_index=False)["score"].mean()


def read_eurostat(path, missing=0.0):
    """JSON-stat of lfsa_egai2d -> long table geo, sex, time, isco2, ths (two-digit rows only; C7)."""
    j = json.load(open(path))
    dims = j["id"]
    sizes = j["size"]
    cats = []
    for d in dims:
        idx = j["dimension"][d]["category"]["index"]
        order = sorted(idx, key=lambda k: idx[k]) if isinstance(idx, dict) else idx
        cats.append(order)
    rows = []
    strides = np.cumprod([1] + sizes[::-1][:-1])[::-1]
    for pos in range(int(np.prod(sizes))):
        rec = {}
        rem = pos
        for d, s, c in zip(dims, strides, cats):
            rec[d] = c[rem // s]
            rem = rem % s
        v = j["value"].get(str(pos))
        rec["ths"] = missing if v is None else float(v)
        rec["flag"] = j.get("status", {}).get(str(pos), "")
        rows.append(rec)
    df = pd.DataFrame(rows)
    df = df[df["isco08"].str.fullmatch(r"OC\d\d")].copy()  # two-digit groups only: not TOTAL, one-digit or NRP
    df["isco2"] = df["isco08"].str[2:]
    df["time"] = df["time"].astype(int)
    return df[["geo", "sex", "time", "isco2", "ths", "flag"]]


def weighted_means(s2, emp, by):
    m = emp.merge(s2, on="isco2", how="inner")  # two-digit groups with no score drop out (C6)
    m["w"] = m["ths"]
    g = m.groupby(by).apply(lambda d: np.average(d["score"], weights=d["w"]) if d["w"].sum() > 0 else np.nan,
                            include_groups=False)
    return g.rename("mean").reset_index()


def build_scores(inputs, restd=False):
    cw = read_crosswalk(f"{inputs}/isco_soc_crosswalk.xlsx")
    src = {
        "AI": read_felten(f"{inputs}/AIOE_DataAppendix.xlsx", "Appendix A", "AIOE"),
        "LM": read_felten(f"{inputs}/felten_lm_aioe.xlsx", "LM AIOE", "Language Modeling AIOE"),
        "IG": read_felten(f"{inputs}/felten_ig_aioe.xlsx", "IG AIOE", "Image Generation AIOE"),
    }
    s4 = {k: soc_to_isco4(v, cw) for k, v in src.items()}
    s4["ILO"] = read_gmyrek(f"{inputs}/gmyrek_scores_isco08.xlsx")
    s3 = {k: isco4_to_isco3(v) for k, v in s4.items()}
    if restd:
        s3 = {k: (restandardise(v) if k != "ILO" else v) for k, v in s3.items()}
    return s4, s3
