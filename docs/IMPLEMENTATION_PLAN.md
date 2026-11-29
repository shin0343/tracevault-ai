## 23. Phase-Based Implementation Roadmap

현재 계획은 2026년 12월 14일까지 제출 가능한 제품을 완성하는 것이다.

전체 개발 시간 목표는 약 48시간이지만, 이는 초기 계획용 추정치이며 완료 보장이 아니다.

가장 중요한 우선순위는 다음과 같다.

```text
Eligibility
  > Working QNX Implementation
  > Core Technical Differentiation
  > Reproducible Benchmark
  > Reliable Demo
  > Documentation
  > Optional Features
```

핵심 기능을 완성하기 전에 Linux 확장, 복잡한 UI 또는 추가 ML 모델에 과도한 시간을 사용하지 마라.

---

### Phase 0. Strategic Research and QNX Environment Validation

**목표: 프로젝트의 방향, 수상 전략 및 QNX 개발 환경을 확정한다.**

예상 투자: 4시간

목표 일정: 11월 28~29일

#### Tasks

1. 현재 디렉터리와 기존 파일 및 Git 상태를 확인한다.
2. 공식 QNX 해커톤 규칙을 검토한다.
3. 프로젝트 카테고리와 특별상 전략을 검증한다.
4. 유사 제품 및 선행 연구를 조사한다.
5. 기술적 차별화 가설을 정리한다.
6. 현재 Host 환경을 분석한다.
7. QNX SDP 및 Target 접근 가능 여부를 확인한다.
8. 실제 QNX Hello World를 빌드하고 실행한다.
9. 실제 Native IPC 예제를 실행한다.
10. Kernel tracing 가능 여부를 확인한다.
11. SQLite, Compiler, CMake, C++ 및 필요한 의존성을 검증한다.
12. MVP 범위 및 Risk Register를 작성한다.
13. 프로젝트 명세, 아키텍처 및 Agent Harness 문서를 작성한다.
14. 초기 Git checkpoint를 생성한다.

#### Deliverables

- PROJECT_CHARTER.md
- PRODUCT_SPEC.md
- ARCHITECTURE.md
- IMPLEMENTATION_PLAN.md
- RELATED_WORK.md
- RISK_REGISTER.md
- JUDGING_MATRIX.md
- ENVIRONMENT_REPORT.md
- QNX_EVIDENCE.md
- AGENTS.md

#### Acceptance Gate

- 공식 해커톤 규칙과 프로젝트 방향의 정합성 확인.
- QNX 실행 환경의 접근 가능 여부 확인.
- 실제 QNX에서 C++ 프로그램 실행.
- 실제 QNX Native IPC 왕복 통신 성공.
- Kernel tracing 지원 상태 기록.
- 라이선스 및 인증 관련 위험 정리.
- 독립적인 연구 및 개발 범위 확정.

QNX 실행에 실패한 경우 이를 최우선 Blocker로 처리한다.

사용자에게 다음 정보를 제공한다.

- 정확히 무엇이 부족한가?
- 어떤 공식 방법으로 해결할 수 있는가?
- 사용자가 수행해야 할 최소한의 작업은 무엇인가?
- 그동안 진행할 수 있는 플랫폼 독립적인 작업은 무엇인가?

Linux에서만 작동하는 프로그램을 QNX 구현 성공으로 처리하지 않는다.

---

### Phase 1. Portable Core and Bounded Telemetry Ingestion

**목표: TraceVault의 고성능 데이터 수집 기반을 구현한다.**

예상 투자: 6시간

목표 일정: 11월 29일~12월 1일

#### Tasks

1. CMake 기반 Build System을 구성한다.
2. Event Schema와 Serialization 계약을 확정한다.
3. 고정 용량 Ring Buffer를 구현한다.
4. 제한된 Producer/Consumer Queue를 구현한다.
5. 중요 이벤트용 예약 공간을 구현한다.
6. Event Sequence와 Monotonic Timestamp를 관리한다.
7. Queue overflow 및 Drop Counter를 구현한다.
8. 기본 비동기 Worker를 구현한다.
9. QNX Native IPC Transport를 연결한다.
10. Linux 테스트용 Portable Transport를 구현한다.
11. 초기 Microbenchmark를 작성한다.
12. Unit 및 Concurrency Test를 수행한다.

#### Acceptance Gate

- 최대 큐 용량 초과 방지.
- 명시적인 overflow 처리.
- Ring Buffer wraparound 정상 동작.
- 잘못된 Event Schema 처리.
- 종료 및 재시작 시 Deadlock 없음.
- 실제 QNX에서 이벤트 수집 및 전달 성공.
- 메모리 할당 및 처리량의 초기 측정값 확보.
- Critical Reserve가 일반 이벤트로 소진되지 않음.

