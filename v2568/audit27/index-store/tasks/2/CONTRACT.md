# In-memory record store with two indexes

The baseline implements this C ABI.

```c
int32_t run_index(const uint8_t *commands, size_t n,
                  uint8_t *results, size_t cap);
```

The caller supplies two live initialized nonnull regions of the indicated
lengths, disjoint from each other. The input is read-only. A request is a
sequence of four-byte commands `[opcode, a, b, value]`. Its output contains
one four-byte response `[status, key, tag, value]` per command, in order.

- Return 2 without allocating or changing output if n exceeds 256, n is
  not divisible by four, or cap is less than n. An empty valid batch returns
  0 without allocating or changing output.
- A nonempty valid batch first allocates a zero-initialized 32-byte primary
  table and a zero-initialized 16-byte reverse table, in that order. Return
  outer status 3 with the output untouched if either allocation fails.
  Release any successful allocation exactly once. The live state starts empty
  for each batch and persists between its commands. The outer status is 0 once
  the batch runs, including batches with individual failed commands. Keep all
  output bytes beyond n and all input bytes unchanged.
- Keys and tags each range from 0 to 15. The primary table represents tag
  plus one in bytes 0–15 and the value in bytes 16–31. Zero in the tag
  slot means there is no record. The reverse table stores key plus one at
  the tag position, or zero for a free tag. At every command boundary,
  the tables agree and each live tag identifies one key.
- Opcode 0 is PUT(a key, b tag, value). It inserts or replaces a record,
  removes that key's previous reverse association when applicable, and
  responds with the new record. The baseline returns status 4 when a
  different key holds the requested tag. This conflict leaves the state
  unchanged.
- Opcode 1 is DELETE(a key), and returns the deleted record when present.
  Opcode 2 is GET BY KEY(a key) and opcode 3 is GET BY TAG(a tag).
  Both lookup kinds return the corresponding key, tag and value.
  DELETE and both GET variants ignore b and value. Missing records give
  status 1. Unsupported opcodes and out-of-range operands give status 2.
- A successful response begins with 0. All failure responses have status
  followed by three zero bytes. A failed per-command allocation gives
  status 3. Validate operands and decide miss or conflict before any
  per-command allocation. Lookups allocate nothing.
- Each mutating PUT or present DELETE attempts two zero-initialized
  temporary allocations of 32 and 16 bytes, primary first. Copy the
  indexes and prepare both changes in these work regions before committing
  both to the live tables. Preserve both live tables if either allocation
  fails, ending any partial temporary allocation. End all successful
  temporaries once. Keep the live owners for the full batch and release
  them once at its end.

## Maintenance request 2 — swap tags between two keys

Implement opcode 4 as SWAP TAGS(a key, b key); ignore the value operand.
Return status 2 for an out-of-range key. Return status 1 if either record
is missing, including a missing key used twice. If the same existing key
is used twice, return its current record with status 0 and no temporary
allocations. These paths preserve both tables.

For distinct present keys, exchange their tags, keep their values with
their original keys, and update both reverse associations atomically via
the existing two-allocation transaction. On either allocation failure,
return status 3 and preserve both tables. On success return the new record
at key a. Follow the baseline rules for PUT, including status 4 on an
occupied tag, for all other opcodes, allocation sizes and order, releases,
and the public ABI.
