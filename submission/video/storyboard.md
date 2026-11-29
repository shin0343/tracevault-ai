# TraceVault AI demo

The [32-second MP4](TraceVault-QNX-demo.mp4) combines the actual QNX browser session with verified build, IPC and held-out results. Use the accompanying [English captions](TraceVault-QNX.en.srt) when uploading the video. The [uncut browser recording](qnx-demo.webm) shows the live test and its measured latency.

|Time|Screen|Narration|
|---|---|---|
|0–5 s|QNX 8.0.0 target facts, Native IPC round trip|TraceVault collects inference evidence on QNX. The native IPC check delivered 400 observations without drops.|
|5–8 s|Import a checksum-verified archive from the target|Start with a recording produced on our QNX target.|
|8–19 s|Start live capture, inject delay, watch latency|Send a delay request to the QNX workload. The model runs through five consecutive delayed iterations and the console displays measured latencies.|
|19–25 s|Inspect the 3.24 ms raw event and the evidence timeline|Select the original observation. Its inputs and prediction survive. The timeline also shows reconstructed inputs and unavailable payloads.|
|25–32 s|Holdout benchmark on QNX using a 3,200-byte file cap|Giving routine observations a quarter of the budget preserved all 99 raw context records and 270 routine coefficients. The matched ring preserves the same raw records and discards the routine stream.|

The video shows actual QNX OS execution inside an x86-64 QEMU guest. Public upload and URL verification follow owner approval.