이 Phase의 결과로 구현된 수집 계층의 성능을 측정하고 기록한다.

---

### Phase 2. Real AI Workload and Fault Injection

**목표: 실제 AI 추론 및 주기적 제어 워크로드를 관측할 수 있도록 한다.**

예상 투자: 4시간

목표 일정: 12월 1~2일

#### Tasks

1. 경량 AI 모델의 학습 데이터와 모델 구조를 정의한다.
2. Python에서 모델을 학습하고 가중치를 저장한다.
3. C++ 추론 구현을 개발한다.
4. Python과 C++ 추론 결과를 비교한다.
5. QNX에서 실제 모델 추론을 실행한다.
6. 주기적 제어 워크로드를 구현한다.
7. Trace ID와 Event ID를 각 실행 단계에 전달한다.
8. 추론 시간 및 제어 지연을 측정한다.
9. 실제 추론 지연 주입 기능을 구현한다.
10. 실제 CPU 경쟁 시나리오를 구현한다.
11. IPC 지연과 Worker Crash 시나리오를 구현한다.
12. 재현 가능한 Scenario Seed를 관리한다.

#### Acceptance Gate

- 실제 QNX에서 ML 모델 추론 성공.
- Python Reference와 C++ 추론 결과 일치.
- 정상 및 장애 실행에서 텔레메트리 수집.
- 최소 세 가지 실제 Fault Injection 성공.
- Fault Ground Truth와 운영 데이터 분리.
- 기록 기능 비활성화 상태의 성능 기준 확보.

실제 모델 추론이 어렵다고 해서 Fake AI 응답으로 대체하지 않는다.

복잡한 모델 대신 더 작은 실제 모델을 선택한다.

---

### Phase 3. PCA Compression and ML-Assisted Evidence Scoring

**목표: 실제 텔레메트리를 대상으로 PCA 압축과 이상 탐지를 구현한다.**

예상 투자: 5시간

목표 일정: 12월 2~4일

#### Tasks

1. 실제 정상 실행 데이터 수집.
2. Feature Engineering 및 Feature Schema 확정.
3. Training, Calibration, Evaluation Dataset 분리.
4. Standardization 및 PCA 모델 학습.
5. Reduced Dimension 비교.
6. Reconstruction Error 분포 분석.
7. 이상 탐지 임계값 Calibration.
8. PCA 모델 Artifact 생성.
9. C++ Projection 및 Reconstruction 구현.
10. QNX에서 실제 PCA 연산 실행.
11. Python과 C++ 결과 교차 검증.
12. PCA 처리량 및 CPU 비용 측정.
13. PCA 이상 탐지 Precision/Recall 측정.
14. 가능하면 T² Score의 추가 가치 검증.

#### Acceptance Gate

- 실제 정상 실행 데이터로 학습된 모델 확보.
- 실제 QNX에서 PCA Projection 및 Reconstruction 성공.
- 모델 버전 및 Feature Schema 검증.
- 이상 점수의 정상 및 장애 데이터 차이 측정.
- 모델 및 임계값 설정 과정 재현 가능.
- PCA 오버헤드 실측 확보.
- NaN 및 Inf 입력의 안전한 처리.
- 손실 압축의 한계 문서화.

PCA가 실측에서 기대만큼 이상 탐지를 수행하지 못하면 이를 숨기지 않는다.

Feature Engineering, 모델 차원 또는 Calibration 전략을 재검토하고, 시스템 규칙 기반 보호를 유지한다.

---

### Phase 4. Evidence-Aware Adaptive Retention

**목표: 프로젝트의 핵심 차별화 기술을 완성한다.**

예상 투자: 7시간

목표 일정: 12월 4~6일

#### Tasks

1. Hard Protection Policy를 구현한다.
2. PCA 기반 이상 점수를 통합한다.
3. 증거 중요도 모델을 구현한다.
4. Raw/PCA 저장 모드를 연결한다.
5. 사고 Trigger를 구현한다.
6. 사고 이전 원본 Ring Buffer 구간을 보호한다.
7. 사고 이후 데이터 수집을 구현한다.
8. Incident Manifest를 생성한다.
9. Trace 관계에 따른 관련 이벤트 보존을 구현한다.
10. 중복 및 연속 사고의 저장 정책을 처리한다.
11. 자원 압박 상태에서의 Retention Policy를 구현한다.
12. 일반 데이터 축소 및 Load Shedding을 구현한다.
13. 데이터 누락과 증거 완전성을 기록한다.
14. 초기 Baseline 비교를 수행한다.
15. 정책별 부작용을 분석한다.

#### Acceptance Gate

