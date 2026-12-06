# The World in a Day

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/wanxbr/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/wanxbr/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)


English front page for the make.fun competition [news-image-20261205](https://make.fun/bounty/news-image-20261205).

The Saturday 5 December 2026 edition covers **33 stories across seven regions**, first published between **00:01 and 22:55 UTC**. UTC **22:55–24:00 was not fully searched**. The edition uses the final `data/wabi-supplement.md` and its structured counterpart `data/stories.json`.

The map numbers match the lead cards. Publication times on the page are in UTC. The courthouse, shipping, and other illustrations are schematic. A `CLAIM` tag marks an attributed statement, `OFFICIAL` marks an agency announcement, `CONFIRMED` marks an explicit official confirmation, and `REPORTED` marks other sourced reporting.

## Run the entry

Use Python 3.13 in a local environment with a writable `/output` directory or in the make.fun sandbox. `main.py` uses only the standard library and writes the same PNG bytes on every run.

```sh
python3 main.py
```

## Rebuild and verify locally

Install Pillow 13.0.0 in your local Python environment for the renderer and verifier. The fonts are bundled, and rendering runs offline.

```sh
python3 render.py
python3 verify.py
python3 main.py
python3 verify.py /output/entry.png
```

`render.py` writes `assets/entry.png`. `verify.py` checks the PNG, the 1 MiB cap, story count, UTC publication window, supplement matches, and the text recorded during rendering.

The code is MIT-licensed. Barlow, IBM Plex Serif, and Instrument Serif are distributed under the SIL Open Font License in `assets/fonts/OFL.txt`.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
