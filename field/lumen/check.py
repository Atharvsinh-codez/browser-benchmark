"""Recompute the launch timings in results.csv from events.csv. Needs only Python 3."""
import csv
import itertools
from pathlib import Path
from statistics import median
import math
import sys


def load(directory, name):
    with (directory / name).open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def check(directory):
    launches = load(directory, "results.csv")
    rounds = load(directory, "events.csv")
    labels = ("lumen", "blood-0.1.5", "blood-0.1.12")
    order = [labels] + list(itertools.permutations(labels)) * 2
    expected = [(str(i), str(j), browser) for i, block in enumerate(order)
                for j, browser in enumerate(block, 1)]
    assert len(launches) == len(expected) == 39
    assert len(rounds) == 5 * len(launches)
    tasks = ["books_ms", "dom_ms", "api_ms", "click_ms"]
    for i, (row, key) in enumerate(zip(launches, expected)):
        assert (row["block"], row["slot"], row["build"]) == key
        assert (row["checks"], row["frames"], row["graphics"]) == ("100", "4", "Timeout")
        diagnostics = [float(row[k]) for k in ("launch_ms", "pss_mib", "capture_ms")]
        assert all(math.isfinite(v) and v > 0 for v in diagnostics)
        section = rounds[5*i:5*i+5]
        for j, record in enumerate(section, 1):
            assert (record["block"], record["slot"], record["build"]) == key
            assert int(record["round"]) == j
        waves = [float(r[f"wave_{n:02d}_ms"]) for r in section for n in range(1, 17)]
        cycles = [sum(float(r[t]) for t in tasks) for r in section]
        assert all(math.isfinite(v) and v > 0 for v in waves + cycles)
        assert all(float(r[t]) > 0 for t in tasks for r in section)
        computed = {k: median(float(r[k]) for r in section) for k in tasks}
        computed.update(jobs_s=320000 / sum(waves), cycle_ms=median(cycles),
                        wave_p95_ms=sorted(waves)[75])
        for k, number in computed.items():
            assert abs(float(row[k]) - number) < 0.000051, (key, k)
    print("Verified 39 launches, 195 rounds and 3,900 individual event timings")
    for label in labels:
        group = [r for r in launches if r["build"] == label and int(r["block"])]
        assert len(group) == 12
        summary = {k: median(float(row[k]) for row in group)
                   for k in ("jobs_s", "cycle_ms", "pss_mib", "wave_p95_ms")}
        print(label, " ".join(f"{key}={value:.4f}" for key, value in summary.items()))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python without -O")
    check(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
