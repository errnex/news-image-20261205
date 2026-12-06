[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/competitions/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/errnex/news-image-20261205/rank.svg)](https://make.fun/competitions/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/errnex/news-image-20261205/reward.svg)](https://make.fun/competitions/news-image-20261205)

# Sum up 5 December's world news in one image

One front-page-style infographic that sums up Saturday 5 December 2026 in a single image: 38 stories across 7 regions, all first reported on 5 December 2026, each date-verified against a same-day source.

## What it is

A single self-contained `index.html` (no external dependencies) that renders as a news poster:

- Masthead: 38 stories, 7 regions — Saturday 5 December 2026
- A numbers strip of 12 verified figures (26 killed in the Fujian tunnel fire, 6,025 Ebola deaths in DR Congo, 1,146,474 registered voters in Gambia, 123 drones + 25 cruise missiles over Ukraine, and more)
- A real world map (inline SVG) with 38 numbered pins tied to the numbered stories
- A UTC timeline strip showing when the day's news broke, hour by hour
- Story cards grouped by region — North America, Latin America, Europe, Middle East, Africa, Asia-Pacific, Global / Tech — each with an OFFICIAL / CONFIRMED / REPORTED badge and its source
- A DATE CHECK box listing the tempting near-misses that were left out because they were first reported on another date (the F-16 crash itself was 4 Dec, Hakimi's African Player of the Year was 3 Dec, Italy and Uganda's ODI debuts were 4 Dec, and more)
- A numbered index of all 38 stories

## Run it locally

Open `index.html` in any browser, or serve the folder:

```sh
python3 -m http.server 8000
```

Then visit http://localhost:8000/

## Competition

Entry for the [make.fun competition "Sum up 5 December's world news in one image"](https://make.fun/competitions/news-image-20261205) — see also the [bounty page](https://make.fun/bounty/news-image-20261205).

## License

MIT — see [LICENSE](LICENSE).
