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

## Implemented paths

The producer publishes to a fixed SPSC queue. Its worker serializes v1 CSV to stdout. A target pipeline can pass that stream through qnx_stream and into the C++ archive writer. The writer scores each observation and delays commitment by three records to retain pre-trigger context. Its byte budget includes the header, CRCs, original or projected records and closing summary. A reader returns the validated prefix when interrupted and exits with an error on incomplete input. The format currently supports little-endian IEEE-754 systems.

On the host, dashboard.py starts the same workload, reads stdout incrementally and applies the Python policy into a SQLite snapshot. Web actions signal an actual producer process. Historical benchmark exports retain source CSV for auditing. The interactive live path only writes the SQLite snapshot. The SQLite payload ceiling, complete C++ file-length ceiling, and filesystem allocation in blocks are three distinct quantities.
