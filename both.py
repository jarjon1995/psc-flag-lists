#!/usr/bin/env python3
"""Compare the two published PSC flag performance lists for the same validity year."""
import json, re, unicodedata
import wgb, tokyo

ALIAS = {
 "korea republic": "korea", "republic of korea": "korea",
 "hong kong china": "hong kong", "hong kong": "hong kong",
 "taiwan china": "taiwan", "tanzania united republic": "tanzania", "tanzania": "tanzania",
 "united states of america": "united states", "iran islamic republic of": "iran",
 "sao tome and principe": "sao tome", "virgin islands british": "virgin islands",
}

def key(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\((uk|china)\)", " ", s)
    s = re.sub(r"\b(republic|principality|federation|the)\b", " ", s)
    s = re.sub(r"[^a-z ]", " ", s)
    s = " ".join(s.split())
    s = ALIAS.get(s, s)
    if s.endswith("s") and not s.endswith("ss"):
        s = s[:-1]
    return s

P = {key(r["flag"]): r for r in wgb.parse(wgb.fetch())}
T = {key(r["flag"]): r for r in tokyo.parse(tokyo.fetch())}
both = sorted(set(P) & set(T))
agree = [f for f in both if P[f]["tier"] == T[f]["tier"]]
dis = [f for f in both if P[f]["tier"] != T[f]["tier"]]
order = {"white": 0, "grey": 1, "black": 2}
out = {"paris_rows": len(P), "tokyo_rows": len(T), "in_both": len(both),
       "agree": len(agree), "disagree": len(dis),
       "only_paris": sorted(set(P) - set(T)), "only_tokyo": sorted(set(T) - set(P)),
       "matrix": {}}
for f in both:
    cell = "P%s/T%s" % (P[f]["tier"][:2], T[f]["tier"][:2])
    out["matrix"][cell] = out["matrix"].get(cell, 0) + 1
print(json.dumps(out, indent=1))
for f in sorted(dis, key=lambda x: (order[P[x]["tier"]], order[T[x]["tier"]])):
    p, t = P[f], T[f]
    print("%-24s Paris %-5s (%5d insp %5.2f%%)  Tokyo %-5s (%6d insp %5.2f%%)" %
          (p["flag"], p["tier"], p["inspections"], p["detention_ratio_pct"],
           t["tier"], t["inspections"], t["detention_ratio_pct"]))
