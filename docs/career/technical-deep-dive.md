# Systems interview notes

Explain the single writer per cursor and why publishing the producer index needs release/acquire. Describe when a nonblocking enqueue drops an event, where the critical reserve ends, and which fields disappear when the payload budget is exhausted. Reproduce one classifier prediction from stored inputs.

For a resume: Implemented and tested a C++20 inference telemetry producer with a fixed 256-slot SPSC queue and 16 reserved slots. Evaluated five evidence-retention policies against identical traces at two payload budgets, with raw source captures and a calibrated held-out comparison.

한국어 설명: 입력 생성 스레드는 파일 쓰기 완료를 기다리지 않는다. 일반 이벤트가 240슬롯을 점유하면 큐가 해당 입력을 거절하고 손실 카운터를 올린다. 소비자가 슬롯을 비운 뒤에야 생산자가 그 슬롯을 재사용한다. 큐의 메모리 상한과 SQLite의 실제 디스크 사용량은 따로 측정해야 한다.

At interview, disclose AI-assisted coding and explain the owner's actual design and validation work. The next portfolio expansion after submission is a Linux producer for measured TTFT and queue pressure from a real inference server; the current synthetic workload cannot establish GPU-serving overhead.
