# Risk register

|Risk|Current evidence|Disposition|
|---|---|---|
|Real QNX execution and entitlement|SDP installed, QCC cross-build and QNX 8.0.0 QEMU execution verified|Closed for the tested image. The build recipe requires an assigned SDP license.|
|Target timing shifts|QNX capture p99 10,007 ns vs 9,006 ns off. FIFO priority applied, with period misses observed.|Keep the 11.1% measured overhead visible. Obtain hardware data before an RT claim.|
|Budget split displaces incident evidence|Initial QNX 3,200-byte adaptive policy retained 68/99. On fresh seeds 25% routine reserve retained 99/99 and 270 PC1 records.|Offer and explain the tested 25% setting. High false-positive, repeated-incident and higher-volume behavior need more data.|
|Synthetic workload|Seeded numerical classifier with controlled injected faults|Record exact assumptions and use a production workload before making deployment claims.|
|Whole-file storage and recovery|C++ file includes framing and CRC. SQLite catalog has separate physical sizes. Target process termination returned a checked prefix.|Corrupt media and power-loss durability remain unverified.|
|Publication|Local video, source, codelab and evidence are ready for review.|Owner checks eligibility, authorizes publication and supplies real public URLs.|
