# Browser benchmark

**New: [51 configurations on a Tesla T4](field/README.md)** — the 11 below plus 40 additions, with separate WebGL validation, raw measurements and capture replays. The original four-CPU study follows unchanged.

**8K charts:** [All 51 scores](field/all-51-scores-8k.png) · [Score vs. extraction time](field/score-vs-runtime-8k.png)

Eleven open-source browsers and automation setups, six tasks, 27,095 verified load-test jobs. Each ran on the same four-CPU machine against the same local pages.

**Blood Browser won the mixed workload. Lightpanda was fastest at scraping.** It extracted 12,000 rows in 250 ms, about half Blood’s time, but left the chart out of every dashboard screenshot.

![Browser benchmark: score vs. time to extract 12,000 rows](score-vs-runtime.png)

[Interactive report](browser-benchmark.html) · [Results CSV](results.csv) · [Raw measurements](evidence/) · [Download the benchmark kit](benchmark-kit.zip)

## Results

| # | Browser or tool | Score /100 | 12,000 rows (ms) | 4 workers (pages/s) | Memory (MiB) |
|---:|---|---:|---:|---:|---:|
| 1 | **Blood Browser** | **95.15** | 491.0 | 137.2 | **66.4** |
| 2 | Obscura | 87.87 | 331.0 | 99.7 | 75.3 |
| 3 | **Lightpanda** | 79.75 | **249.7** | **170.2** | 67.5 |
| 4 | Chromium | 72.97 | 690.5 | 69.0 | 350.2 |
| 5 | Servo | 71.92 | 736.9 | 66.9 | 473.5 |
| 6 | Puppeteer | 71.74 | 597.2 | 60.3 | 343.8 |
| 7 | agent-browser | 71.62 | 653.6 | 60.4 | 362.1 |
| 8 | WebKit | 70.24 | 1,584.5 | 54.3 | 439.2 |
| 9 | Brave | 68.12 | 1,031.3 | 42.3 | 520.5 |
| 10 | Firefox | 67.83 | 658.3 | 40.8 | 540.3 |
| 11 | Plasmate | 48.12 | 1,474.4 | 24.3 | 68.4 |

- **12,000 rows** is the median time to navigate, read the DOM and return every SKU and quantity. Lower is better.
- **Pages/s** counts only pages with the correct job ID and all 400 expected rows. Higher is better.
- **Memory** is proportional set size (PSS) across browser processes after the 12,000-row task, not peak RAM.

Puppeteer and agent-browser are controllers, not separate engines. Both ran the same Chromium 158 headless shell as the Playwright baseline. The numbers include each controller’s overhead. [Exact builds and drivers](results.json) are included.

## What separated them

- **Blood Browser** scraped a catalog page in 6.23 ms versus Chromium’s 22.69 ms. It also returned a valid dashboard PNG in 91.9 ms versus 234.5 ms.
- **Obscura** was second fastest on the large list and passed every check. Its dashboard screenshot took 395.7 ms, the slowest valid result.
- **Lightpanda** won all three four-worker batches. If you only need structured data, that result matters more than its overall rank.
- **Plasmate** passed the large extraction and asynchronous fetch tasks. The click returned none of the 834 expected values, and the page update function was unavailable during capture.

The same page at the same step, with no replacement images:

| Blood Browser | Lightpanda |
|---|---|
| ![Full dashboard with bars and an orange cursor](evidence/blood-3.png) | ![Dashboard text with the colored chart missing](evidence/panda-3.png) |

[Side-by-side capture video](capture-comparison.mp4) · [Continuous Chromium replay](chromium-replay.mp4)

The comparison plays the saved frames at the same speed. The Chromium video is an untimed repeat. Neither video measures native recording speed.

## How it was scored

Each task is worth 10 points times the fraction of checks passed. A fast wrong answer earns no credit for that check.

