# TraceVault AI

Preserve the sensor readings around an inference failure within a telemetry payload budget. A C++ producer executes a trained logistic classifier. A host tool fits PCA on a separate normal capture and decides which events retain their original inputs. A developer can inspect the saved timeline and replay a prediction.

[Open the interactive QNX demo](https://tracevault-ai.pages.dev/) to inspect a recorded 4.97 ms spike, replay the classifier prediction, and compare archive policies. The page runs in your browser.

![Measured host incident and its retained evidence](submission/video/host-example.png)

## Try the host demo

Requires CMake 3.16+, a C++20 compiler, POSIX threads and Python 3.9+ with SQLite.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
ctest --test-dir build --output-on-failure
python3 tools/dashboard.py build/workload benchmarks/live/model.json runs/demo
```

Open http://127.0.0.1:8877, start a capture, then inject a delay. The panel plots measured latencies. After the 1,500th event, inspect trigger records and compare raw, reconstructed and missing payloads. Each live session streams into a SQLite snapshot under runs/demo. Model thresholds in this quickstart were learned on a Mac; calibrate on the target before using them for diagnosis.

[Interactive QNX codelab](https://shin0343.github.io/tracevault-ai/codelab/) · [Host benchmark](docs/evaluation/CLAIM_LEDGER.md) · [QNX build and target check](docs/qnx/QNX_EVIDENCE.md) · [Phase status](docs/STATUS.md)

To inspect a native recording, use the same dashboard command with --archive followed by the returned .tv path. For a comparison with complete file-length ceilings, run tools/archive_benchmark.py against build/archive. The [21-second host recording](submission/video/host-demo.webm) shows the current live demo.

## Verified on QNX 8

The x86-64 QNX 8.0.0 QEMU run passed the native IPC, overflow, recovery and archive readback checks. The [QNX target guide](docs/qnx/QNX_EVIDENCE.md) reproduces the build, image launch and on-device checks. The [96.8-second English demo](submission/video/TraceVault-QNX-judge.mp4) shows a real delay injected on QNX and the measured archive trade-off. See the [target evaluation](docs/evaluation/QNX_REPORT.md) for the storage trade-off and the measured latency limits.

The public explorer reads a JSON export of the committed QNX archive and the separate nine-run holdout. Regenerate it after building the host archive reader with `python3 tools/export_demo.py build/archive > docs/demo/recording.json`.
