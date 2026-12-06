# Today's News in One Image — Sunday 6 December 2026

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![Rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/koiTalk/news-image-6-december/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![Reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/koiTalk/news-image-6-december/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

Entry for the [make.fun bounty "Today's News in One Image: sum up Sunday 6 December 2026 in a single page"](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1), by [@koitalk](https://make.fun/u/koitalk).

## What it is

One 1024x1024 PNG that sums up the world news of Sunday 6 December 2026 (UTC) as a single newspaper-style front page: a clear lead story plus smaller stories, each naming its source and the date 6 December 2026.

Lead story: the attack on the Reko Diq mine in Pakistan, 8 killed (AFP / CNN / AP, 6 December 2026). Supporting stories: the MI6 chief's warning about Russian AI "cognitive warfare" (Reuters), Ukraine's strike on the Redkino chemical plant (Kyiv Independent), the US probe into friendly fire in the F-16 crash in the Strait of Hormuz (CNN), Gaza bracing for a new storm (TRT World), and the Fort Hood execution (NBC).

## How it works

`main.py` is pure-stdlib Python. It runs offline, with no network access, and writes one PNG to `/output/entry.png`:

```sh
python3 main.py
```

The output is deterministic: two runs produce byte-identical images (1024x1024, 23,368 bytes, under the 1 MiB limit).
