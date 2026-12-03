"""Black Sea MoU detention records: per-ship detentions, aggregated by flag.

Source: Black Sea MoU public detention database (bsis.bsmou.org/public_det),
mirrored weekly by OpenSanctions as dataset `black_sea_mou_detention`.
The primary endpoint returns an empty HTML shell to a plain GET or POST, so the
mirror is the only machine-readable route I could reach without a JS browser.

WHAT THIS IS NOT: it is NOT a flag performance list. It carries detentions only,
never the number of inspections per flag, so no detention RATE is computable
from it. Counts without a denominator rank exposure, not performance.

LICENSING: OpenSanctions bulk files are open to download and inspect; using them
in a product (screening or redistribution) requires a paid license. This tool is
for my own analysis only.
"""
import csv, io, json, re, sys, urllib.request

URL = ("https://data.opensanctions.org/datasets/latest/"
       "black_sea_mou_detention/targets.simple.csv")

# ISO country codes used by the mirror -> flag names, only the ones that are
# ambiguous as two letters; everything else is reported as the code.
CODES = {"pa": "Panama", "lr": "Liberia", "mh": "Marshall Islands",
         "km": "Comoros", "pw": "Palau", "kn": "Saint Kitts and Nevis",
         "tz": "Tanzania", "cm": "Cameroon", "tg": "Togo", "mt": "Malta",
         "vu": "Vanuatu", "bz": "Belize", "sl": "Sierra Leone",
         "hk": "Hong Kong, China", "bb": "Barbados", "md": "Moldova",
         "ck": "Cook Islands", "ag": "Antigua and Barbuda",
         "bs": "Bahamas", "ua": "Ukraine", "sx": "Sint Maarten",
         "gm": "Gambia", "st": "Sao Tome and Principe", "ir": "Iran",
         "mn": "Mongolia", "dj": "Djibouti", "in": "India",
         "tw": "Taiwan", "ge": "Georgia", "ru": "Russian Federation"}


def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "anselm-household-research"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return io.StringIO(r.read().decode("utf-8", "replace"))


def load(f=None):
    rows = list(csv.DictReader(f or fetch()))
    ves = [r for r in rows if r["schema"] == "Vessel"]
    for v in ves:
        v["imos"] = [t[3:] for t in v["identifiers"].split() if t.startswith("IMO")]
        v["flags"] = [c for c in v["countries"].split() if c]
        v["codes"] = [p.strip()[:4] for p in v["sanctions"].split(" - ")
                      if p.strip().isdigit()]
    return rows, ves


def summary(ves):
    per_flag = {}
    for v in ves:
        for c in v["flags"]:
            per_flag.setdefault(c, 0)
            per_flag[c] += 1
    ranked = sorted(per_flag.items(), key=lambda kv: (-kv[1], kv[0]))
    return [{
        "code": c,
        "flag": CODES.get(c, c),
        "detained_vessel_records": n,
        "share_of_records": round(100.0 * n / len(ves), 1),
    } for c, n in ranked]


def run(flag=None, ship=None, imo=None, top=25):
    rows, ves = load()
    out = {
        "source": "Black Sea MoU detention database via OpenSanctions mirror",
        "records_total": len(rows),
        "vessel_records": len(ves),
        "unique_imo_numbers": len({i for v in ves for i in v["imos"]}),
        "distinct_flag_codes": len({c for v in ves for c in v["flags"]}),
        "limits": [
            "detentions only - no inspection counts, so no detention rate",
            "one row per vessel per snapshot; a ship detained twice may appear once",
            "Black Sea region only - absence of a flag here is not evidence about it",
            "mirror is weekly and may lag the primary database",
            "OpenSanctions bulk use in a product needs a paid license",
        ],
    }
    if flag:
        key = flag.strip().lower()
        hit = [c for c, n in CODES.items() if n.lower() == key] or (
            [key] if key in {c for v in ves for c in v["flags"]} else [])
        out["query_flag"] = flag
        out["matched_codes"] = hit
        out["detained_records_for_flag"] = sum(
            1 for v in ves for c in v["flags"] if c in hit)
        out["vessels"] = [{"name": v["name"], "imo": v["imos"],
                           "first_seen": v["first_seen"],
                           "last_seen": v["last_seen"],
                           "deficiency_codes": v["codes"][:6]}
                          for v in ves if any(c in hit for c in v["flags"])][:40]
    if ship:
        q = ship.strip().upper()
        out["query_ship"] = ship
        out["vessels"] = [{"name": v["name"], "flag": [CODES.get(c, c) for c in v["flags"]],
                           "imo": v["imos"], "sanctions": v["sanctions"][:300]}
                          for v in ves if q in v["name"].upper()][:20]
    if imo:
        q = re.sub(r"\D", "", imo)
        out["query_imo"] = q
        out["vessels"] = [{"name": v["name"], "flag": [CODES.get(c, c) for c in v["flags"]],
                           "sanctions": v["sanctions"][:300]}
                          for v in ves if q in v["imos"]][:10]
    if not (flag or ship or imo):
        out["by_flag_top"] = summary(ves)[:top]
    return out


if __name__ == "__main__":
    a = json.load(sys.stdin) if not sys.stdin.isatty() else {}
    print(json.dumps(run(a.get("flag"), a.get("ship"), a.get("imo"),
                        int(a.get("top", 25))), indent=2, ensure_ascii=False))
