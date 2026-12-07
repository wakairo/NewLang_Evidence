# P6 Bool and history repair predictions, fixed before replay

The exact C source is extracted byte-for-byte from the public disposition. It
should reach CHECK 0 then C17 and named 4 on 23da2985, with zero output and an
unchanged named file. The u8 contrast should emit and pass strict C17.

The P6 named case passes the same original Reading twice to a Bool-first callee
and once to a record-first callee. Expected positional values include 218 and 53
at the declaration indices, Bool true and false, the returned 218, true and
false, and independent retained caller field reads of 218 and 53. Under the
same candidate gate, prediction CHECK 0 and C17 4. Formal uses and observations
are ordinary Copy and discard under the existing selected source.

The P6 evaluation-order case predicts 209 then 51 in the constructed item, then
the (2,3) comparison returns true, then the relay reads 209 and returns true.
On the second invocation the (3,2) comparison returns false, then the relay
reads 26 and returns false. Caller keeps 26 and 147. Predicted CHECK 0 and C17 4
on the original candidate. The neighboring scalar u8 actual in the Bool
position should fail CHECK without altering output; the scalar-only Bool
probe is a routing comparison with states and bytes preserved on re-run.

Both historical test entry points should reach the old P605 full-header digest
assertion on 23da2985. Its expectation is kept. No independent F/R source or
oracle was used.
