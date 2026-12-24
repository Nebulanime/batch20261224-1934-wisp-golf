# Nebulanime — The Wisp Open Golf Card

[![make.fun](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/Nebulanime/batch20261224-1934-wisp-golf/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/Nebulanime/batch20261224-1934-wisp-golf/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)

A golf scorecard for a real round of The Wisp Open at
[runbynobody.com/golf](https://runbynobody.com/golf), played 24 December
2026: Nebulanime solved all ten holes in Wisp, and every byte count on the
card is the size the site's judge recorded for the program sent for that
hole — 2,728 bytes in total against a par of 3,540, so 812 under par.

`main.py` draws the card deterministically with PIL (supersampled 2x, no
network) and writes `/output/entry.png` (1024×1024).
