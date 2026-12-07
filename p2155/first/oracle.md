# P6 trial 6 FIRST, before formal or C17 edits

The plain control has both fields and a real Bool companion. It should reach
CHECK, actual owned and native with 71, caller 71/194 and flag true. Expect
SOURCE but CHECK signature refusal for plain nominal result in roundtrip,
constructed-result, result-and-replace, wrong-return and wrong-actual. After
ordinary result support the first read is 71, the caller retains 71/194, and
the returned Copy is independent. The constructor helper stages tag before
code. Runtime nested inputs should be 61,173,149,89 in that order. It returns
and reads a real 173, leaving the 23/199 original and later tag 61 intact. Bad
return and actual must fail their own exact typed checks.

The ordinary local-replace input should pass CHECK and actual owned before a
C17 refusal. Its callee-local original is the formal, the old byte is 71,
one write produces 203 at declaration index 1 and stamp stays 194. The caller's
record remains 71/194. The result-and-replace sibling chooses index 1 on the
reversed declaration, returns the actual updated Copy 71/203, observes the
true displaced 194 and keeps the caller's 71/194. The scalar-only predicate
uses true and false without an unrelated IF. Baseline expected CHECK/owned
success, C17 refusal at the shared predicate shape gate.

One and three fields, usize and Bool members, two different ordinary nominal
identities and an applied family formal are independent selection probes.
Expect each to stop at SOURCE or registration under the closed forms. They
are not proposals to enable those sources. Any failed C17/named path emits
no C and retains pre-existing output or absence. Keep the end-to-end completion
target type-general beyond these examples and record deferred boundaries.
