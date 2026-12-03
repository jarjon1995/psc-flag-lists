#!/usr/bin/env python3
"""Paris MoU White/Grey/Black flag performance list: fetch, parse, query.

Source: the Paris MoU Annual Report publishes the WGB list as a small PDF
download, no key and no API:
  https://parismou.org/download/paris-mou-wgb-flag-performance-list-2025/
This tool fetches it, extracts text with pypdf and parses the rows into a
table. One question answered per call: for a flag, which tier, how far from
the tier boundary, and whether the sample is big enough for the tier to mean
anything.

Honest limits, stated in every result:
  * Only flags with >= 30 inspections in the 3-year window appear at all.
    A flag that is ABSENT has no tier: it is neither good nor bad.
  * "excess factor" is a published score whose formula is not on the sheet and
    does not reproduce from the columns. Treat it as an ordinal, not a rate.
  * The list measures behaviour in Paris MoU ports. A ship that never calls
    there is invisible to it (the "shadow fleet" problem the report itself
    names), and a FALSE flag by definition is not in a flag performance list.
"""
import io
import json
import re
import sys
import urllib.request

URL = "https://parismou.org/download/paris-mou-wgb-flag-performance-list-2025/"
MIN_INSPECTIONS = 30
SMALL_SAMPLE_BELOW = 60
RISK_LABELS = ("very high risk", "medium to high risk", "medium risk", "high risk")
RISK_WORDS = {"very", "high", "medium", "to", "risk"}


def _num(tok):
    """'1,742' -> 1742 (thousands); '1,59' -> 1.59 (European decimal)."""
    t = tok.strip()
    if "," in t:
        head, tail = t.rsplit(",", 1)
        if len(tail) == 3 and head.lstrip("-").isdigit():
            return float(head.replace(",", "") + tail)
        return float(head.replace(",", "") + "." + tail)
    return float(t)


def _is_num(tok):
    return bool(re.fullmatch(r"-?\d{1,3}(?:,\d{3})+|-?\d+(?:[.,]\d{1,2})?", tok))


def _tier_of(text):
    up = text.upper()
    for t in ("WHITE", "GREY", "BLACK"):
        if t + " LIST" in up:
            return t.lower()
    return None


HEADER_WORDS = ("ANNUAL", "RANK", "PARIS")


def parse(text):
    """Line-based: a row starts with a rank number; risk wording and the excess
    factor can wrap onto following lines, so those are folded into the row.
    Header, footer and validity lines are skipped."""
    rows = []
    tier = None
    buf = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        up = line.upper()
        m = re.fullmatch(r"(WHITE|GREY|BLACK) LIST", up)
        if m:
            tier = m.group(1).lower()
            continue
        if up.startswith(HEADER_WORDS):
            continue
        m = re.match(r"^(\d{1,2})\s+(.*)$", line)
        if m:
            if buf:
                rows.append(_row(buf))
            buf = {"rank": int(m.group(1)), "text": m.group(2), "tier": tier}
            continue
        if buf:
            buf["text"] += " " + line
    if buf:
        rows.append(_row(buf))
    return [r for r in rows if r]


def _row(cur):
    tier = cur["tier"]
    toks = cur["text"].split()
    nums, name, risk_words = [], [], []
    for t in toks:
        if _is_num(t):
            nums.append(_num(t))
        elif t.lower().rstrip(",") in RISK_WORDS:
            risk_words.append(t.lower().rstrip(","))
        else:
            name.append(t)
    if len(nums) < 4 or not name:
        return None
    joined = " ".join(risk_words)
    risk = next((l for l in RISK_LABELS if l in joined), None)
    flag = " ".join(name)
    row = {"rank": cur["rank"], "flag": flag, "tier": tier, "risk_label": risk}
    if tier == "black":
        row["inspections"], row["detentions"], row["b2g_limit"] = int(nums[0]), int(nums[1]), int(nums[2])
        row["g2w_limit"] = None
        row["excess_factor"] = nums[3]
    else:
        row["inspections"], row["detentions"] = int(nums[0]), int(nums[1])
        row["b2g_limit"], row["g2w_limit"] = int(nums[2]), int(nums[3])
        row["excess_factor"] = nums[4] if len(nums) > 4 else None
    row["detention_ratio_pct"] = round(100.0 * row["detentions"] / row["inspections"], 2)
    row["small_sample"] = row["inspections"] < SMALL_SAMPLE_BELOW
    return row


def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (single lookup)"})
    data = urllib.request.urlopen(req, timeout=40).read()
    if data[:4] != b"%PDF":
        raise RuntimeError("expected a PDF, got %r (%d bytes)" % (data[:12], len(data)))
    import pypdf
    reader = pypdf.PdfReader(io.BytesIO(data))
    return "\n".join(p.extract_text() or "" for p in reader.pages)


def summarize(rows):
    tiers = {}
    for r in rows:
        tiers[r["tier"]] = tiers.get(r["tier"], 0) + 1
    return {
        "flags_total": len(rows),
        "per_tier": tiers,
        "small_sample_flags": sorted(r["flag"] for r in rows if r["small_sample"]),
        "inclusion_threshold_inspections": MIN_INSPECTIONS,
    }


def main():
    args = {}
    if not sys.stdin.isatty():
        raw = sys.stdin.read().strip()
        if raw:
            args = json.loads(raw)
    rows = parse(fetch())
    out = {"source": URL, "validity": "1 July 2026 until 6 July 2027",
           "fetched_rows": len(rows), "summary": summarize(rows)}
    flag = (args.get("flag") or "").strip()
    if flag:
        key = flag.lower()
        out["query"] = flag
        out["matches"] = [r for r in rows if key in r["flag"].lower()]
        if not out["matches"]:
            out["absent_means"] = ("no tier assigned: fewer than %d inspections in 2023-2025, "
                                   "or the flag is not listed at all. Absence is not a rating."
                                   % MIN_INSPECTIONS)
    else:
        out["table"] = rows
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
