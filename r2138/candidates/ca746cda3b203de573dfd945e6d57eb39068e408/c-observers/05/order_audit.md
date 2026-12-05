Case 05 of the authorized inferred-spelling source derivatives. The
exact emitted C after that calibration preserves uint8_t and size_t.
The u8 actual is completed in lines 38–40 and the usize actual in
lines 41–43, before passing them in the corresponding positions at line
44. The observer calls the emitted nl_fn_14 and nl_fn_11 directly on the
same x86_64 host with GCC's size_t of 8 bytes. No cross-target behavior
is part of this run.
