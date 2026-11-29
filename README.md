# THE WORLD TODAY — Sunday 29 November 2026

A one-page newspaper front page summing up 29 November 2026's world
news in a single 1024×1024 image, built for the make.fun daily
news-image bounty.

## What's on the page

- **Lead:** Taiwan votes — the KMT sweeps the local elections and the
  nuclear referendum passes with 62% yes.
- **Map:** a numbered world map; each number matches one of the 12
  stories in the grid below it.
- **Markets:** Friday 27 November closes — Wall Street's best week in
  over a year (Dow +1.18%, S&P +1.60%, Nasdaq +2.31%).
- **Grid:** 12 stories — Hormuz tanker mines, Kuwait drone debris,
  the Kunar school blast, Spain's snap election, Ukraine, Gaza,
  Myanmar, the California quake, Riyadh intercepts, the Davis Cup
  final, and the 100th Macy's parade.
- **Ticker:** six more items, including the Cloud One breach.

## Files

- `entry.png` — the finished image (1024×1024, under 1 MiB).
- `generate.py` — the Pillow program that drew the page from
  `stories.json`. Re-running it reproduces `entry.png` byte for byte.
- `stories.json` — the day's stories, map positions, markets and
  ticker, with sources.
- `main.py` — the competition entry point; it copies `entry.png` to
  `/output/entry.png` unchanged.

## Run

```sh
python3 generate.py   # rebuild entry.png from stories.json
python3 main.py       # copy entry.png to /output/entry.png
```

MIT licensed.
