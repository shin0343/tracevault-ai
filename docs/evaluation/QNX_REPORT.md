# QNX 8 target evaluation

The tested system used QNX 8.0.0 x86-64 in QEMU 11.1.3 on Apple Silicon, with two emulated CPUs and 768 MiB guest RAM. CMake built all seven executable targets with QCC 12.2.0. These are target measurements in emulation. Scheduling and throughput depend on QEMU and the Mac host.

## Evidence retention

Each trace contains 400 measured inference observations. Train and calibration seeds 11 and 22 are distinct from evaluation seeds 41–43 and 51–53. Delay, added computation and sensor drift each change five iterations. The benchmark labels those five and three neighboring observations on each side. Only the evaluator reads these labels. The policies use the same input and complete C++ archive file allowance, including metadata and CRCs. Every tested output was inspected and checked against its byte cap.

|Study|Cap per run|Policy|Raw incident context across 9 fault runs|Routine PC1 records across 9 fault runs|
|---|---:|---|---:|---:|
|Initial holdout|3,200|Raw until full|0/99|0|
|Initial holdout|3,200|Latency ring|87/99|0|
|Initial holdout|3,200|Matched ring|99/99|0|
|Initial holdout|3,200|Adaptive, 50% routine ceiling|68/99|549|
|Initial holdout|12,000|Adaptive, 50% routine ceiling|99/99|2,070|
|New holdout|3,200|Matched ring|99/99|0|
|New holdout|3,200|Adaptive, 50% routine ceiling|71/99|549|
|New holdout|3,200|Adaptive, 25% routine ceiling|99/99|270|
|New holdout|12,000|Adaptive, 25% routine ceiling|99/99|1,035|

The original 50% routine ceiling displaced raw evidence at the smaller cap. The second study tests a 25% ceiling on fresh seeds. It kept the matched ring's raw recall and retained 270 routine coefficients across the same nine runs. The 25% setting remains optional to preserve the original default and its reproducibility. At 12,000 bytes the more generous routine allocation preserves twice as many reduced observations in this corpus. Study size and synthetic fault patterns limit generalization.

The original holdout compared 96 runs, and the additional reserve study compared 120. Archive file lengths at the 3,200-byte cap were always within budget. Each complete 400-event raw archive would require 21,706 bytes under the same v1 container framing. This baseline is a format calculation. Measurements in `physical.csv` are the actual constrained files. SQLite's host indexes and catalog have their own physical footprint.

## Timing, inference, memory and recovery

- The target's 4,800 held-out C++ projections and reconstructions matched the Python reference within numeric tolerance in each study. The original maximum classifier probability error was `2.22e-16`. Raw input captures, scores, model parameters and compiled workload hash are retained.
- Five 10,000-event pairs had a median p99 of 9,006 ns with capture disabled and 10,007 ns with capture enabled. The ratio of medians was **11.1%**, above the 5% goal. This measures request generation through optional enqueue. It excludes the sleep between observations and storage on the target. The median observed capture throughput including pacing and SSH was 588 observations/s, with zero drops in those runs.
- A separate producer run yielded 40 QNX `/proc/<pid>/vmstat` RSS samples. Maximum sampled workload RSS was 3.457 MB. Samples include shared mappings according to QNX's counter definition. A true kernel high-watermark RSS for the entire service remains unmeasured. [QNX vmstat documentation](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.sys_arch/topic/vmstat.html)
- When the consumer slept for three seconds, the live queue accepted 2,296 observations and explicitly dropped 704 of 3,000. The reserve and overflow behavior also passed its native queue unit test. After a forced writer exit, the reader returned the CRC-validated prefix of 55 records and reported truncation. The test covers process failure. Physical power loss and persistent-device failure remain open.
- The target verified a native IPC round trip, exactly 400 live deliveries with zero source drops, and the equality of sent and received data. The kernel trace has both injected fault markers and kernel message calls. The scheduling probe verified FIFO policy 1 and effective priority 15. The priority-15 sample still missed 597 of 1,000 1 ms periods in emulation. It provides no real-time guarantee.

The [initial inputs and raw results](../../benchmarks/qnx-x86_64) include the target validation transcripts. The [reserve comparison](../../benchmarks/qnx-x86_64-reserve) records the second cohort independently.

A 12,800-observation target run took 2.18 s wall time for projection, reconstruction, CSV parsing and formatting. A raw file copy took 0.03 s. This measures the executable path, including I/O and formatting. It cannot isolate PCA arithmetic. The target rejected an input containing NaN. The complete notes are in `validation/pca-and-scheduling.txt`.

Suspending the native IPC receiver caused the sender to exit with code 4. Restarting the receiver restored a fresh 400-record stream. This verifies the timeout/failure path and a new process instance, without claiming automatic reconnect.

## Reproduction checks

The archived build manifest records QNX ELF interpreters and executable SHA-256 hashes. The kernel artifact can be verified with `gzip -dc benchmarks/qnx-x86_64/validation/trace.kev.gz | shasum -a 256`; its uncompressed digest is in `validation/kernel-trace.txt`. The 32.36-second H.264 demo was decoded end to end. The browser-injected event window 145–149 yielded five raw predictions that matched the replay reference exactly.
