## 2. 공식 해커톤 규칙 및 수상 전략

### 2.1 공식 정보

아래 공식 자료를 작업 시작 시 직접 확인하라.

- https://qnx.devpost.com/
- https://qnx.devpost.com/rules
- https://qnx.devpost.com/resources
- https://qnx.devpost.com/updates
- https://www.qnx.com/developers/docs/8.0/
- https://qnx.software/en/developers/get-started/qnx-everywhere
- https://learning.qnx.com/
- https://oss.qnx.com/

공식 규칙이 변경되었거나 이 프롬프트와 충돌한다면 공식 규칙을 우선하고 변경 사항을 문서화하라.

현재 계획에 사용되는 일정은 다음과 같다.

- Registration and Submission: November 2 – December 15, 2026
- Official Deadline: December 15, 2026, 2:00 PM ET / 11:00 AM PT
- Internal Submission Target: December 14, 2026, 6:00 PM PT
- Judging Period: January 15–29, 2027
- Winners Announcement: Around February 4, 2027

### 2.2 상금 및 수상 우선순위

- Grand Prize: $10,000
- Best of Developer Tooling & Host Tools: $4,000
- Developer Tooling & Host Tools Runner-Up: $2,000
- Best use of QNX-specific Technologies: $3,500
- Best Codelab / Tutorial: $3,500
- Honorable Mention: $1,000
- Community Choice: 별도 비현금 수상

최종 수상 전략은 Grand Prize를 노리되 카테고리 입상 및 특별상 후보 자격까지 확보하는 것이다.

동시 수상 가능 범위는 공식 규칙에서 다시 확인하라.

### 2.3 심사 기준

공식 심사 기준은 네 가지이며 동일 비중이다.

1. Technological Implementation
2. Design
3. Potential Impact
4. Innovation & AI Creativity

구현 이전에 다음 문서를 작성하라.

`docs/strategy/JUDGING_MATRIX.md`

각 심사 항목에 대해 다음을 작성한다.

- 심사위원이 평가하는 핵심 질문
- 우리가 구현할 대응 기능
- 해당 기능의 소스코드 위치
- 테스트 및 벤치마크 증거
- 데모 영상에서 보여줄 장면
- 현재 구현 상태
- 현재 확인되지 않은 주장
- 경쟁작 대비 잠재적 약점
- 개선 우선순위

이 문서를 각 Phase 종료 후 실제 결과에 맞게 갱신하라.

### 2.4 수상 전략의 핵심

다음 조건을 모두 충족하는 것을 목표로 한다.

**A. QNX를 사용해야 하는 이유가 명확해야 한다.**

단순 POSIX 애플리케이션 포팅이 아니라 QNX의 Native Message Passing, Microkernel Architecture, Priority Scheduling, Timer Services, Kernel Event Tracing 등을 실질적으로 활용해야 한다.

**B. AI가 실제로 기술적 가치를 만들어야 한다.**

학습된 PCA 모델을 이용해 수치형 텔레메트리를 압축하고 이상 패턴을 감지하며, 원본으로 보존해야 할 데이터를 식별한다.

**C. 정량적인 우위가 존재해야 한다.**

동일한 저장 및 메모리 예산에서 기존 기록·압축 정책보다 중요한 장애 증거를 더 많이 보존하거나, 동등한 진단 품질을 더 적은 자원으로 달성하는지를 검증한다.

**D. 시스템 엔지니어링의 깊이가 있어야 한다.**

고정 크기 버퍼, 동시성 처리, 자원 제한, 비동기 기록, 장애 복구, 데이터 무결성 및 p99 지연시간을 다룬다.

**E. 데모가 직관적이어야 한다.**

심사위원이 30초 이내에 문제를 이해하고, 90초 이내에 제품이 어떻게 문제를 해결하는지 확인할 수 있어야 한다.

**F. 다른 QNX 개발자가 실제로 사용할 수 있어야 한다.**

재현 가능한 CLI, SDK, 통합 예제 및 영어 Codelab을 제공한다.

---

|Criterion|Evidence today|Demo scene|Highest remaining weakness|
|---|---|---|---|
|Technological implementation|src/queue.hpp, src/archive.cpp, tests/test_archive.py; bounded complete file size and interrupted writer test|Inspect checksum-validated records after capture|Run native IPC, trace and scheduling checks on the target|
|Design|tools/viewer.html, tools/verify_demo.py, submission/video/host-demo.webm|Select a trigger and compare its exact inputs to a reconstructed observation|Verify the judge workflow against a physical or virtual QNX device|
|Potential impact|benchmarks/calibrated/physical.csv, docs/codelab/README.md|Show explicit loss at a small budget|Synthetic classifier workload and no independent developer study|
|Innovation & AI creativity|Matched-trigger ablation and projection parity test|Inspect drift invisible to the latency ring|Matched ring ties or beats adaptive on raw recall; quantify value of routine reconstruction|

## QNX target follow-up

|Criterion|Verified evidence|Remaining weakness|
|---|---|---|
|Technological implementation|Seven QCC Release executables, native IPC, queued backpressure, fault markers in `tracelogger` output, validated prefix after writer termination|QEMU and isolated scenarios leave hardware latency and power-loss durability untested.|
|Design|Real QNX workload injection through the browser, native archive import, keyboard timeline and 32-second demo|Grant reviewers public access after the owner authorizes publication.|
|Potential impact|At 3,200 total file bytes, 25% routine allocation preserved matched-ring raw recall and 270 routine coefficients on fresh seeds.|The workload is synthetic and sample rates are paced.|
|Innovation and AI creativity|Model calibrated on distinct QNX runs, native PCA results verified against Python, controlled reserve ablation|The matched triggered ring also retains all incident context. The incremental benefit observed is routine context.|
