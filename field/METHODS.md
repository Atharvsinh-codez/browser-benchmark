# Tesla T4 field test

[Results](README.md) · [Exact order](order.txt) · [Test page](fixture.mjs) · [Server](measure.mjs) · [Adapters](launch.mjs) · [Scoring](analyze.py)

## Scope

The field contains the [original eleven](../README.md), plus forty additions. It includes commercial software. Several products share an engine. Chromium shell, Puppeteer and agent-browser use the same `@sparticuz/chromium` shell, but with different drivers and launch defaults. The SDK and GUI rows are **configurations, not independent engines**. A pilot established compatibility before the scored run; no pilot timings enter the results.

One Debian 13 x86-64 VM, seven logical CPUs, 24 GiB RAM, NVIDIA Tesla T4 (15,360 MiB, driver 595.112.07), Node 22.23.5. One configuration at a time, in a fixed shuffled order. A fresh temporary HOME, isolated Xvfb (1600×1000) and D-Bus session per launch. Actual viewports are recorded, not necessarily identical. The original study used a different CPU, versions, timing boundaries and scoring. Neither rankings nor absolute times should be treated as a before/after GPU speedup.

## Tests and timing

The browser opens one loopback page. The server prebuilds every payload, disables caching, and times from just before it acknowledges the preceding result to receipt of the complete next result body on the same monotonic clock. That includes loopback, JavaScript, DOM work, serialization and return transfer but excludes server-side comparison, memory inspection, captures and startup. The first acknowledgement follows a 300 ms settling interval. The optional ready column is one launch-to-first-POST observation. The 120 s overall deadline includes startup. The server validates answers against the [fixture definitions](../site.mjs); outputs are reduced to event timings, IDs and pass flags rather than stored as millions of duplicate strings.

Each of five rounds runs these in order:

1. **Catalog:** fetch the [five saved Books to Scrape pages](../fixtures/), insert each in the working area and return all titles and prices in order.
2. **DOM:** fetch, insert, select and return all 12,000 SKU/value pairs. The chart requires five exact returns.
3. **API:** clear the large list, fetch 24 JSON responses concurrently, parse 24,000 records, filter quantities above 95, create matching paragraphs, read and return their text.
4. **Sort:** insert 2,500 values, invoke the button’s DOM click, filter multiples of three, sort descending, replace the list and return the values. This does not test physical input.
5. **Load:** 16 waves of four concurrent fetches. Each response contains its own job ID and 400 rows parsed in a detached element. A wave passes only if all four IDs and all 1,600 pairs match. These are fetch-and-parse jobs, not independent tabs or full navigations. Jobs/s = 320 divided by the sum of 80 wave times in seconds; wave p95 is the 76th sorted observation. A complete configuration requests 25 catalog pages, five large lists, 120 JSON inputs and 320 batches.

The four-task cycle is the median of the five per-round sums (tasks 1–4), not the sum of medians. Each individual median requires all five valid observations. A complete series has 100 validated events; speed points require the corresponding series to be complete. A timeout leaves partial data in the raw file, not a fabricated latency. Desktop startup dialogs and rendering differences can affect results. Five observations in one process are not five independent cold launches. Close rankings can change on rerun.

## Captures and graphics

After load, the page moves an orange cursor to four positions. The server waits 170 ms per update and checks fixed header, background, bar and position-specific cursor colors (per-channel difference below 12), searching for the panel on a four-pixel grid. A match yields a 660×300 crop. These are marker checks, not full image fidelity or text validation. Playwright/Puppeteer use screenshot APIs, agent-browser uses its CLI and GUI-only adapters use the isolated screen. Plasmate’s CDP timeout is 1.5 s. The screen APIs are not speed-ranked. `captures.mp4` is a **normalized frame replay**, 0.8 s per sample, not real-time footage. Missing frames are labeled.

The graphics probe uses a WebGL 2 full-screen triangle, 1920×1080 canvas, and a 32-iteration fragment shader. One warm-up and three sets of eight draws. Each draw reads an encoded index at (0,0) and a scene pixel at (895,490). Validity requires 25 marker passes, opaque scene samples, no GL errors, more than one distinct scene sample and three positive set durations. Draw ms = median set time / 8. Browser clock resolution and synchronous GPU readbacks matter. This is not FPS, device-only execution time, a game, or a WebGPU test. The graphics deadline is 15 s after the last capture.

**Tesla T4** requires a valid run, the explicit NVIDIA Tesla T4 renderer string, and positive host-wide GPU memory used in the post-test `nvidia-smi` sample. This corroborates the renderer; it does not give process-specific VRAM or prove continuous use. Sampling can miss brief activity. SwiftShader and llvmpipe identify software. A valid generic, masked or implausible device name is **unattributed**. Invalid pixels, missing contexts and timeouts earn no GPU result. We do not assume a browser used the T4 for the DOM, screenshots or every compositing operation. The Linux guest lacks `smaps_rollup`; summed `smaps` PSS diagnostics in raw events can be incomplete, synthetic or miss detached processes. They are excluded from comparison and score.

## Score out of 100

Published scores are capped at **99.98** for every configuration. This reporting rule was added after the run, not as a measured penalty. `uncapped_score` preserves the sum of the components rounded to two decimals. Only Blood Browser reached the ceiling. Its WebGL timeout did not affect either score.

