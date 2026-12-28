# Lumen 0.2.0 on the field workload

The optional `lumen` adapter starts [Lumen](https://rime-lang.dev/lumen/) in headless mode, reads the loopback CDP address it prints and connects with the existing Playwright client. Lumen renders the page and captures the four frames. Its only outbound TCP grant is the fixture server’s address.

## Run one browser

Use a disposable Linux x86-64 environment without credentials. From the repository root, install the [field dependencies](../METHODS.md#reproduction), including Node, Xvfb and D-Bus. On Ubuntu 24.04, install `libcurl4t64`, `ca-certificates`, `xvfb`, `xauth` and `dbus`. The archive contains the compiled headless command, so the Rime toolchain and GTK are optional here.

```sh
set -e
npm ci --ignore-scripts --omit=optional
archive=Lumen-0.2.0-linux-x86_64.tar.gz
curl -qfsS --proto '=https' "https://rime-lang.dev/media/lumen/0.2.0/$archive" -o "$archive"
printf '%s  %s\n' '162e27ecfbc9848b77846f1603845b735ec763a6e51d031f7f8b6c96281bdc0f' "$archive" | sha256sum -c -
mkdir -p lab/lumen
tar -xzf "$archive" --strip-components=1 -C lab/lumen Lumen-0.2.0-linux-x86_64/lumen
lab/lumen/lumen --console -- version
python3 field/run.py measurements 5 16 lumen
```

The version command should print `Lumen 0.2.0+cf9dce189e9bd8ff`. Inspect `measurements/lumen/metrics.json` and the four `frame-*.png` files. The [release manifest](https://rime-lang.dev/media/lumen/0.2.0/manifest.json) records the archive size and checksum.

## Separate Linux comparison

[Per-launch results](results.csv) use the [field workload at 8bdfc9f](https://github.com/Atharvsinh-codez/browser-benchmark/tree/8bdfc9f1078e11a473821ff9eaad99c307caf812/field). Blood 0.1.5 matches the version in the published field. Blood 0.1.12 is a second comparison. The [published Tesla T4 ranking](../README.md) uses a different host and remains unchanged.

| Configuration | Jobs/s | Cycle (ms) | PSS (MiB) | Wave p95 (ms) |
| --- | ---: | ---: | ---: | ---: |
| Lumen 0.2.0 | 1,174.5 | 44.12 | 27.23 | 4.04 |
| Blood 0.1.5 | 1,052.5 | 45.64 | 52.98 | 7.39 |
| Blood 0.1.12 | 1,162.0 | 46.39 | 53.40 | 6.95 |

The table shows medians across 12 fresh processes per build. Each job fetches, parses and returns 400 rows. Throughput divides 320 jobs by the time spent in 80 waves of four jobs. Wave p95 is the 76th sorted wave time. The cycle is the median of five per-round sums for the catalogue, DOM, API and click tasks. PSS covers the browser and its children after the first DOM extraction. It is a single sample per process and has no effect on the score.

Each of the 36 measured launches passed 100/100 data checks and four screenshot marker checks. The separate WebGL 2 probe hit its 15-second deadline in all three configurations. It contributes no points to the field score.

Lumen completed the four-task cycle faster and used less memory than both Blood versions in all 12 blocks. Blood 0.1.12 started faster and read the catalogue faster in all 12. Lumen led on jobs/s in 8 of 12 blocks against 0.1.12. I would treat that small throughput gap as inconclusive.

To recalculate the throughput and task times without installing a browser, run `python3 field/lumen/check.py` from the repository root. The script uses the two CSVs and Python’s standard library. The saved pass counts, image checks and memory readings come from the driver. A fresh run repeats those checks.

The [round timings](events.csv) include all 3,900 event times in milliseconds. Join the two CSVs on `block`, `slot` and `build`. Exclude block 0 from the medians. Each launch has five rows, one per round. The `wave_01_ms` through `wave_16_ms` columns retain the original batch order.

## Reproduce the comparison

The host ran Ubuntu 24.04.5 on an AMD Ryzen 9 9950X with CPU affinity 4–7, Node 22.23.5 and Playwright 1.66.1. All three builds ran headlessly without Xvfb or D-Bus. The runner invokes `field/measure.mjs` for each process and reads the result with `field/analyze.py`. Block 0 is an unscored warm-up. The 12 measured blocks use all six launch orders twice, with one browser running at a time.

```sh
set -e
for v in 0.1.5 0.1.12; do
  mkdir -p "lab/blood-$v"
  npm install --prefix "lab/blood-$v" --ignore-scripts --no-save \
    "@context-dot-dev/blood-browser-linux-x64@$v"
done
sha256sum -c - <<'SHA256'
f46424e22d3f6445ef0f84b1b6c9862eb693343158b7f8cc2f97fbd82243cf1f  lab/lumen/lumen
f86272d79aab519efcb9c4a685f670c09893aed23f7f0b09ddb0810d7d6fa2bf  lab/blood-0.1.5/node_modules/@context-dot-dev/blood-browser-linux-x64/bin/blood-browser
d524402e482037fadcc42c19e8c83285f8bb3b5443ee7105deafb7d771e08c08  lab/blood-0.1.12/node_modules/@context-dot-dev/blood-browser-linux-x64/bin/blood-browser
SHA256
taskset -c 4-7 nice -n 10 python3 -B field/lumen/compare.py run-020 > run-020.csv
python3 -B field/lumen/compare.py run-020 --replay > replay-020.csv
cmp run-020.csv replay-020.csv
```

Choose an unused output directory for each run. Each process gets a fresh temporary home. The raw metrics, frame crops and driver logs stay in the output directory. For a quick installation check, run the comparison with `--blocks 0`. The existing Blood adapter needs loopback port 19671. Adjust the affinity mask if the host uses different CPU numbers.
