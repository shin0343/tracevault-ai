# TraceVault AI

Embedded inference teams need original evidence when a model stalls or its inputs drift. A tight storage budget makes continuous raw capture expensive. TraceVault keeps raw records around a detected incident and stores compact principal-component coefficients for routine observations.

The C++ inference producer runs on QNX 8.0.0. A fixed-capacity queue feeds a native QNX message stream. The archive enforces a complete file budget and checks each record on readback. A local web console can inject delay in the QNX workload, then show original inputs, reconstructed observations and explicit evidence losses.

A QEMU x86-64 run verified 400 Native IPC deliveries with no drops, C++/Python projection parity and kernel trace markers. At a 3,200-byte cap on three new seeds and three controlled fault types, the policy with a 25% routine allocation retained all 99 raw incident-context events and 270 routine coefficients. The matched-detector ring retained all 99 raw events and zero routine coefficients. A 50% routine allocation retained 71 of the same 99 context events. The repository includes the inputs, results, build steps and limits.

**Category**
Developer Tooling & Host Tools
