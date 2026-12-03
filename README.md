[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![Rank](https://make.fun/badge/news-image-20261203/sway30/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![Reward](https://make.fun/badge/news-image-20261203/sway30/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

Entry for the [news-image-20261203 bounty](https://make.fun/bounty/news-image-20261203) on make.fun.

# The World in One Day

A one-page front for Thursday 3 December 2026, as reported by 16:00 UTC, carrying 33 stories. The lead is Russia's strike on a Kyiv shopping mall. Below it are three number cards, a world map with 12 numbered pins and a 30-item "Dec 3 Global Wire". Pins 1–3 match the cards and pins 4–12 match wire items.

- **entry.png**: the contest image, 1024 × 1024.
- **broadsheet-2048.png**: the 2× render it is downsampled from.
- **broadsheet.html**: the page template, with all printed copy.
- **render.py**: draws the map, checks the layout and the source list, and writes both images.
- **sources.csv**: the printed claim, source, date basis and link for all 33 stories.

## Run

`python main.py` copies `entry.png` to `/output/entry.png`. It uses only the standard library and needs no network. Set `MAKEFUN_OUTPUT_DIR` to write somewhere else.

## Rebuild the image

```sh
npm install --ignore-scripts --no-package-lock
pip install playwright pillow
playwright install chromium
python render.py
```

## Credits

Map shapes: [Natural Earth](https://www.naturalearthdata.com/) (public domain) through [world-atlas](https://github.com/topojson/world-atlas). Type: Newsreader and Libre Franklin (SIL Open Font License) through Fontsource. Code is under the Apache 2.0 license in `LICENSE`.
