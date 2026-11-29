|Risk|Effect|Resolution evidence|
|---|---|---|
|SDP entitlement and supported host unavailable|All on-target gates open|Deploy license on x86 host and retain target logs|
|Timing distributions shift across hardware|Host threshold can miss target incidents|Retrain and evaluate on separate QNX runs|
|Synthetic input workload|Impact on production inference unknown|Integrate an independent producer before a production claim|
|Payload budget excludes catalog|Disk footprint can exceed payload budget|Report physical database bytes separately|

Host follow-up: a native archive independently enforces a complete file-length ceiling. The host SQLite catalog keeps a payload-only allowance. Matched-trigger ring recall exceeded adaptive at the smaller file budget (99/99 vs 97/99). The measured producer p99 ratio exceeded the original 5% goal. Both findings limit submission claims.
