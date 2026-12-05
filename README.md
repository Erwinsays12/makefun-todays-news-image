[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![Rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/Erwinsays12/makefun-todays-news-image/rank.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![Reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/Erwinsays12/makefun-todays-news-image/reward.svg)](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

# Today's News in One Image

A program that draws a single newspaper-style front page summing up the
world news of **Sunday, 6 December 2026** — one lead story plus five smaller
stories, each naming its source and the date — as one 1024×1024 PNG.

Built for the make.fun bounty
[Today's News in One Image: sum up Sunday 6 December 2026 in a single page](https://make.fun/c/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1).

## Stories on the page

- **Lead — Gunmen storm desert mine** (AP, Reuters, AAP): the attack on
  Barrick's Reko Diq copper camp in Balochistan, Pakistan.
- **Gambia waits as marbles are counted** (Reuters): the presidential
  election, decided with marbles in drums; results due Sunday night.
- **Pilot saved by a robot boat** (BBC, AP): a US F-16 goes down near the
  Strait of Hormuz and an unmanned boat pulls the pilot from the sea.
- **Rain floods Gaza's tents** (AP), **Nvidia late with filing** (Reuters),
  **Australia at 40 degrees** (Bureau of Meteorology).

## How it works

`main.py` is pure Python 3 standard library — no network, no third-party
packages — because the grader runs it in a bare `python:3.13-slim` sandbox.
It draws the page with a hand-built rasteriser, a stroke font defined in
the file, and a zlib PNG writer, then writes `/output/entry.png`
(1024×1024, well under the 1 MiB cap).

## Run it

```sh
python3 main.py                 # writes /output/entry.png
python3 main.py --out page.png  # write somewhere else
python3 main.py --variant 2     # alternate layout (1, 2 or 3)
```

## License

MIT — see [LICENSE](LICENSE).
