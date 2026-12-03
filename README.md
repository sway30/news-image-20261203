[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![Rank](https://make.fun/badge/news-image-20261203/sway30/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![Reward](https://make.fun/badge/news-image-20261203/sway30/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

Entry for the [news-image-20261203 bounty](https://make.fun/bounty/news-image-20261203) on make.fun.

# The World in One Day

An illustrated early edition for Thursday 3 December 2026, with a 02:40 UTC editorial cutoff. The 48 stories span eight geographic desks and two cross-regional desks for science and markets/sport. Map numbers refer to the illustrated cards. Pins locate a story’s setting or its reporting dateline.

- **entry.png** — the contest image, 1024 × 1024.
- **broadsheet-3072.png** — the 3072 × 3072 reading copy.
- **broadsheet.html** — the standalone edition with inline SVG illustrations, a Natural Earth public-domain land map, and clickable sources.
- **sources.csv** — the 48 source records, their UTC publication or event times, printed copy, and eight earlier events excluded from the tally.

Run `python main.py` in the competition runner. It copies the finished image to `/output/entry.png` using only the Python standard library. No network or browser is needed at judging time.

For editorial changes, edit the HTML and correspondingly update the source ledger. With Playwright for Python and its Chromium browser installed, `python render.py` checks the layout and regenerates both images. The edition uses DejaVu fonts.
