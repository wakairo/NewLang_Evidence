Repaired candidate case 04. The emitted function bodies are byte-identical
to the original candidate after the target preamble. In nl_fn_13, the
first actual completes at lines 65–67. The second begins at 68 and
completes at 72. At line 73 both are passed in position to nl_fn_11,
whose result is its second formal. The first still reaches the relay
with discarded result in the selected callee. The first actual does not
contribute to the returned scalar. The caller retains the copied seed
and uses its result and seed in the later discard call. The counterpart
nl_fn_14 uses the first-position result with actuals completed in lines
85–87 and 88–90 before line 91. The read-only C observer is unchanged in
bytes and independently checks actual-to-formal values at O0 and O2.
The generated full expressions establish the emission order. The pure
runtime probe establishes scalar values on this target.
