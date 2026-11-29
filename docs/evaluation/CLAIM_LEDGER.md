# Measured host results

The initial design and calibrated results are under benchmarks/host and benchmarks/calibrated. Each contains 14 source captures, a model, per-run timing and a 120-row policy comparison. The first design used a fixed 500 µs trigger. Compute injections ran approximately 79–87 µs and the ring baseline retained 0/33 expected records. Calibrating the common latency trigger restored recall on fresh seeds.

|Policy at 3,200 payload bytes|Delay raw recall|Compute raw recall|Sensor drift raw recall|
|---|---:|---:|---:|
|First raw until full|0/33|0/33|0/33|
|Every eighth raw|3/33|3/33|3/33|
|Latency-triggered ring|33/33|33/33|0/33|
|Per-event anomaly|15/33|15/33|15/33|
|Adaptive with context|33/33|33/33|33/33|

Each denominator pools three runs with 11 labeled events each. The anomaly baseline correctly retains the five altered iterations per run; it has no surrounding context policy. The ring matches adaptive on two fault types. The matched-detector follow-up below isolates the value of storing routine coefficients.

On seed 41 drift, adaptive retained 18 raw and 382 PC1, using 2,104 payload bytes versus 12,800 bytes for all raw payloads (83.6% lower). The SQLite file was 24,576 bytes. The budget covers payloads only and the experiment keeps the source CSV for auditing. Results cannot establish a device disk limit or physical disk savings of 83.6%.

Across the three calibrated normal host runs, nearest-rank p99 from input generation through optional enqueue was 83/84/125 ns with capture off and 167/208/125 ns with it on. Median run throughput was 7,419 events/s with capture, including pacing. The producer RSS measurement was 1,523,712 bytes over a separate 2,000-event run (zero drops). It excludes the host dashboard and database process. The very short classifier duration, small repetitions and coarse clock quantization prevent a stable percentage-overhead conclusion. See metrics.json, results.csv and rss.txt. QNX metrics remain open.

A matched-trigger ablation on the same saved traces is in combined-ring.csv. A ring with latency and PCA residual triggers retains 99/99 context records at 3,200 bytes, matching adaptive. Adaptive's extra output is routine PC1 coverage. The measured comparison supports the value of the residual trigger for this drift scenario; incident recall alone gives no evidence of an advantage for adaptive allocation over that ring.

## Whole-file budget and longer latency runs

The standalone C++ writer in src/archive.cpp accounts for every byte in its finished archive, including metadata and checksums. On 96 runs over saved held-out traces the largest file was 11,986 bytes under a 12,000-byte ceiling. At 3,200 bytes, adaptive preserved 97/99 raw incident-context records and 549 routine coefficients across nine fault runs. The equally informed combined ring preserved 99/99 and zero routine coefficients. At 12,000 bytes adaptive preserved 99/99 and 2,070 routine coefficients. The raw-until-full policy also retained 99/99 at this larger allowance because the fault window fits before exhaustion. Results depend on incident position. File length excludes filesystem block rounding and unrelated files. Use tools/archive_benchmark.py to reproduce physical.csv directly from the published compressed CSVs.

Five fresh 10,000-event normal runs per mode, following a discarded 500-event warm-up per mode, produced median run p99 of 250 ns (off) and 291 ns (capture). The ratio of these medians gives 16.4% overhead, above the 5% goal. All five recorded runs completed without a source drop. The producer was paced and the writer sent CSV to the null device. This test isolates capture cost and excludes the storage process. Run tools/latency_benchmark.py to reproduce latency-10k.csv.

## QNX target follow-up

The QNX gates previously listed as open now have on-target evidence for cross-build, real inference, IPC, kernel tracing, process recovery, file limits and comparative evaluation. See [the QNX report](QNX_REPORT.md) for current claims, limits and independent reserve ablation. The measurements above remain macOS host results.
