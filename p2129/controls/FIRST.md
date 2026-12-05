# P2129 independent FIRST

Pinned untouched main 39e0c1324ac6527f94c5d94bf15ed8d8c8fc4a24.
For admitted unit sources, REQUIRE CHECK → owned → strict C17/native,
with no native stdout. Observe the original roots and values separately.

- array-first-some: index 2, Some(81), report 81, exactly one write on original
  Settings.retry, displaced 13, current retry 81, sibling mode 167.
  Predicted CHECK/C17 success on adopted main.
- destination-first-some: the same actual index, arm and destination state.
  Only the two independent initialization statements are exchanged.
  Predicted baseline SOURCE profile rejection; if qualified, destination
  initialization must be first in emitted C.
- destination-first-none: index 3, None, report 29, no destination write,
  Settings.retry 13 and mode 167. Predicted same baseline SOURCE refusal.
- destination-late and destination-first-wrong-write-root: reject before any
  C output, existing named output intact. The late destination cannot be
  used while the loan is open; the Array is not the independent destination.
- destination-first-bounds: reject before any C output, existing named output
  intact. If source eligibility is recognized, CHECK must reject index 4.
- nominal-literal: whole-copy of the exact Sample<usize> with mark 19 and
  count 769. Predicted success using the adopted typed literal.
- nominal-named: same ideal values with a local usize producer; predicted
  nominal-body rejection. Draft17.46 §21.4b explicitly defers this producer.