| Task | What had to work | Checks per setup |
|---|---|---:|
| Catalog | Extract all 20 titles and prices from each of five [Books to Scrape](https://books.toscrape.com/) pages | 25 |
| Large list | Return 12,000 SKU and quantity pairs in order | 5 |
| Async JavaScript | Fetch 24,000 records across 24 responses, filter them and read the resulting DOM | 5 |
| Click | Sort and filter 2,500 rows, then return the 834 expected values in order | 5 |
| Screenshot | Load a 1,800-location dashboard and check the PNG dimensions, header, bar, background and cursor | 5 |
| Frame sequence | Move the cursor through 24 positions and verify the image at each step | 24 |

The other 40 points are relative to the field:

- **Throughput /25** = 25 × verified four-worker rate ÷ fastest rate.
- **Memory /15** = 15 × lowest median PSS ÷ this setup’s median PSS.

For Blood Browser, that’s **60.00 + 20.15 + 15.00 = 95.15**. [The scorer](analyze.py) uses unrounded inputs. Cold start and the eight-worker run are reported separately and do not affect the score.

![Score breakdown: task checks, throughput and memory](score-breakdown.png)

## Task latency

Median milliseconds across five fresh sessions, except the catalog column, which covers 25 reads. Launch includes opening a small page and verifying its text. A dash means no valid result.

| Setup | Launch | Catalog | 24 fetches | Click | Screenshot |
|---|---:|---:|---:|---:|---:|
| Blood Browser | **34.2** | **6.23** | 58.9 | **15.3** | **91.9** |
| Obscura | 61.6 | 18.61 | 85.6 | 38.9 | 395.7 |
| Lightpanda | 40.1 | 12.16 | **50.0** | 24.3 | — |
| Chromium | 109.7 | 22.69 | 494.4 | 119.3 | 234.5 |
| Servo | 182.9 | 27.31 | 68.5 | 84.9 | 285.1 |
| Puppeteer | 121.8 | 19.17 | 107.7 | 116.6 | 264.9 |
| agent-browser | 233.5 | 39.44 | 162.6 | 135.3 | 258.6 |
| WebKit | 276.8 | 23.29 | 163.2 | 1,918.5 | 303.6 |
| Brave | 276.8 | 37.29 | 632.5 | 127.5 | 254.3 |
| Firefox | 1,329.9 | 63.19 | 138.2 | 86.9 | 195.8 |
| Plasmate | 272.5 | 122.80 | 358.2 | — | — |

## What happened under load

One and four workers ran three bursts of 16 pages per worker. Eight workers ran continuously for 30 seconds per setup. All **2,640 burst jobs** and **24,455 sustained jobs** returned the correct data. The p95 columns show the time within which 95% of jobs finished.

| Setup | 1 worker (pages/s) | 4 workers (pages/s) | p95 (ms) | 8 workers (pages/s) | p95 (ms) |
|---|---:|---:|---:|---:|---:|
| Blood Browser | 44.3 | 137.2 | 38.3 | **155.8** | 73.2 |
| Obscura | 36.6 | 99.7 | 47.2 | 107.2 | 98.1 |
| Lightpanda | **63.5** | **170.2** | **30.0** | 152.5 | **69.5** |
| Chromium | 21.2 | 69.0 | 73.5 | 58.4 | 203.3 |
| Servo | 24.0 | 66.9 | 72.0 | 66.8 | 168.8 |
| Puppeteer | 27.4 | 60.3 | 92.7 | 67.7 | 184.0 |
| agent-browser | 21.2 | 60.4 | 91.8 | 49.7 | 224.7 |
| WebKit | 21.6 | 54.3 | 93.3 | 62.9 | 184.4 |
| Brave | 21.7 | 42.3 | 128.8 | 29.7 | 410.2 |
| Firefox | 31.6 | 40.8 | 131.2 | 27.0 | 446.2 |
| Plasmate | 6.5 | 24.3 | 195.7 | 35.7 | 298.5 |

Blood and Lightpanda were only 2.2% apart at eight workers. With one sustained run each, call that a tie. The four-worker result was clearer: Lightpanda’s slowest burst (159.0 pages/s) beat Blood’s fastest (137.3).

## Limits

- **One machine.** Ubuntu 24.04.5, four logical AMD EPYC CPUs, 16,017 MiB RAM, Node 24.22.3. Small timing gaps are not reliable rankings.
- **Local pages.** The catalog pages were replayed without external assets or scripts. The other pages were generated locally. This measures automation, not internet latency, bot detection or model reasoning.
- **The score favors visual output.** Screenshots and frame capture account for 20 points. A missing chart matters for a visual agent, but may not matter for a text crawler. The pixel checks do not certify full rendering accuracy.
- **One correction.** The last cursor position covered a background sample. The validator now checks the opposite end on that step. The [original measurements](evidence/film.jsonl), [rechecked results](evidence/validated.jsonl) and source PNGs are all retained.
- **Builds matter.** WebKit is a Linux test build, not Safari. Plasmate used one Tokio thread per browser after the default configuration disconnected during the pilot.

## Reproduce

To verify the saved screenshots and recalculate all 11 scores without launching a browser, use Python 3 with Pillow:

```sh
python3 validate.py
python3 analyze.py
```

To run the browsers yourself, follow [the setup and full run instructions](METHODS.md#reproduce) on a disposable Linux VM. For an interactive view of the published results, download [the standalone HTML report](browser-benchmark.html?raw=1) and open it locally.

## Layout

```text
fixtures/             Frozen catalog pages and expected answers
site.mjs              Local server and generated workloads
engines.mjs           Browser launchers and controller adapters
run.mjs, soak.mjs     Task timing, burst load and eight-worker runs
evidence/             Raw observations, PNGs and per-browser video clips
validate.py           Independent checks on the captured images
analyze.py            Score calculation and summary tables
results.csv, .json    Measured timings, pass counts, memory and scores
report.py, export.mjs Interactive report and both charts
compare.py, replay.mjs  Side-by-side video and Chromium replay
```

## Author

Created by **Atharvsinh Jadav**. Follow [@athrix_codes on X](https://x.com/athrix_codes) for benchmark updates.
