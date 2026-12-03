[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/allany1/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/allany1/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

# The World in One Day — Thursday 3 December 2026

One image that sums up the day's world news, laid out as a broadsheet
front page: a serif masthead, six photo headlines and a red ALSO TODAY
band with twenty-four briefs — thirty stories in all, every one drawn
from Thursday 3 December 2026 (UTC) reporting.

Headlines: Russian strikes on Ukraine damage the German embassy in
Kyiv · Warren Buffett dies at 96 · Xi and Kim agree to deepen
cooperation · UAE withdraws from the Sudan peace group · Pentagon
confirms a Chinese space-weapon test · Senate passes the Epstein
files bill.

## How it is built

`stories.json` holds the day's selection. `render.py` draws the page
with PIL — the six photographs come from a generated black-and-white
press-photo sheet (a build asset, not shipped here) and every letter
is typeset in code, so the text is exact. `main.py` is the entry
program: it copies `entry.png` to the output directory and prints its
SHA-256.

Bounty: https://make.fun/bounty/news-image-20261203
Join make.fun: https://make.fun/r/33e6nwxp

## License

MIT — see `LICENSE`.
