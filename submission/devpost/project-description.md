# TraceVault AI

A sensor can drift even while a classifier is responding on time. TraceVault records a compact representation of routine inputs and keeps the original readings around unusual latency or sensor behavior. The incident console lets a developer inject a real delay, inspect retained evidence and see precisely which payloads were lost.

In three synthetic host drift experiments the adaptive policy retained all 33 labeled context records within a 3,200-byte payload allowance. A latency-triggered ring retained none. The same ring recovered all expected records for delay and compute faults. Reproduction commands and raw inputs accompany the repository.

Category: Developer Tooling & Host Tools. Before publication, add verified QNX target details, target footage, repository and codelab URLs. Current experimental results are from macOS arm64.

A stricter comparison uses an equally informed ring and complete C++ archive bytes. At 3,200 bytes per file, the adaptive recorder kept 97/99 incident-context records and 549 routine sensor coefficients across nine fault runs. The matched ring kept 99/99 original context records and discarded routine observations. This trade-off is visible in the published experiment. The live console and its screen recording currently demonstrate the host workflow.
