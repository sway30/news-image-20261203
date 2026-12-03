[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![Rank](https://make.fun/badge/news-image-20261203/sway30/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![Reward](https://make.fun/badge/news-image-20261203/sway30/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

Entry for the [news-image-20261203 bounty](https://make.fun/bounty/news-image-20261203) on make.fun.

# The World in One Day

An illustrated front page for Thursday 3 December 2026, as reported by 16:35 UTC, carrying 31 stories. A six-figure number strip sits above 13 illustrated stories (three large, ten small), a world map with pins 1–13, a numbered list of stories 14–31 and a "date check" strip of nearby events that did not happen on 3 December.

- **entry.png**: the contest image, 1024 × 1024.
- **broadsheet-2048.png**: the 2× render it is downsampled from.
- **sources.csv**: all 31 stories, one row each. The page prints its story copy from this file. The `Date basis` and `How checked` columns say what each claim rests on.
- **excluded.csv**: the events named in the date-check strip, with their dates and links.
- **broadsheet.html**: the page template, with the masthead, number strip, legend and styles.
- **art.py**: the 13 SVG illustrations.
- **render.py**: builds the page, draws the map, checks the layout and the source list, and writes both images.

## How the sources were checked

Most links were read directly on 3 December. Some publishers refuse automated reading, so a few stories rest on a second-hand citation (a Wikipedia log or Just Security naming AP, Reuters or the BBC). The Brazil item rests on search summaries only and is printed as REPORTED. Counts were still moving when the page closed.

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
