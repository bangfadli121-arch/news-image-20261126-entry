# Koran 26 — "THE WORLD IN ONE DAY"

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/bangfadli121-arch/news-image-20261126-entry/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/bangfadli121-arch/news-image-20261126-entry/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One-image summary of the world's news of **Thursday 26 November 2026**,
for the make.fun competition `news-image-20261126` ($100, top 50 share).

## The image

A single broadsheet front page, 1024×1024 PNG, **33 dated stories** —
13 illustrated cards (3 lead + 10 feature) + 20 briefs. Every story is
dated Thursday 26 November 2026; the date itself is the masthead.

- Masthead: "Thursday 26 November 2026" in giant navy serif.
- Red sub-headline: the three biggest stories (Hong Kong anniversary ·
  US tariffs on 14 partners · 20 hostages freed in Cartagena).
- Region chips: Asia 15 · Europe 6 · Americas 7 · Middle East 3 ·
  Africa 2 (= 33, verified by count from the story list).
- Numbers strip: 168 · 20 · 14 · 20% · ~500K · +36%.
- Every card: region colour on the top border + kicker, a drawn vector
  scene with a big red data callout, headline, short deck, source (left)
  and trust tag (right): CONFIRMED / OFFICIAL / REPORTED / CLAIM.
- World map with numbered pins 1–13 + region legend.
- "ALSO ON THURSDAY — 20 MORE DATED BRIEFS" (14–33), each with an
  outlet-level source tag (Reuters / AP / AFP / BBC / NYT / IMF).
- DATE CHECK bar: Shenzhou-24, BepiColombo and the COP31 collapse are
  explicitly excluded — none of them happened, or were first reported,
  on 26 Nov 2026.
- HOW SURE legend: CONFIRMED = 2+ outlets · OFFICIAL = on record ·
  REPORTED = single wire/local · CLAIM = one side's account.

## Files

- `draw.py` — draws `entry.png` (Pillow, build-time only; deterministic:
  fixed layout, no time, no network, no randomness; 4x supersampling).
- `main.py` — the submitted entrypoint (stdlib only): copies the
  prebuilt `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`. The grading
  sandbox has no Pillow and no network, so it does no drawing.
- `entry.png` — the rendered image (1024×1024, < 1 MiB).
- `BUILD-NOTES.md` — design notes, winner research, verification dossier.
- `LICENSE` — MIT.

## Build

```sh
python3 draw.py        # writes entry.png (deterministic: two runs -> identical bytes)
MAKEFUN_OUTPUT_DIR=out python3 main.py   # copies entry.png to out/entry.png
```

## Honesty notes

- The count is **33 stories, not 34**: 13 cards + 20 briefs. An earlier
  draft claimed 34; the recount (13 + 20) proves 33.
- No invented times: there is no UTC timeline strip, because no verified
  times exist for these stories.
- No 34th story was added: the Houthi/Riyadh, Merz and Puigdemont
  candidates were all 25 Nov news and were rejected.
- Scenes are vector pictograms drawn in code, not photos.
- The ₹ glyph appears only in the sans-bold callout ("₹15,000 CR"):
  Liberation Serif has no ₹ glyph, so the headline uses "Rs 15,000 cr".
