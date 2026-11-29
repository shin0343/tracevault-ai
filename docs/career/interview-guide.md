|Interview prompt|Evidence-based answer|
|---|---|
|What did an early metric conceal?|A smaller payload did not imply a smaller SQLite file. Count complete file bytes and enforce a separate native archive ceiling.|
|Why a ring baseline?|Delayed detection needs pre-trigger context. Comparing only with fixed sampling would attribute ring-buffer benefits to ML.|
|When did PCA help?|Perturbing channel correlation broke the learned one-dimensional relation during drift. Delay alone could detect compute and sleep faults.|
|Where is the budget trade-off visible?|At 3,200 complete bytes, retaining routine coefficients displaced two required raw context records. A matched ring kept both.|
|What survives interruption?|Completed checksummed native records before the first invalid/truncated frame. Missing footer yields an incomplete result. Target power failure has yet to be tested.|
|How would you defend a p99 claim?|Give the measurement interval, sample count, warm-up, ordering and baseline. The 5 × 10,000 host result missed the 5% goal.|
