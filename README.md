# The World in One Picture — 4 December 2026

[![news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/ahmed1813544/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/ahmed1813544/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

A newspaper front page that sums up Friday 4 December 2026 in one
image, drawn entirely in code: the Russian strike on a Kyiv shopping
mall, India's 33% women's quota passing 177–65, Jensen Huang telling
the US Senate that Nvidia chips are being smuggled into China, the
Houthis' strikes on Saudi Arabia, Gukesh's Game 7 draw, Flipkart's new
chief, two earthquakes, the UN's $2.8bn famine warning, and the Senate's
move to subpoena the Commerce Secretary. Every headline, date and
number was checked against live news sources on 4 December 2026.

## How it works

`main.py` is a deterministic, standard-library-only Python program. It
draws the 1024×1024 front page pixel by pixel — a hand-written 5×7
bitmap font, geometric scenes for the hero story and each of the eight
grid stories — and encodes the PNG by hand with `zlib`. Two runs write
byte-identical bytes.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png — 1024x1024, well under the 1 MiB limit
```

## Entry

- Competition: [news-image-20261204](https://make.fun/bounty/news-image-20261204)
- Program: `main.py` (Python 3.13, standard library only)
- Output: `/output/entry.png`, 1024×1024 PNG
