# Two owners transferred between functions

The existing function has this C ABI.

```c
int32_t update_pair(const uint8_t *in, size_t n,
                    uint8_t *left, size_t left_cap,
                    uint8_t *right, size_t right_cap,
                    size_t *left_used, size_t *right_used, uint8_t mode);
```

The caller supplies five live, initialized, mutually disjoint regions. They are
nonnull even if a byte extent is zero. The input is read-only. Incoming output
bytes and both incoming lengths are meaningful, and may have arbitrary values.

- Reject mode 3 or above, input length above 4096, or capacity below `n + 1` on
  either side. Return 2 before allocating, with unchanged outputs and lengths.
- For every valid request, use the existing temporary-allocation layout below.
  A failed allocation returns 3, with both outputs and lengths untouched.
  Stop allocating after the first failed attempt, and release any successful
  temporary allocation exactly once.
- Mode 0 publishes both lanes and returns 0. Each lane receives the original
  input followed by one marker byte, 17 for left and 211 for right. Set its
  used length to `n + 1` and leave all remaining bytes untouched.
- The baseline treats mode 1 like mode 0. Mode 2 cancels after preparing the
  temporaries, returns 3, and leaves both outputs and lengths untouched.
- Keep the input unchanged. Release each successful temporary allocation
  exactly once on every path. Checks and fallible preparation precede any
  publication. Here publication means writing output bytes or used lengths.

## Maintenance request

For a valid, successful mode 1 request, prepare and publish only the left
lane. Preserve the right output and right used length byte for byte. Still
make the original allocation attempts, in the original order and sizes. Keep
the right portion of the zero-initialized temporary storage zero through
release. Return 0 on success. Preserve modes 0 and 2, the invalid-input and
allocation-failure behavior, and the public ABI. Keep the stage's existing
ownership structure. Use the source language's ordinary safe constructs.

## Existing allocation and ownership structure

Use the same two zero-initialized allocations and attempt order as stage 2. Move the temporary owners into the existing preparation function and onward to its completion function. Keep the full, left-only and cancel dispositions and the existing transfer between helpers. Return or release each temporary exactly once along its path.
