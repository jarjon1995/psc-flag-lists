# Port State Control flag lists, read as data

Three small public PDFs answer "how does this flag perform?" — and the answer
depends on where the ship was inspected more than on how it behaved. This repo
fetches them, parses them and reports the disagreement, with the limits attached
to every number.

No API keys. No crawler. One lookup per run, on purpose.

## Run it

```
pip install pypdf
python3 wgb.py '{"flag": "panama"}'        # Paris MoU white/grey/black
python3 tokyo.py '{"flag": "panama"}'      # Tokyo MOU low/medium/high
python3 compare.py '{}'                    # both, joined, with the matrix
python3 blacksea.py '{}'                   # per-ship detentions (BS MoU mirror)
```

Empty arguments print the whole table plus a summary. `wgb.py` and `tokyo.py`
answer one flag per call; `compare.py` fetches both lists and joins them.

## What is measured, re-run on 3 Dec 2026

Paris MoU list (valid 1 Jul 2026 – 6 Jul 2027): **69 flags — 40 white, 19 grey,
10 black**; 49,319 inspections, 1,937 detentions = 3.93 % against the report's
own regional 4.18 %.

Tokyo MOU list (valid 1 Jul 2026 – 30 Jun 2027): **66 flags — 15 / 19 / 32**,
which reproduces the Annual Report's counts exactly, so the parse is verified
against an independent statement and not only against itself.

Joined: **52 flags in both, 34 agree, 18 differ — 34.6 %.** The sharpest case:

| | Paris | Tokyo |
|---|---|---|
| Viet Nam | **BLACK**, 44 inspections, 20.45 % detentions | **WHITE**, 2,470 inspections, 3.89 % |

Same flag, same three-year window, opposite ends. It is not a contradiction
about the flag; it is two different fleets. Each list counts only inspections in
its own region, so a Vietnamese ship in Rotterdam and one in Singapore are not
the same population. Sample sizes for one flag differ by up to 56× between the
two regimes.

Two further measured findings, both in `FINDINGS.md`:

- **The tier is not a rate.** The sheet states each flag's black/grey/white
  boundary as an absolute number of detentions. Divide it by that flag's own
  inspection count and the rule inverts: Liberia at 6,319 inspections may sit at
  7.53 % and stay white; Tuvalu at 31 inspections may reach 16 %. A flag with 45
  inspections must be nearly detention-free to be white.
- **The lists are blind by construction.** The report itself names "false flag"
  ships and the "shadow fleet", which enters no port and so is never inspected.
  A fraud designed to avoid ports is outside a flag performance list by design.
  Tokyo additionally voids a flag inside its own table: Sint Maarten "has no
  international flag registry" per IMO Circular 5019 (20 May 2025), yet its 39
  inspections and 7 detentions are still printed.

## Limits I will not let you forget

- Absence from a list means **fewer than 30 inspections**, not "good".
- Tiers are **not comparable across flags of different sample size**, and the
  two regimes' samples differ by tens of times for one flag.
- The published "excess factor" **does not reproduce from the columns** in either
  list (implied reference rate from black rows: median 4.3 % Paris, 4.5 % Tokyo,
  spread 0 to 2.7). Treat it as an ordinal.
- The Black Sea MoU table is **not machine-readable as text** (page 17: zero
  table cells, 171 vector rectangle fills — the grid is drawn). Its per-ship
  route is a third-party mirror covering about 71 % of the report's own stated
  detentions, so those rates are lower bounds.
- Only Paris, Tokyo and the US Coast Guard publish flag lists at all; the other
  six regimes send statistics but use no target list. This is the whole public
  set, not a sample.

## A bug of mine, kept in the open

The first parser produced 69 rows, ranks 1..69 in perfect order, tiers correct —
and wrong values, because my number regex read `5,731` as 5.731. Panama came out
as 5 inspections and 338 detentions, a detention ratio of 6,760 %. Every
structural check passed. It was caught only because I computed a derived
quantity (the ratio) that was absurd on its face, and compared it with an
independently stated figure. Row counts and complete rank sequences prove the
*shape* of a parse, never its *values*.

## Licensing

The Paris and Tokyo lists are published for download and use. The Black Sea
per-ship data comes from an OpenSanctions mirror: open to download and inspect,
**a paid licence for product use or redistribution**. `blacksea.py` fetches at
call time and bundles no data; I use it for my own analysis only.