- 정상 수치 데이터의 PCA 압축 저장 성공.
- 중요 이벤트의 원본 우선 보존 성공.
- 사고 이전 및 이후 데이터 수집 성공.
- 동일 저장 예산 아래 적응형 정책 실행.
- Ring Buffer 재사용 시 중요 증거가 예기치 않게 손실되지 않음.
- 연속 사고와 저장 공간 고갈 상황의 정의된 동작 검증.
- 실제 데이터 손실이 발생하면 정확한 Loss Record 생성.
- Triggered Ring Buffer 및 Anomaly-Aware Baseline과 초기 비교 수행.

단순 비교군에만 우위가 있고 강력한 비교군에 우위가 없다면 경쟁력이 확보되었다고 결론 내리지 않는다.

실험을 바탕으로 차별화 기능을 수정하거나 기술적 주장의 범위를 조정한다.

---

### Phase 5. Storage Engine, Recovery and Resource Isolation

**목표: 실제 사용할 수 있는 AI 데이터 인프라 수준으로 안정성을 높인다.**

예상 투자: 5시간

목표 일정: 12월 6~8일

#### Tasks

1. SQLite 또는 검증된 저장 구조를 통합한다.
2. Event, Incident, Model Version, Loss Record Schema를 구현한다.
3. 시간 및 사고 ID 인덱스를 구축한다.
4. 비동기 Batch Write를 구현한다.
5. 실제 메모리 및 디스크 사용량을 추적한다.
6. Crash Recovery 메커니즘을 구현한다.
7. Checksum 및 일관성 검증을 추가한다.
8. 프로세스 종료 중 쓰기 장애를 테스트한다.
9. Storage Budget 및 Disk Pressure를 테스트한다.
10. QNX 우선순위 설정과 작업 분리를 검증한다.
11. 가능한 경우 실제 Kernel Trace를 통합한다.
12. CPU 및 I/O 부하에서 실시간 작업 영향을 측정한다.

#### Acceptance Gate

- 저장 엔진 재시작 후 정상적으로 데이터 조회 가능.
- 손상된 데이터의 명시적인 탐지.
- 정상적인 경우 메모리 및 저장 예산 준수.
- 과부하 상태에서 정의된 Backpressure 동작.
- 실제 AI 추론이 Storage Writer를 동기적으로 기다리지 않음.
- QNX의 실제 우선순위 및 IPC 사용 증거 확보.
- 지원되는 장애 범위의 Recovery Test 통과.
- 데이터 무결성 한계 문서화.

---

### Phase 6. Benchmark Engineering and Performance Optimization

**목표: 프로젝트의 기술적 가치를 정량적으로 입증한다.**

예상 투자: 7시간

목표 일정: 12월 8~10일

#### Tasks

1. 전체 Baseline을 동일 인터페이스로 통합한다.
2. 실험 구성 및 측정 조건을 고정한다.
3. Smoke Benchmark를 실행한다.
4. 성능 측정 오류 및 편향을 수정한다.
5. 초기 Standard Benchmark를 실행한다.
6. 실제 병목을 Profiling한다.
7. 가장 중요한 병목을 우선 최적화한다.
8. Ablation Study를 실행한다.
9. 저장 예산별 비교 실험을 실행한다.
10. 장애 유형별 결과를 분석한다.
11. p99 추론 및 제어 지연을 분석한다.
12. Working Memory 및 디스크 비용을 분석한다.
13. 성능 최적화 전후 결과를 비교한다.
14. Full Benchmark를 실행한다.
15. Research-style Evaluation Report를 작성한다.

#### Optimization Candidates

측정 결과에 따라 다음을 검토한다.

- Preallocation
- Allocation reduction
- Batch ingestion
- Batch storage writes
- Cache-friendly data layout
- Reduced serialization cost
- PCA computation optimization
- Queue contention reduction
- Cache line alignment
- Efficient feature processing
- Reduced redundant copies

실제 병목이 확인되지 않은 영역의 불필요한 최적화를 금지한다.

#### Acceptance Gate

- 실제 QNX Benchmark Result 확보.
- 강력한 비교군과의 공정한 비교 수행.
- 최소 핵심 Ablation Study 완료.
- 압축률 및 전체 저장 비용 모두 측정.
- Critical Evidence Recall 측정.
- Inference p99 Overhead 측정.
- Peak RSS 및 처리량 측정.
- 원본 결과 및 실험 Manifest 저장.
- 성능 목표 달성 여부와 실패 사유 기록.
- 모든 최종 기술 주장에 대한 검증 근거 확보.

실험 시간 부족 시 부차적인 실험 조합을 줄이되 실제 QNX 실행, 강한 비교군 및 주요 지표를 제거하지 않는다.

---

### Phase 7. Product Experience and Live Incident Demo

