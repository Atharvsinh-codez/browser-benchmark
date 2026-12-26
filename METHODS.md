# Browser benchmark: run notes and reproduction

The [leaderboard](README.md) is based on the 26 December 2026 run.

Linux x86-64, Ubuntu 24.04.5, 4 logical AMD EPYC CPUs, 16,017 MiB RAM, Node 24.22.3, FFmpeg 6.1.1, Python 3. The numbers are local, end-to-end automation measurements, not an internet-speed or production-readiness test. Playwright 1.66.1, Puppeteer 26.3.0 and the agent-browser native executable are pinned in the npm lock. Chromium is the @sparticuz/chromium 158.0.1 headless shell (158.0.8127.0), not Google Chrome. See results.csv for the remaining versions and drivers.

## Read the evidence

- `evidence/single.jsonl`: one observation per line. `r` is a zero-based fresh-browser round; `id` is the zero-based book page in the rotated order. Timed latencies end on delivery of the result, before the standalone correctness check. The DOM rows contain post-extraction memory (MiB PSS) and contributing process count.
- `evidence/load.jsonl`: `n` independent warmed processes, 16 unique no-store pages per worker, 3 batches at each concurrency. The outer `ms` includes checking all results; `jobs` contains request durations, IDs and validation outcomes. Worker launches and one preflight per worker are outside the clock. Rate = median across batches of valid results divided by batch seconds. p95 is nearest rank over successful jobs. Batches are short bursts, not sustained capacity.
- `evidence/soak.jsonl`: eight separate browsers, continuously fed for 30 seconds each, then drained. One trial per stack. The time includes the final in-flight jobs. The extra stress test does not change the 4-worker score. Summed PSS before and after the window is a snapshot; growth does not prove a leak.
- `evidence/validated.jsonl` rechecks the original frame PNGs with Pillow. The last orange marker covered the original background reference at (1180,236), so frame 23 samples the clear opposite end at (72,236) instead. The uncorrected `film.jsonl` is retained; the corrected check is in `run.mjs` for future runs. This did not alter timings or source images.
- `evidence/film.jsonl`: 24 commanded changes and PNG captures per stack unless the first command fails before capture. `ms` on each frame includes the JS update and screenshot return, not validation. `at` is elapsed arrival time from sequence start. Outer `ms` includes validation and saving. The PNGs under each engine directory are the raw frames. Playback is normalized to 6 changes/s. This tests screen capture, not native video encoding or real-time dropped frames. `chromium-replay.mp4` is an extra continuous Playwright recording of an untimed repeat, paced for viewing, not a recording of the timed benchmark.
- `evidence/NAME-R.png` is the unedited screenshot from `single`, including visual failures when a file was returned. No substitute images. `results.csv` and `results.json` contain the computed summaries. Time columns are ms; rate columns are verified pages/s; memory is MiB; low/high are three-batch extrema. Empty values mean no verified result.
- `analyze.py` computes the score: six 10-point pass fractions (book, DOM, API, click, PNG, 24 steps), 25 × relative four-worker rate, 15 × inverse relative DOM PSS. The fastest and lightest tested rows provide the reference denominators, so scores are cohort-dependent. No score for cold start, no credit for missing visual output. This index is a preference for automation that can both scrape and capture. It is not a browser compatibility standard.

## Reproduce

Use a fresh disposable Ubuntu 24.04 x86-64 VM with Node 24, npm, Python 3, curl, xauth, Xvfb, FFmpeg, fonts-inter and Pillow. Use no secrets or sensitive data. The setup script uses sudo through the Playwright dependency installer; read it first. The test uses local loopback only for page content. Browsers may have their own background services. Use a clean /tmp because the external releases are unpacked there. Do not expose the control ports. Run in a fresh copy; the commands below replace the local result files.

```sh
bash setup.sh
mv evidence reference-evidence
mkdir evidence
for mode in single load film; do
  xvfb-run -a node run.mjs "$mode" >"evidence/$mode.log" 2>&1 || exit 1
done
xvfb-run -a node soak.mjs >evidence/soak.log 2>&1
python3 validate.py
python3 analyze.py
python3 compare.py
node replay.mjs
```

The logs append. Use an empty `evidence` directory per run. For a quick experiment, `xvfb-run -a node run.mjs pilot blood chromium` writes a separate `pilot/` directory. `prepare.py` optionally refreshes pages 1–5 from the scraping practice site https://books.toscrape.com/catalogue/page-1.html; do not refresh for exact replication. The frozen test pages are included with scripts, image and link tags removed; prices and titles in companion JSON are extracted independently using Python. No other page bodies are downloaded during the run. `site.mjs` generates the remaining workloads. Ports starting at 19040 must be free. Plasmate is limited to one Tokio thread per process because its stock server closed the CDP target on this VM. There is no CPU pinning. Node and the local HTTP server share this VM with each tested stack. PSS is a snapshot, not peak memory, based on accessible marked processes and their descendants; it excludes the Node controller, Xvfb and local server. Each fresh run uses warmed OS caches, not a cold machine.

To rebuild the interactive page and charts from the results, use `python3 report.py` followed by `node export.mjs`. Set `CHROMIUM_PATH` to a current desktop Chrome or Chromium executable for chart export. The default path is `/usr/local/bin/chromium`. The screenshots used by the page are embedded locally.

Always compare on the same machine. The published report describes this specific run; rerunning `analyze.py` updates the CSV and JSON, not its editorial conclusions. The page template and export assertions reflect the published run. Review them before publishing a new cohort or different results.
