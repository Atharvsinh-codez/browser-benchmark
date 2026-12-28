"""Replay the three headless Linux builds with the existing field driver."""
import argparse
import csv
import itertools
import json
import os
from pathlib import Path
import signal
import socket
from statistics import median
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "field"))
import analyze

BUILDS = ("lumen", "blood-0.1.5", "blood-0.1.12")
ORDERS = list(itertools.permutations(BUILDS))


def launch(build, key, folder):
    if key == "blood":
        # The existing adapter uses a fixed local port. Skip a busy host.
        with socket.socket() as check:
            check.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            check.bind(("127.0.0.1", 19671))
    with tempfile.TemporaryDirectory() as work:
        home = Path(work)
        for part in ("field", "fixtures"):
            (home / part).symlink_to(ROOT / part)
        lab = home / "lab"
        lab.mkdir()
        part = "lumen" if key == "lumen" else "node_modules"
        target = ROOT / "lab" / build
        (lab / part).symlink_to(target if key == "lumen" else target / part)
        env = dict(PATH=os.environ["PATH"], HOME=work, TMPDIR=work, XDG_RUNTIME_DIR=work, LANG="C.UTF-8")
        command = ["node", "field/measure.mjs", key, str(folder / "raw"), "5", "16"]
        with (folder / "driver.log").open("xb") as log:
            child = subprocess.Popen(command, env=env, cwd=home, stdout=log,
                                     stderr=subprocess.STDOUT, start_new_session=True)
            try:
                status = child.wait(timeout=145)
            finally:
                for sig in (signal.SIGTERM, signal.SIGKILL):
                    try:
                        os.killpg(child.pid, sig)
                    except ProcessLookupError:
                        break
                    if sig == signal.SIGTERM:
                        time.sleep(.25)
                child.wait()
        if status:
            raise RuntimeError(f"See {folder / 'driver.log'}")


def sample(folder, block, slot, build, replay):
    key = "lumen" if build == "lumen" else "blood"
    if not replay:
        folder.mkdir(parents=True)
        launch(build, key, folder)
    data = json.loads((folder / "raw" / key / "metrics.json").read_bytes())
    analyze.base = folder
    analyze.names["lumen"] = "Lumen"
    analyze.versions[key] = "0.2.0" if key == "lumen" else build.removeprefix("blood-")
    row = analyze.analyze(key, data)
    if (row["checks"], row["frames"], row["jobs"]) != (100, 4, 320):
        raise ValueError(f"Incomplete run at {folder}")
    memory = data["events"][1]["memory"]
    if memory["missing"] or not memory["count"]:
        raise ValueError(f"Incomplete memory sample at {folder}")
    metrics = ("jobs_s", "cycle_ms", "launch_ms", "books_ms", "dom_ms", "api_ms", "click_ms", "wave_p95_ms")
    return dict(block=block, slot=slot, build=build, checks=row["checks"], frames=row["frames"],
                **{name: round(row[name], 4) for name in metrics}, pss_mib=memory["mib"],
                capture_ms=round(median(f["captureMs"] for f in data["frames"]), 4),
                graphics=row["graphics"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--blocks", type=int, default=12, choices=[0, 6, 12, 24])
    parser.add_argument("--replay", action="store_true", help="Read saved runs only")
    args = parser.parse_args()
    output = args.directory.resolve()
    writer = None
    for block in range(args.blocks + 1):
        order = ORDERS[(block - 1) % len(ORDERS)] if block else BUILDS
        for slot, build in enumerate(order, 1):
            folder = output / f"{block:02d}-{slot}-{build}"
            row = sample(folder, block, slot, build, args.replay)
            if writer is None:
                writer = csv.DictWriter(sys.stdout, fieldnames=row, lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)
            sys.stdout.flush()


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Use Python without -O so the field assertions run")
    main()
