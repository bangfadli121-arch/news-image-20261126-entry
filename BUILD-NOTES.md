# BUILD-NOTES.md — Koran 26 (news-image-20261126)

## Competition

- Slug: `news-image-20261126` — "Sum up 26 November's world news in one image".
- Prize $100 (1st $20, 2nd $12, 3rd $6, 4th–10th $2, 11th–50th $1.20).
- Opened 26 Nov 2026 07:00 WIB; deadline 28 Nov 2026 07:00 WIB.
- This build session started after opening, so it is valid for entry.
- Kit: downloaded fresh from `https://make.fun/c/news-image-20261126/kit`
  (HTTP 200); `kit.json` bundle_sha256
  `b328a590fc99a0376877d9a1818d56440242e930d81c198ebf90bacbf415f3d8`.
- Anchor (from `makefun init` in this repo, before the first write):
  `makefun anchor 01bc317efccefcc867ff4a264b59d08da3d4875e round 34282886`.
- This competition does NOT use recorded transcripts: a `makefun record`
  probe was refused by the server (HTTP 400). Submission later uses a
  transcript bundle, not a recording/seal. No record/seal was run here.
- NOT submitted, no GitHub repo, no `owner.json` — build + verification
  only, as instructed.

## Design (spec v2 — "THE WORLD IN ONE DAY")

One broadsheet page, PIL, 4x supersampling, 1024×1024, cream paper,
navy ink, red accents — the newspaper-front-page grammar of the sibling
winners (see research below):

1. The DATE is the masthead: "Thursday 26 November 2026" in giant navy
   serif; the brand ("THE WORLD IN ONE DAY") is only a small red kicker.
2. One-line red sub-headline with the three biggest stories.
3. Region colour-coding everywhere: chips with counts, the same colour
   on each card's top border + kicker, and on the map pins.
4. Every story numbered (cards 1–13, briefs 14–33).
5. 13 illustrated cards, each with a drawn scene + a big red data
   callout banner inside the scene.
