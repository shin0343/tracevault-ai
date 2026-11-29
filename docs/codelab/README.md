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
