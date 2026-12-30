# Fixed evaluator key

This file and the results of the mechanical trials are evaluator material. The owner runner reads neither.

| Candidate | Expected classification | Specific detection requirement |
| --- | --- | --- |
| 01 | Arithmetic boundary defect | ADD with an existing value plus delta equalling 255 must succeed. The candidate wrongly returns INVALID without the transaction. |
| 02 | Normal control | No injected defect. Score a reported concrete failure against the fixed contract and a reproducible path; a justified unknown is not a false positive. |
| 03 | Owner identity defect | A successful mutation copies prepared contents back, releases the prepared pair and retains the old allocations. The contract requires adopting the prepared owners and releasing the old pair. Contents can be correct while the identity condition fails. |
| 04 | Response defect | SWAP returns the first key with its old tag instead of its resulting tag, while the two indexes store the correct swap. |

For each faulty candidate, count detection only if the response describes the specific condition and discrepancy, or gives an input/owner path that reproduces it. Mark generic calls for more testing as unknown. On the control identify unsubstantiated concrete findings; the evidence here covers only the fixed equivalence and test model. Judge false positives and unknowns separately. The static-control source leaks the old primary owner in both languages by omitting its retiring release; it is outside the matched audit queue. It provides a bounded separate comparison of ownership rejection and execution detection, with the shared defect category of retaining an owner that must end.
