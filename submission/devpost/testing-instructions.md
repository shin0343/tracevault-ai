# Testing TraceVault

Open the [interactive QNX demo](https://tracevault-ai.pages.dev/), select the peak and click **Replay prediction** to verify the recorded prediction. The browser demo uses the checked-in QNX capture.

Use the root README for the host build and UI. Use `docs/qnx/QNX_EVIDENCE.md` to cross-build and run on QNX 8.0.0 x86-64. The verified setup used QCC 12.2.0 and QEMU 11.1.3 with an SDK-generated image.

1. Deploy the binaries and run `sh target-check.sh`. Expect 400 observations with byte-identical native IPC transfer, then a verified archive.
2. Run `sh target-recovery.sh`. Expect explicit incomplete-archive detection and a checked prefix.
3. Start the dashboard with the target SSH alias and the supplied QNX archive. Start capture and inject 2 ms of delay. Inspect a raw event and the file-budget comparison.
4. Follow the [public Codelab](https://shin0343.github.io/tracevault-ai/codelab/) to rerun the policy comparison and replay stored evidence.
