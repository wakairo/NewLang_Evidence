# Lookup maintenance pilot

The public ABI is `uint32_t lookup(uint8_t seed, uint8_t selector)`. For selector 0, 1, 2 the results are respectively seed, 11, 29. The baseline returns 256 for every other selector.

The requested change is to return 47 for selector 3. Preserve every other answer and the ABI. Keep the four-element local array and the guarded indexed read. The routine takes two values, owns its temporary array and must return for every pair of argument values. It must stay within the local array and have no externally visible effects or input preconditions. Keep the implementation in the given language. No dynamic allocation, C foreign calls or unchecked Pank operations are needed.
