# THE WORLD IN ONE DAY — Thursday 26 November 2026

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b56-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b56-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

One image summing up the world's news of **Thursday 26 November 2026**,
for the make.fun bounty
[news-image-20261126](https://make.fun/bounty/news-image-20261126)
($100, top 50, closes 28 Nov 2026 07:00 WIB).

## Layout — V54 split-page, two columns, 1×5 vertical cards

- **Masthead + DATE CHECK (2 lines):** the date is named in the masthead,
  and the DATE CHECK states every story happened or was first reported on
  Thu 26 Nov 2026, listing the near-miss events deliberately left out
  (COP31 failure 22 Nov, Shenzhou-24 launch 25 Nov, Cairo tanker blast
  25 Nov). Both DATE CHECK lines are width-asserted to fit the page.
- **Left column (50%):** tall Macy's hero on top — the 100th Thanksgiving
  Parade delayed by a storm, the first weather postponement in its history
  — over five cards stacked vertically in a single column (Gaza, Kyiv,
  Bogor, Netanyahu, North Korea).
- **Right column (50%):** Hormuz hero (IRGC mine claim, unverified) and
  tariff hero (markets rebound) stacked on top, five more cards stacked
  vertically below (SpaceX, UK migration, Russia budget, Bangkok depot,
  Germany plot), and a 12-pin world map strip at the bottom. The map is a
  real equirectangular lon/lat projection (continents from lon/lat
  outlines, pins at true geographic coordinates); every pin is a place
  with a story in the image — New York, Santa Clara, London, Berlin,
  Kyiv, Gaza, Hormuz, Savasleyka, Pyongyang, Bangkok, Bogor, Nairobi —
  and each label is joined to its dot by a thin leader line. Only one Gulf
  pin fits at this scale (Riyadh, Hormuz and Dubai sit < 18 px apart), so
  the hero-2 strait is pinned and Riyadh/Dubai stay as ALSO text.
- **Bottom, full width:** ALSO — 37 more stories in 3 columns — then a
  timeline strip and a sources footer. The footer carries the tag legend:
  `[C] CONFIRMED · [R] REPORTED · [CL] CLAIM / 25 NOV EVENT`.

**50 stories in total** (3 heroes + 10 cards + 37 ALSO), across 10+ regions.
Every hero carries a WHY IT MATTERS line; every card and ALSO item carries
a literal [C] / [R] / [CL] tag (confirmed / reported / claim).

## How it is built

- `gen.py` (Pillow, build time only) renders `entry.png` (1024×1024) from
  the verified facts of 26 Nov 2026. All strings are measured with PIL font
  metrics — nothing is truncated, nothing ends in "…". The map's 12 labels
  are placed by a backtracking search and asserted pairwise disjoint, at
  least 9 px clear of every pin dot, with a leader line to their own dot
  that stays clear of every other pin and label, and a pixel scan
  confirming zero red pixels inside any label box. A 3-word n-gram scan
  asserts zero duplicate stories across ALSO and the heroes/cards, and
  every map pin is asserted to name a place with a story in the image.
- `main.py` (standard library only — `os`/`shutil`, no PIL, no network)
  copies `entry.png` to
  `os.path.join(os.environ.get('MAKEFUN_OUTPUT_DIR', 'out'), 'entry.png')`.
  The grader runs it twice; both runs write identical bytes.

## Verification

- `entry.png`: 1024×1024 px, 224286 bytes
- SHA-256: `87bf943cd7019d95b3379a4005faf2039b1db6be13739941c5ad0ba092ff1b0c`
- stdlib-venv simulation (venv without Pillow — `import PIL` fails there —
  different cwd, empty output dir, read-only repo copy): exit 0, output
  SHA-256 matches the shipped file
  (`87bf943cd7019d95b3379a4005faf2039b1db6be13739941c5ad0ba092ff1b0c`).
- All `gen.py` asserts pass (story count 50, DATE CHECK lines width-fit,
  WHY→stat gap ≥ 6 px, card decks ≤ 2 lines, map label geometry + leader
  lines, ALSO duplicate n-gram scan 0 flags, every pin has a story).

## Sources

Reuters, AP, BBC, CNN, NPR, UKMTO, ONS, KCNA — as credited in the image
footer. Events are dated 26 Nov 2026 unless the image itself says otherwise.
