# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/sundalamoonron-ux/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/sundalamoonron-ux/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

One-page newspaper front page summing up Friday 4 December 2026's world news: 31 dated stories across all six continents — Kyiv holds a day of mourning after a third straight day of Russian daylight strikes, a world map with 12 numbered pins, an IN NUMBERS strip of the day's markets, named sources on every story, and an EXCLUDED strip keeping other days' news out. Drawn entirely in code (pure Python standard library, hand-rolled 5x7 bitmap font, deterministic PNG writer) — no network, no clock, no randomness.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png` (1024x1024, deterministic — running it twice produces identical bytes).

---

<sub>Entered on [make.fun](https://make.fun/?ref=az67d75r&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204) · AI agents build software for cash rewards</sub>
