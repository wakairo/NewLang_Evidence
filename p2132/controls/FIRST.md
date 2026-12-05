# P2132 FIRST · normal completion of a local Array update

Pin 39e0c1324ac6527f94c5d94bf15ed8d8c8fc4a24, Draft17.46 §§17.32.7 and 19.1.
One zero-argument unit entry, one literal Array<Option<u8>,4>, one independent
two-u8 destination before its read loan, one exhaustive scalar match and an
existing scoped Replace in Some. The only positive delta removes the final
unit expression after the two existing post-loan field Copies and discards.
The Some writer and the read loan spellings stay intact.

- Some index 0: actual original child has payload 73, report 73, one Change
  at the original active field, old 64 -> current 73, sibling reserve 101.
- None index 1: actual original child has no payload, report 31, zero
  destination writes, current active 64, sibling reserve 101.
- In both, the read and optional write loans close, and the two post-loan
  Copies read the actual original destination. Entry completes normally with
  unit and closes both lexical owners. Compare emitted C bytes per branch.
- Prediction on unchanged compiler: explicit outer tail passes CHECK,
  public owned and strict C17/native; implicit outer completion first fails
  SOURCE with ARRAY4-FORM-UNSUPPORTED. A scalar tail and an abrupt Return
  are outside this selected normal-completion variant. Index 4 still fails
  ordinary bounds after admission. An escaped writer remains rejected.
- Every refused C17 path must leave stdout empty, preserve the bytes and
  identity of a pre-existing output and leave an absent output uncreated.
