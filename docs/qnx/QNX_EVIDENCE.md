# QNX 8 target evidence

Gate open. Source-level implementation consists of a parent/child round trip in src/ipc_probe.cpp and a separate CSV sender/receiver in src/qnx_stream.cpp. Blocking MsgSend runs outside the inference producer. Receiver checks packet length and schema version and acknowledges after flushing its output. Deadline bounds sender waits. Host dashboard currently launches a local workload.

On an entitled Linux SDK host source the installed SDP environment, then run from the repository root:

```sh
cmake -S . -B build-qnx -DCMAKE_TOOLCHAIN_FILE=cmake/qnx8-aarch64.cmake -DCMAKE_BUILD_TYPE=Release
cmake --build build-qnx --parallel
```

For the official x86-64 QEMU image, use a separate build directory and select the x86-64 toolchain:

```sh
cmake -S . -B build-qnx-x86 -DCMAKE_TOOLCHAIN_FILE=cmake/qnx8-x86_64.cmake -DCMAKE_BUILD_TYPE=Release
cmake --build build-qnx-x86 --parallel
```

QNX Software Center provides the image under package ID `com.qnx.qnx800.quickstart.qemu`. Follow the [QEMU quick-start guide](https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.target_images/topic/qsti_qemu/getting_started.html) to unpack and launch it. Select the same architecture for the executables and target. The x86-64 toolchain configuration awaits testing with the installed SDP.

Copy workload, project, queue_test, ipc_probe, qnx_stream and tools/target-check.sh into one directory on the corresponding QNX 8 target. Run `sh target-check.sh` there. Save stdout, stderr, exact SDP build and target/image identification. The probe checks a versioned round trip, FIFO behavior and identical received bytes. The workload output and IPC stream may also be connected with a pipe. The check uses a file to allow byte comparison. A reported tracelogger executable only demonstrates installation. Capture real kernel events and inspect scheduling before claiming tracing or priority isolation.

Start with the [license request](https://www.qnx.com/getqnx), assign the entitlement to your account and follow the [supported host guide](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.qnxsdp.quickstart/topic/install_host.html). This Apple Silicon macOS system is outside the supported SDP host list. Never include entitlement files in evidence.

Include the archive binary with the other target executables. The harness now projects the received CSV and round-trips a complete byte-capped archive. Its fixed test parameters only exercise the binary. Train and calibrate against independent normal target runs for benchmark evidence. An alternative route after entitlement is the [QNX Developer Desktop](https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.qdd/topic/about.html), which supports native compilation in the QEMU or Raspberry Pi quick-start image.

To inspect a returned incident.tv file on the host, first build archive and workload in the same build directory. Start the dashboard with the optional --archive argument:

```sh
python3 tools/dashboard.py build/workload benchmarks/live/model.json runs/demo --archive /path/to/incident.tv
```

The importer verifies all record checksums and the closing accounting record before showing data. The inspector displays original durations for raw events and reconstructed sensor inputs for PC1. The file identifies source losses and policy discards in aggregate. Device identity must come from a separate target transcript; the UI labels the source as an imported archive.

Also copy the control binary. It measures wake-up lateness against absolute monotonic deadlines. The target harness records an idle sample and a concurrent producer sample and reports the effective scheduling policy and priority. To verify an authorized FIFO priority explicitly, run control with an additional numeric priority argument and retain its output. Failure to apply a requested priority is reported and terminates the run.
