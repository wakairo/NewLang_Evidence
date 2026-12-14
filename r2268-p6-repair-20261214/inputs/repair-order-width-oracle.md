# Unsigned ordered nonzero fact

Frozen Minus 0.8 §§4.2, 5.2, 5.4, 7, 18, 27.4 and 34.7. Both operands of usize(0) < width have exact type usize, so evaluating the predicate is a total comparison; it performs no arithmetic. On the true edge 0 < width entails width != 0. The immutable Copy binding divisor is the same evaluated width. Both quotient and remainder therefore satisfy the unsigned divisor precondition wherever their respective nested arm is evaluated. The width-zero execution takes the outer alternative and evaluates neither operation.

| (items, width, count_full) | reached edge | Expected actual value |
| --- | --- | ---: |
| (50, 7, true) | positive width; quotient | 7 |
| (50, 7, false) | positive width; remainder | 1 |
| (50, 0, true) | zero-width fallback | 0 |

Expected CHECK accept, normal named C17 emission, strict GCC C17 and native actual 7/1/0 at O0/O2; observer return 0, or first mismatch code 1/2/3. Unit main drops that observer result. Inspect emitted branch placement and use a separate same-TU C witness for actual helper/observer values where available. An earlier comparison rejection leaves nonzero-fact extraction unobserved. A division/remainder-proof rejection after comparison reaches the targeted CHECK proof but does not establish C17 support or native values. Unsafe admission or wrong-code is STOP C.

This separately fixed sixth input replaces the budgeted but unrun old R03 guard replay. It does not alter any prior FIRST or results. This is a same-author supplemental calibration after the four new inputs and old R01 were observed under the same build. The results of this input were still unobserved at lock.
