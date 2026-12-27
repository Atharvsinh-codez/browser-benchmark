# 51 browser configurations on a Tesla T4

By [Atharvsinh Jadav](https://x.com/athrix_codes) · 27 December 2026

**Blood Browser won the scraping and capture benchmark (99.98/100), but timed out on the separate WebGL test.** It had the fastest four-task cycle (159.9 ms) and the highest throughput (340.3 jobs/s). The ego-browser SDK on Chrome led the 12,000-row extraction (52.2 ms).

[Download the interactive report](https://raw.githubusercontent.com/Atharvsinh-codez/browser-benchmark/main/field/browser-benchmark.html) · [CSV](results.csv) · [Raw measurements](raw/) · [Capture replay](captures.mp4) · [Method and setup](METHODS.md)

**8K charts:** [All 51 scores](all-51-scores-8k.png) · [Score vs. extraction time](score-vs-runtime-8k.png)

![Combined score versus verified extraction time](score-vs-runtime.png)

## What we measured

The [original 11](../README.md) plus 40 additions ran one at a time on the same Debian host. They returned **16,064 verified load jobs** (6,425,600 rows), passed **184 of 204 dashboard checks** and ran a separate 1080p WebGL 2 probe where supported. This includes proprietary software, controllers and forks, not 51 independent rendering engines.

The score rewards correct output (40), verified frames (20), cycle time (20) and load throughput (20). The four-task cycle combines a five-page catalog, 12,000-row extraction, 24 parallel API responses and a click-sort. Load jobs each fetched and parsed 400 rows, four at a time. **WebGL is separate.** The first study used controller timings and another host, so don't compare its scores numerically.

## The T4 results

**18 configurations passed the T4 evidence rule.** Ladybird had the lowest measured time, 1.84 ms per synchronized draw. Each draw includes two pixel reads. This is not display FPS. A generic or masked renderer cannot prove use of the T4. Software paths and missing contexts are listed separately below.

![Verified Tesla T4 timings](tesla-t4.png)

## Blood and the requested additions

Blood Browser ranked **1** with **99.98** points. Published scores are capped at 99.98 for every configuration. Only Blood reached the cap. The [CSV](results.csv) preserves the uncapped totals.

The replay shows four real captures per setup when verified; missing captures are marked, never reconstructed. A separate [Chrome screen recording](chrome-t4.mp4) shows the workload and the normally offscreen shader with extra pauses, outside scoring.

![Blood, Kitesurf, Moli, Ladybird, ego-browser and Chrome](dashboard.png)

Ladybird needed a memory-discard compatibility shim. The ego-browser SDK ran through an unofficial Linux bridge to Chrome, not the native Ego Lite app. Kitesurf used the official workerd bundle. Moli reported WebGL but failed pixel validation. Playwright WebKit completed 22 of 100 data checks before the 120-second deadline. Blood hit the 15-second graphics deadline after the dashboard test. GNOME Web’s default-browser prompt covered the dashboard. Ghostery opened its welcome page in front of the test. Plasmate did not return a verified screenshot.

## All 51 results

Lower milliseconds and higher jobs/s are better. A dash means a missing or invalid series. Select any name for its raw measurements. See the [CSV](results.csv) for individual tasks, versions, p95 latency and score components.

| Rank | Setup | Score | Cycle ms | 12k ms | Jobs/s | Frames | WebGL 2 | Draw ms |
|---:|---|---:|---:|---:|---:|---:|---|---:|
| 1 | [Blood Browser](raw/blood/metrics.json) | 99.98 | 159.88 | 69.31 | 340.27 | 4/4 | Timeout | — |
| 2 | [Camoucat](raw/camoucat/metrics.json) | 88.05 | 465.05 | 69.79 | 226.60 | 4/4 | Software | 28.75 |
| 3 | [Thorium](raw/thorium/metrics.json) | 87.63 | 531.07 | 69.13 | 236.03 | 4/4 | Tesla T4 | 5.35 |
| 3 | [Alacrium](raw/alacrium/metrics.json) | 87.63 | 547.15 | 64.60 | 240.68 | 4/4 | Tesla T4 | 5.44 |
| 5 | [Ardia](raw/ardia/metrics.json) | 87.58 | 528.54 | 63.47 | 233.88 | 4/4 | Tesla T4 | 5.00 |
| 6 | [Zen](raw/zen/metrics.json) | 87.26 | 401.10 | 66.78 | 182.03 | 4/4 | Software | 27.00 |
| 7 | [Yandex](raw/yandex/metrics.json) | 87.21 | 541.65 | 69.81 | 227.15 | 4/4 | Tesla T4 | 5.39 |
| 8 | [Vivaldi](raw/vivaldi/metrics.json) | 86.94 | 616.71 | 84.46 | 238.77 | 4/4 | Tesla T4 | 5.36 |
| 9 | [Chrome](raw/chrome/metrics.json) | 86.80 | 582.00 | 70.27 | 226.57 | 4/4 | Tesla T4 | 4.74 |
| 10 | [ego-browser SDK](raw/ego/metrics.json) | 86.77 | 603.98 | 52.21 | 231.11 | 4/4 | No WebGL 2 | — |
| 11 | [Brave](raw/brave/metrics.json) | 86.71 | 536.16 | 73.64 | 212.17 | 4/4 | Tesla T4 | 5.03 |
| 12 | [Puppeteer](raw/puppeteer/metrics.json) | 86.47 | 619.47 | 70.46 | 226.41 | 4/4 | No WebGL 2 | — |
| 13 | [agent-browser](raw/agent/metrics.json) | 86.45 | 599.67 | 71.75 | 221.17 | 4/4 | Software | 114.08 |
| 14 | [SRWare Iron](raw/iron/metrics.json) | 86.43 | 619.79 | 61.12 | 225.37 | 4/4 | Tesla T4 | 4.56 |
| 15 | [Basilisk](raw/basilisk/metrics.json) | 86.28 | 695.41 | 441.60 | 237.00 | 4/4 | Unattributed | 28.25 |
| 16 | [Obscura](raw/obscura/metrics.json) | 86.19 | 380.96 | 229.86 | 148.87 | 4/4 | No WebGL 2 | — |
| 17 | [Opera GX](raw/gx/metrics.json) | 86.03 | 670.22 | 71.09 | 225.03 | 4/4 | Tesla T4 | 5.21 |
| 18 | [Waterfox](raw/waterfox/metrics.json) | 85.84 | 524.63 | 67.29 | 186.30 | 4/4 | Software | 27.50 |
| 19 | [Firefox](raw/firefox/metrics.json) | 85.59 | 618.94 | 91.27 | 202.33 | 4/4 | Unattributed | 2.00 |
| 20 | [Slimjet](raw/slimjet/metrics.json) | 85.57 | 622.46 | 77.28 | 202.60 | 4/4 | Tesla T4 | 4.72 |
| 21 | [Chromium shell](raw/chromium/metrics.json) | 85.19 | 805.60 | 62.55 | 225.58 | 4/4 | Software | 115.47 |
| 22 | [Inbrowse](raw/inbrowse/metrics.json) | 84.79 | 425.67 | 264.90 | 133.55 | 4/4 | No WebGL 2 | — |
| 23 | [Opera](raw/opera/metrics.json) | 84.53 | 718.03 | 79.68 | 193.76 | 4/4 | Tesla T4 | 4.66 |
| 24 | [Floorp](raw/floorp/metrics.json) | 84.32 | 475.80 | 65.53 | 137.69 | 4/4 | Software | 27.62 |
| 25 | [Ladybird](raw/lady/metrics.json) | 84.03 | 1178.49 | 79.53 | 236.15 | 4/4 | Tesla T4 | 1.84 |
| 26 | [Ungoogled Chromium](raw/ungoogled/metrics.json) | 83.76 | 815.75 | 80.92 | 189.05 | 4/4 | Tesla T4 | 4.96 |
| 27 | [Edge](raw/edge/metrics.json) | 83.39 | 841.98 | 76.31 | 183.11 | 4/4 | Tesla T4 | 4.75 |
| 28 | [BrowserOS](raw/browseros/metrics.json) | 83.11 | 911.18 | 107.11 | 184.64 | 4/4 | Tesla T4 | 4.76 |
| 29 | [Servo](raw/servo/metrics.json) | 82.38 | 785.86 | 160.13 | 151.92 | 4/4 | No WebGL 2 | — |
| 30 | [Cromite](raw/cromite/metrics.json) | 82.23 | 680.64 | 101.26 | 133.64 | 4/4 | No WebGL 2 | — |
| 31 | [Naver Whale](raw/whale/metrics.json) | 82.07 | 1119.75 | 93.10 | 179.13 | 4/4 | Tesla T4 | 4.92 |
| 32 | [Helium](raw/helium-linux/metrics.json) | 81.70 | 1047.25 | 74.70 | 163.97 | 4/4 | Tesla T4 | 4.67 |
| 33 | [LibreWolf](raw/librewolf/metrics.json) | 81.47 | 555.19 | 77.73 | 98.10 | 4/4 | No WebGL 2 | — |
| 34 | [Compass](raw/compass/metrics.json) | 81.08 | 1235.98 | 77.70 | 163.96 | 4/4 | Tesla T4 | 4.84 |
| 35 | [Luakit](raw/luakit/metrics.json) | 80.63 | 3041.63 | 75.97 | 218.87 | 4/4 | No WebGL 2 | — |
| 36 | [surf](raw/surf/metrics.json) | 80.32 | 3076.04 | 70.08 | 211.43 | 4/4 | No WebGL 2 | — |
| 37 | [Pale Moon](raw/palemoon/metrics.json) | 80.17 | 844.26 | 564.56 | 111.86 | 4/4 | Unattributed | 30.00 |
| 38 | [Vimb](raw/vimb/metrics.json) | 79.89 | 3110.85 | 73.94 | 200.51 | 4/4 | No WebGL 2 | — |
| 39 | [qutebrowser](raw/qute/metrics.json) | 79.71 | 1084.12 | 111.17 | 123.04 | 4/4 | No WebGL 2 | — |
| 40 | [Morph](raw/morph/metrics.json) | 79.41 | 1316.01 | 138.92 | 131.56 | 4/4 | No WebGL 2 | — |
| 41 | [Konqueror](raw/konqueror/metrics.json) | 79.37 | 1254.39 | 103.12 | 127.18 | 4/4 | No WebGL 2 | — |
| 42 | [FireDragon](raw/firedragon/metrics.json) | 78.41 | 1043.35 | 96.06 | 95.16 | 4/4 | No WebGL 2 | — |
| 43 | [Moli](raw/moli/metrics.json) | 77.45 | 877.42 | 395.91 | 67.64 | 4/4 | Invalid | — |
| 44 | [Falkon](raw/falkon/metrics.json) | 77.19 | 1191.03 | 104.96 | 82.76 | 4/4 | No WebGL 2 | — |
| 45 | [Mercury](raw/Mercury/metrics.json) | 76.92 | 952.58 | 123.79 | 64.79 | 4/4 | Software | 30.75 |
| 46 | [Cloudflare Kitesurf](raw/kite/metrics.json) | 75.61 | 1048.27 | 512.68 | 51.74 | 4/4 | No WebGL 2 | — |
| 47 | [Lightpanda](raw/panda/metrics.json) | 75.55 | 165.51 | 104.36 | 214.98 | 0/4 | No WebGL 2 | — |
| 48 | [Ghostery](raw/ghostery/metrics.json) | 59.23 | 775.40 | 382.50 | 87.55 | 0/4 | Software | 26.75 |
| 49 | [GNOME Web](raw/epiphany/metrics.json) | 59.10 | 3325.27 | 121.29 | 184.12 | 0/4 | Unattributed | 28.12 |
| 50 | [Plasmate](raw/plasmate/metrics.json) | 53.42 | 1395.74 | 694.90 | 37.61 | 0/4 | Not verified | — |
| 51 | [WebKit](raw/webkit/metrics.json) | 11.20 | — | — | — | 0/4 | Not verified | — |
