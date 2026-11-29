# QNX 8 target evidence

Verified on QNX 8.0.0 x86-64, kernel build `2026/10/30-09:10:05EDT`, in QEMU 11.1.3 with two virtual CPUs and 768 MiB RAM. The Release build used QCC 12.2.0 (`gcc_ntox86_64`), CMake 3.31.6 and Ninja 1.11.1 on an Ubuntu 22.04 x86-64 guest. The emulator itself ran on an Apple Silicon Mac. The evidence supports function and emulated measurements. Physical-device timing remains open.

## Build and boot

Deploy a valid QNX SDP 8 license through [myQNX](https://www.qnx.com/getqnx) and install the SDK using the [supported host guide](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.qnxsdp.quickstart/topic/install_host.html). On the SDK host, build TraceVault:

```sh
source ~/qnx800/qnxsdp-env.sh
cmake -S . -B build-qnx-x86 -DCMAKE_TOOLCHAIN_FILE=cmake/qnx8-x86_64.cmake -DCMAKE_BUILD_TYPE=Release
cmake --build build-qnx-x86 --parallel
```

For an AArch64 QNX target, use `cmake/qnx8-aarch64.cmake` in a separate build directory. The evidence in this repository covers x86-64.

Use an existing x86-64 QNX 8 target, the [official QEMU quick-start image](https://www.qnx.com/developers/docs/qnxeverywhere/com.qnx.doc.target_images/topic/qsti_qemu/getting_started.html), or generate a fresh lab image using the `mkqnximage` from your licensed SDK. Run in a separate directory, using an existing public SSH key:

```sh
mkqnximage --type=qemu --arch=x86_64 --graphics=no --hostname=tracevault \
  --ssh-ident="$HOME/.ssh/id_ed25519.pub" --build
qemu-system-x86_64 -machine pc -accel tcg,thread=multi -cpu max -smp 2 -m 768 \
  -kernel output/ifs.bin -drive file=output/disk-qemu,if=ide,format=raw \
  -object rng-random,filename=/dev/urandom,id=rng0 -device virtio-rng-pci,rng=rng0 \
  -netdev user,id=tvnet,hostfwd=tcp:127.0.0.1:55224-:22 \
  -device virtio-net-pci,netdev=tvnet,disable-modern=on -nographic
```

This lab image uses a loopback-only SSH forward. Keep its disk, keys and SDK installation local. The recipe follows the SDK [image builder](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/m/mkqnximage.html). On this Mac, loading the IFS directly and selecting legacy virtio networking gave a working boot and SSH link.

## On-target checks

Copy `workload`, `project`, `queue_test`, `ipc_probe`, `qnx_stream`, `archive`, `control` and the two target scripts to `/data/tracevault` on the target. For a different target directory, use `--remote` with the benchmark or `--remote-dir` with the dashboard. Invoke `sh target-check.sh` and `sh target-recovery.sh` there. The former checks the FIFO reserve, native IPC event transfer while the producer runs, count and byte consistency, native PCA projection and complete archive readback. The latter kills a writer and verifies that the reader reports truncation and returns an intact prefix.

For a kernel capture, start `tracelogger -s 4 -F2 -f /tmp/tracevault.kev` in a root target shell, then run `TRACEVAULT_CASE=delay TRACEVAULT_TRACE=1 sh target-check.sh`. Use `traceprinter -f tracevault.kev` on the SDK host. The saved excerpt includes the user markers `begin id=200` and `end id=205`, and native message calls. The markers link QNX kernel tracing and CSV sample IDs. The trace excerpt contains system-wide IPC calls and does not assign each call to a particular sample. [TraceEvent reference](https://www.qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.lib_ref/topic/t/traceevent.html)

Run `./control 1000 1000 15` as an authorized target user to request priority 15 and report the effective scheduling policy. The emulated timer ran and showed lateness. A real-time guarantee requires suitable hardware and a controlled workload.

## Benchmarks and browser demo

Configure an SSH alias for the target. Run the benchmark orchestrator from the host:

```sh
python3 tools/qnx-evaluate.py tracevault-qnx runs/qnx-baseline --compiler 'QCC 12.2.0 gcc_ntox86_64'
python3 tools/qnx-evaluate.py tracevault-qnx runs/qnx-reserve --compiler 'QCC 12.2.0 gcc_ntox86_64' \
  --seed 51 52 53 --reserve-ablation --skip-latency
```

Build the host binaries as described in the README. Start the browser demo with the target SSH alias. The supplied archive was produced by the verified QNX IPC run.

```sh
python3 tools/dashboard.py build/workload benchmarks/qnx-x86_64/model.json runs/qnx-demo \
  --target tracevault-qnx --archive submission/video/qnx-delay.tv
```

The console will show its live source as QNX. The `Inject 2 ms delay` action sends a fixed command through the active SSH session to the target process. The browser service and SQLite catalog run on the host. The standalone, byte-capped C++ archive and the kernel capture run on QNX.
