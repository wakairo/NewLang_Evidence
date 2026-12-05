# P2134 FIRST · preserve two actual post-loan Copies without requiring names

Actual main c97b36ed9d8245efb258eb387bb9baafb87a30df · Draft17.46 §§17.32.7, 19.1.
Each case keeps the two already selected original locals, one Array Copy, the
same selected Some-only scoped Change, and both post-loan observations in
source order (route, then kind). Bare field expression items use the ordinary
discard of a u8 Copy. In a mixed form the one received Copy is discarded next,
after both reads. Keep explicit normal entry unit and the existing loan forms.

The Array-first named controls should pass. Some at index 2: display 53, one
store into original route 144→53, sibling kind 37. None at index 3: fallback
19, zero writes, destination (kind 37, route 144). Mixed first direct, mixed
second direct, both direct Some and destination-first both direct None should
show the same outcomes after qualification but currently predict SOURCE
ARRAY4-FORM-UNSUPPORTED from the exact post-loan subject/statement fence.
Every owned field read must still identify the original place/child at its
current fact after both loan closes. Native should show each actual operand and
field read once, in source order.

Duplicate field, wrong original, a missing named discard and a wrong named
discard are outside this selected pair. Index 4 in an otherwise eligible form
must reach ordinary CHECK bounds after the source fence is corrected. Refusal
must emit no C and preserve existing output bytes/identity and absent output.
Successful output must roll back when a reached allocation fails, with complete
recovery. The alternate §21.4a/b nominal fan-out control is predicted to already
reach C17 with two direct typed copies of the same pattern-bound usize 1097;
named Count producers and transitive consumers are not the selected increment.
