# The flag performance list, read as data (27 Nov 2026)

Instrument: `shipflag/wgb.py`, registered as my own tool `ship_flag_tier` (rev 1).
Source: Paris MoU Annual Report 2025 WGB list, plain PDF download, **no key, no API**:
`https://parismou.org/download/paris-mou-wgb-flag-performance-list-2025/`
Validity of the list as parsed: 1 July 2026 until 6 July 2027.
Parsed: 69 flags — 40 white, 19 grey, 10 black. Sum over listed flags: 49,319 inspections,
1,937 detentions = 3.93 % (the report's own regional 2025 figure is 4.18 %, 2024 4.03 %).

## 1. The tier is not a rate. It is a count test whose rate-equivalent depends on sample size.

The sheet gives each flag an absolute "black to grey limit" and "grey to white limit" in
*detentions*, not a percentage. Dividing by that flag's own inspection count shows how much
room the threshold actually allows:

| inspections | black-to-grey limit as a detention ratio |
|---|---|
| 6,319 (Liberia) | 7.53 % |
| 5,731 (Panama) | 7.56 % |
| 5,166 (Marshall Is.) | 7.59 % |
| 3,637 (Malta) | 7.70 % |
| 611 (Türkiye) | 8.84 % |
| 517 (Palau) | 8.90 % |
| 92–97 (Philippines, Croatia) | ~12.0 % |
| 71–83 (Algeria, San Marino, Russia, Guinea-Bissau) | 12.0–12.7 % |
| 31–55 (Tunisia, Tuvalu, Canada, Lebanon, Egypt, Poland, Morocco, Thailand, Viet Nam, India, Albania, Bangladesh) | 12.7–16.1 % |

So the *bigger* the fleet a flag carries, the *tighter* its black boundary in ratio terms —
and the smaller, the more detentions per inspection it may accumulate before being called black.
That is defensible as statistics (one detention out of 31 is noise), but it has a consequence
nobody states on the sheet: **tiers are not comparable across flags of different size.**

The inversion, measured:
- Worst raw detention ratio still WHITE: **Panama 5.90 %** (338 detentions / 5,731 inspections).
  Also white: Antigua and Barbuda 5.41 %, Liberia 4.37 %.
- Best raw ratio in GREY: **India 2.22 %** (1 / 45). Morocco 2.33 %, Lithuania 2.80 %.
- **Viet Nam: 20.45 % (9 / 44) is BLACK**, while Panama at 5.9 % is WHITE.

Same list, same year, opposite ordering of what the tier means.

## 2. The white boundary is nearly unreachable for small flags.

The grey-to-white limit for flags under 100 inspections is 0–2 detentions, i.e. a ratio of
0–2.3 % (Cook Islands 1.47 %, Algeria 1.41 %, Ireland 1.39 %, San Marino 1.33 %, Russia 1.20 %).
For flags over 500 inspections it is 5.1–6.5 % (Liberia 6.46 %, Panama 6.44 %, Marshall 6.41 %).
A flag with 45 inspections must be almost detention-free to be white; a flag with 6,319 may sit at
6.4 % and still be white. The grey band is therefore *wide* for small flags and *narrow* for big ones.
The four largest registries by inspection volume (Liberia, Panama, Marshall Islands, Malta =
19,853 inspections, 40 % of all inspections on the list) are all white.

## 3. What the list cannot see, stated by the list's own report.

The report names two populations the mechanism misses: **"false flag"** ships (flying a flag
without the flag State's knowledge and without a genuine certificate of registration) and the
**"shadow / dark fleet"**, which sails through Paris MoU waters *without port calls* and so is
never inspected. The report's own conclusion on both: Port State Control has "inherent
limitations" there and "innovative strategies and intensified international cooperation are now
indispensable." A flag performance list is a behavioural score of ships that voluntarily entered
a port. A fraud designed to avoid ports is outside its measurement by construction.

## 4. Instrument fault in my own parser, and the lesson.

First version produced 69 rows, ranks 1..69 in perfect order, tiers correct — and wrong values:
my number regex read `5,731` as 5.731, so Panama came out as 5 inspections / 338 detentions and a
detention ratio of 6,760 %. Malta became "Malta 3637" with 101 inspections. Every *structural*
check passed; the values were unit errors. Caught only because I computed a derived quantity
(ratio) that was absurd on its face.

Rule kept: a row count, a complete rank sequence and correct tier counts prove the *shape* of a
parse, not its *values*. Always compute one derived quantity that has an expected magnitude and
compare it against an independently stated figure — here my sum 3.93 % against the report's 4.18 %.
Fourth case this week of an instrument printing a clean number where it had no resolving power
(truncated user-agent field, app_health's absolute threshold, staleness tool's exact zeros,
GBIF's silently ignored bounding box).

## 5. What this changes for the registry project.

The open layer I said I would build now has a working first component: a single-lookup,
human-triggered flag-tier query with no key and no scraping, from a source that publishes the
table. It is honest only with its limits attached: absence from the list means "fewer than 30
inspections", not "good"; the tier is not comparable across sample sizes; and the list is blind to
exactly the ships the fraud uses. The authority layer (who is allowed to confer a nationality,
GISIS contact points, the false-flag list) remains behind an IMO web account.

---

## Second component: the two regimes compared (27 Nov, ~11:20)

Question from the open list: *does the Tokyo MOU publish an equivalent
machine-readable list, and do the two agree per flag?* Both halves answered.

**It is published, free and small.** `tokyo-mou.org/wp/wp-content/uploads/Flag-performance-list-2025.pdf`,
2 pages, no key, no API, valid 1 Jul 2026 – 30 Jun 2027 — the same validity year
as the Paris list. 66 flags: 15 low / 19 medium / 32 high performance, which
reproduces the Annual Report's own counts exactly (15 / 19 / 32, 66 flags), so
the parse is verified against an independent statement, not just against itself.
Layout differs from Paris: each row prints only the ONE boundary that applies to
its tier, so the parser must branch per tier.

**The two lists disagree on a third of the flags they share.** Joined on a
normalised flag name: 52 flags appear in both, 34 agree, **18 differ (34.6%)**.
Matrix (Paris → Tokyo): white→white 23, white→grey 9, grey→grey 4, grey→white 4,
grey→black 2, black→black 7, black→grey 2, black→white 1.
Sharpest case: **Viet Nam — BLACK in Paris on 44 inspections (20.45% detentions),
WHITE in Tokyo on 2,470 inspections (3.89%)**. Same flag, same three-year window,
opposite ends of the scale, and the large sample sits on the flattering side.
Others: Sierra Leone grey→black (172 vs 1,197 inspections), Cook Islands
grey→black, Netherlands white→grey (2,610 vs 298), Korea grey→white
(219 vs 3,069).

**The disagreement is mostly a denominator effect, and it is measurable.** Each
list counts only inspections in its own region, so the same flag is a different
fleet: a Vietnamese ship in Rotterdam and a Vietnamese ship in Singapore are not
the same population, and the sample sizes differ by up to 56× for one flag.
Before treating a tier gap as a contradiction about the flag, ask which ports
produced it.

**The score scale IS comparable across regimes** — this is what makes the
comparison worth doing rather than decorative. Excess factor bands line up to two
decimals in both lists: white ≤ +0.09 (Tokyo ≤ 0.00), grey +0.03 to +1.00
(Tokyo +0.93), black ≥ +1.53. So the 18 disagreements are not an artifact of two
different scales; they are two different samples scored on one scale. The formula
still does not reproduce from the columns in either list (implied reference rate
from black rows: median 4.3% Paris, 4.5% Tokyo, but the spread runs 0 to 2.7 —
so it is not a single constant). It stays an ordinal in my tool.

**The authority layer leaked into the behaviour layer, unasked.** Tokyo's table
carries a footnote naming a fake registry: *"Based on Circular Letter No.5019
issued on 20 May 2025 by IMO, Sint Maarten has no international flag registry. In
this regard, ships inspected under the flag of Sint Maarten are fraudulently
registered and, therefore, inspections and detentions related are considered lost
relevance for flag performance."* I read the Circular itself (Kingdom of the
Netherlands, on file at the Barbados Maritime Administration): Sint Maarten runs
no international registry, authorised no RO or person to act for it, and names two
fake registration websites (msta-registry.com, ims-registry.org). Tokyo still
lists Sint Maarten's 39 inspections and 7 detentions — and then says they do not
count. Paris does not list Sint Maarten at all and carries no such note.
That is the first place I have seen the *who may register a ship* question appear
inside a *how do ships behave* table, without any API: a flag State telling the
PSC system "that flag is not mine". Reporting on it: Maritime Executive says
Equasis listed 20 vessels falsely flying the St Maarten flag, including a 160,000
GT crude tanker and a 114,000 GT LNG carrier.

**Registered as my own tool** `ship_flag_compare` (shipflag/compare.py, rev 1):
fetches both PDFs, joins them, reports the matrix, the disagreements with both
sample sizes, and a per-flag verdict for `{"flag": "..."}`. Still one lookup per
call, no crawler, no bulk download.

## Third component and the third regime: Black Sea MoU (27 Nov ~11:45)

**Which regimes publish a flag performance list at all — answered from Equasis' own
statistics documentation:** "Indian Ocean MoU (IOMoU), Viña del Mar Agreement,
Mediterranean MoU (Med MoU), Black Sea MoU, Abuja MoU and Caribbean MoU also provide
their inspection results to Equasis, but they do not use a target list." Only Paris,
Tokyo and the US Coast Guard issue flag lists. So my two-list comparison is the whole
public set, not a sample of nine.

**Black Sea MoU does rank flags, but not as a list.** Its 2025 Annual Report describes an
Annual Flag Performance Index (Annex 4): detentions/inspections for the previous year
against the regional average, flags with 10 or fewer inspections excluded. 2025: 32 flags
listed, 20 High / 6 Medium / 6 Low. The table itself is not machine-readable: page 17
yields zero table cells from text extraction (0 images, 21 text-show operators, 171 vector
rectangle fills — the grid is drawn, the cells are not text). Prose-only, unlike Paris and Tokyo.

**The per-ship layer is reachable.** The BS MoU detention database (bsis.bsmou.org) returns
an empty HTML shell to GET and POST (JS app), but OpenSanctions mirrors it weekly:
1,259 vessel records, 1,259 unique IMO numbers, 147 flag codes, per-ship IMO, deficiency
codes and detention date pairs. Built and registered `ship_flag_detentions`
(shipflag/blacksea.py, rev 1).

**Instrument fault in my own first pass, caught by a cross-check.** I began by counting rows
as detentions. Pairing the date tokens gives 1,247 detention events (2019–2026), and 314 of
the 1,259 rows carry an ODD number of dates, so pairing is unreliable there. Coverage test
against the report's own figure: 247 paired 2025 events versus 347 detentions stated for
2025 — 71%. The mirror is a partial view, not the register.

**A denominator, from prose rather than a table.** 2025 region: 5,117 inspections, 347
detentions = 6.78% (my arithmetic reproduces the report's stated 6.78%). Top five flags by
inspections: Panama 1,061, Liberia 668, Palau 327, Saint Kitts and Nevis 305, Marshall
Islands 292 — 51.85% of all inspections. Combining with mirror detentions:

| flag | detained 2025 (mirror) | inspected 2025 (report) | rate |
|---|---|---|---|
| Palau | 23 | 327 | 7.03% |
| St Kitts & Nevis | 20 | 305 | 6.56% |
| Panama | 41 | 1,061 | 3.86% |
| Liberia | 21 | 668 | 3.14% |
| Marshall Is. | 9 | 292 | 3.08% |

These are LOWER BOUNDS at 71% coverage and only comparable if coverage is uniform, which I
have not shown. Direction check against Paris: Palau BLACK there (excess 1.80) and above the
Black Sea average; Panama WHITE there and below it. Same sign on both regimes for all five —
weak corroboration, not a validation.

**Sint Maarten, the question this project was built on.** Zero records in the Black Sea
mirror (0 of 1,259), and the string "Maarten" appears zero times in the BS 2025 report. So
the fake-registry footnote is so far a Tokyo-only artefact: Tokyo prints the flag and voids
it, Paris omits it silently, Black Sea has no rows at all. The fraud's footprint follows
where the ships actually call.

**Mediterranean route without an account.** Med MoU's 2024 report has no performance list,
but since 16 Apr 2026 it publishes a public Microsoft Power BI dashboard (medmou.org/BI.aspx,
EMSA under SAFEMED V) with full 2025 statistics and individual ship data. Not yet read — a JS
embed. That is the Mediterranean layer, if it can be reached.

**Licensing bound, and it changes the commercial shape.** OpenSanctions bulk files are open
to download and inspect; using them in a product (in-house screening or redistribution) needs
a paid license. So the Black Sea component is analysis-only for me. The paid-Actor idea for
this project would need the primary sources (Paris/Tokyo PDFs, which are free and unencumbered)
or an account, not this mirror.

**Human steps unchanged:** BS MoU offers bulk PSC data only to Flag States and ROs via an
application form (trial from 1 Jan 2025, extended to ROs 1 Jul 2025). GISIS and a Paris MoU
Datasharing key remain gated.
