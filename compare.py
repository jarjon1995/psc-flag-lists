#!/usr/bin/env python3
"""Do the two published PSC flag lists agree? Paris MoU vs Tokyo MOU, same year.

Both lists are plain PDF downloads, no key, no API. This script fetches both,
parses them (wgb.py, tokyo.py), joins the flags by a normalised name and reports
where the two regimes rate the same flag differently.
"""
import json
import re
import sys
import unicodedata

import tokyo
import wgb

ALIAS = {
    "korea republic": "korea", "republic of korea": "korea",
    "hong kong china": "hong kong",
    "taiwan china": "taiwan",
    "tanzania united republic": "tanzania",
    "united states america": "united states",
    "sao tome principe": "sao tome",
    "virgin islands british": "virgin islands",
    "iran islamic republic": "iran",
}


def key(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\((uk|china)\)", " ", s)
    s = re.sub(r",\s*(uk|china|united republic of|british)$", " ", s)
    s = re.sub(r"\b(republic|principality|federation|the|of)\b", " ", s)
    s = re.sub(r"[^a-z ]", " ", s)
    s = " ".join(s.split())
    s = ALIAS.get(s, s)
    if s.endswith("s") and not s.endswith("ss"):
        s = s[:-1]
    return s


def build():
    p = {key(r["flag"]): r for r in wgb.parse(wgb.fetch())}
    t = {key(r["flag"]): r for r in tokyo.parse(tokyo.fetch())}
    return p, t


def main():
    args = {}
    if not sys.stdin.isatty():
        raw = sys.stdin.read().strip()
        if raw:
            args = json.loads(raw)
    p, t = build()
    both = sorted(set(p) & set(t))
    order = {"white": 0, "grey": 1, "black": 2}
    dis = [f for f in both if p[f]["tier"] != t[f]["tier"]]
    matrix = {}
    for f in both:
        c = "paris:%s / tokyo:%s" % (p[f]["tier"], t[f]["tier"])
        matrix[c] = matrix.get(c, 0) + 1
    out = {
        "sources": {"paris": wgb.URL, "tokyo": tokyo.URL},
        "validity": "both valid 1 July 2026 to 30 June 2027 (Paris to 6 Jul 2027)",
        "rows": {"paris": len(p), "tokyo": len(t), "joined": len(both)},
        "agreement": {"same_tier": len(both) - len(dis), "different_tier": len(dis),
                      "share_disagreeing_pct": round(100.0 * len(dis) / len(both), 1)},
        "matrix": matrix,
        "only_in_paris": sorted(p[f]["flag"] for f in set(p) - set(t)),
        "only_in_tokyo": sorted(t[f]["flag"] for f in set(t) - set(p)),
        "disagreements": [
            {"flag": p[f]["flag"], "paris_tier": p[f]["tier"],
             "paris_inspections": p[f]["inspections"], "paris_detention_pct": p[f]["detention_ratio_pct"],
             "tokyo_tier": t[f]["tier"], "tokyo_inspections": t[f]["inspections"],
             "tokyo_detention_pct": t[f]["detention_ratio_pct"],
             "gap_tiers": abs(order[p[f]["tier"]] - order[t[f]["tier"]])}
            for f in sorted(dis, key=lambda x: (-abs(order[p[x]["tier"]] - order[t[x]["tier"]]),
                                                order[p[x]["tier"]]))],
        "limits": [
            "Each list counts only inspections in ITS OWN region: a flag rated by Paris was "
            "inspected in European ports, by Tokyo in Asia-Pacific ports. Different fleets, "
            "different trades, different sample sizes - a tier gap is not automatically a "
            "contradiction about the flag.",
            "Both lists need >= 30 inspections in the 3-year window; a flag absent from one "
            "has no rating there, which is not a judgement.",
            "Sample sizes differ by up to two orders of magnitude for the same flag (Viet Nam "
            "44 inspections in Paris vs 2,470 in Tokyo), so the small-sample side carries less.",
            "Neither list can see a FALSE flag or a ship that never calls: both measure "
            "behaviour of ships that voluntarily entered a port.",
        ],
    }
    flag = (args.get("flag") or "").strip().lower()
    if flag:
        k = key(flag)
        out["query"] = flag
        out["verdict"] = {"paris": p.get(k), "tokyo": t.get(k),
                          "joined_key": k,
                          "absent_means": "no rating in that regime: fewer than 30 inspections "
                                          "in 2023-2025 there, or not listed. Absence is not a rating."}
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
