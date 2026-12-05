Repaired candidate derivative case 05. The emitted function bodies are
byte-identical to the original candidate after the target preamble.
The uint8_t actual is completed in lines 43–45 and the size_t actual
in lines 46–48 before the positional call at line 49. The same observer
tests both mixed-width results on GCC x86_64-linux-gnu. The tested
native host has 8-byte size_t. The emitted guard preamble is separate
evidence.
