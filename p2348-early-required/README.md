# P2343 / Draft #2348 Early and Required qualification

- Base 2b76722a28d3096c0b178501625d3331ccc14634.
- Original Draft 033139e3d0d4bd4adfce193742ceece93f36e7ee.
- Repair b962671ad6038f9cb94de7a7634b4143584146e2. The follow-up is test-only.
- `first-get.json` records the three original Early comparisons; `required-first-get.json`
  records the eight additional Required suites. The hosted job logs are from the
  original pin. The independently retrieved Failed artifact ZIP was unavailable
  through its signed redirect. Logs and native data are retained directly.
- `required-compare` records the same input in the original baseline and candidate.
  The local combined repair suites are recorded per host and sanitizer. The normal
  adjacent suite's initial environment failure and corrected toolchain run are
  separate. `review.md` and `review-observations` record P-side Option A.
- The original compiler, source, historical oracle and runtime fixtures still
  have their original Git identities. Compilers and generated executables are
  reproducible; this archive retains the inputs, status, diagnostics, receipts
  and generated C needed for the report.
