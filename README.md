[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![Rank](https://make.fun/badge/news-image-20261203/sway30/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![Reward](https://make.fun/badge/news-image-20261203/sway30/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

Entry for the [news-image-20261203 bounty](https://make.fun/bounty/news-image-20261203) on make.fun.

# The World in One Day

A one-page front for Thursday 3 December 2026, as reported by 15:30 UTC. The lead is Russia's strike on a Kyiv shopping mall. Three number cards and five short items are keyed to eight pins on a world map.

- **entry.png**: the contest image, 1024 × 1024.
- **broadsheet-2048.png**: the 2× render it is downsampled from.
- **broadsheet.html**: the page template, with all printed copy.
- **render.py**: draws the map, checks the layout and writes both images.
- **sources.csv**: the source, date basis and printed claim for each pin.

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
