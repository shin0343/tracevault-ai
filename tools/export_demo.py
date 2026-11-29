"""Export the committed QNX archive and holdout results for GitHub Pages."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re

from import_archive import load

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "submission/video/qnx-delay.tv"
RESULTS = ROOT / "benchmarks/qnx-x86_64-reserve/physical.csv"
POLICIES = ("combined-ring", "adaptive-25", "adaptive")


def holdout():
    cap = 3200
    faults = {"delay", "compute", "drift"}
    groups = {name: [] for name in POLICIES}
    with RESULTS.open() as results:
        for row in csv.DictReader(results):
            if int(row["cap_bytes"]) == cap and row["fault"] in faults and row["policy"] in groups:
                if int(row["file_bytes"]) > cap:
                    raise ValueError(f"Archive exceeded the stated budget: {row}")
                groups[row["policy"]].append(row)

    runs = {(str(seed), fault) for seed in (51, 52, 53) for fault in faults}
    comparisons = []
    for policy, rows in groups.items():
        if {(row["seed"], row["fault"]) for row in rows} != runs or len(rows) != len(runs):
            raise ValueError(f"Expected one comparison per matched fault run for {policy}")
        comparisons.append({
            "policy": policy,
            "raw": sum(int(row["context_raw"]) for row in rows),
            "expected": sum(int(row["context_expected"]) for row in rows),
            "pc1": sum(int(row["pc1"]) for row in rows),
        })
    return {"capBytes": cap, "faultRuns": len(runs), "policies": comparisons}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reader", type=Path, help="path to the built archive executable")
    args = parser.parse_args()

    capture = load(args.reader.resolve(), ARCHIVE)
    events = capture["archive"]
    expected = capture["expected"]
    event_ids = [event[0] for event in events]
    if (capture["missing"] or not capture["rows"] or len(set(event_ids)) != len(events)
            or not all(0 <= event_id < expected for event_id in event_ids)):
        raise ValueError("The demo requires a complete source and unique archived event IDs")
    weights_header = (ROOT / "src/weights.hpp").read_text()
    weights = [float(value) for value in re.search(r"\{([^}]+)\}", weights_header)[1].split(",")]
    if len(weights) != 3:
        raise ValueError("The demo replays a classifier with two inputs and one intercept")

    artifact = ARCHIVE.read_bytes()
    data = {
        "capture": {
            "archiveBytes": len(artifact),
            "sha256": hashlib.sha256(artifact).hexdigest(),
            "events": events,
            "expected": expected,
            "discarded": capture["discarded"],
        },
        "weights": weights,
        "holdout": holdout(),
    }
    print(json.dumps(data, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