| Component | Rule |
|---|---|
| Output, 40 | Eight points per group × fraction of scheduled events that passed within that group |
| Visual, 20 | Five points per verified dashboard position |
| Cycle, 20 | 20 × √(lowest complete cycle ms / setup cycle ms) |
| Load, 20 | 20 × √(setup jobs/s / highest complete jobs/s) |

An incomplete timing series receives zero for its speed component. The square root reduces the influence of outliers. The score measures a mixed extraction and capture use case, not a universal recommendation. WebGL, startup and RAM carry no points. Results are relative to this cohort. Equal scores to two decimals share a rank.

## Special cases

- **Blood** 0.1.5 via the publisher’s Linux npm package, rather than 0.1.1 from the older root lock. **Moli** used `--layout --resource`. **Kitesurf** 2026.12.7 ran its own `workerd` and bundle extracted from the official OCI image. Only absolute paths were relocated. Native evaluation and private-network flags are for these trusted fixtures only.
- **Ladybird** 2026.52.0 stock crashed in `DecommitWorker`: the VM returned `EINVAL` for `madvise(MADV_FREE)`. The scored run uses [a compatibility shim](discard.c) for this app and its render helper. It retries that failed discard as `MADV_DONTNEED` ([upstream discard implementation](https://github.com/LadybirdBrowser/ladybird/blob/2026.52.0/Libraries/LibGC/Rust/src/os.rs)). This may affect performance. The GPU helper logged a Vulkan initialization failure; the measured WebGL path identified NVIDIA via OpenGL ES.
- **ego-browser** is the official [JavaScript SDK](https://github.com/citrolabs/ego-lite/tree/98d33c9de9d3a3d5dcfe1fe9cea64c8cf0feb29f/package/ego-browser) over the [unofficial Linux transport](https://github.com/citrolabs/ego-lite/pull/234) and stock Chrome, **not native Ego Lite**. The SDK opened the task space and page. A CDP attachment captured that same page. This is not a separate rendering engine.
- Most Blink builds request Vulkan through ANGLE; this does not guarantee a GPU context. Vivaldi uses its `--disable-vivaldi` mode. Desktop forks use fresh profiles. Some WebKitGTK and Qt builds have no WebGL 2 in this display environment. The adapters and [manifest](releases.json) record flags and sources.
- **Plasmate** delivered all 100 data events despite its CDP navigation acknowledgement timing out. Its screenshot calls also timed out. During shutdown an extra ready POST overwrote its raw `launchMs` and viewport after the measured interval (24,139 ms versus 23,259 ms elapsed). Neither is used. Data event times and request counts were already complete. The published harness also rejects repeated ready messages and traffic after completion. **WebKit** spent 94,928 ms on the first API step and reached the 120 s deadline in round two.

## Reproduction

The [optional Lumen adapter and Linux comparison](lumen/README.md) run separately from the 51 configurations above.

Use a disposable Linux x86-64 VM without credentials, preferably with the same driver, Chrome package and OS. Test only the bundled loopback pages. Some builds are old, run without a browser sandbox, or allow loopback access. Browser startup may make unrelated background requests. Do not use this setup for third-party sites. Allow at least 35 GB for downloads and extraction.

Run from the repository root. Python 3.11+, Pillow, GCC, npm, curl, git, unzip, xz, tar, dpkg-deb, Xvfb, xauth, D-Bus, Vulkan and the usual Playwright dependencies are needed. Install the Debian desktop packages `epiphany-browser falkon konqueror surf luakit qutebrowser vimb morph-browser libdbus-glib-1-2`. Exact tested package versions are in [results.csv](results.csv). The manifest hashes are authoritative; moving download URLs (notably Chrome stable) may require a matching archived file in `lab/downloads/`. No binaries are redistributed.

```sh
npm ci --ignore-scripts
node_modules/.bin/playwright-core install --with-deps firefox webkit
mkdir -p lab
(cd lab && npm i --prefix . --ignore-scripts @context-dot-dev/blood-browser@0.1.5)
python3 field/packages.py
sh field/extras.sh
sh field/ladybird.sh
python3 field/run.py measurements 5 16 $(cat field/order.txt)
```

`extras.sh` uses Docker to unpack Kitesurf, not to run the test. Without a local daemon, extract on another machine, copy `lab/kitefull` and relocate paths in `entrypoint.sh` and `config.capnp` to the destination. The Ego build can also be staged separately (`package/ego-browser/dist` and `package/ego-linux`). Use `ladybird.sh` only for guests that reject `MADV_FREE`. For a short smoke test use `python3 field/run.py pilot 1 2 blood chrome lady`. Run one suite at a time: local services share port 19671. Never publish unreviewed logs or desktop screenshots.

To regenerate the published tables and graphics from the frozen raw data, run:

```sh
python3 field/analyze.py
python3 field/figures.py
python3 field/posters.py
python3 field/report.py
python3 field/validate.py
```

These use Python, Pillow, Inter and Liberation fonts, and ffmpeg with libx264. To analyze a new run, replace `field/raw/` in a separate working copy with the matching `metrics.json` and verified `frame-*.png` files, keeping the per-key directories. The analyzer verifies event order, counts, request totals, frame files and non-overlapping run intervals.

`node field/record.mjs` runs a separate Chrome demonstration with Playwright video recording and the Playwright ffmpeg package installed. It deliberately pauses between tasks, displays the normally offscreen canvas and adds 75 draws before the WebGL check. It writes `replay/chrome-t4.mp4`. None of its times are scored.
