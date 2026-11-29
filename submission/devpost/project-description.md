## Why we built TraceVault AI

A latency alert can tell an embedded ML team when an inference stalled. Diagnosing the incident takes the original inputs and prediction around the spike. Continuous raw capture quickly fills a fixed storage budget. TraceVault AI keeps the evidence needed to replay an incident and uses the rest of the budget for compressed routine observations.

## How it works on QNX 8

A C++ inference producer writes to a fixed-capacity queue. A separate streaming path uses native QNX message passing. The QNX archive writer stores raw observations around detected faults and one principal-component coefficient per retained routine observation. Every stored record has a CRC. The reader recovered a verified prefix of 55 records after a forced writer exit.

In the live console, inject a delay into the running QNX workload and inspect the original inputs, duration and classifier probability for the selected event. The console labels reconstructed and missing payloads. A separate kernel trace has TraceEvent markers bounding the injected fault and native message calls.

## What we measured

At the same 3,200-byte complete archive cap on QNX 8.0.0 x86-64 in QEMU, the matched ring kept 99 of 99 raw context events over nine fault runs. A 25% routine allocation kept those 99 events and 270 PC1 records. A 50% routine allocation kept 71 raw context events and 549 PC1 records. The 25% ceiling is an opt-in configuration. Capture increased median inference-path p99 from 9.006 to 10.007 microseconds across five emulated pairs. The 5% goal remains open, along with physical-device timing.

## Try it in your browser

[Open the interactive QNX demo](https://tracevault-ai.pages.dev/) to inspect a recorded delay, replay the prediction from its raw inputs, and compare the measured archive policies.

## Reproduce it

[Open the hands-on Codelab](https://shin0343.github.io/tracevault-ai/codelab/) to build, capture and replay. [Target build and test instructions](https://github.com/shin0343/tracevault-ai/blob/v1.0.0-rc1/docs/qnx/QNX_EVIDENCE.md) cover the SDK, target check and trace. The [evaluation report](https://github.com/shin0343/tracevault-ai/blob/v1.0.0-rc1/docs/evaluation/QNX_REPORT.md) links the raw data, seeds and policy details.

**Category**
Developer Tooling & Host Tools
