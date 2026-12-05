# Frozen FIRST, P2137 direct Copy calls

Rule under test — Draft17.46 §§13.5c, 18.1, 19, 21.8. In a straight-line nonrecursive ordinary call graph, dependency-free Copy scalar actuals bind to their own registered formals in source order. Calls evaluate actuals once, including actuals paired with unused formals. The caller receives the real result as a fresh binding or discards a permitted result. No loan, field, runtime guard, or effectful statement is part of the proposed subset.

- two.nl: forward = 37, backward = 186, after = 37. CHECK predicted 0, baseline C17 predicted exit 4 (two u8 actuals).
- nested.nl: calls marker() → 73, inner take_right(17,212) → 212, forward(1037,73,212) whose take_right(212,73) → 73. Call order is actuals left-to-right then the callee. answer = held = 73, unchanged = 212. CHECK predicted 0, C17 predicted 4. This also varies definition order and explicit Return independently.
- unary.nl: answer = held = unchanged = 91. CHECK/C17 predicted 0 as control for the supported scalar leaf.
- unit_helper.nl: observe receives 4097 and 154 in that order, retained = 154. CHECK predicted 0; baseline C17 predicted 4.
- arity.nl, type.nl, shadow.nl: CHECK predicted nonzero because of wrong arity, wrong exact parameter type, and a visible local shadowing the ordinary callee. Provide no C stdout and preserve any preexisting named output.

Post-adoption base expected to be identical to original pin for these receipts. Measure from both unmodified pins. Success requires genuine checked direct invocation, distinct invocation/formal identity, typed C using actuals rather than replayed constants, strict native results and source-order calls. Adjacent control and effect shapes keep existing routing and diagnostics.
