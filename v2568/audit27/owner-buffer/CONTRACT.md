# Owner-buffer maintenance change

Keep the existing C ABI, `rebox(const uint8_t *in, size_t n, uint8_t *out, size_t cap, size_t *used)`. The three ranges are non-null, live, initialized and disjoint; the caller supplies a valid `size_t` output location. Legal input sizes can be zero. The body rejects `n > 4096` or `cap < n+1` with status 2, used 0, and unchanged out.

For every valid size, copy the input into the first buffer of n+1 bytes, move the original allocation from Source to Sink, and attempt to reserve a second buffer of n+2 bytes. On successful allocation, copy the existing logical bytes, append byte 211 and publish n+1 bytes. Leave out beyond used unchanged. Release both successful allocations exactly once and never release an allocation before the succeeding state has been prepared. On a failed first allocation, return 3 with used 0 and unchanged out.

Make the following one change to the baseline. If the second allocation fails, return 3 and publish a snapshot of the old buffer contents and original length n. Leave all remaining bytes of out unchanged, and release the original allocation exactly once after publishing. Preserve every other path, the allocation order and the ownership transfer. Keep the implementation in its original language; in Pank use the existing HeapArray workflow.
