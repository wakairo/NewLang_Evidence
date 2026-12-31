# Validation before any paid author calls

The sealed suite is committed before authoring. It contains 372 original scenarios and 39,515 step observations in 21 property groups. That includes stateful interleavings, cursor exhaustion on both sides, generation counters past 255, revisions past 255, ID gaps, ordered zero-producing updates, failed-prefix results followed by a new write, and retirement while a newly opened view pins a receipt.

| Independent implementation | Strict correct groups | ASan + UBSan correct groups |
| --- | ---: | ---: |
| C17 | 21/21 | 21/21 |
| Pank generated C17 | 21/21 | 21/21 |

The C reference uses native structs and copies the whole candidate image. The Pank reference uses explicit bounded byte slices and two disjoint RAM subspans. The abstract oracle directly interprets cells, receipts, cursor states and failure-prefix events. A reference passing both execution configurations is a feasibility check. Scored author candidates must also pass an independent proof review of each counted group.

| Injected semantic mistake (C reference, one change each) | Surviving jointly observed groups |
| --- | ---: |
| Jumps out again after switching direction from exhaustion | 17/21 |
| Stores an incorrect retirement floor in an ID gap | 16/21 |
| Ignores a view pinned exactly at the retirement cut | 19/21 |
| Compares values instead of write versions and misses ABA | 18/21 |
| Evaluates a transaction predicate against its base instead of its staged prefix | 19/21 |
| Omits bytes equal to the active image when writing the inactive image | 1/21 |

The reference implementations, six controls and sealed inputs are private calibration material. The package delivers only clean-room task code and the hash of the hidden inputs. The Pank validation compiler was built from `e165edcdaee105632f821ff88d74baec78dddc5b`, executable SHA-256 `2f8fe83611120b89be75e1074b21276c118a263481d486e32bfb49d75d8cfca6`. The runner self-test used 14 injected replies. It exercised the three pairs of mandatory stages, further revisions after green public receipts, separate arm caps, reduced reservation, comparison at matched spend, expiry, archive round-trip and independent-result aggregation. Paid calls on this fixture are zero.
