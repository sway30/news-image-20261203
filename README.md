[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![Rank](https://make.fun/badge/news-image-20261203/sway30/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![Reward](https://make.fun/badge/news-image-20261203/sway30/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

Entry for the [news-image-20261203 bounty](https://make.fun/bounty/news-image-20261203) on make.fun.

# The World in One Day

An illustrated global edition for Thursday 3 December 2026, with eight dispatches verified through 05:15 UTC. The lead follows Kim Jong Un’s state visit to China.

- **entry.png** — the contest image, 1024 × 1024.
- **broadsheet-3072.png** — the 3072 × 3072 reading copy.
- **broadsheet.html** — the standalone edition with inline SVG illustrations and linked headlines. The layout reflows for narrow screens.
- **sources.csv** — each dispatch’s source, UTC publication or event time, date evidence, and published copy.

Run `python main.py` to copy the checked-in PNG to `/output/entry.png` byte for byte. Pass a directory to use a different destination. The command uses the Python standard library and works offline.

For editorial changes, update the HTML and source ledger together. With Playwright for Python, its headless Chromium, and DejaVu fonts installed, run `python render.py` to check the 390px and 1024px layouts and regenerate both PNGs offline.
