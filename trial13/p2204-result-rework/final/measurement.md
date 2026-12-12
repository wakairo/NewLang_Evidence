# #2204 P6 rework

The first inputs and executable are pinned to the public Draft #2206
e45bef97d4b256c8264bbd823e21cf11922b3f1d. These are P's inputs.
The preceding main FIRST and initial Draft qualification are archived
at NewLang_Evidence commit 30d702fda4f1f88f92b3a415b72fd67d2c522457.

1. An ordinary direct Result<usize,u8> call supplies the MATCH operand.
   The normal arm wraps its payload as another Ok and the explicit Err
   Return uses a separate local Copy. The normal value is then passed to
   a by-value ordinary helper. Both runtime input choices on the old
   compiler fail registration at RESULT-MATCH-CONTINUATION.
   CHECK and both C17 output modes return 3. C17 stdout is empty and
   the existing named file is unchanged. Direct scalar-only MATCH,
   local Copy tail, and readonly call inside the scalar Ok are controls.
2. The known Ok producer returns the ordinary parameter value directly.
   CHECK succeeds on e45bef97, while both C17 output modes return 4
   (V1-BACKEND-UNSUPPORTED) with zero stdout and the named file intact.
   Inspection of the source-issued graph at the same pin shows tag 1
   package 13 with payload 0 where its constructor operand is 12.
   The known Err control lowers; its tag differs from the replay variant.

The existing normal-arm frame validation remains mandatory. A normal
Result outcome now checks its complete loose Copy package, tag, and
typed scalar payload ownership in the issuing arm world. Different
normal result types still fail. The known variant's lexical replay
consumes a Copy of the package; the ended input retains the source
constructor's original payload, with no live ownership attached to that
historical package. The retained arm and Return are still the genuine
existing CHECK artifacts and no C17 validator or emitter has changed.

The regression driver compares intact strict C17 with a separately
instrumented copy. It observes the ordinary producer exactly once,
the success helper once on Ok and never on Err, and the separately
observed caller tag and payload. Probe observations check actual/formal,
normal arm, input package and target-qualified Return. The two new OOM
inputs independently reach the rewrapped-normal path and the
known-scrutinee Copy path, using the existing rollback driver.