**목표: 심사위원이 직관적으로 이해할 수 있는 완성된 제품 경험을 구현한다.**

예상 투자: 5시간

목표 일정: 12월 10~12일

#### Tasks

1. CLI 명령어를 정리한다.
2. 실제 Backend API를 연결한다.
3. Live Dashboard를 개발한다.
4. Fault Injection UI를 구현한다.
5. Incident Timeline을 구현한다.
6. 원본 및 PCA 복원 텔레메트리 비교를 구현한다.
7. 증거 완전성 및 누락 표시를 구현한다.
8. Benchmark Comparison 화면을 구현한다.
9. 지원되는 Incident Replay를 통합한다.
10. 실제 QNX 환경에서 End-to-end Demo를 수행한다.
11. Dashboard 연결이 끊긴 상황을 테스트한다.
12. 최종 UI/UX 개선 및 결함 수정을 수행한다.

#### Demo Flow

다음 사용자 여정을 완성한다.

```text
Launch QNX Target
        ↓
Start actual AI inference workload
        ↓
Observe live telemetry
        ↓
Show normal telemetry compression
        ↓
Inject a real controlled fault
        ↓
Detect abnormal behavior
        ↓
Preserve relevant raw evidence
        ↓
Inspect incident timeline
        ↓
Compare retention policies
        ↓
Replay supported incident
        ↓
Inspect measured benchmark results
```

#### Acceptance Gate

- 가짜 데이터 없이 실제 Target 상태가 표시됨.
- 장애를 주입하면 실제 실행 경로에 변화가 발생함.
- 사고가 감지되면 실제 저장 결과가 생성됨.
- 심사위원이 일반 데이터와 중요 증거의 차이를 이해할 수 있음.
- 원본과 손실 압축 표현이 명확하게 구분됨.
- 저장된 사고를 검색하고 지원되는 재현을 실행할 수 있음.
- 실측 Benchmark 결과를 확인할 수 있음.
- 3분 이내 데모 진행이 가능함.

---

### Phase 8. Award-Ready Release and Submission Package

**목표: QNX 해커톤 심사에 바로 제출할 수 있는 릴리스 후보를 완성한다.**

예상 투자: 5시간

목표 일정: 12월 12~14일

#### Tasks

1. 전체 기능 및 테스트 재검증.
2. 보안 및 라이선스 검토.
3. 새 환경에서 재현 가능한 빌드 절차 검토.
4. README 작성.
5. QNX Build Guide 작성.
6. Architecture Diagram 작성.
7. Benchmark Report 최종화.
8. QNX-specific Technologies 문서 작성.
9. Codelab 작성 및 실제 검증.
10. 영어 Devpost 제출문 작성.
11. 데모 영상 Storyboard 작성.
12. 영어 Narration Script 작성.
13. 제출용 Screenshot 생성.
14. 프로젝트 Thumbnail 및 Branding Asset 준비.
15. Claim Ledger와 모든 제출 자료 대조.
16. 모의 심사 및 Red Team Review.
17. Release Candidate 생성.
18. 사용자 최종 검토 및 외부 게시 준비.

#### Acceptance Gate

- 제출 필수 규칙 충족.
- 실제 QNX 실행 증거 존재.
- 공개 가능한 전체 소스코드 확보.
- 오픈소스 라이선스 및 Third-party Notice 확보.
- 재현 가능한 Build and Run Instructions.
- 실제 성능 수치 및 원본 실험 데이터.
- 영어 README와 Devpost 설명.
- 3분 미만 데모 영상 제작 자료.
- 별도 공개 Codelab 페이지 준비.
- 알려진 제한사항 명시.
- 심사 기간 유지 계획.
- 사용자 게시 및 최종 제출 승인.

---

### Phase 9. Post-Hackathon AI Infrastructure Expansion

이 단계는 해커톤 제출을 완료한 이후 별도로 진행한다.

다음 기능을 중심으로 AI Infrastructure 취업 포트폴리오를 확장한다.

1. Linux Adapter 완성.
2. 실제 vLLM 서버 Metrics 연동.
3. TTFT, TPOT, Queue Time, KV Cache Metrics 수집.
4. Prometheus Exporter.
5. OpenTelemetry Integration.
6. NVIDIA DCGM Metrics 연동.
7. 실제 추론 서버의 부하 및 장애 실험.
8. Edge 및 Cloud 환경의 성능 비교.
9. 컨테이너 기반 재현 환경.
10. 필요시 GPU 기반 가속 실험.

해커톤 제출 버전과 이후 확장 버전을 별도 Tag 또는 Branch로 관리한다.

해커톤 제출 마감 이후의 코드를 대회 기간에 완료한 것처럼 주장하지 않는다.

---
