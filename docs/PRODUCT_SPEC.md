## 3. 제품의 문제 정의

AI 모델이 탑재된 로봇, 자동차, 산업용 장비 및 Edge AI 시스템은 지속적으로 많은 운영 데이터를 생성한다.

- 센서 입력
- 모델 추론 요청 및 응답
- CPU 사용량
- 메모리 사용량
- IPC 지연시간
- 스케줄링 지연
- 스레드 실행 상태
- 처리량
- 오류 및 장애 이벤트
- 제어 명령
- 시스템 상태 변경

제한된 자원을 가진 임베디드 시스템에서 이 모든 정보를 원본 상태로 무한정 저장하는 것은 불가능하다.

관측 시스템 자체의 CPU 사용, 메모리 소비 및 디스크 I/O가 AI 추론과 실시간 제어의 성능을 저하시킬 수도 있다.

반대로 고정 샘플링이나 지나치게 공격적인 압축을 적용하면 장애 분석에 가장 중요한 정보가 손실될 수 있다.

따라서 TraceVault AI가 해결하는 문제는 다음과 같다.

**How can AI infrastructure retain diagnostically valuable evidence within strict resource budgets while minimizing interference with inference and real-time workloads?**

이 문제에 대한 제품의 답은 다음과 같다.

- 정상적인 수치 텔레메트리는 손실 허용 압축을 적용한다.
- 장애와 관련된 중요한 증거는 원본으로 보존하도록 우선 처리한다.
- 모든 데이터에 동일한 저장 정책을 적용하지 않는다.
- 관측 시스템 자체의 자원 사용량을 제한한다.
- 사고 발생 시 센서, AI, IPC, 스케줄러 및 제어 이벤트를 연결한다.
- 저장된 정보를 검색하고 분석하며 지원되는 장애 시나리오를 재현한다.

TraceVault AI는 단순 로그 저장기나 벡터 데이터베이스가 아니다.

**Resource-bounded, evidence-aware, multi-fidelity telemetry infrastructure for AI systems**다.

---
## 6. 제품 요구사항 및 우선순위

### P0 — 해커톤 제출 필수 기능

- 실제 QNX 8.0에서 C++ Core Engine 실행
- 실제 QNX Native IPC를 통한 이벤트 수집
- 경량 ML 모델의 실제 추론
- AI 추론 및 시스템 텔레메트리 수집
- 고정 용량 원본 링 버퍼
- 오프라인 학습된 PCA 모델의 C++ 추론
- PCA 재구성 오차 기반 이상 점수
- 시스템 규칙 기반 중요 이벤트 보호
- 원본 및 PCA 압축의 이중 저장 방식
- 사고 이전·이후 증거 보존
- 메모리 및 저장 공간 예산 제한
- 비동기 저장 및 명시적인 과부하 처리
- SQLite 기반 시간 및 사고 인덱스
- 실제 실행 기반 장애 주입
- 장애 타임라인 및 증거 검색
- 지원되는 시나리오의 재생
- 강력한 Baseline 비교 벤치마크
- QNX 네이티브 기술의 사용 증거
- 재현 가능한 CLI 및 Codelab
- 공개 저장소 및 제출 패키지

### P1 — 핵심 기능이 안정화된 후 구현

- QNX 커널 추적 이벤트와 애플리케이션 이벤트의 정교한 연결
- Hotelling's T² 이상 점수
- 저장 예산에 따른 통계 요약 계층
- Incident Evidence Graph
- 자동 원인 후보 제시
- SQLite 및 세그먼트 저장의 장애 복구
- 다중 생산자 동시 수집
- 자동 생성 Benchmark Report
- Linux Native Adapter
- OpenTelemetry 또는 Prometheus 호환 Exporter

QNX 커널 추적 수집 가능 여부는 Phase 0에서 검증한다. 지원되는 경우 특별상 경쟁력을 위해 P0로 승격한다.

### P2 — 해커톤 이후 취업 포트폴리오 확장

- 실제 Linux vLLM 서버 연동
- GPU Metrics 및 DCGM 연동
- Incremental PCA
- Frequent Directions
- Autoencoder 기반 압축 비교
- SIMD 최적화
- CUDA 기반 텔레메트리 처리
- Kubernetes Deployment
- Multi-node Observability
- Distributed Incident Correlation

P2 기능 때문에 QNX 해커톤의 핵심 구현 및 실험을 지연시키지 마라.

---
