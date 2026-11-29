# QNX technology statement — pending on-device validation

The source separates the inference process, native message sender and collector. src/qnx_stream.cpp uses ChannelCreate, ConnectAttach, MsgSend, MsgReceive and MsgReply to transport versioned telemetry on the same target. The sender sets a deadline on send and reply. Blocking native I/O occurs outside the inference producer thread. src/control.cpp independently measures timer wake-up lateness and can request an explicit FIFO priority.

tools/target-check.sh checks a native round trip, compares the received bytes, and exercises PCA, bounded storage and checksummed readback on the target. The current verified executions are host runs of portable components. Before using this essay for entry, attach the actual QNX version, board or virtual image ID, effective scheduling settings, target build, successful transcript and target footage. The QNX guide is in docs/qnx/QNX_EVIDENCE.md.
