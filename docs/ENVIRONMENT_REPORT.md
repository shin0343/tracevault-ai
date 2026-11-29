# Environment report

|Role|Environment|
|---|---|
|Portable build and browser|Darwin 25.6 arm64, AppleClang 21.0.0, Chrome with Playwright, Python SQLite|
|Cross-build host|Ubuntu 22.04 x86-64 in Lima/QEMU, QNX SDP 8, QCC 12.2.0, CMake 3.31.6, Ninja 1.11.1|
|Target|QNX 8.0.0 x86-64, kernel build 2026/10/30-09:10:05EDT, SDK-generated image, QEMU 11.1.3 TCG, 2 vCPUs, 768 MiB|

The owner deployed a named user non-commercial license and entered credentials directly in the installer. The verified build produced seven ELFs using the QNX dynamic loader. The installed Software Center 2.0.4 Java runtime raised SIGILL in the Linux emulator with its default JIT. Interpreter mode (`JAVA_TOOL_OPTIONS=-Xint`) allowed authenticated installation. The emulator required a direct IFS boot and a legacy virtio NIC for this image. Installation keys, SDK binaries and target images stay on their local systems.

For the exact target release, build variant and results, see [target reproduction](qnx/QNX_EVIDENCE.md) and [target results](evaluation/QNX_REPORT.md).
