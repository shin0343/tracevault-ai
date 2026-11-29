# QNX technologies in TraceVault AI

TraceVault runs its classifier and a versioned telemetry transport on QNX 8.0.0 x86-64. The sender uses `ConnectAttach`, `MsgSend` and a monotonic `TimerTimeout`. The collector uses `ChannelCreate`, `MsgReceive` and `MsgReply`, and the inference thread publishes through a bounded queue. The transport delivered 400 observations with byte equality. Suspending the receiver exercised the sender timeout, and a fresh receiver restored collection.

QNX `TraceEvent` inserts workload markers carrying sample IDs. The verified `tracelogger` output records both boundaries of the delay episode and native message calls. The independent control process requested and observed FIFO priority 15. The QEMU run still had period misses, which is reflected in the evaluation.

The reproduction uses an SDP-generated QEMU image, QCC 12.2.0 and the x86-64 target variant. See `docs/qnx/QNX_EVIDENCE.md` and `benchmarks/qnx-x86_64/validation/` for build and target proof.
