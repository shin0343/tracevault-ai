# Independent engineering review

An internal AI-assisted review of revision `41ee29b` on Darwin arm64. The reviewer reran the queue, vault and projection CTest targets (3/3 passed), recomputed aggregates from the calibrated results CSV and exercised two edge cases against a temporary database. No external judge participated.

| Perspective | Evidence | Gate or next discriminating test |
|---|---|---|
| QNX systems | Source contains a versioned native message exchange, a sender timeout and a round-trip probe. The target harness compares sent and received capture files. | Obtain an SDP 8 build log and target transcript. Include PCA parity, receiver failure, scheduling behavior and a real trace capture. Checking whether tracelogger exists only establishes tool availability. |
| AI infrastructure | Fixed-size SPSC queue with an explicit reserve and a separate writer thread. Held-out normal workload capture p99 was 167, 208 and 125 ns compared with 83, 84 and 125 ns with capture disabled. | Three short paced runs give limited precision. The timed operation ends at enqueue and excludes retention and SQLite. Test a sustained pipeline, slow storage, queue drops and deadline misses on target. |
| Research | At a 3,200-byte payload allowance, adaptive recovered 99/99 raw context events across three seeds and three injected faults. The latency ring recovered 66/99. Both retained all delay and compute contexts. The drift scenario explains the entire difference. | The workload deliberately perturbs correlation between two channels, which suits the PCA detector. Compare a ring driven by the same latency and residual triggers, then vary fault position, direction, duration, and incidents per run. The existing experiment cannot attribute the recall difference to adaptive budget allocation. |
| Developer experience | A real browser action injects delay into the running host workload. The console exposes event IDs and fidelity tiers. | The default workflow saves the full CSV before running the retention policy. Local disk use includes both files. A decisive demo would replay one genuine QNX capture, show evidence gaps, and compare equal physical footprints. |
| Integrity and loss accounting | Raw-payload checksum faults are covered by the unit suite. In a separate two-row test with IDs 0 and 2, the reader returned both rows with no loss notice for ID 1. Changing event 2's timestamp to 98765 in SQLite also passed its payload checksum. | Persist source gaps and producer totals, and specify which metadata corruption can be detected. Exercise process interruption during publication and power-loss assumptions separately. |

With the 1,600-byte allowance, adaptive retained 97/99 incident-context events. At the 3,200-byte allowance every adaptive database measured 24,576 bytes. SQLite metadata and per-event records dominate this small workload. Raw recall counts on normal runs have a zero incident denominator; adaptive still retained 7, 31 and 14 raw samples on the three normal runs at the larger budget. These are costs incurred by the policy.

The host tests establish a reproducible engineering prototype. On-target execution, budgets covering total durable storage, and the incremental value over an equally informed triggered ring remain the most important open questions for judges.

Follow-up to revision 41ee29b: schema 2 checksums the event ID, timestamp, trigger and tier together with its payload. New snapshots store contiguous missing source ID ranges and optionally use the producer count to detect trailing loss. The live recorder streams rows directly into SQLite staging. Historical benchmark and browser results above describe the reviewed revision.

## Target follow-up

The project now runs on QNX 8.0.0 in QEMU. The cross-build SHA list, IPC transfer, blocked-receiver failure, process interruption, FIFO policy and kernel markers are recorded together under `benchmarks/qnx-x86_64/validation`. Byte counts refer to complete native archive files. The 25% routine option was evaluated on a fresh seed cohort after the initial 50% policy lost context. It recovered the same raw context as the matched-trigger ring and also kept routine coefficients.

Review limits remain concrete. The QEMU p99 overhead exceeded the 5% goal. The FIFO sample had deadline misses. Phase 5 claims process-crash recovery only, and Phase 6 reports sampled producer RSS. The browser uses an explicit localhost binding and issues a fixed delay command to the QNX child process. Local release review remains distinct from external publication and owner signoff.