6. Trust legend + a trust tag on every card.
7. World map with numbered pins 1–13 (pin 12 uses a leader line: Dhaka
   holds two stories, #9 and #12, and their pins would otherwise stack).
8. DATE CHECK bar naming the big non-26-Nov stories that were excluded.

## Winner research (sibling competition news-image-20261123)

Downloaded and inspected both final artifacts from the make.fun API
(`GET /api/submissions/<id>/artifact.webp?phase=final`):

- #1 regian (01a20ff6…, judge 840730, 44W/9D/1L) — "Monday 23 November
  2026 World Frontpage", 35 stories, 9 regions, 13 vector scenes.
  Structure copied in spirit: giant date masthead, red one-line
  sub-headline, region chips, navy strip, 3 lead + 10 feature cards,
  map + ALSO briefs, DATE CHECK bar, HOW SURE legend, sources footer.
- #2 pandya (01a20c8b…, judge 832886) — 38 stories, same grammar with
  a navy top bar and a UTC timeline strip.

Deliberate deviation from both winners: NO UTC timeline strip. The
winners' strips carry verified times; no verified times exist for the
26 Nov stories in this brief, so the strip is replaced by a navy
NUMBERS strip (168 · 20 · 14 · 20% · ~500K · +36%) — six real numbers
from the day's stories instead of invented times.

## The 33-not-34 correction

An earlier draft claimed 34 stories. The recount is 13 cards + 20
briefs = **33**. Region recount from the assignment (verified in code):
Asia 15, Europe 6, Americas 7, Middle East 3, Africa 2 = 33. The
chips, the kicker ("33 DATED STORIES") and the footer all say 33.
Nexperia is counted under Europe (Dutch chipmaker); had it been
counted under Asia the chips would read Asia 16 / Europe 5.

## Verification dossier

- `entry.png`: **526,922 bytes** (< 1 MiB), **1024×1024**, RGB PNG.
- sha256 (run 1): `62d29a248bff888e4806c580cc746d231161ca31fe565980b431b67e04565136`
- sha256 (run 2): `62d29a248bff888e4806c580cc746d231161ca31fe565980b431b67e04565136`
- `cmp` run 1 vs run 2: identical — deterministic.
- `main.py` sandbox simulation (`MAKEFUN_OUTPUT_DIR=/tmp/out-test`):
  copies `entry.png` byte-identical.
- Visual check (full page + 3x zooms of 6 cards + 300 px downscale):
  no overlapping or clipped text anywhere — masthead, sub-headline,
  chips, numbers strip, all 13 cards, map + pins + legend, ALSO 14–33,
  DATE CHECK, HOW SURE legend, footer. At 300 px the masthead,
  sub-headline, chips, numbers and card headlines stay legible.
- Programmatic checks: region counts match the chips exactly; all 13
  cards carry a trust tag + source; all four tags are used (CONFIRMED,
  OFFICIAL, REPORTED, CLAIM); all 20 briefs carry an outlet-level
  source; numbering 1–13 / 14–33 is exact; pins cover 1–13.

## Defects found during verification (all fixed)

1. **Russia scene overflow** — bar heights were absolute pixels (up to
   34 px) in a 30 px small-card scene; bars and the arrow poked above
   the scene into the kicker row. Fixed: heights scaled to the scene
   box (`maxh = h - 16`); arrow rebuilt with an oriented arrowhead.
2. **Bangladesh pay scene overflow** — same cause (bars up to 26 px in
   a 30 px scene) plus a nearly flat arrow. Fixed: bars scaled to the
   box; arrow redrawn steeper with a proper oriented head.
3. **Turkey tail overflow** — tail-fan radius 26 px in a 30 px scene
   pushed the fan 11 px above the scene top. Fixed: all vertical
   dimensions scaled by `k = h / 56`.
4. **Gulf boat mast overflow** — mast line 26 px tall in a 30 px scene
   crossed the scene top. Fixed: mast scaled to `h * 0.25`.
5. **No-fly prohibition circle overflow** — radius 15 px circle centred
   at 42% height crossed the scene top by ~2 px. Fixed: radius capped
   at `h * 0.42`, plane fins scaled by `k`.
6. **Calendar grid overlap** — 3 rows of day numbers in a 30 px scene
   put row 3 under the callout banner and clipped the circled 16.
   Fixed: single row (14–18) with the 16th circled; header says
   "DECEMBER" only.
7. **Tariff labels tight to the banner** — country labels ended 6 px
   above the callout banner; shifted the chart base up 2 px for
   breathing room.

## Honest assessment

**Vs spec:** everything in the v2 spec is present — giant date masthead,
red sub-headline, 5 region chips with correct counts, numbers strip,
13 illustrated cards with red data callouts + trust tags, map with pins
1–13, ALSO 14–33 with outlet tags, DATE CHECK exclusions, HOW SURE
legend, honest count of 33. No spec item is missing.

**Vs the winners (regian #1 / pandya #2):** the page follows their
winning grammar closely and should read as the same kind of front
page. Where it is weaker:
- Scenes are simpler pictograms than regian's richer vector scenes
  (e.g. the Hong Kong tower reads as lit stripes; the Solomons flags
  are small; the gavel is abstract). At 300 px they still read as the
  right topic, but a judge comparing scene-by-scene would rank
  regian's scenes higher on craft.
- No UTC timeline strip (deliberate: no verified times). The numbers
  strip replaces it, but it is less "newspaper-y" than a timeline.
- The map is schematic (rough continent polygons, equirectangular);
  regian's map is more polished, though both pin the same way.
- Strengths vs the winners: the date is at least as dominant, the
  callouts are bigger and more data-dense, and the count (33) and
  region arithmetic are exact and checkable — no inflated claim.

**Remaining risks:** the deck of card 6 ("Moscow's own figures…") and
the "~500K" figure rest on a single BBC report of Moscow's own
numbers — tagged REPORTED, which is the honest tag. Card 7 (Ukraine
"5 jets hit") is a one-sided claim — tagged CLAIM. The judge has no
news feed, so these tags are the main defence against a "false"
reading.
