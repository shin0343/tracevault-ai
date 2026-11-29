## 5. 프로젝트 전체 아키텍처

다음은 목표 아키텍처다.

```text
QNX 8.0 Target
|
|-- Physical AI Workload
|   |-- Sensor / Input Producer
|   |-- ML Inference Worker
|   |-- Periodic Control Workload
|   |-- Fault Injection Hooks
|
|-- QNX Platform Adapter
|   |-- Native Message Passing
|   |-- Scheduling and Timer Services
|   |-- Kernel Trace Integration
|   |-- Clock and Resource Metrics
|
|-- TraceVault Core Engine
|   |-- Bounded Ingestion Pipeline
|   |-- Preallocated Raw Ring Buffer
|   |-- Feature Extraction
|   |-- PCA Projection and Scoring
|   |-- Incident Trigger
|   |-- Evidence Policy Engine
|   |-- Adaptive Retention
|   |-- Backpressure Controller
|   |-- Evidence Lineage
|   |-- Storage Writer
|   |-- Recovery Manager
|
|-- Local Evidence Storage
|   |-- Raw Event Segments
|   |-- Reduced Telemetry Segments
|   |-- Statistical Summaries
|   |-- SQLite Metadata Catalog
|   |-- Incident Manifest
|
|-- Telemetry Export / Developer API
            |
            v
Host Developer Tool
|
|-- Interactive Dashboard
|-- Incident Timeline
|-- Evidence Explorer
|-- Benchmark Comparison
|-- Fault Replay
|-- CLI
```

플랫폼 의존 코드와 플랫폼 독립적인 알고리즘 코드를 분리하라.

핵심 엔진은 가능한 한 QNX와 Linux에서 동일한 코드가 사용되도록 한다.

권장 인터페이스는 다음과 같다.

- IPlatformClock
- IEventTransport
- IResourceMonitor
- ITraceCollector
- IStorageBackend
- ICompressionModel
- IRetentionPolicy
- IReplaySource

실제 필요성 없이 모든 컴포넌트를 추상화하는 오버엔지니어링은 피한다.

아키텍처 선택의 근거는 ADR에 기록하라.

---
