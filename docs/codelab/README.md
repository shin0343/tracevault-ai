# Recover the events around a sensor drift

Build the host binaries using the root README. Run these commands from the repository root using a new working directory for each run.

```sh
mkdir -p runs
lab=$(mktemp -d runs/lab.XXXXXX)
build/workload 400 11 normal capture > "$lab/train.csv"
build/workload 400 22 normal capture > "$lab/cal.csv"
python3 tools/vault.py fit "$lab/train.csv" "$lab/cal.csv" > "$lab/model.json"
build/workload 400 41 drift capture > "$lab/drift.csv"
python3 tools/vault.py retain "$lab/drift.csv" "$lab/trace.db" "$lab/model.json" adaptive 3200
python3 tools/vault.py inspect "$lab/trace.db"
python3 tools/replay.py "$lab/trace.db" 197 207
```

Each run executes an independently trained classifier on synthetic sensor inputs. Drift changes the second channel for five iterations. The policy sees observed feature residuals and latency. It keeps three neighboring records before and after a trigger when the remaining budget permits. A raw row carries duration, two inputs and the original probability. A PC1 row reconstructs two approximate inputs from one coefficient. A lost row retains only catalog metadata.

Repeat retain with policy ring and a different output filename. Count raw records in the same window. A latency trigger can miss input drift even when inference completes quickly. Use the host benchmark for three repetitions, multiple fault types and two equal payload budgets:

```sh
python3 tools/benchmark.py build/workload "$lab/benchmark"
```

Inspect results.csv for physical database size and payload bytes. For on-target replication follow the [QNX guide](../qnx/QNX_EVIDENCE.md). Replay verifies the prediction for stored raw inputs with the repository classifier. Timing and OS scheduling are outside its replay scope.

To repeat the whole-file comparison on the supplied traces:

```sh
python3 tools/archive_benchmark.py build/archive "$lab/physical.csv"
```

This runs 96 comparisons. Try grouping by cap_bytes and policy and adding context_raw for the three fault types. The official reference results live in benchmarks/calibrated/physical.csv.

## Repeat on QNX

Build and deploy using the [QNX target guide](../qnx/QNX_EVIDENCE.md). Run `target-check.sh` on the target, then use the following host command with the corresponding SSH alias:

```sh
python3 tools/qnx-evaluate.py tracevault-qnx runs/qnx-codelab --compiler 'QCC 12.2.0 gcc_ntox86_64' \
  --seed 51 52 53 --reserve-ablation --skip-latency
```

Compare `adaptive-25`, `adaptive` and `combined-ring` at the 3,200-byte whole-file budget. The reference for this target is `benchmarks/qnx-x86_64-reserve/physical.csv`. On a different machine the calibration latency threshold can change. Look at raw recall and routine PC1 coverage together.

For a saved dashboard catalog, list incident ranges and query either IDs or time bounds:

```sh
python3 tools/vault.py incidents path/to/vault.db
python3 tools/vault.py inspect path/to/vault.db --first-id 197 --last-id 207
python3 tools/replay.py path/to/vault.db 197 207
```
