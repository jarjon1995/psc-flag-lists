#!/usr/bin/env python3
"""Tokyo MOU flag performance list: fetch, parse, and compare with Paris MoU.

Source: https://tokyo-mou.org/wp/wp-content/uploads/Flag-performance-list-2025.pdf
(2 pages, plain PDF, no key, no API). Valid 1 July 2026 - 30 June 2027.

Layout differs from Paris: three tiers named LOW / MEDIUM / HIGH, and each row
prints only the ONE boundary that applies to its tier (low rows print the
low-to-medium limit, high rows the medium-to-high limit, medium rows both).
"""
import io
import re
import urllib.request

URL = "https://tokyo-mou.org/wp/wp-content/uploads/Flag-performance-list-2025.pdf"
MIN_INSPECTIONS = 30
SMALL_SAMPLE_BELOW = 60
TIER_MAP = {"LOW": "black", "MEDIUM": "grey", "HIGH": "white"}
HEADER = re.compile(r"^(FLAG|Flag Inspections|FLAG PERFORMANCE|\(1\)|Based on|ships inspected|In this regard)")


def _num(tok):
    t = tok.strip().rstrip("().")
    if "," in t:
        head, tail = t.rsplit(",", 1)
        if len(tail) == 3 and head.lstrip("-").isdigit():
            return float(head.replace(",", "") + tail)
        return float(head.replace(",", "") + "." + tail)
    return float(t)


def _is_num(tok):
    return bool(re.fullmatch(r"-?\d{1,3}(?:,\d{3})*|-?\d+(?:\.\d{1,2})?", tok))


def parse(text):
    rows, tier = [], None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        up = line.upper()
        m = re.match(r"^(LOW|MEDIUM|HIGH)\s+(PERFORMAN[A-Z]*|PERFORMANCE)\s*LIST?", up)
        if m:
            tier = TIER_MAP[m.group(1)]
            continue
        if HEADER.match(line) or up.startswith("FLAG INSPECTIONS"):
            continue
        if not tier:
            continue
        toks = line.split()
        nums, name = [], []
        for t in toks:
            if _is_num(t):
                nums.append(_num(t))
            else:
                name.append(t)
        if not nums or not name:
            continue
        flag = " ".join(name).replace("(UK)", "").replace("(1)", "").strip()
        row = {"flag": flag, "tier": tier}
        if tier == "black":
            row["inspections"], row["detentions"], row["b2g_limit"] = int(nums[0]), int(nums[1]), int(nums[2])
            row["g2w_limit"] = None
            row["excess_factor"] = nums[3] if len(nums) > 3 else None
        elif tier == "white":
            row["inspections"], row["detentions"] = int(nums[0]), int(nums[1])
            row["b2g_limit"], row["g2w_limit"] = None, int(nums[2])
            row["excess_factor"] = nums[3] if len(nums) > 3 else None
        else:
            row["inspections"], row["detentions"] = int(nums[0]), int(nums[1])
            row["b2g_limit"], row["g2w_limit"] = int(nums[2]), int(nums[3])
            row["excess_factor"] = nums[4] if len(nums) > 4 else None
        row["detention_ratio_pct"] = round(100.0 * row["detentions"] / row["inspections"], 2)
        row["small_sample"] = row["inspections"] < SMALL_SAMPLE_BELOW
        rows.append(row)
    return rows


def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (single lookup)"})
    data = urllib.request.urlopen(req, timeout=40).read()
    if data[:4] != b"%PDF":
        raise RuntimeError("expected a PDF, got %r (%d bytes)" % (data[:12], len(data)))
    import pypdf
    r = pypdf.PdfReader(io.BytesIO(data))
    return "\n".join(p.extract_text() or "" for p in r.pages)


if __name__ == "__main__":
    import json
    rows = parse(fetch())
    tiers = {}
    for r in rows:
        tiers[r["tier"]] = tiers.get(r["tier"], 0) + 1
    print(json.dumps({"fetched_rows": len(rows), "per_tier": tiers,
                      "sum_check_15_19_32": tiers == {"black": 15, "grey": 19, "white": 32}},
                     indent=1))
    print(json.dumps(rows[:3] + rows[14:17] + rows[-3:], indent=1))
